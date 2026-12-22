# conteiner-local Specification

## Purpose

Permitir que a consulta rode num contêiner na própria máquina, com os PDFs e o banco
guardados fora da imagem e reaproveitados entre reconstruções, sem baixar de novo o que
já está em cache.

## Requirements

### Requirement: Imagem sem dados

A imagem de contêiner DEVE trazer o código e os programas de que a coleta, a
extração e a consulta dependem, e NÃO DEVE trazer PDFs nem banco. Os dados DEVEM
vir de um diretório persistente indicado por variável de ambiente, que sobrevive a
reconstruções da imagem e reinícios.

#### Scenario: Build sem dados no repositório

- **WHEN** a imagem é construída a partir de um checkout limpo, sem `dados/`
- **THEN** o build termina com sucesso, sem acessar o site da UEM

#### Scenario: Build com dados locais

- **WHEN** a imagem é construída numa máquina que tem `dados/` com cache e banco
- **THEN** nenhum arquivo de `dados/` entra na imagem

#### Scenario: Dados sobrevivem à reconstrução

- **WHEN** a imagem é reconstruída e o contêiner sobe de novo com o mesmo diretório
- **THEN** o cache de PDFs e o banco da versão anterior continuam no diretório
  persistente

### Requirement: Diretório vazio não coleta

Enquanto o cache de PDFs não tem nenhuma edição, a preparação NÃO DEVE
coletar da rede. A página DEVE subir e informar que nenhuma edição foi carregada.

#### Scenario: Primeira subida sem cache

- **WHEN** o contêiner sobe com o diretório persistente vazio
- **THEN** nenhuma requisição é feita ao site da UEM
- **AND** a página responde e informa que nenhuma edição foi carregada

### Requirement: Coleta das edições faltantes ao subir

Com alguma edição no cache, a preparação DEVE coletar, antes de servir, cada edição do
catálogo que ainda não tem pasta no cache, e somente essas. Uma falha na coleta DEVE
ser registrada como aviso e NÃO DEVE impedir a página de subir.

#### Scenario: Edição nova no catálogo

- **WHEN** o cache tem as dez edições atuais e o catálogo passa a incluir `VER_2026`
- **AND** o contêiner sobe com a nova versão
- **THEN** só `VER_2026` é coletada
- **AND** as outras dez edições não são consultadas na rede

#### Scenario: Site indisponível

- **WHEN** a coleta de uma edição faltante falha por erro de rede
- **THEN** o log do contêiner registra o aviso com a edição e o motivo
- **AND** a página sobe com as edições já disponíveis

### Requirement: Reextração por versão

A preparação DEVE reextrair o banco quando ele não existe ou quando foi gerado por
outra versão do código que interpreta os PDFs. Caso contrário, NÃO DEVE reextrair.
A versão do banco em uso DEVE ficar registrada no diretório persistente.

#### Scenario: Mudança só na página

- **WHEN** a nova versão altera apenas a página ou o servidor
- **THEN** o contêiner sobe sem reextrair, com o banco existente

#### Scenario: Mudança na extração

- **WHEN** a nova versão altera o código que interpreta os PDFs ou o catálogo
- **THEN** o banco é reextraído do cache antes de a página voltar a responder

#### Scenario: Banco ausente

- **WHEN** o contêiner sobe com cache e sem banco
- **THEN** o banco é extraído do cache

### Requirement: Banco antigo preservado em falha

A reextração NÃO DEVE alterar o banco em uso até terminar sem erro. Se falhar, o
banco anterior DEVE continuar servindo, a versão registrada NÃO DEVE mudar e o erro
DEVE ir para o log do contêiner.

#### Scenario: Extração com erro

- **WHEN** a reextração interrompe uma edição por linha não reconhecida
- **THEN** a página sobe com o banco anterior, sem mudança nos resultados
- **AND** a próxima subida tenta reextrair de novo

#### Scenario: Interrupção no meio

- **WHEN** o contêiner é parado durante a reextração
- **THEN** o banco anterior continua íntegro na próxima subida

### Requirement: Contêiner atende só a própria máquina

O projeto DEVE documentar como construir a imagem e subir o contêiner com o diretório de
dados da máquina. O comando documentado DEVE publicar a página somente em `127.0.0.1`, e
o acesso pela rede local DEVE exigir a troca explícita desse endereço.

#### Scenario: Subida pelo README

- **WHEN** o usuário segue os comandos do README com o cache já preenchido
- **THEN** a página responde em `http://127.0.0.1:8080/` e a busca funciona
- **AND** outros aparelhos da rede não alcançam a página

#### Scenario: Acesso pelo iPhone

- **WHEN** o usuário publica a porta no IP da máquina na rede local
- **THEN** a página responde nesse endereço para aparelhos da mesma rede

#### Scenario: Dono dos arquivos

- **WHEN** o contêiner grava o banco ou PDFs novos no diretório de dados
- **THEN** os arquivos pertencem ao usuário da máquina, que consegue usá-los e apagá-los
  fora do contêiner
