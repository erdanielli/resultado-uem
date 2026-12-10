# hospedagem Specification

## Purpose

Manter a consulta publicada na internet a partir da `main`, com os PDFs e o banco
guardados fora da imagem e reaproveitados entre deploys, sem baixar de novo o que
já está em cache.

## Requirements

### Requirement: Imagem sem dados

A imagem de contêiner DEVE trazer o código e os programas de que a coleta, a
extração e a consulta dependem, e NÃO DEVE trazer PDFs nem banco. Os dados DEVEM
vir de um diretório persistente indicado por variável de ambiente, que sobrevive a
deploys e reinícios.

#### Scenario: Build sem dados no repositório

- **WHEN** a imagem é construída a partir de um checkout limpo, sem `dados/`
- **THEN** o build termina com sucesso, sem acessar o site da UEM

#### Scenario: Build com dados locais

- **WHEN** a imagem é construída numa máquina que tem `dados/` com cache e banco
- **THEN** nenhum arquivo de `dados/` entra na imagem

#### Scenario: Dados sobrevivem ao deploy

- **WHEN** uma nova versão é publicada
- **THEN** o cache de PDFs e o banco da versão anterior continuam no diretório
  persistente

### Requirement: Seed do cache

O projeto DEVE documentar como enviar, uma única vez, o cache de PDFs já baixado
nesta máquina para o diretório persistente da hospedagem. Os PDFs enviados DEVEM ser
reaproveitados como se tivessem sido coletados lá.

#### Scenario: Cache enviado

- **WHEN** o usuário segue o procedimento do README com o cache local de dez edições
- **AND** a máquina é reiniciada
- **THEN** o banco é extraído a partir desses PDFs
- **AND** nenhum PDF já presente é baixado outra vez

### Requirement: Volume vazio não coleta

Enquanto o cache de PDFs da hospedagem não tem nenhuma edição, a preparação NÃO DEVE
coletar da rede. A página DEVE subir e informar que nenhuma edição foi carregada.

#### Scenario: Primeiro deploy antes do seed

- **WHEN** a máquina sobe com o diretório persistente vazio
- **THEN** nenhuma requisição é feita ao site da UEM
- **AND** a página responde e informa que nenhuma edição foi carregada

### Requirement: Coleta das edições faltantes no boot

Com o cache já semeado, a preparação DEVE coletar, antes de servir, cada edição do
catálogo que ainda não tem pasta no cache, e somente essas. Uma falha na coleta DEVE
ser registrada como aviso e NÃO DEVE impedir a página de subir.

#### Scenario: Edição nova no catálogo

- **WHEN** o cache tem as dez edições atuais e o catálogo passa a incluir `VER_2026`
- **AND** a nova versão sobe
- **THEN** só `VER_2026` é coletada
- **AND** as outras dez edições não são consultadas na rede

#### Scenario: Site indisponível

- **WHEN** a coleta de uma edição faltante falha por erro de rede
- **THEN** o log da máquina registra o aviso com a edição e o motivo
- **AND** a página sobe com as edições já disponíveis

### Requirement: Reextração por versão

A preparação DEVE reextrair o banco quando ele não existe ou quando foi gerado por
outra versão do código que interpreta os PDFs. Caso contrário, NÃO DEVE reextrair.
A versão do banco em uso DEVE ficar registrada no diretório persistente.

#### Scenario: Mudança só na página

- **WHEN** a nova versão altera apenas a página ou o servidor
- **THEN** a máquina sobe sem reextrair, com o banco existente

#### Scenario: Mudança na extração

- **WHEN** a nova versão altera o código que interpreta os PDFs ou o catálogo
- **THEN** o banco é reextraído do cache antes de a página voltar a responder

#### Scenario: Banco ausente

- **WHEN** a máquina sobe com cache e sem banco
- **THEN** o banco é extraído do cache

### Requirement: Banco antigo preservado em falha

A reextração NÃO DEVE alterar o banco em uso até terminar sem erro. Se falhar, o
banco anterior DEVE continuar servindo, a versão registrada NÃO DEVE mudar e o erro
DEVE ir para o log da máquina.

#### Scenario: Extração com erro

- **WHEN** a reextração interrompe uma edição por linha não reconhecida
- **THEN** a página sobe com o banco anterior, sem mudança nos resultados
- **AND** o próximo boot tenta reextrair de novo

#### Scenario: Interrupção no meio

- **WHEN** a máquina é parada durante a reextração
- **THEN** o banco anterior continua íntegro no próximo boot

### Requirement: Acesso público explícito

O contêiner DEVE servir a página em todas as interfaces, indicando esse endereço de
forma explícita ao subir o servidor, para que a plataforma a publique na internet
por HTTPS. A página hospedada NÃO DEVE exigir autenticação.

#### Scenario: Consulta pela internet

- **WHEN** alguém abre `https://<app>.fly.dev/` de qualquer rede
- **THEN** a página carrega e a busca funciona

#### Scenario: Padrão local preservado fora do contêiner

- **WHEN** o usuário sobe o servidor localmente sem indicar endereço
- **THEN** a página continua atendendo apenas a própria máquina

### Requirement: Deploy contínuo a partir da main

Cada push na `main` DEVE rodar os testes do projeto e, somente se todos passarem,
publicar a nova versão na hospedagem. Deploys disparados em sequência NÃO DEVEM
rodar em paralelo.

#### Scenario: Push com testes verdes

- **WHEN** um commit chega à `main` e os testes passam
- **THEN** a nova versão é publicada sem passo manual

#### Scenario: Push com teste falhando

- **WHEN** um commit chega à `main` e algum teste falha
- **THEN** nada é publicado e a versão anterior continua no ar

#### Scenario: Push em outra branch

- **WHEN** um commit chega a outra branch
- **THEN** nada é publicado
