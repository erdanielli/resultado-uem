# Spec Delta

## MODIFIED Requirements

### Requirement: Resposta em tempo interativo

A busca DEVE responder em tempo interativo sobre a edição completa.

#### Scenario: Busca sobre o Inverno 2026

- **WHEN** uma busca é feita sobre os 10.562 nomes distintos do Inverno 2026
- **THEN** a resposta leva menos de 300 ms

#### Scenario: Busca sobre todas as edições

- **WHEN** uma busca é feita sem filtro de edição sobre as sete edições carregadas,
  que somam 40.459 nomes distintos
- **THEN** a resposta leva menos de 300 ms

## ADDED Requirements

### Requirement: Filtro por edição

A busca DEVE aceitar, opcionalmente, uma edição e, quando ela é informada, DEVE
considerar apenas os candidatos dessa edição. O filtro DEVE ser aplicado antes do
limite de resultados, para que nomes da edição escolhida não sejam descartados por
acertos de outras edições.

#### Scenario: Sem filtro de edição

- **WHEN** a busca é feita sem informar edição
- **THEN** os resultados podem vir de qualquer edição carregada

#### Scenario: Com filtro de edição

- **WHEN** a busca é feita informando a edição Inverno 2024
- **THEN** todos os resultados pertencem ao Inverno 2024

#### Scenario: Filtro aplicado antes do limite

- **WHEN** a consulta corresponde, nas sete edições juntas, a mais nomes que o limite
  de resultados
- **AND** a busca é feita informando uma edição em que a consulta tem acertos
- **THEN** a busca devolve os acertos mais próximos dessa edição até o limite
- **AND** nenhum acerto dessa edição é descartado por haver acertos mais próximos
  em outras edições

#### Scenario: Edição desconhecida

- **WHEN** a busca é feita informando uma edição que não está carregada
- **THEN** a busca devolve nenhum resultado e informa que a edição não está disponível

### Requirement: Mesmo nome em edições diferentes

Os números de inscrição recomeçam a cada edição, então não há identificação da
mesma pessoa entre edições. A busca DEVE devolver um candidato por edição e
inscrição, identificado por ambas, sem fundir candidatos de edições diferentes.

#### Scenario: Nome presente nas sete edições

- **WHEN** a consulta corresponde a um nome que aparece com uma inscrição em cada uma
  das sete edições
- **THEN** a busca devolve sete candidatos separados
- **AND** cada um traz sua edição e seu número de inscrição

### Requirement: Edição mais recente primeiro entre acertos equivalentes

Quando candidatos têm a mesma proximidade com a consulta, a busca DEVE ordená-los da
edição mais recente para a mais antiga. Dentro de um mesmo ano, o Verão é mais
recente que o Inverno.

#### Scenario: Mesmo nome em várias edições

- **WHEN** a consulta corresponde a um nome presente no Inverno 2023, no Verão 2024 e
  no Inverno 2026
- **THEN** os candidatos aparecem na ordem Inverno 2026, Verão 2024, Inverno 2023

#### Scenario: Inverno e Verão do mesmo ano

- **WHEN** a consulta corresponde a um nome presente no Inverno 2025 e no Verão 2025
- **THEN** o candidato do Verão 2025 aparece antes do candidato do Inverno 2025
