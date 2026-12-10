# pagina-consulta Specification

## Purpose

Oferecer a interface local pela qual o usuário digita um nome e vê onde cada
candidato correspondente ficou, agrupando as opções de curso de um mesmo candidato
e mantendo homônimos visivelmente separados.

## Requirements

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
- **THEN** a página informa quantas edições estão carregadas e o intervalo delas,
  como `7 edições carregadas, de 01/2023 a 01/2026`
- **AND** a orientação de como digitar o nome fica no placeholder do campo, sem um
  texto de instrução à parte

#### Scenario: Sem total de resultados

- **WHEN** a página exibe candidatos encontrados
- **THEN** a página não exibe a quantidade de candidatos encontrados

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
- **THEN** o bloco identifica a edição como `01/2025`, e não pelo código `INV_2025`
- **AND** o hint da edição traz o nome por extenso, com `Inverno 2025`

#### Scenario: Mesmo nome em edições diferentes

- **WHEN** a consulta devolve candidatos com o mesmo nome em duas edições
- **THEN** a página exibe um bloco para cada edição
- **AND** cada bloco traz sua edição e seu número de inscrição

### Requirement: Situação legível

A página DEVE exibir a situação de cada opção de curso em texto legível, e não no
código abreviado publicado no PDF. A palavra da situação, a opção e a cota DEVEM
ficar visíveis junto do ícone de situação sem exigir toque ou hover, e a cota DEVE
ser exibida como texto, nunca apenas como ícone.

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

#### Scenario: Situação em destaque

- **WHEN** a página exibe uma opção aprovada em 1ª opção pela concorrência universal
- **THEN** a opção traz um selo de situação, a palavra `Aprovado` em destaque e, logo
  abaixo, a opção e a cota em texto curto, como `1ª opção · Universal`
- **AND** essas palavras são legíveis sem tocar ou passar o mouse sobre nada

#### Scenario: Cota sempre em texto

- **WHEN** a página exibe uma opção de qualquer cota, inclusive cota para negros,
  cota social ou PcD
- **THEN** a cota aparece como texto
- **AND** nenhuma cota é representada apenas por um ícone

### Requirement: Dados de cada opção de curso

Cada opção de curso exibida DEVE trazer o curso e o desempenho do candidato nela.

#### Scenario: Conteúdo de uma opção

- **WHEN** a página exibe uma opção de curso de um candidato
- **THEN** exibe o nome do curso e seu turno
- **AND** as notas das questões objetivas, da redação e o escore final
- **AND** a classificação do candidato naquele curso

#### Scenario: Campus principal omitido

- **WHEN** a página exibe uma opção de curso do campus de Maringá
- **THEN** o campus não é exibido

#### Scenario: Campus fora de Maringá

- **WHEN** a página exibe uma opção de curso do campus de Umuarama
- **THEN** a página exibe `Umuarama` junto do curso

#### Scenario: Empate no escore final

- **WHEN** o registro da opção está marcado com empate no escore final
- **THEN** a página sinaliza o empate junto da classificação

#### Scenario: Candidato ausente

- **WHEN** o registro indica ausência em vez de notas
- **THEN** a página indica a ausência em vez de exibir zero como nota

### Requirement: Execução local por padrão

A página DEVE ser servida por padrão apenas para a máquina do usuário. Ela SÓ PODE
ficar acessível a outros hosts quando o usuário indicar explicitamente, ao subir o
servidor, o endereço de rede em que ela deve atender.

#### Scenario: Acesso local

- **WHEN** o usuário sobe o servidor sem indicar endereço e abre a página na própria
  máquina
- **THEN** a consulta funciona

#### Scenario: Acesso de outro host

- **WHEN** o servidor foi iniciado sem indicar endereço
- **AND** outro host da rede tenta alcançar a página
- **THEN** a conexão não é atendida

#### Scenario: Exposição explícita na rede local

- **WHEN** o usuário sobe o servidor indicando o endereço `192.168.1.250`
- **AND** um iPhone da mesma rede abre `http://192.168.1.250:<porta>/`
- **THEN** a consulta funciona no iPhone

#### Scenario: Endereço informado ao subir

- **WHEN** o servidor sobe
- **THEN** o terminal mostra a URL pela qual a página pode ser aberta, com o endereço
  efetivamente usado
- **AND** só afirma que a página é acessível apenas nesta máquina quando o endereço
  é de loopback

#### Scenario: Endereço fora do projeto

- **WHEN** o usuário expõe a página na rede local
- **THEN** o endereço de rede vem da linha de comando, e não de um valor fixo no
  projeto

### Requirement: Dados ausentes

A página DEVE deixar claro quando a edição ainda não foi coletada ou extraída, em
vez de apresentar uma busca que não encontra nada.

#### Scenario: Nenhuma edição carregada

- **WHEN** a página é aberta e não há dados extraídos
- **THEN** a página informa que nenhuma edição foi carregada
- **AND** indica que é preciso executar a coleta e a extração

### Requirement: Edição exibida por semestre

A página DEVE identificar cada edição como `01/AAAA` para o vestibular de Inverno
(prova em julho) e `02/AAAA` para o de Verão (prova em dezembro), em que `AAAA` é o
ano da edição. Esse rótulo vale só para a página: as mensagens da linha de comando
continuam usando o nome por extenso.

#### Scenario: Inverno

- **WHEN** a página exibe a edição Inverno 2026
- **THEN** o rótulo exibido é `01/2026`

#### Scenario: Verão

- **WHEN** a página exibe a edição Verão 2025
- **THEN** o rótulo exibido é `02/2025`

#### Scenario: Linha de comando inalterada

- **WHEN** o usuário roda a extração do Inverno 2026
- **THEN** a mensagem do terminal identifica a edição como `Inverno 2026`

### Requirement: Rótulos como ícones com hint

A página DEVE representar por ícones os rótulos secundários de cada candidato e
opção: inscrição, edição, curso, turno, campus, objetivas, redação, escore final,
classificação, empate, ausência e origem remanejada da vaga. Cada ícone DEVE ter um
hint com a palavra correspondente, que abre ao tocar e ao passar o mouse, e DEVE
ser anunciado por leitores de tela pela mesma palavra.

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

### Requirement: Instalação na Tela de Início

A página DEVE poder ser adicionada à Tela de Início do iPhone pelo Safari e, aberta
por lá, DEVE ocupar a tela inteira, sem a interface do navegador, com ícone e nome
curto próprios.

#### Scenario: Adicionar à Tela de Início

- **WHEN** o usuário abre a página no Safari do iPhone e escolhe "Adicionar à Tela
  de Início"
- **THEN** o atalho criado usa o ícone e o nome curto da página, e não uma captura
  da tela

#### Scenario: Abrir pelo ícone

- **WHEN** o usuário abre a página pelo ícone da Tela de Início
- **THEN** a página ocupa a tela inteira, sem barra de endereço
- **AND** o conteúdo não fica escondido sob o notch nem sob a barra inferior

### Requirement: Uso no teclado do celular

O campo de nome DEVE se comportar bem com o teclado do iPhone: sem autocorreção e
sem capitalização automática, com a tecla de ação identificada como busca, e sem
ampliar a página ao receber foco.

#### Scenario: Nome próprio sem correção

- **WHEN** o usuário digita `furlaneto` no iPhone
- **THEN** o texto não é trocado pelo corretor nem tem a primeira letra
  capitalizada automaticamente

#### Scenario: Foco sem zoom

- **WHEN** o usuário toca no campo de nome no iPhone
- **THEN** a página não amplia

#### Scenario: Teclado recolhe ao rolar

- **WHEN** o teclado está aberto e o usuário rola a lista de resultados
- **THEN** o teclado é recolhido

### Requirement: Aparência clara e escura

A página DEVE seguir a aparência clara ou escura do sistema do usuário.

#### Scenario: Modo escuro

- **WHEN** o iPhone está em modo escuro
- **THEN** a página exibe fundo escuro e texto claro, mantendo a distinção entre
  aprovado e lista de espera
