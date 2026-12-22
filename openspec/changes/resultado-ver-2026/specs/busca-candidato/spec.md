# Spec Delta

## MODIFIED Requirements

### Requirement: Resposta em tempo interativo

A busca DEVE responder em tempo interativo sobre a edição completa.

#### Scenario: Busca sobre o Inverno 2026

- **WHEN** uma busca é feita sobre os 10.562 nomes distintos do Inverno 2026
- **THEN** a resposta leva menos de 300 ms

#### Scenario: Busca sobre todas as edições

- **WHEN** uma busca é feita sobre as oito edições do vestibular e as quatro do PAS
  carregadas, que somam 80.055 nomes distintos
- **THEN** a resposta leva menos de 300 ms
