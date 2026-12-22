# Design

## Context

A motivação está em `proposal.md` (Why), e os requisitos em `specs/`. O código atual foi
executado contra as duas edições publicadas, num cache e num banco à parte:

| Edição   | Descoberta                   | Download | Extração                          |
|----------|------------------------------|----------|-----------------------------------|
| VER_2026 | ok, 94 listas                | 94/94    | falha: `IntegrityError`           |
| PAS_2026 | falha: sem PDF da Etapa 1    | 91/91 *  | ok, 16.510 notas conferidas *     |

`*` com a descoberta do PAS substituída em memória.

**Índice do PAS.** Em 2023 a 2025 os PDFs das Etapas 1 e 2 estão no índice. Em 2026 há
um nível a mais só para elas:

```
  PAS_2023..2025/                    PAS_2026/
    +-- LG1nnn000.pdf                  +-- etapa1_index.html --> LG1064000.pdf
    +-- LG2nnn000.pdf                  +-- etapa2_index.html --> LG2064000.pdf
    +-- etapa3_index.html              +-- etapa3_index.html
          +-- [etapa3_]listao.html           +-- listao.html
```

O HTML é novo, mas os links seguem o padrão que as regex atuais aceitam. Os PDFs do PAS
2026 usam os layouts por objetivas de 2025, então o interpretador não muda.

**Linha repetida.** Em 16.176 linhas do Verão 2026 há um único caso, em `LG065601.pdf`.
A repetição está no próprio PDF. Ela viola `UNIQUE (curso_id, inscricao)`, e o
`sqlite3.IntegrityError` não é `ExtracaoErro`, a única exceção que `executar_extracao`
trata por edição. Por isso o comando inteiro cai, antes de chegar ao PAS 2026.

**Contêiner.** A imagem atual foi construída e executada nesta máquina, sem mudança, com
uma cópia de `dados/` e as dez edições: 39 s na primeira subida, com reextração, 3 s ao
reiniciar e pico de cerca de 100 MB. `preparar` só troca o banco quando todas as edições
passam. Com uma falha, a página segue com o banco antigo e a extração se repete a cada
subida, então as duas correções acima também são necessárias para o contêiner.

## Goals / Non-Goals

**Goals:**

- Descobrir as duas estruturas de índice do PAS sem condicional por ano.
- Tolerar só a repetição observada, mantendo o interpretador estrito para o resto.

**Non-Goals:**

- Mudar o esquema. A restrição `UNIQUE` continua como última defesa.
- Capturar `IntegrityError` de forma genérica em `executar_extracao`. Isso esconderia
  defeitos do código como se fossem problemas da lista.

## Decisions

### Descoberta do PAS: índice primeiro, página da etapa depois

Para cada uma das Etapas 1 e 2:

1. Procurar o PDF no índice, com a regex atual. Um achado resolve; mais de um é erro,
   como hoje.
2. Sem nenhum, seguir o link `etapaN_index.html` do índice e exigir exatamente um PDF
   da etapa nessa página, com a mesma regex.

O erro cita a etapa e o último endereço consultado. A descoberta termina antes de
qualquer gravação, então o cache não é tocado em falha.

*Alternativa*: escolher a estrutura pelo ano (`ano >= 2026`). Fixa no código uma
suposição sobre as próximas edições e quebra se a UEM republicar uma antiga no formato
novo.

### Repetição resolvida na interpretação, antes do banco

A checagem fica no laço que lê as linhas de uma lista de curso, em `interpretar_texto`
e `interpretar_texto_e3`, onde arquivo e página ainda são conhecidos. Uma função comum
em `extracao.py` compara a linha nova com a anterior da mesma inscrição, usando todos
os campos menos `clas`:

- iguais: mantém a primeira e acrescenta a ignorada à lista `repetidas` do resultado;
- diferentes: `ExtracaoErro`, com arquivo, página e inscrição.

Nas Etapas 1 e 2 do PAS não há classificação nem caso conhecido, então qualquer
repetição é `ExtracaoErro`.

*Alternativas*: `INSERT OR IGNORE` descartaria também repetições divergentes, em
silêncio. Relaxar o `UNIQUE` para guardar as duas linhas mostraria o mesmo curso duas
vezes no cartão.

### Relato sem nome e sem mudar o código de saída

Os relatórios das edições ganham `repetidas`, e `executar_extracao` imprime uma linha
por caso, ao lado do aviso de lista vazia, por exemplo:

```
  linha repetida ignorada: LG065601.pdf, inscrição NNNNN-N (mantida a classificação 10, ignorada a 11)
```

Não é falha: o comando sai com 0, porque um código diferente faria `preparar` descartar
o banco novo. O nome fica de fora porque a saída também vai para o log do contêiner.

### Remover o Fly e manter `preparar`

Sai só o que depende do Fly: `fly.toml`, o job de deploy e a seção do README. O
`Dockerfile` já não tem nada do Fly além de um comentário. `preparar` fica porque é o que
o contêiner executa ao subir, e com ele uma edição nova só pede reconstruir a imagem.

O workflow vira `testes.yml`, com o job de testes como está. Como o GitHub usa o workflow
do commit enviado, o próprio push desta change já não dispara deploy.

*Alternativa*: remover também `preparar` e rodar `coletar` e `extrair` à mão antes de
`servir`. Perderia a troca atômica do banco e a reextração por versão.

### Contêiner publicado só em `127.0.0.1`, com o usuário da máquina

Dentro do contêiner o servidor precisa escutar em `0.0.0.0`. Quem limita o acesso é a
publicação da porta, então o comando documentado é:

```
docker build -t resultado-uem:local .
docker run --rm --name resultado-uem --user "$(id -u):$(id -g)" \
  -p 127.0.0.1:8080:8080 -v "$PWD/dados:/dados" resultado-uem:local
```

`-p 8080:8080`, a forma mais comum, abriria a página para a rede. `--user` evita que o
banco e os PDFs novos fiquem com dono root em `dados/`. Para o iPhone, troca-se
`127.0.0.1` pelo IP da rede local, como já se faz com `--host`.

*Alternativa*: um `compose.yaml`. Encurtaria o comando, mas é mais um arquivo para um
contêiner só.

### `conteiner-local` no lugar de `hospedagem`

A spec antiga trata de publicação na internet, e o nome e o propósito deixariam de
descrever o que sobra. Os requisitos de imagem, coleta, reextração e banco preservado
passam para a nova com o mesmo comportamento.

## Risks / Trade-offs

- [A UEM pode corrigir os PDFs: os que foram verificados têm data de 22/12/2026, 12h
  GMT, depois do índice] → As contagens das specs foram medidas nesse dia. A primeira
  tarefa com dados reais as confere de novo. Se divergirem, comparar os PDFs antes de
  ajustar qualquer número.
- [O contêiner e o uso direto compartilham `dados/`] → `extrair` fora do contêiner
  regrava o mesmo banco. Não rodar os dois ao mesmo tempo, e avisar no README.
- [Em sistemas com SELinux aplicado aos contêineres, como o Podman no Fedora, a pasta
  montada pode ser negada] → Citar no README o sufixo `:z` do volume. O Docker desta
  máquina não precisa.
- [As classificações depois da linha ignorada continuam como publicadas, com um salto
  de 10 para 12] → Aceito. Renumerar inventaria um dado que a UEM não publicou.
- [Os testes com dados reais são pulados no CI, que não tem cache] → As duas regras de
  repetição e as duas estruturas de índice têm testes com texto sintético e fixtures.
- [Apagar o volume do Fly é irreversível] → Ele só guarda uma cópia do cache e um banco
  reconstruível. O cache local tem as dez edições.

## Migration Plan

1. Rodar `coletar`, `extrair` e a suíte localmente, com as doze edições.
2. Reconstruir a imagem e subir o contêiner.
3. Push na `main`, quando o usuário autorizar. Só os testes rodam.
4. O usuário apaga o app e o volume no painel do Fly e o secret `FLY_API_TOKEN`.

Rollback: reverter o commit e rodar `extrair` de novo. Depois do passo 4, voltar a
hospedar exigiria criar o app outra vez.
