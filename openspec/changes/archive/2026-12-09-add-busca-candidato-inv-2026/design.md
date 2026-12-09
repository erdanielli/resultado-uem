# Design

## Context

Ver `proposal.md` — Why para a motivação, e as specs em `specs/` para os requisitos.

O projeto está vazio: nenhuma estrutura, dependência ou convenção estabelecida. O que
restringe o desenho vem da forma dos dados publicados e do ambiente da máquina, ambos
medidos antes deste documento:

**Os dados do Inverno 2026** (edição completa baixada e medida):

| Medida | Valor |
|---|---|
| Listas de curso (PDFs) | 84 |
| Páginas de PDF | 605 |
| Tamanho em disco | 3,8 MB |
| Linhas de candidato-curso | 25.974 |
| Inscrições distintas | 10.570 |
| Nomes distintos | 10.562 |
| Nomes compartilhados por mais de uma inscrição | 7 |
| Aprovados / lista de espera | 1.114 / 24.860 |

**O formato publicado**, verificado idêntico entre 2023 e 2026:

```
  vestibular.uem.br/resultado/INV_2026/
      index.html  -->  listao.html  -->  LG062011.pdf ... (84 arquivos)
```

O listão geral contém todos os inscritos; as listas de aprovados e de cotas são
recortes dele. Uma única fonte basta.

Cada PDF traz o texto em colunas de largura fixa, com cabeçalho repetido por página:

```
  CURSO: 021 - Administração (Matutino-Maringá)
  VAGAS: 24 (UNIV.: 17 - CT.SOC.: 3 - CT.SOC.NEG.: 2 - CT.NEG.: 1 - CT.PcD: 1)

  INSCR.    NOME DO CANDIDATO        OBJETIVAS REDAÇÃO  FINAL      CLAS   SITUAÇÃO
  24027-0   ADRIANO CÉSAR ANDREOLLA RIBAS  108.3   77.0  185.3      371   L.Espera 3a. Op. (Univ)
  18917-7   OLAVO AUGUSTO JUNQUEIRA F...   120.6  103.0  223.6  *    52   L.Espera 2a. Op. (Univ)
                                                                ^
                                                   coluna de empate, sem título
```

**O ambiente**: Python 3.15, Node 22 e Java 25 disponíveis; `pdftotext` (poppler) e
`rapidfuzz` já instalados; `sqlite3` da stdlib em SQLite 3.54.1, com FTS5 e tokenizer
`trigram` disponíveis mas não necessários (ver Decisões).

## Goals / Non-Goals

**Goals:**

- Separar a ingestão (rede e PDF, executada poucas vezes por ano) da consulta
  (executada sempre), para que um erro no interpretador se corrija sem rebaixar nada.
- Modelar edição, curso e candidato de modo que as outras edições e o PAS entrem
  depois sem remodelagem, mesmo não sendo implementados aqui.
- Manter a busca simples: nenhuma estrutura de índice que precise ser mantida
  em sincronia com os dados.

**Non-Goals:**

- Desempenho além do interativo. 10 mil nomes não justificam otimização.
- Qualquer empacotamento, instalador ou execução fora da máquina do usuário.
- Identificar a mesma pessoa entre edições diferentes (ver Riscos).

## Decisions

### Python para todo o pipeline

`pdftotext` extrai o texto limpo destes PDFs e `rapidfuzz` já está instalado; os dois
pontos mais arriscados do projeto já têm ferramenta pronta e verificada. `sqlite3` é
stdlib. O custo de dependências novas fica próximo de zero.

*Alternativas consideradas*: Node, que exigiria uma biblioteca de PDF menos confiável
para layout em colunas; Java, cujo peso de projeto não se paga numa ferramenta local.

### `pdftotext -layout` + expressões regulares por posição, não uma biblioteca de PDF

As colunas têm largura fixa e o texto é extraível (não é imagem, não precisa de OCR).
Uma regex sobre a saída do `pdftotext -layout` casou **25.974 de 25.974 linhas** da
edição, validada antes deste desenho.

*Alternativa considerada*: `pdfplumber`, que daria coordenadas por palavra e
permitiria detectar colunas geometricamente. É mais robusto a mudanças de layout, mas
é uma dependência nova para resolver um problema que não existe: o layout está estável
desde 2023, e o `pdftotext` já acerta tudo.

### O interpretador falha alto em vez de descartar linhas

Esta é a decisão que o próprio processo de exploração motivou. A primeira regex que
escrevi parecia funcionar — não levantou erro algum — mas engolia o `*` de empate
dentro do campo de situação, corrompendo 23 registros em silêncio. Um interpretador
que descarta o que não entende esconde exatamente esse tipo de defeito.

Então: toda linha que comece com um número de inscrição e não case com o formato
esperado, e toda situação não reconhecida, interrompem a extração com o arquivo e a
linha de origem. As contagens medidas (25.974 linhas, 23 empates, 1.114 aprovados)
entram como teste de regressão, porque são a única defesa contra uma regex que casa
mas casa errado.

### Situação decomposta na ingestão, não na exibição

As 65 strings distintas de situação são geradas por uma gramática de quatro campos:

```
  Ap.Univ-1                 -> aprovado       | 1a | universal     |
  Ct.Soc.Neg-2              -> aprovado       | 2a | social-negros |
  L.Espera 3a. Op. (Ct.PcD) -> lista-espera    | 3a | pcd           |
  Ap.Univ-1**<-Ct.PcD       -> aprovado       | 1a | universal     | origem: pcd
```

Decompondo uma vez na ingestão, a página e qualquer consulta futura trabalham com
campos, não com texto. O texto original fica guardado junto, para que uma variante
mal interpretada seja auditável sem reprocessar os PDFs.

*Alternativa considerada*: guardar só a string e interpretar na exibição — rejeitada
porque espalharia a gramática por todo consumidor dos dados.

### SQLite para armazenamento, busca difusa em memória

A busca varre os nomes distintos com `rapidfuzz` a partir de uma lista carregada em
memória; o SQLite guarda os registros e faz os joins para montar o resultado.

Com 10.562 nomes, a varredura completa mede ~5 ms. Medi 374 ms para 300 mil nomes, o
volume estimado de todas as edições desde 2023 — ainda interativo. Nenhum índice de
busca precisa existir, então nenhum índice pode ficar dessincronizado dos dados.

*Alternativa considerada*: FTS5 com tokenizer `trigram` como pré-filtro, e depois
reordenar com `rapidfuzz`. Está disponível e seria mais rápido, mas resolve um gargalo
que não existe nesta escala e acrescenta um índice a manter. Fica registrado como o
caminho natural caso a varredura algum dia incomode.

### Pontuação por tokens, não o `WRatio` padrão

O `WRatio` do `rapidfuzz` acertou todos os casos de erro de digitação que testei, mas
falha no caso de nome parcial: para a consulta `adriana frota` ele deu **85.5 tanto
para `ADRIANA SANTOS FROTA` quanto para `RHAYRA ADRIANA OLIVEIRA BALESTRIM`**, um
empate entre o acerto certo e o ruído. É o `partial_ratio` interno achatando a nota.

A pontuação precisa exigir que **cada token da consulta** tenha correspondência em
algum token do nome publicado, e combinar isso com a similaridade do nome inteiro. O
cenário do `RHAYRA` na spec de `busca-candidato` existe para travar esse
comportamento.

### Cache de PDFs em disco, separado do banco

A coleta grava os PDFs e nada mais; a extração lê só do disco. Assim um defeito no
interpretador se corrige reprocessando 3,8 MB locais, sem tocar na rede nem no site da
UEM, e a coleta vira idempotente de graça.

### Servidor local mínimo em vez de página estática

A página precisa de busca difusa sobre 10 mil nomes e de joins para agrupar por
candidato. Um processo local que serve uma página e responde às consultas resolve os
dois.

*Alternativa considerada*: HTML estático com os dados embutidos e busca no navegador.
Para esta edição seria viável, mas inviabiliza as 9 edições seguintes (cerca de 300
mil linhas) e obrigaria a reimplementar a pontuação em JavaScript.

### Modelo de dados

```
  edicao     tipo (INV), ano (2026), titulo
     |
  curso      codigo, nome, turno, campus, vagas por cota
     |
  resultado  inscricao, nome, nome_norm,
             obj, redacao, final, ausente, empate, clas,
             situacao_raw, resultado, opcao, cota, cota_origem
```

A chave de agrupamento da página é `(edicao, inscricao)`, não o nome: é o que mantém
homônimos separados. `nome_norm` (sem acentos, maiúsculas, espaços colapsados) é o que
a busca varre.

## Risks / Trade-offs

**Homônimos sem identificador estável de pessoa** → Os números de inscrição reiniciam
a cada edição (5 dígitos no vestibular, 9 com o ano no PAS), então não existe chave de
pessoa entre edições. Sete nomes do Inverno 2026 pertencem a mais de uma inscrição, um
deles a três. Mitigação: o agrupamento é por inscrição, nunca por nome, e a inscrição
aparece sempre junto do nome. A ferramenta não afirma histórico por pessoa, e não deve
passar a afirmar quando outras edições entrarem.

**Regex que casa mas casa errado** → Já aconteceu na exploração, com a coluna de
empate. Mitigação: as contagens medidas viram testes de regressão, e situação
desconhecida ou linha não interpretável interrompem a extração.

**Mudança de layout numa edição futura** → O layout está estável de 2023 a 2026, mas
nada garante a próxima. Mitigação: a falha alta transforma uma mudança de layout em
erro visível na ingestão, não em dados faltando na consulta. O custo é intencional.

**Formato do PAS é outro** → Sem curso nas etapas 1 e 2, colunas diferentes, um PDF
único de 207 páginas, inscrição de 9 dígitos, e notas `AUS` que não aparecem no
vestibular. Mitigação: a `situacao`/`ausente` já estão no modelo e a extração é
separada da coleta, então o PAS entra como um segundo interpretador. Fora de escopo
aqui por decisão explícita.

**Concentração de dados pessoais** → Juntar 84 PDFs num índice buscável por nome muda
a natureza do acesso, mesmo os dados sendo públicos. Mitigação: execução restrita à
máquina local, verificada por requisito próprio na spec de `pagina-consulta`. O banco e
o cache ficam fora do controle de versão.

## Open Questions

- Qual limiar de similaridade descarta um acerto, e quantos resultados a busca
  devolve no máximo. Dá para calibrar contra os dados reais depois que a busca rodar,
  sem mexer nas specs nem no desenho.
- Se a situação legível na página mostra a cota por extenso ou abreviada. Decisão de
  texto, tomável na implementação.
