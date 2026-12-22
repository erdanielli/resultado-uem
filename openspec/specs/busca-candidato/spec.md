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

A busca DEVE escolher os resultados pela proximidade entre o nome digitado e o nome
publicado, DEVE descartar nomes distantes demais do que foi digitado, e DEVE usar a
proximidade para ordenar os candidatos de uma mesma edição.

#### Scenario: Correspondência exata em primeiro lugar

- **WHEN** a consulta corresponde exatamente ao nome normalizado de um candidato
- **THEN** esse candidato é o primeiro resultado da sua edição

#### Scenario: Nenhum candidato parecido

- **WHEN** nenhum nome publicado está próximo o suficiente da consulta
- **THEN** a busca devolve nenhum resultado em vez de devolver acertos distantes

#### Scenario: Limite de resultados

- **WHEN** muitos candidatos são próximos da consulta
- **THEN** a busca devolve os mais próximos até um limite definido
- **AND** a escolha de quais entram no limite é feita pela proximidade, e não pela
  edição

### Requirement: Resposta em tempo interativo

A busca DEVE responder em tempo interativo sobre a edição completa.

#### Scenario: Busca sobre o Inverno 2026

- **WHEN** uma busca é feita sobre os 10.562 nomes distintos do Inverno 2026
- **THEN** a resposta leva menos de 300 ms

#### Scenario: Busca sobre todas as edições

- **WHEN** uma busca é feita sobre as oito edições do vestibular e as quatro do PAS
  carregadas, que somam 80.055 nomes distintos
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

### Requirement: Mesmo nome em edições diferentes

No vestibular os números de inscrição recomeçam a cada edição, então não há
identificação da mesma pessoa entre edições. A busca DEVE devolver um candidato por
edição e inscrição no vestibular, sem fundir edições diferentes, e DEVE manter o PAS
separado do vestibular.

#### Scenario: Nome presente nas sete edições

- **WHEN** a consulta corresponde a um nome que aparece com uma inscrição em cada uma
  das sete edições do vestibular
- **THEN** a busca devolve sete candidatos separados
- **AND** cada um traz sua edição e seu número de inscrição

#### Scenario: Mesmo nome em inscrições diferentes do PAS

- **WHEN** a consulta corresponde a um nome que aparece no PAS com duas inscrições
  diferentes
- **THEN** a busca devolve duas turmas separadas, cada uma com sua inscrição

### Requirement: Edição mais recente primeiro

A busca DEVE ordenar os candidatos escolhidos da edição mais recente para a mais
antiga, mesmo quando um candidato de edição mais antiga é mais próximo da consulta.
Dentro de um mesmo ano, o Verão é mais recente que o Inverno, e o PAS é mais recente
que os dois. Uma turma do PAS se posiciona pela edição mais recente em que aparece.
Dentro de uma mesma edição, vale a ordem por proximidade.

#### Scenario: Mesmo nome em várias edições

- **WHEN** a consulta corresponde a um nome presente no Inverno 2023, no Verão 2024 e
  no Inverno 2026
- **THEN** os candidatos aparecem na ordem Inverno 2026, Verão 2024, Inverno 2023

#### Scenario: Inverno e Verão do mesmo ano

- **WHEN** a consulta corresponde a um nome presente no Inverno 2025 e no Verão 2025
- **THEN** o candidato do Verão 2025 aparece antes do candidato do Inverno 2025

#### Scenario: PAS e vestibular do mesmo ano

- **WHEN** a consulta corresponde a um nome presente no Verão 2025 e a uma turma do
  PAS cuja edição mais recente é o PAS 2025
- **THEN** a turma do PAS aparece antes do candidato do Verão 2025

#### Scenario: Turma do PAS pela edição mais recente

- **WHEN** a consulta corresponde a uma turma do PAS presente no PAS 2023 e no
  PAS 2024, e a um candidato do Inverno 2025
- **THEN** o candidato do Inverno 2025 aparece antes da turma do PAS

#### Scenario: Edição prevalece sobre proximidade

- **WHEN** a consulta é idêntica a um nome do Inverno 2023
- **AND** um nome apenas parecido do Inverno 2026 também é escolhido pela busca
- **THEN** o candidato do Inverno 2026 aparece antes do candidato do Inverno 2023

#### Scenario: Proximidade dentro da edição

- **WHEN** dois nomes do Inverno 2026 são escolhidos pela busca, um idêntico à
  consulta e outro apenas parecido
- **THEN** o idêntico aparece antes do parecido

### Requirement: Turma do PAS agrupada por inscrição

No PAS a inscrição se mantém nas três etapas. A busca DEVE devolver um único
resultado por inscrição do PAS, reunindo todas as etapas e edições do PAS em que essa
inscrição aparece. O agrupamento é sempre pela inscrição, nunca pelo nome.

#### Scenario: Turma com as três etapas

- **WHEN** a consulta corresponde a um candidato cuja inscrição aparece na Etapa 1 do
  PAS 2023, na Etapa 2 do PAS 2024 e na Etapa 3 do PAS 2025
- **THEN** a busca devolve um único resultado para essa inscrição
- **AND** ele traz as três etapas

#### Scenario: Homônimos no PAS

- **WHEN** duas inscrições diferentes do PAS têm o mesmo nome
- **THEN** a busca devolve dois resultados separados, cada um com sua inscrição

#### Scenario: Sem vínculo entre PAS e vestibular

- **WHEN** a consulta corresponde a um nome presente no PAS e em uma edição do
  vestibular
- **THEN** a busca devolve o resultado do PAS e o do vestibular separados
- **AND** nenhum dos dois é apresentado como sendo a mesma pessoa

### Requirement: Qualquer grafia do nome encontra a turma do PAS

O nome de uma mesma inscrição do PAS pode ser publicado com grafias diferentes em
etapas diferentes. A busca DEVE encontrar a turma por qualquer das grafias publicadas
e DEVE usar a mais próxima da consulta para ordená-la.

#### Scenario: Sobrenome acrescentado numa etapa posterior

- **WHEN** uma inscrição é publicada como `MARIA SILVA` na Etapa 1 e como
  `MARIA SILVA DE SOUZA` na Etapa 2
- **AND** a consulta é `maria silva de souza`
- **THEN** a busca devolve essa turma, com as duas etapas

#### Scenario: Grafia mais próxima define a ordem

- **WHEN** a consulta é idêntica a uma das grafias publicadas de uma inscrição do PAS
- **THEN** a proximidade dessa turma é a da grafia idêntica
