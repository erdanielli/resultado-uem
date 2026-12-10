# Spec Delta

## RENAMED Requirements

- FROM: `### Requirement: Edição mais recente primeiro entre acertos equivalentes`
- TO: `### Requirement: Edição mais recente primeiro`

## REMOVED Requirements

### Requirement: Filtro por edição

**Reason**: A página deixa de oferecer o seletor de edição, e ela é a única
consumidora da busca. Sem consumidor, o filtro só manteria um caminho de código e
de testes que nada exercita.

**Migration**: `/api/busca` deixa de aceitar o parâmetro `edicao`. A busca considera
sempre todas as edições carregadas e ordena os candidatos da edição mais recente
para a mais antiga (requisito "Edição mais recente primeiro").

## MODIFIED Requirements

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

- **WHEN** uma busca é feita sobre as sete edições carregadas, que somam 40.459 nomes
  distintos
- **THEN** a resposta leva menos de 300 ms

### Requirement: Edição mais recente primeiro

A busca DEVE ordenar os candidatos escolhidos da edição mais recente para a mais
antiga, mesmo quando um candidato de edição mais antiga é mais próximo da consulta.
Dentro de um mesmo ano, o Verão é mais recente que o Inverno. Dentro de uma mesma
edição, vale a ordem por proximidade.

#### Scenario: Mesmo nome em várias edições

- **WHEN** a consulta corresponde a um nome presente no Inverno 2023, no Verão 2024 e
  no Inverno 2026
- **THEN** os candidatos aparecem na ordem Inverno 2026, Verão 2024, Inverno 2023

#### Scenario: Inverno e Verão do mesmo ano

- **WHEN** a consulta corresponde a um nome presente no Inverno 2025 e no Verão 2025
- **THEN** o candidato do Verão 2025 aparece antes do candidato do Inverno 2025

#### Scenario: Edição prevalece sobre proximidade

- **WHEN** a consulta é idêntica a um nome do Inverno 2023
- **AND** um nome apenas parecido do Inverno 2026 também é escolhido pela busca
- **THEN** o candidato do Inverno 2026 aparece antes do candidato do Inverno 2023

#### Scenario: Proximidade dentro da edição

- **WHEN** dois nomes do Inverno 2026 são escolhidos pela busca, um idêntico à
  consulta e outro apenas parecido
- **THEN** o idêntico aparece antes do parecido
