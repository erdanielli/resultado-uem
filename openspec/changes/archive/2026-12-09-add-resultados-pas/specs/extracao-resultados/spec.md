# Spec Delta

## ADDED Requirements

### Requirement: Extração das Etapas 1 e 2 do PAS

O sistema DEVE extrair cada linha de candidato dos PDFs das Etapas 1 e 2 do PAS, que
não têm curso, registrando edição, etapa, inscrição, nome, notas e situação. Linha
que comece por inscrição e não seja interpretável DEVE interromper a edição com erro.

#### Scenario: Contagens da Etapa 1

- **WHEN** a extração conclui sobre a Etapa 1 de cada edição do PAS
- **THEN** o PAS 2023 tem 10.528 registros, o PAS 2024 tem 11.002 e o PAS 2025 tem
  11.172

#### Scenario: Contagens da Etapa 2

- **WHEN** a extração conclui sobre a Etapa 2 de cada edição do PAS
- **THEN** o PAS 2023 tem 6.946 registros, o PAS 2024 tem 7.725 e o PAS 2025 tem 7.970

#### Scenario: Layout por matéria

- **WHEN** a linha traz as colunas `CONH. GERAIS`, `LIN. PORT`, `LIN. ESTR`, `RED` e
  `TOTAL ETAPA`, como em 2023 e 2024
- **THEN** o registro tem as notas de cada matéria, a redação e o total da etapa

#### Scenario: Layout por objetivas

- **WHEN** a linha traz as colunas `QUESTÕES OBJETIVAS`, `RED` e `TOTAL ETAPA`, como
  em 2025
- **THEN** o registro tem as objetivas, a redação e o total da etapa

#### Scenario: Ausente na etapa

- **WHEN** a linha traz `AUS` nas notas e a situação `AUSENTE`
- **THEN** o registro indica ausência em vez de atribuir notas
- **AND** o PAS 2025 tem 1.165 ausentes na Etapa 1 e 537 na Etapa 2

#### Scenario: Inscrição do PAS

- **WHEN** a linha traz uma inscrição como `202412345-6`
- **THEN** o registro guarda a inscrição com os 9 dígitos e o dígito verificador,
  exatamente como publicada

### Requirement: Notas do PAS no mesmo formato em todos os anos

Para cada etapa do PAS, o sistema DEVE registrar objetivas, redação e total, seja qual
for o layout do ano. Quando a lista publica as notas por matéria, as objetivas DEVEM
ser a soma das matérias. As notas por matéria DEVEM ficar guardadas como publicadas.

#### Scenario: Objetivas pela soma das matérias

- **WHEN** a linha da Etapa 1 de 2023 traz `37.5`, `11.0` e `14.5` nas matérias e
  `108.0` na redação
- **THEN** o registro tem objetivas `63.0`, redação `108.0` e total `171.0`
- **AND** as três notas por matéria ficam disponíveis no registro

#### Scenario: Etapa 3 com cinco matérias

- **WHEN** a linha da Etapa 3 de 2023 ou 2024 traz `CONH. GERAIS`, `LIN. PORT`,
  `LIN. ESTR`, `HIS` e `MAT`
- **THEN** as objetivas da Etapa 3 são a soma das cinco matérias

### Requirement: Verificação aritmética do PAS

O sistema DEVE conferir as relações entre as notas publicadas no PAS e DEVE
interromper a edição com erro, identificando arquivo, página e linha, quando alguma
relação não fechar.

#### Scenario: Total da etapa

- **WHEN** uma linha não ausente é extraída
- **THEN** a soma de objetivas e redação é igual ao total publicado da etapa, com
  tolerância de arredondamento de uma casa decimal

#### Scenario: Escore final da Etapa 3

- **WHEN** uma linha da Etapa 3 é extraída
- **THEN** o escore final é igual a duas vezes a nota da Etapa 3, mais duas vezes a
  nota da Etapa 2, mais a nota da Etapa 1, com a mesma tolerância

#### Scenario: Notas anteriores coincidem com os PDFs das etapas

- **WHEN** uma linha da Etapa 3 cita as notas de Etapa 1 e Etapa 2 de uma inscrição
  que também está nos PDFs dessas etapas carregados
- **THEN** as notas citadas coincidem com os totais desses PDFs

#### Scenario: Divergência

- **WHEN** qualquer uma dessas relações não fecha numa linha
- **THEN** a extração daquela edição encerra com erro e não grava nada dela

### Requirement: Extração da Etapa 3 do PAS

O sistema DEVE extrair as listas por curso da Etapa 3 do PAS como as do vestibular,
registrando também as notas de Etapa 3, Etapa 2 e Etapa 1 que compõem o escore final.

#### Scenario: Contagens da Etapa 3

- **WHEN** a extração conclui sobre a Etapa 3 de cada edição do PAS
- **THEN** o PAS 2023 tem 3.149 registros, 3.149 inscrições e 77 cursos
- **AND** o PAS 2024 tem 2.899 registros, 2.899 inscrições e 81 cursos
- **AND** o PAS 2025 tem 9.217 registros, 3.721 inscrições e 87 cursos

#### Scenario: Notas por etapa na Etapa 3

- **WHEN** a linha da Etapa 3 traz `153.7`, `167.5` e `191.0` nas colunas de Etapa 3,
  Etapa 2 e Etapa 1, e `833.4` no escore final
- **THEN** o registro guarda as três notas por etapa e o escore final

#### Scenario: Etapa 3 por resultado

- **WHEN** a extração conclui sobre a Etapa 3 de cada edição do PAS
- **THEN** o PAS 2023 tem 613 aprovados e 2.536 em lista de espera
- **AND** o PAS 2024 tem 347 aprovados e 2.552 em lista de espera
- **AND** o PAS 2025 tem 730 aprovados, 8.487 em lista de espera e 62 registros com
  cota de origem

#### Scenario: Vagas na linha do curso

- **WHEN** o cabeçalho traz as vagas na mesma linha do curso, como
  `CURSO: 021 - Administração (Matutino-Maringá) (VAGAS: 16)`
- **THEN** o curso é registrado com nome `Administração`, turno `Matutino`, campus
  `Maringá` e 16 vagas no total, sem divisão por cota

#### Scenario: Vagas por cota sem total

- **WHEN** o cabeçalho traz `VAGAS: (UNIV.: 10 - CT.SOC.: 2 - CT.SOC.NEG.: 2 - CT.NEG.: 1 - CT.PcD.: 1)`
  sem o total antes dos parênteses
- **THEN** as vagas por cota ficam registradas no curso
- **AND** o total é a soma delas

#### Scenario: Lista sem candidatos

- **WHEN** uma lista da Etapa 3 não tem cabeçalho de curso nem linha de candidato,
  como `LG3051501.pdf` do PAS 2023
- **THEN** a extração não encerra com erro
- **AND** nenhum curso nem registro é criado a partir dela
- **AND** a lista é relatada como vazia

### Requirement: Situação da Etapa 3 sem opção

A Etapa 3 do PAS 2023 e do PAS 2024 publica a situação sem opção de curso e, na lista
de espera, também sem cota. O sistema DEVE reconhecer essas formas e DEVE registrar
opção e cota como não informadas quando a lista não as publica.

#### Scenario: Aprovado sem cota

- **WHEN** a situação publicada é `APROVADO`
- **THEN** o registro indica resultado aprovado e cota universal
- **AND** não indica opção

#### Scenario: Aprovado por cota

- **WHEN** a situação publicada é `AP.CT.SOC.NEG`
- **THEN** o registro indica resultado aprovado e cota social para negros
- **AND** não indica opção

#### Scenario: Lista de espera sem cota

- **WHEN** a situação publicada é `LISTA DE ESPERA`
- **THEN** o registro indica resultado lista de espera
- **AND** não indica opção nem cota

#### Scenario: Vocabulário da Etapa 3 de 2025

- **WHEN** a situação publicada na Etapa 3 do PAS 2025 é `Ct.Soc-2**<-Ct.Neg`
- **THEN** a situação é decomposta como no vestibular: aprovado, 2ª opção, cota
  social e cota para negros como origem da vaga

#### Scenario: Vaga de origem na mesma cota

- **WHEN** a situação publicada é `Ct.Soc-3**<-Ct.Soc`
- **THEN** o registro indica resultado aprovado, 3ª opção e cota social
- **AND** indica a cota social como origem da vaga

## MODIFIED Requirements

### Requirement: Extração de todas as edições do catálogo

O sistema DEVE, por padrão, extrair todas as edições do catálogo, tratando cada
edição como uma unidade independente: a falha de uma edição não altera os dados já
gravados de nenhuma outra.

#### Scenario: Extração sem edição indicada

- **WHEN** a extração é executada sem indicar edição e o cache tem as sete edições
  do vestibular e as três do PAS
- **THEN** o banco passa a conter as dez edições
- **AND** 152.106 registros de candidato-curso do vestibular
- **AND** 15.265 registros de candidato-curso da Etapa 3 do PAS e 55.343 registros das
  Etapas 1 e 2

#### Scenario: Falha em uma edição

- **WHEN** a extração de todas as edições é executada e uma delas tem uma linha não
  interpretável
- **THEN** os dados dessa edição no banco permanecem como estavam antes da execução
- **AND** as demais edições são extraídas normalmente
- **AND** ao final o sistema relata qual edição falhou e encerra com erro

#### Scenario: Falha numa etapa do PAS

- **WHEN** a extração de uma edição do PAS encontra uma linha não interpretável em
  qualquer uma das três etapas
- **THEN** nenhuma das três etapas dessa edição é gravada
- **AND** os dados dessa edição no banco permanecem como estavam antes da execução

#### Scenario: Edição do catálogo ainda não coletada

- **WHEN** a extração de todas as edições é executada e o cache não tem os PDFs de
  uma delas
- **THEN** o sistema relata que essa edição precisa ser coletada antes
- **AND** extrai as demais edições
