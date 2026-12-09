# pagina-consulta Specification

## Purpose

Oferecer a interface local pela qual o usuário digita um nome e vê onde cada
candidato correspondente ficou, agrupando as opções de curso de um mesmo candidato
e mantendo homônimos visivelmente separados.

## Requirements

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

### Requirement: Resultados agrupados por candidato

A página DEVE agrupar os resultados por candidato, e não por linha de curso, de modo
que as opções de curso de um mesmo candidato apareçam juntas em um único bloco.

#### Scenario: Candidato com três opções de curso

- **WHEN** um candidato encontrado concorreu a três cursos
- **THEN** a página exibe um único bloco para esse candidato
- **AND** dentro dele as três opções de curso, cada uma com sua situação

#### Scenario: Ordem das opções

- **WHEN** um bloco de candidato traz mais de uma opção de curso
- **THEN** as opções são exibidas na ordem da opção declarada pelo candidato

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

### Requirement: Dados de cada opção de curso

Cada opção de curso exibida DEVE trazer o curso e o desempenho do candidato nela.

#### Scenario: Conteúdo de uma opção

- **WHEN** a página exibe uma opção de curso de um candidato
- **THEN** exibe o nome do curso, seu turno e seu campus
- **AND** as notas das questões objetivas, da redação e o escore final
- **AND** a classificação do candidato naquele curso

#### Scenario: Empate no escore final

- **WHEN** o registro da opção está marcado com empate no escore final
- **THEN** a página sinaliza o empate junto da classificação

#### Scenario: Candidato ausente

- **WHEN** o registro indica ausência em vez de notas
- **THEN** a página indica a ausência em vez de exibir zero como nota

### Requirement: Execução apenas local

A página DEVE ser servida apenas para a máquina do usuário e NÃO DEVE ficar
acessível a outros hosts da rede.

#### Scenario: Acesso local

- **WHEN** o usuário abre a página na própria máquina
- **THEN** a consulta funciona

#### Scenario: Acesso de outro host

- **WHEN** outro host da rede tenta alcançar a página
- **THEN** a conexão não é atendida

### Requirement: Dados ausentes

A página DEVE deixar claro quando a edição ainda não foi coletada ou extraída, em
vez de apresentar uma busca que não encontra nada.

#### Scenario: Nenhuma edição carregada

- **WHEN** a página é aberta e não há dados extraídos
- **THEN** a página informa que nenhuma edição foi carregada
- **AND** indica que é preciso executar a coleta e a extração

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
