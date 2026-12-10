# Spec Delta

## ADDED Requirements

### Requirement: Cartão de turma do PAS

A página DEVE exibir cada inscrição do PAS encontrada num único cartão de turma, com
uma linha por etapa, da Etapa 1 à Etapa 3. Na Etapa 3, o cartão DEVE trazer as opções
de curso com a situação, como no cartão do vestibular.

#### Scenario: Turma com as três etapas

- **WHEN** a página exibe uma turma presente na Etapa 1 do PAS 2023, na Etapa 2 do
  PAS 2024 e na Etapa 3 do PAS 2025
- **THEN** o cartão traz três linhas de etapa, na ordem Etapa 1, Etapa 2, Etapa 3
- **AND** cada linha traz o ano da etapa, as objetivas, a redação e o total
- **AND** a linha da Etapa 3 traz também o escore final e, abaixo dela, cada opção de
  curso com curso, turno, classificação e situação

#### Scenario: Turma ainda sem Etapa 3

- **WHEN** a página exibe uma turma presente só na Etapa 1 do PAS 2024 e na Etapa 2
  do PAS 2025
- **THEN** o cartão traz as duas linhas de etapa e nenhuma opção de curso

#### Scenario: Identificação no cartão

- **WHEN** a página exibe uma turma do PAS
- **THEN** o cartão traz o nome, a inscrição e o rótulo do PAS

#### Scenario: Nome da etapa mais recente

- **WHEN** a inscrição foi publicada como `MARIA SILVA` na Etapa 1 e como
  `MARIA SILVA DE SOUZA` na Etapa 2
- **THEN** o cartão exibe `MARIA SILVA DE SOUZA`

### Requirement: Rótulo do PAS

A página DEVE identificar a turma do PAS pela palavra `PAS` seguida dos anos das
edições do PAS em que a inscrição aparece, e não pelo prefixo da inscrição. O hint do
rótulo DEVE trazer o nome por extenso.

#### Scenario: Turma em três edições

- **WHEN** a inscrição aparece no PAS 2023, no PAS 2024 e no PAS 2025
- **THEN** o rótulo exibido é `PAS 2023–2025`

#### Scenario: Turma em uma edição

- **WHEN** a inscrição aparece só no PAS 2025
- **THEN** o rótulo exibido é `PAS 2025`

#### Scenario: Hint do rótulo

- **WHEN** o usuário toca no rótulo do PAS
- **THEN** o hint mostra `Programa de Avaliação Seriada`

### Requirement: Etapa conhecida só pela Etapa 3

Quando a Etapa 3 cita a nota de uma etapa anterior que não está nos PDFs carregados,
a página DEVE exibir essa etapa com o total citado, sem objetivas, sem redação e sem
ano.

#### Scenario: Turma que só aparece na Etapa 3

- **WHEN** a página exibe uma turma presente só na Etapa 3 do PAS 2023, cujas notas
  de Etapa 1 e Etapa 2 vêm das colunas da própria Etapa 3
- **THEN** o cartão traz as linhas da Etapa 1 e da Etapa 2 apenas com o total
- **AND** nenhuma delas exibe ano

### Requirement: Situação sem opção ou cota

Quando o registro não informa opção ou cota, a página DEVE omitir o que falta, em vez
de exibir um valor inventado ou um campo vazio.

#### Scenario: Aprovado sem opção

- **WHEN** a opção registrada é aprovado pela cota social, sem opção informada
- **THEN** a página exibe `Aprovado` e, abaixo, `Cota social`, sem mencionar opção

#### Scenario: Lista de espera sem opção nem cota

- **WHEN** a opção registrada é lista de espera, sem opção e sem cota informadas
- **THEN** a página exibe `Lista de espera` sem texto de opção nem de cota

### Requirement: Ausência numa etapa do PAS

A página DEVE indicar a ausência numa etapa do PAS em vez de exibir as notas zeradas
publicadas.

#### Scenario: Ausente na Etapa 2

- **WHEN** o registro da Etapa 2 de uma turma indica ausência
- **THEN** a linha da Etapa 2 indica ausência
- **AND** não exibe `0.0` como total

## MODIFIED Requirements

### Requirement: Consulta por nome na página

A página DEVE oferecer um campo para o nome do candidato e DEVE exibir os
candidatos correspondentes de todas as edições carregadas, da edição mais recente
para a mais antiga.

#### Scenario: Consulta com resultados

- **WHEN** o usuário digita um nome que corresponde a candidatos de várias edições
- **THEN** a página exibe os candidatos da edição mais recente para a mais antiga
- **AND** dentro de uma mesma edição, do mais próximo ao menos próximo

#### Scenario: Consulta sem resultados

- **WHEN** o usuário digita um nome que não corresponde a nenhum candidato
- **THEN** a página informa que nada foi encontrado
- **AND** não exibe uma lista vazia sem explicação

#### Scenario: Página inicial

- **WHEN** a página é aberta e nenhuma consulta foi feita
- **THEN** a página informa quantas edições do vestibular estão carregadas e o
  intervalo delas, e o intervalo do PAS carregado, como
  `7 edições carregadas, de 01/2023 a 01/2026 · PAS 2023–2025`
- **AND** a orientação de como digitar o nome fica no placeholder do campo, sem um
  texto de instrução à parte

#### Scenario: Página inicial sem PAS

- **WHEN** a página é aberta, há edições do vestibular carregadas e nenhuma do PAS
- **THEN** a página informa as edições do vestibular sem mencionar o PAS

#### Scenario: Sem total de resultados

- **WHEN** a página exibe candidatos encontrados
- **THEN** a página não exibe a quantidade de candidatos encontrados

### Requirement: Rótulos como ícones com hint

A página DEVE representar por ícones os rótulos secundários de cada candidato e
opção: inscrição, edição, curso, turno, campus, objetivas, redação, total da etapa,
escore final, classificação, empate, ausência e origem remanejada da vaga. Cada ícone
DEVE ter um hint com a palavra correspondente, que abre ao tocar e ao passar o mouse,
e DEVE ser anunciado por leitores de tela pela mesma palavra.

#### Scenario: Hint ao tocar no iPhone

- **WHEN** o usuário toca no ícone que acompanha a nota de redação
- **THEN** a página mostra o hint `Redação` junto do ícone
- **AND** o hint fecha ao tocar fora dele

#### Scenario: Hint ao passar o mouse

- **WHEN** o usuário passa o mouse sobre o ícone de classificação no desktop
- **THEN** a página mostra o hint `Classificação`

#### Scenario: Leitor de tela

- **WHEN** um leitor de tela percorre uma opção de curso
- **THEN** cada ícone é anunciado pela palavra do seu hint

#### Scenario: Valores continuam visíveis

- **WHEN** a página exibe as notas de uma opção
- **THEN** os valores das objetivas, da redação, do escore final e a classificação
  aparecem ao lado dos respectivos ícones, sem exigir toque

#### Scenario: Total da etapa do PAS

- **WHEN** o usuário toca no ícone que acompanha o total de uma etapa do PAS
- **THEN** a página mostra o hint `Total da etapa`
