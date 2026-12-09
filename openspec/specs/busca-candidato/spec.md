# busca-candidato Specification

## Purpose

Localizar candidatos a partir de um nome digitado de forma aproximada, tolerando
ausência de acentuação, erros de digitação e nome incompleto, e ordenar os acertos
de modo que o candidato procurado apareça no topo.

## Requirements

### Requirement: Busca insensível a acentuação e caixa

A busca DEVE encontrar o candidato independentemente de acentuação e de caixa no
texto digitado e no nome publicado.

#### Scenario: Consulta sem acentos e em minúsculas

- **WHEN** a consulta é `ana beatriz goncalves`
- **AND** existe o candidato `ANA BEATRIZ RANGEL GONÇALVES`
- **THEN** esse candidato está entre os resultados

#### Scenario: Espaços irrelevantes

- **WHEN** a consulta traz espaços repetidos ou espaços no início e no fim
- **THEN** o resultado é o mesmo da consulta sem esses espaços

### Requirement: Tolerância a erros de digitação

A busca DEVE encontrar o candidato quando o nome digitado difere do publicado por
letras trocadas, faltantes, excedentes ou por grafias foneticamente equivalentes.

#### Scenario: Troca de s por z

- **WHEN** a consulta é `ANA BEATRIS RANGEL GONSALVES`
- **AND** existe o candidato `ANA BEATRIZ RANGEL GONÇALVES`
- **THEN** esse candidato é o primeiro resultado

#### Scenario: Letra faltando e sobrenome com grafia alternativa

- **WHEN** a consulta é `aron de oliveira de souza`
- **AND** existe o candidato `AARON DE OLIVEIRA DE SOUSA`
- **THEN** esse candidato é o primeiro resultado

#### Scenario: Letras transpostas

- **WHEN** a consulta é `adriana santso frota`
- **AND** existe o candidato `ADRIANA SANTOS FROTA`
- **THEN** esse candidato é o primeiro resultado

### Requirement: Busca por nome parcial

A busca DEVE encontrar o candidato quando a consulta traz apenas parte de seu nome,
desde que cada termo digitado corresponda a alguma parte do nome publicado.

#### Scenario: Primeiro nome e último sobrenome

- **WHEN** a consulta é `adriana frota`
- **AND** existe o candidato `ADRIANA SANTOS FROTA`
- **THEN** esse candidato é o primeiro resultado

#### Scenario: Termo da consulta não presente no nome

- **WHEN** a consulta é `adriana frota` e existe o candidato
  `RHAYRA ADRIANA OLIVEIRA BALESTRIM`, que não tem nenhuma parte parecida com `frota`
- **THEN** esse candidato é classificado abaixo de `ADRIANA SANTOS FROTA`

### Requirement: Ordenação por proximidade

A busca DEVE ordenar os resultados pela proximidade entre o nome digitado e o nome
publicado, e DEVE descartar nomes distantes demais do que foi digitado.

#### Scenario: Correspondência exata em primeiro lugar

- **WHEN** a consulta corresponde exatamente ao nome normalizado de um candidato
- **THEN** esse candidato é o primeiro resultado

#### Scenario: Nenhum candidato parecido

- **WHEN** nenhum nome publicado está próximo o suficiente da consulta
- **THEN** a busca devolve nenhum resultado em vez de devolver acertos distantes

#### Scenario: Limite de resultados

- **WHEN** muitos candidatos são próximos da consulta
- **THEN** a busca devolve os mais próximos até um limite definido

### Requirement: Resposta em tempo interativo

A busca DEVE responder em tempo interativo sobre a edição completa.

#### Scenario: Busca sobre o Inverno 2026

- **WHEN** uma busca é feita sobre os 10.562 nomes distintos do Inverno 2026
- **THEN** a resposta leva menos de 300 ms

### Requirement: Consulta vazia ou curta demais

A busca DEVE recusar consultas que não permitam distinguir candidatos, em vez de
devolver resultados arbitrários.

#### Scenario: Consulta vazia

- **WHEN** a consulta não tem nenhum caractere útil
- **THEN** a busca devolve nenhum resultado e informa que a consulta está vazia

#### Scenario: Consulta curta demais

- **WHEN** a consulta tem menos caracteres que o mínimo definido
- **THEN** a busca devolve nenhum resultado e informa o mínimo exigido

### Requirement: Homônimos permanecem distinguíveis

Candidatos diferentes podem ter o mesmo nome. A busca DEVE devolver cada candidato
separadamente, identificado por seu número de inscrição, sem fundir homônimos.

#### Scenario: Nome compartilhado por três candidatos

- **WHEN** a consulta corresponde a `PEDRO HENRIQUE DE SOUZA`, que no Inverno 2026
  pertence a três inscrições distintas
- **THEN** os três candidatos aparecem como resultados separados
- **AND** cada um traz seu número de inscrição
