# extracao-resultados Specification

## Purpose

Converter o texto dos PDFs de resultado em registros estruturados de edição, curso e
candidato, preservando sem perda tudo que a lista publicada afirma sobre cada
candidato, inclusive marcadores que o cabeçalho do PDF não anuncia.

## Requirements

### Requirement: Extração completa das linhas de candidato

O sistema DEVE extrair toda linha de candidato das listas de uma edição e DEVE
falhar explicitamente quando encontrar uma linha de candidato que não consiga
interpretar, em vez de descartá-la em silêncio.

#### Scenario: Edição do Inverno 2026

- **WHEN** a extração é executada sobre as 84 listas do Inverno 2026
- **THEN** o sistema produz 25.974 registros de candidato-curso
- **AND** 10.570 números de inscrição distintos
- **AND** 84 cursos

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

#### Scenario: Linha sem marcador de empate

- **WHEN** a linha do candidato não traz marcador entre o escore final e a classificação
- **THEN** o registro não marca empate
- **AND** os demais campos são lidos nas mesmas posições

#### Scenario: Inverno 2026 tem 23 linhas com empate

- **WHEN** a extração conclui sobre as listas do Inverno 2026
- **THEN** exatamente 23 registros estão marcados com empate no escore final
- **AND** nenhum registro tem o marcador `*` dentro do campo de situação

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
