# Design

## Context

A motivação está em `proposal.md` (Why), e os requisitos em `specs/`. O que molda o
desenho vem da forma como o PAS é publicado. Tudo abaixo foi medido nas três edições
antes deste documento.

**Estrutura publicada**, diferente da do vestibular:

```
  resultado/PAS_2025/              (index da edição)
     +-- LG1060000.pdf             Etapa 1: PDF único, ~200 páginas, sem curso
     +-- LG2060000.pdf             Etapa 2: PDF único, ~150 páginas, sem curso
     +-- etapa3_index.html
            +-- listao.html        (2023: etapa3_listao.html)
                   +-- LG060021.pdf ... um PDF por curso   (2023: LG3051021.pdf ...)
```

**Uma edição reúne três turmas.** A inscrição traz o ano de entrada e se mantém nas
três etapas:

```
  publicação ->  PAS_2023   PAS_2024   PAS_2025
  2021xxxxx      E3
  2022xxxxx      E2         E3
  2023xxxxx      E1         E2         E3
  2024xxxxx                 E1         E2
  2025xxxxx                            E1
```

O prefixo não garante a turma. Há 78, 54 e 63 inscrições na Etapa 3 de 2023, 2024 e
2025 com prefixo um ano mais antigo, e nenhuma delas aparece na Etapa 2 anterior. Das
42.849 inscrições, 269 têm mais de uma grafia de nome entre as etapas.

**Quatro layouts de linha em três anos:**

| Layout          | Onde                 | Colunas numéricas, na ordem                           |
|-----------------|----------------------|-------------------------------------------------------|
| E12 por matéria | E1/E2 de 2023 e 2024 | CONH.GERAIS LIN.PORT LIN.ESTR RED TOTAL               |
| E12 objetivas   | E1/E2 de 2025        | OBJETIVAS RED TOTAL                                   |
| E3 por matéria  | E3 de 2023 e 2024    | 5 matérias, RED, E3, E2, E1, FINAL, [*], CLAS         |
| E3 objetivas    | E3 de 2025           | OBJETIVAS, RED, E3, E2, E1, FINAL, [*], CLAS          |

Os vocabulários de situação são três: `CLASSIFICADO`/`AUSENTE` nas Etapas 1 e 2;
`APROVADO`, `AP.CT.*` e `LISTA DE ESPERA` na E3 de 2023 e 2024, com um curso por
inscrição e sem opção; e o vocabulário do vestibular na E3 de 2025, com até três
opções.

**A aritmética publicada fecha em 100% das linhas.** Matérias somam as objetivas,
objetivas mais redação dão o total, e o escore final é 2·E3 + 2·E2 + E1. As notas de
E1 e E2 citadas na E3 coincidem com os PDFs das etapas em 21.155 conferências, sem
nenhuma divergência.

**Estado atual do código:** `curso`/`resultado` exigem `opcao`, `cota` e `clas`; o
esquema é criado com `CREATE TABLE IF NOT EXISTS`, sem controle de versão. A busca
agrupa por `(edição, inscrição)`. `Edicao` conhece só `INV`/`VER`.

## Goals / Non-Goals

**Goals:**

- Fazer o PAS entrar pelo mesmo pipeline (coletar, extrair, servir), sem um
  segundo comando nem um segundo banco.
- Manter o vestibular intocado: nenhuma contagem nem cenário existente muda.
- Usar a aritmética publicada como verificação da extração, no lugar de confiar só
  na regex.

**Non-Goals:**

- Uma tabela de turmas ou de pessoas. A turma é montada na consulta, agrupando pela
  inscrição.
- Generalizar o interpretador do vestibular para cobrir o PAS. Os formatos
  compartilham pouco além do cabeçalho de curso.

## Decisions

### `Edicao` ganha o tipo `PAS`, com URL e ordem próprias

`Edicao("PAS", 2025)` tem `id` `PAS_2025`, `titulo` `PAS 2025` e
`ordem = (ano, 2)`. Com isso o PAS de um ano vem depois do Verão do mesmo ano, como
pede a spec de busca. A regra é fixa, não derivada de datas. As datas de publicação
variam (o PAS 2025 saiu em 15/12/2025, depois do Verão 2025, de 04/12/2025), mas uma
regra fixa é previsível. `rotulo` não se aplica ao PAS: o rótulo do cartão depende das
edições em que a turma aparece e é montado na apresentação.

*Alternativa*: um catálogo separado para o PAS. Duplicaria `--edicao`, o laço da CLI
e o relatório por edição, que já tratam cada edição como unidade independente.

### Coleta: cache por etapa e descoberta pelo índice

O cache de uma edição do PAS ganha subpastas `etapa1/`, `etapa2/` e `etapa3/`. Pelo
nome do arquivo não dá para separar as etapas com segurança, porque em 2023 a E1 é
`LG1051000.pdf` e a E3 é `LG3051021.pdf`.

Descoberta:

1. Ler o índice da edição e localizar os PDFs `LG1nnn000.pdf` e `LG2nnn000.pdf`, além
   do link para `etapa3_index.html`.
2. Ler `etapa3_index.html` e seguir o link do listão geral em ordem alfabética
   (`listao.html` ou `etapa3_listao.html`, o que estiver lá). O nome do arquivo não é
   fixado no código.
3. Ler o listão com a mesma regex de links que o vestibular já usa.

A etapa atribuída na coleta é confirmada na extração pelo título do PDF
(`RESULTADO DO PAS-UEM 2025 - ETAPA 1`). Se divergir, é erro.

O restante (gravação atômica, idempotência, falha por arquivo) reaproveita
`coleta.py` como está.

### Extração: módulo próprio com layouts fechados

`extracao_pas.py` reconhece o layout pela linha de títulos de coluna de cada página e
o compara com um conjunto fechado: os quatro layouts da tabela. Título desconhecido
interrompe a edição, como já acontece com a linha não interpretável. Uma linha de
candidato é casada assim: inscrição de 9 dígitos, nome, exatamente N números (N vem
do layout) e o resto, que é situação nas E1/E2 e `[*] CLAS situação` na E3.

O nome termina onde começa a sequência final de N números. Isso evita depender da
posição de coluna, que varia entre páginas no `pdftotext -layout`.

A E3 reaproveita `interpretar_curso` e a decomposição da situação do vestibular. Três
coisas são novas:

- `VAGAS: 16` dentro da linha do curso (2023);
- `VAGAS: (...)` sem total (2024 e 2025), em que o total vira a soma das cotas;
- o vocabulário `APROVADO` / `AP.CT.<cota>` / `LISTA DE ESPERA`, sem opção.

Uma lista sem cabeçalho de curso **e** sem linha de candidato é aceita como vazia.
Cabeçalho ausente com linhas de candidato continua sendo erro.

As verificações aritméticas rodam linha a linha, com tolerância de 0,05. A conferência
das notas de E1/E2 citadas na E3 compara com o que estiver no banco para aquela
inscrição: na mesma edição ou em edições do PAS já gravadas. Extrair o catálogo
inteiro em ordem cronológica garante que E1 e E2 já estejam lá quando a E3 que as cita
for lida. Uma etapa ainda não extraída simplesmente não é conferida.

*Alternativa*: estender `extracao.py` com flags de layout. Misturaria dois formatos
num interpretador cuja força é ser estrito.

### Esquema: E3 em `curso`/`resultado`, E1/E2 numa tabela própria

```
  edicao    + tipo 'PAS'
  curso     sem mudança (E3 do PAS usa os mesmos campos)
  resultado + nota_e3, nota_e2, nota_e1 REAL      -- só PAS
            + materias TEXT                       -- JSON {"conh_gerais": 37.5, ...}
            ~ opcao INTEGER        (passa a aceitar NULL)
            ~ cota  TEXT           (passa a aceitar NULL)
  pas_etapa   edicao_id, etapa (1|2), inscricao, nome, nome_norm,
              objetivas, redacao, total, ausente, situacao_raw, materias, arquivo
              UNIQUE (edicao_id, etapa, inscricao)
```

A E3 é estruturalmente uma lista de curso, e reaproveitá-la mantém uma só forma de
"opção com situação" para a busca e para a página. E1 e E2 não têm curso,
classificação nem opção, e forçá-las em `resultado` tiraria a obrigatoriedade de
`curso_id` e `clas` também do vestibular.

O esquema ganha `PRAGMA user_version = 2`. `conectar` recria as tabelas quando a
versão gravada é menor. Isso é seguro porque tudo é reconstruível a partir do cache,
sem rede.

*Alternativas*:

- Uma tabela única para todas as etapas com colunas anuláveis. Rejeitada pela perda de
  restrições do vestibular.
- `ALTER TABLE` incremental. O SQLite não remove `NOT NULL` com `ALTER`, e recriar
  sai mais barato que migrar dados descartáveis.

### Busca: índice sobre as duas tabelas, turma montada na expansão

`Indice.do_banco` lê `nome_norm` de `resultado` e de `pas_etapa` (68.488 nomes, cerca
de 60 ms por busca, medido). Na expansão, cada nome acertado vira:

- no vestibular, como hoje, os grupos `(edição, inscrição)`;
- no PAS, as inscrições que têm aquele nome em qualquer etapa. Para cada inscrição
  carregam-se **todas** as linhas dela, de qualquer edição do PAS e com qualquer
  grafia.

Uma turma acertada por duas grafias aparece uma vez, com a maior nota de
proximidade. A ordenação final usa a chave
`(ordem da edição mais recente do grupo, proximidade)`, que vale igualmente para
candidatos do vestibular e turmas do PAS.

### API e apresentação

Cada item de `/api/busca` ganha `tipo` (`vestibular` ou `pas`). O item do PAS tem
este formato:

```
  { tipo: "pas", inscricao, nome, rotulo: "PAS 2023–2025",
    rotulo_extenso: "Programa de Avaliação Seriada",
    etapas: [ { etapa: 1, ano: 2023 | null, objetivas, redacao, total, ausente },
              { etapa: 2, ... },
              { etapa: 3, ano, objetivas, redacao, total, final,
                opcoes: [ ...mesmo formato das opções do vestibular... ] } ] }
```

- `nome` vem da linha da etapa mais recente.
- E1/E2 sem linha em `pas_etapa` são preenchidas com `nota_e1`/`nota_e2` da E3, com
  `ano: null` e sem objetivas nem redação.
- `situacao_texto` passa a omitir opção e cota quando forem `NULL`.
- `/api/status` ganha o intervalo do PAS carregado.

## Risks / Trade-offs

**Dados de menores reunidos por trajetória** → As Etapas 1 e 2 são de alunos do 1º
e do 2º ano do ensino médio, e o cartão de turma junta três anos de notas de uma
pessoa. Os dados são públicos, mas o agregado revela mais do que cada lista.
Mitigação: nada muda na exposição (só local por padrão, `--host` explícito, nomes fora
do log do servidor), e o README passa a dizer que o índice inclui o PAS. Os exemplos
das specs usam nomes fictícios.

**Layout novo a cada ano** → Foram quatro layouts em três anos, e o PAS 2026
provavelmente traz outro. Mitigação: conjunto fechado de layouts, com título
desconhecido virando erro na ingestão, e a aritmética conferida em toda linha. Um
layout novo custa um item na tabela, não uma investigação de dados errados.

**Conferência de E1/E2 depende da ordem de extração** → Extrair só o PAS 2025 com o
banco vazio não confere nada contra a E1/E2 de 2023/2024. Mitigação: a extração
padrão percorre o catálogo em ordem cronológica, e a conferência dentro da própria
linha (escore final) vale sempre.

**Grafia de nome divergente** → 269 inscrições têm mais de um nome. Exibir o da
etapa mais recente pode surpreender quem buscou pela grafia antiga. Mitigação: a
busca casa por qualquer grafia, e a inscrição fica sempre visível no cartão.

**Recriação do banco ao subir a versão** → Um banco antigo é recriado vazio na
primeira conexão. Até rodar `extrair`, a página mostra "nenhuma edição carregada".
Mitigação: a mensagem atual já orienta a executar a coleta e a extração, e o README
registra o passo.

## Migration Plan

1. Atualizar o código e rodar `python3 -m resultado_uem coletar`, que baixa só o PAS
   porque o vestibular já está no cache.
2. Rodar `python3 -m resultado_uem extrair`. Na primeira conexão o banco é recriado
   na versão 2, e as dez edições são extraídas a partir do cache.
3. Rollback: voltar o código e rodar `extrair` de novo. O banco é descartável.
