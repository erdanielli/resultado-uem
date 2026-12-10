# Spec Delta

## ADDED Requirements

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

## MODIFIED Requirements

### Requirement: Resposta em tempo interativo

A busca DEVE responder em tempo interativo sobre a edição completa.

#### Scenario: Busca sobre o Inverno 2026

- **WHEN** uma busca é feita sobre os 10.562 nomes distintos do Inverno 2026
- **THEN** a resposta leva menos de 300 ms

#### Scenario: Busca sobre todas as edições

- **WHEN** uma busca é feita sobre as sete edições do vestibular e as três do PAS
  carregadas, que somam 68.488 nomes distintos
- **THEN** a resposta leva menos de 300 ms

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
