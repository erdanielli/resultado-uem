# Spec Delta

## MODIFIED Requirements

### Requirement: Consulta por nome na página

A página DEVE oferecer um campo para o nome do candidato e DEVE exibir os
candidatos correspondentes.

#### Scenario: Consulta com resultados

- **WHEN** o usuário digita um nome que corresponde a candidatos da edição
- **THEN** a página exibe os candidatos encontrados, do mais próximo ao menos próximo

#### Scenario: Consulta sem resultados

- **WHEN** o usuário digita um nome que não corresponde a nenhum candidato
- **THEN** a página informa que nada foi encontrado
- **AND** não exibe uma lista vazia sem explicação

#### Scenario: Página inicial

- **WHEN** a página é aberta e nenhuma consulta foi feita
- **THEN** a página informa quantas edições estão carregadas

### Requirement: Identificação do candidato no bloco

Cada bloco de candidato DEVE exibir o nome, o número de inscrição e a edição, para
que homônimos não sejam confundidos.

#### Scenario: Homônimos na mesma consulta

- **WHEN** a consulta devolve três candidatos com o nome `PEDRO HENRIQUE DE SOUZA`
- **THEN** a página exibe três blocos separados
- **AND** cada bloco traz seu número de inscrição junto do nome

#### Scenario: Edição pelo título

- **WHEN** a página exibe um candidato do Inverno 2025
- **THEN** o bloco identifica a edição como `Inverno 2025`, e não pelo código
  `INV_2025`

#### Scenario: Mesmo nome em edições diferentes

- **WHEN** a consulta devolve candidatos com o mesmo nome em duas edições
- **THEN** a página exibe um bloco para cada edição
- **AND** cada bloco traz sua edição e seu número de inscrição

### Requirement: Situação legível

A página DEVE exibir a situação de cada opção de curso em texto legível, e não no
código abreviado publicado no PDF.

#### Scenario: Aprovado pela universal

- **WHEN** a situação registrada é resultado aprovado, 1ª opção, cota universal
- **THEN** a página exibe uma descrição legível de aprovação em 1ª opção pela
  concorrência universal, e não o texto `Ap.Univ-1`

#### Scenario: Lista de espera

- **WHEN** a situação registrada é lista de espera
- **THEN** a página exibe que o candidato está em lista de espera, com a opção e a cota

#### Scenario: Vaga remanejada

- **WHEN** a situação registrada indica uma cota como origem da vaga
- **THEN** a página indica que a vaga foi remanejada e de qual cota

#### Scenario: Vaga aproveitada da concorrência universal

- **WHEN** a situação registrada indica a concorrência universal como origem da vaga
- **THEN** a página indica que o candidato ocupou uma vaga não preenchida da
  concorrência universal
- **AND** não descreve a concorrência universal como uma cota

#### Scenario: Distinção entre aprovado e lista de espera

- **WHEN** um bloco de candidato traz uma opção aprovada e outras em lista de espera
- **THEN** a aprovação é visualmente distinguível das opções em lista de espera

## ADDED Requirements

### Requirement: Seletor de edição

A página DEVE oferecer um seletor de edição com a opção "Todas as edições", que vem
selecionada por padrão, seguida de cada edição carregada, da mais recente para a
mais antiga. A busca DEVE considerar apenas a edição selecionada.

#### Scenario: Opções do seletor

- **WHEN** a página é aberta com as sete edições carregadas
- **THEN** o seletor oferece "Todas as edições" e depois Inverno 2026, Verão 2025,
  Inverno 2025, Verão 2024, Inverno 2024, Verão 2023 e Inverno 2023, nessa ordem
- **AND** cada edição traz a quantidade de inscrições dela

#### Scenario: Seleção padrão

- **WHEN** a página é aberta
- **THEN** "Todas as edições" está selecionada
- **AND** uma consulta devolve candidatos de qualquer edição

#### Scenario: Restringir a uma edição

- **WHEN** o usuário seleciona Verão 2024 e digita um nome
- **THEN** a página exibe apenas candidatos do Verão 2024

#### Scenario: Troca de edição com consulta digitada

- **WHEN** há um nome digitado e o usuário troca a edição selecionada
- **THEN** a página refaz a busca na nova edição sem exigir que o nome seja digitado
  de novo

#### Scenario: Apenas edições carregadas

- **WHEN** uma edição do catálogo não foi extraída
- **THEN** o seletor não a oferece
