# extracao-resultados Specification

## Purpose

Converter o texto dos PDFs de resultado em registros estruturados de edição, curso e
candidato, preservando sem perda tudo que a lista publicada afirma sobre cada
candidato, inclusive marcadores que o cabeçalho do PDF não anuncia.

## Requirements

### Requirement: Extração completa das linhas de candidato

O sistema DEVE extrair toda linha de candidato das listas de uma edição e DEVE
falhar explicitamente quando encontrar uma linha de candidato que não consiga
interpretar, em vez de descartá-la em silêncio. A única linha que não gera registro é
a repetida, que é relatada.

#### Scenario: Edição do Inverno 2026

- **WHEN** a extração é executada sobre as 84 listas do Inverno 2026
- **THEN** o sistema produz 25.974 registros de candidato-curso
- **AND** 10.570 números de inscrição distintos
- **AND** 84 cursos

#### Scenario: Edições de 2023 a 2025

- **WHEN** a extração é executada sobre as listas de cada edição de 2023 a 2025
- **THEN** o Inverno 2023 produz 27.570 registros, 11.094 inscrições e 80 cursos
- **AND** o Verão 2023 produz 16.483 registros, 6.860 inscrições e 86 cursos
- **AND** o Inverno 2024 produz 23.376 registros, 9.711 inscrições e 76 cursos
- **AND** o Verão 2024 produz 17.116 registros, 7.061 inscrições e 89 cursos
- **AND** o Inverno 2025 produz 21.997 registros, 9.001 inscrições e 83 cursos
- **AND** o Verão 2025 produz 19.590 registros, 8.018 inscrições e 90 cursos

#### Scenario: Edição do Verão 2026

- **WHEN** a extração é executada sobre as 94 listas do Verão 2026
- **THEN** o sistema produz 16.175 registros, 6.792 inscrições e 94 cursos
- **AND** relata uma linha repetida ignorada

#### Scenario: Linha de candidato não interpretável

- **WHEN** uma linha começa com um número de inscrição mas não corresponde ao
  formato de colunas esperado
- **THEN** o sistema encerra com erro identificando o arquivo, a página e o texto da linha
- **AND** não grava registros parciais daquela edição

#### Scenario: Cabeçalho repetido a cada página

- **WHEN** uma lista de curso tem várias páginas e repete o cabeçalho em cada uma
- **THEN** o sistema não gera registros de candidato a partir das linhas de cabeçalho,
  de rodapé ou de numeração de página

### Requirement: Marcador de empate em coluna sem título

A lista publicada traz um marcador de empate no escore final entre as colunas de
escore final e de classificação, e o cabeçalho do PDF não nomeia essa coluna. O
sistema DEVE reconhecer esse marcador como campo próprio.

#### Scenario: Linha com marcador de empate

- **WHEN** a linha do candidato traz `*` entre o escore final e a classificação
- **THEN** o registro marca empate no escore final
- **AND** a classificação é lida como o número que vem depois do marcador
- **AND** a situação não contém o marcador nem o número da classificação

#### Scenario: Marcador colado ao escore final

- **WHEN** a linha do candidato traz o marcador sem espaço depois do escore final,
  como `265.8*`
- **THEN** o escore final é lido como `265.8`
- **AND** o registro marca empate no escore final
- **AND** a classificação é lida como o número que vem depois do marcador

#### Scenario: Linha sem marcador de empate

- **WHEN** a linha do candidato não traz marcador entre o escore final e a classificação
- **THEN** o registro não marca empate
- **AND** os demais campos são lidos nas mesmas posições

#### Scenario: Inverno 2026 tem 23 linhas com empate

- **WHEN** a extração conclui sobre as listas do Inverno 2026
- **THEN** exatamente 23 registros estão marcados com empate no escore final
- **AND** nenhum registro tem o marcador `*` dentro do campo de situação

#### Scenario: Empates nas edições de 2023 a 2025

- **WHEN** a extração conclui sobre as listas de cada edição de 2023 a 2025
- **THEN** estão marcados com empate 2 registros no Inverno 2023, 0 no Verão 2023,
  0 no Inverno 2024, 15 no Verão 2024, 2 no Inverno 2025 e 0 no Verão 2025
- **AND** nenhum registro tem o marcador `*` dentro do campo de situação

#### Scenario: Verão 2026 sem empates

- **WHEN** a extração conclui sobre as listas do Verão 2026
- **THEN** nenhum registro está marcado com empate no escore final

### Requirement: Decomposição da situação do candidato

O sistema DEVE decompor a situação publicada em resultado, opção de curso, cota de
concorrência e cota de origem da vaga, preservando também o texto original.

#### Scenario: Aprovado pela concorrência universal

- **WHEN** a situação publicada é `Ap.Univ-1`
- **THEN** o registro indica resultado aprovado, 1ª opção e cota universal
- **AND** não indica cota de origem

#### Scenario: Aprovado por cota

- **WHEN** a situação publicada é `Ct.Soc.Neg-2`
- **THEN** o registro indica resultado aprovado, 2ª opção e cota social para negros

#### Scenario: Lista de espera

- **WHEN** a situação publicada é `L.Espera 3a. Op. (Ct.PcD)`
- **THEN** o registro indica resultado lista de espera, 3ª opção e cota PcD

#### Scenario: Vaga remanejada de outra cota

- **WHEN** a situação publicada é `Ap.Univ-1**<-Ct.PcD`
- **THEN** o registro indica resultado aprovado, 1ª opção e cota universal
- **AND** indica cota PcD como origem da vaga

#### Scenario: Vaga aproveitada da própria concorrência universal

- **WHEN** a situação publicada é `Ap.Univ-3**<-Ap.Univ`
- **THEN** o registro indica resultado aprovado, 3ª opção e cota universal
- **AND** indica a concorrência universal como origem da vaga

#### Scenario: Texto original preservado

- **WHEN** um registro é gravado
- **THEN** o texto da situação exatamente como publicado fica disponível no registro

#### Scenario: Situação desconhecida

- **WHEN** a situação publicada não corresponde a nenhuma forma reconhecida
- **THEN** o sistema encerra com erro identificando o texto da situação e a linha de origem

#### Scenario: Inverno 2026 por resultado

- **WHEN** a extração conclui sobre as listas do Inverno 2026
- **THEN** 1.114 registros têm resultado aprovado
- **AND** 24.860 registros têm resultado lista de espera
- **AND** 55 registros indicam cota de origem da vaga

#### Scenario: Edições de 2023 a 2025 por resultado

- **WHEN** a extração conclui sobre as listas de cada edição de 2023 a 2025
- **THEN** o Inverno 2023 tem 1.130 aprovados, 26.440 em lista de espera e 182
  registros com cota de origem
- **AND** o Verão 2023 tem 1.142 aprovados, 15.341 em lista de espera e 200 com
  cota de origem
- **AND** o Inverno 2024 tem 1.101 aprovados, 22.275 em lista de espera e 103 com
  cota de origem
- **AND** o Verão 2024 tem 865 aprovados, 16.251 em lista de espera e 67 com cota
  de origem
- **AND** o Inverno 2025 tem 931 aprovados, 21.066 em lista de espera e 95 com cota
  de origem
- **AND** o Verão 2025 tem 959 aprovados, 18.631 em lista de espera e 51 com cota
  de origem

#### Scenario: Verão 2026 por resultado

- **WHEN** a extração conclui sobre as listas do Verão 2026
- **THEN** 1.188 registros têm resultado aprovado
- **AND** 14.987 registros têm resultado lista de espera
- **AND** 88 registros indicam cota de origem da vaga

### Requirement: Decomposição do curso

O sistema DEVE registrar, para cada curso, seu código, seu nome, seu turno e seu
campus, a partir do cabeçalho da lista publicada.

#### Scenario: Curso com turno e campus simples

- **WHEN** o cabeçalho da lista traz `CURSO: 021 - Administração (Matutino-Maringá)`
- **THEN** o curso é registrado com código `021`, nome `Administração`, turno
  `Matutino` e campus `Maringá`

#### Scenario: Turno composto

- **WHEN** o nome publicado do curso é
  `Física - Bacharelado em Física Médica (Vespertino e Noturno-Goioerê)`
- **THEN** o turno é `Vespertino e Noturno` e o campus é `Goioerê`
- **AND** o hífen presente no nome do curso não é confundido com o separador de turno e campus

#### Scenario: Campus com espaço no nome

- **WHEN** o nome publicado do curso é `Engenharia Agrícola (Integral-Cidade Gaúcha)`
- **THEN** o campus é `Cidade Gaúcha`

#### Scenario: Vagas do curso

- **WHEN** o cabeçalho da lista traz a linha de vagas do curso
- **THEN** o total de vagas e as vagas por cota ficam registrados no curso

### Requirement: Notas e classificação do candidato

O sistema DEVE registrar as notas e a classificação de cada candidato tal como
publicadas, inclusive quando a nota não é um número.

#### Scenario: Notas numéricas

- **WHEN** a linha traz as notas das questões objetivas, da redação e o escore final
- **THEN** os três valores ficam registrados como números

#### Scenario: Candidato ausente

- **WHEN** uma nota é publicada como `AUS` em vez de um número
- **THEN** o registro indica ausência em vez de atribuir zero à nota

### Requirement: Extração repetível

O sistema DEVE permitir reprocessar uma edição já extraída sem duplicar registros,
de forma que uma correção no interpretador seja aplicada aos dados já coletados.

#### Scenario: Reprocessamento da mesma edição

- **WHEN** a extração é executada duas vezes sobre a mesma edição
- **THEN** a contagem final de registros é a mesma da primeira execução
- **AND** nenhum candidato aparece duplicado no mesmo curso

### Requirement: Extração de todas as edições do catálogo

O sistema DEVE, por padrão, extrair todas as edições do catálogo, tratando cada
edição como uma unidade independente: a falha de uma edição não altera os dados já
gravados de nenhuma outra.

#### Scenario: Extração sem edição indicada

- **WHEN** a extração é executada sem indicar edição e o cache tem as oito edições
  do vestibular e as quatro do PAS
- **THEN** o banco passa a conter as doze edições
- **AND** 168.281 registros de candidato-curso do vestibular
- **AND** 23.520 registros de candidato-curso da Etapa 3 do PAS e 72.274 registros das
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

### Requirement: Extração das Etapas 1 e 2 do PAS

O sistema DEVE extrair cada linha de candidato dos PDFs das Etapas 1 e 2 do PAS, que
não têm curso, registrando edição, etapa, inscrição, nome, notas e situação. Linha
que comece por inscrição e não seja interpretável DEVE interromper a edição com erro.

#### Scenario: Contagens da Etapa 1

- **WHEN** a extração conclui sobre a Etapa 1 de cada edição do PAS
- **THEN** o PAS 2023 tem 10.528 registros, o PAS 2024 tem 11.002, o PAS 2025 tem
  11.172 e o PAS 2026 tem 10.287

#### Scenario: Contagens da Etapa 2

- **WHEN** a extração conclui sobre a Etapa 2 de cada edição do PAS
- **THEN** o PAS 2023 tem 6.946 registros, o PAS 2024 tem 7.725, o PAS 2025 tem 7.970
  e o PAS 2026 tem 6.644

#### Scenario: Layout por matéria

- **WHEN** a linha traz as colunas `CONH. GERAIS`, `LIN. PORT`, `LIN. ESTR`, `RED` e
  `TOTAL ETAPA`, como em 2023 e 2024
- **THEN** o registro tem as notas de cada matéria, a redação e o total da etapa

#### Scenario: Layout por objetivas

- **WHEN** a linha traz as colunas `QUESTÕES OBJETIVAS`, `RED` e `TOTAL ETAPA`, como
  em 2025 e 2026
- **THEN** o registro tem as objetivas, a redação e o total da etapa

#### Scenario: Ausente na etapa

- **WHEN** a linha traz `AUS` nas notas e a situação `AUSENTE`
- **THEN** o registro indica ausência em vez de atribuir notas
- **AND** o PAS 2025 tem 1.165 ausentes na Etapa 1 e 537 na Etapa 2
- **AND** o PAS 2026 não tem ausentes em nenhuma das duas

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
- **AND** o PAS 2026 tem 8.255 registros, 3.164 inscrições e 89 cursos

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
- **AND** o PAS 2026 tem 378 aprovados, 7.877 em lista de espera e 4 registros com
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

### Requirement: Linha repetida na lista de um curso

A lista publicada de um curso pode trazer a mesma inscrição mais de uma vez. Quando as
linhas são iguais em tudo menos na classificação, o sistema DEVE manter a primeira,
ignorar as demais e relatar cada linha ignorada. Vale para as listas do vestibular e
da Etapa 3 do PAS.

#### Scenario: Candidato repetido em Engenharia Ambiental

- **WHEN** a lista `LG065601.pdf` do Verão 2026 traz a mesma inscrição nas posições 10 e
  11, com nome, notas e situação iguais
- **THEN** a inscrição tem um único registro nesse curso, com a classificação 10
- **AND** a edição é gravada e o comando não termina com erro por causa da repetição

#### Scenario: Relato da linha ignorada

- **WHEN** a extração ignora uma linha repetida
- **THEN** a saída do comando identifica o arquivo, a inscrição, a classificação mantida
  e a ignorada
- **AND** não traz o nome do candidato

#### Scenario: Mesma inscrição em cursos diferentes

- **WHEN** a mesma inscrição aparece uma vez na lista de cada curso escolhido
- **THEN** cada curso mantém o seu registro e nada é relatado como repetido

### Requirement: Repetição divergente interrompe a edição

Quando a mesma inscrição se repete numa lista de curso com outra diferença além da
classificação, ou se repete no PDF das Etapas 1 ou 2 do PAS, o sistema DEVE
interromper aquela edição com erro, sem escolher uma das linhas.

#### Scenario: Notas diferentes na repetição

- **WHEN** uma lista de curso traz a mesma inscrição duas vezes com notas, nome ou
  situação diferentes
- **THEN** a extração dessa edição encerra com erro identificando o arquivo, a página e
  a inscrição
- **AND** os dados dessa edição no banco permanecem como estavam antes da execução
- **AND** as demais edições são extraídas normalmente

#### Scenario: Inscrição repetida na Etapa 1

- **WHEN** o PDF da Etapa 1 de uma edição do PAS traz a mesma inscrição duas vezes
- **THEN** a extração dessa edição encerra com erro identificando o arquivo, a página e
  a inscrição
