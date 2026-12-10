# Spec Delta

## ADDED Requirements

### Requirement: Descoberta das listas de uma edição do PAS

Para uma edição do PAS, o sistema DEVE coletar o PDF único da Etapa 1, o PDF único da
Etapa 2 e as listas por curso da Etapa 3. As listas por curso DEVEM ser descobertas no
listão da Etapa 3 publicado pela edição, e não numa relação de cursos mantida à mão.

#### Scenario: PAS 2025

- **WHEN** a coleta é executada para o PAS 2025
- **THEN** o sistema obtém a página de índice da edição
- **AND** registra o PDF da Etapa 1, o PDF da Etapa 2 e as 87 listas por curso da
  Etapa 3 a coletar

#### Scenario: Listas da Etapa 3 por edição

- **WHEN** a coleta é executada para cada edição do PAS
- **THEN** o sistema registra 78 listas por curso da Etapa 3 no PAS 2023, 81 no
  PAS 2024 e 87 no PAS 2025

#### Scenario: Listão da Etapa 3 em endereço diferente

- **WHEN** a coleta é executada para o PAS 2023, cujo listão da Etapa 3 é publicado
  como `etapa3_listao.html`, e não como `listao.html`
- **THEN** o sistema descobre as listas da Etapa 3 da mesma forma que nas demais
  edições do PAS

#### Scenario: Etapa identificável no cache

- **WHEN** os PDFs de uma edição do PAS estão no cache
- **THEN** cada arquivo é atribuível à sua edição e à sua etapa

#### Scenario: Índice do PAS indisponível

- **WHEN** a página de índice de uma edição do PAS ou o listão da sua Etapa 3 não
  pode ser obtido
- **THEN** o sistema encerra a coleta dessa edição com erro identificando a edição e
  o endereço tentado
- **AND** não altera o cache local

## MODIFIED Requirements

### Requirement: Catálogo de edições suportadas

O sistema DEVE manter uma relação explícita das edições suportadas e DEVE, por
padrão, coletar todas as edições dessa relação. DEVE também permitir coletar uma
única edição indicada pelo usuário.

#### Scenario: Edições do catálogo

- **WHEN** o usuário consulta quais edições o sistema suporta
- **THEN** a relação contém Inverno e Verão de 2023, Inverno e Verão de 2024,
  Inverno e Verão de 2025 e Inverno 2026
- **AND** contém o PAS 2023, o PAS 2024 e o PAS 2025

#### Scenario: Coleta sem edição indicada

- **WHEN** a coleta é executada sem indicar edição
- **THEN** o sistema coleta cada edição do catálogo, inclusive as do PAS
- **AND** relata o resultado de cada edição separadamente

#### Scenario: Coleta de uma única edição

- **WHEN** a coleta é executada indicando a edição Verão 2024
- **THEN** o sistema coleta apenas essa edição
- **AND** não altera os arquivos de nenhuma outra edição no cache

#### Scenario: Coleta de uma única edição do PAS

- **WHEN** a coleta é executada indicando a edição `PAS_2025`
- **THEN** o sistema coleta apenas as três etapas do PAS 2025
- **AND** não altera os arquivos de nenhuma outra edição no cache

#### Scenario: Falha em uma edição do catálogo

- **WHEN** a coleta de todas as edições é executada e o índice de uma delas não
  pode ser obtido
- **THEN** o sistema segue coletando as demais edições
- **AND** ao final relata qual edição falhou e encerra com erro
