# coleta-pdfs Specification

## Purpose

Obter e manter localmente os PDFs de resultado publicados pela CVU/UEM, de modo que a
extração e a consulta funcionem a partir de arquivos em disco e não dependam da rede
nem da disponibilidade do site a cada execução.

## Requirements

### Requirement: Descoberta das listas de uma edição

O sistema DEVE descobrir o conjunto de listas de resultado de uma edição a partir da
página de índice publicada dessa edição, sem depender de uma relação de cursos
mantida à mão.

#### Scenario: Edição do Inverno 2026

- **WHEN** a coleta é executada para a edição Inverno 2026
- **THEN** o sistema obtém a página do listão geral da edição
- **AND** extrai dela a referência de cada lista de curso publicada
- **AND** registra 84 listas a coletar

#### Scenario: Índice com referências sem aspas

- **WHEN** a página de índice da edição traz as referências às listas sem aspas,
  como `href=LG058021.pdf`, e codificada em ISO-8859-1
- **THEN** o sistema extrai a referência de cada lista da mesma forma que de um
  índice com referências entre aspas

#### Scenario: Listas por edição do catálogo

- **WHEN** a coleta é executada para cada edição de 2023 a 2025
- **THEN** o sistema registra 80 listas no Inverno 2023, 86 no Verão 2023, 76 no
  Inverno 2024, 89 no Verão 2024, 83 no Inverno 2025 e 90 no Verão 2025

#### Scenario: Edição do Verão 2026

- **WHEN** a coleta é executada para a edição Verão 2026
- **THEN** o sistema registra 94 listas a coletar

#### Scenario: Página de índice indisponível

- **WHEN** a página de índice da edição não pode ser obtida
- **THEN** o sistema encerra com erro identificando a edição e o endereço tentado
- **AND** não altera o cache local

### Requirement: Cache local dos PDFs

O sistema DEVE gravar cada PDF coletado em um cache local e DEVE reutilizar o arquivo
já presente em vez de baixá-lo outra vez.

#### Scenario: Primeira coleta

- **WHEN** a coleta é executada e o cache está vazio
- **THEN** o sistema baixa cada lista descoberta e a grava no cache

#### Scenario: Coleta repetida

- **WHEN** a coleta é executada e os PDFs da edição já estão no cache
- **THEN** o sistema não baixa nenhum arquivo outra vez
- **AND** relata que a edição já está coletada

#### Scenario: Reprocessamento sem rede

- **WHEN** a extração é executada com o cache preenchido e sem acesso à rede
- **THEN** a extração conclui usando apenas os arquivos do cache

### Requirement: Coleta parcial não corrompe o cache

O sistema DEVE tratar cada PDF individualmente, de forma que uma falha em um arquivo
não deixe arquivos truncados no cache nem impeça a coleta dos demais.

#### Scenario: Falha no download de uma lista

- **WHEN** o download de uma das listas falha ou retorna conteúdo que não é um PDF
- **THEN** o sistema não grava esse arquivo no cache
- **AND** segue coletando as listas restantes
- **AND** ao final relata quais listas não foram coletadas

#### Scenario: Retomada após falha parcial

- **WHEN** a coleta é executada novamente depois de uma falha parcial
- **THEN** o sistema baixa somente as listas que faltam no cache

### Requirement: Identificação da edição coletada

O sistema DEVE registrar a qual edição cada PDF coletado pertence, de modo que
edições diferentes convivam no cache sem ambiguidade.

#### Scenario: Cache com mais de uma edição

- **WHEN** PDFs de edições diferentes estão no cache
- **THEN** cada arquivo é atribuível à sua edição
- **AND** a coleta de uma edição não afeta os arquivos de outra

### Requirement: Catálogo de edições suportadas

O sistema DEVE manter uma relação explícita das edições suportadas e DEVE, por
padrão, coletar todas as edições dessa relação. DEVE também permitir coletar uma
única edição indicada pelo usuário.

#### Scenario: Edições do catálogo

- **WHEN** o usuário consulta quais edições o sistema suporta
- **THEN** a relação contém Inverno e Verão de 2023, Inverno e Verão de 2024,
  Inverno e Verão de 2025 e Inverno e Verão de 2026
- **AND** contém o PAS 2023, o PAS 2024, o PAS 2025 e o PAS 2026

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

### Requirement: Descoberta das listas de uma edição do PAS

Para uma edição do PAS, o sistema DEVE coletar o PDF único da Etapa 1, o PDF único da
Etapa 2 e as listas por curso da Etapa 3. As listas por curso DEVEM ser descobertas no
listão da Etapa 3 publicado pela edição, e não numa relação de cursos mantida à mão.
Os PDFs das Etapas 1 e 2 DEVEM ser encontrados tanto no índice da edição quanto na
página própria da etapa ligada por ele.

#### Scenario: PAS 2025

- **WHEN** a coleta é executada para o PAS 2025
- **THEN** o sistema obtém a página de índice da edição
- **AND** registra o PDF da Etapa 1, o PDF da Etapa 2 e as 87 listas por curso da
  Etapa 3 a coletar

#### Scenario: Listas da Etapa 3 por edição

- **WHEN** a coleta é executada para cada edição do PAS
- **THEN** o sistema registra 78 listas por curso da Etapa 3 no PAS 2023, 81 no
  PAS 2024, 87 no PAS 2025 e 89 no PAS 2026

#### Scenario: Etapas 1 e 2 em páginas próprias

- **WHEN** a coleta é executada para o PAS 2026, cujo índice não traz os PDFs das
  Etapas 1 e 2, e sim links para `etapa1_index.html` e `etapa2_index.html`
- **THEN** o sistema obtém a página de cada etapa e registra o PDF que ela publica
- **AND** registra 91 arquivos a coletar no total

#### Scenario: PDF da etapa não encontrado

- **WHEN** nem o índice da edição nem a página da etapa trazem o PDF da Etapa 1 ou
  da Etapa 2, ou a página da etapa não pode ser obtida
- **THEN** o sistema encerra a coleta dessa edição com erro identificando a edição, a
  etapa e o endereço consultado
- **AND** não altera o cache local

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
