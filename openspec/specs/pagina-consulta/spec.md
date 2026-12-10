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

### Requirement: Cor própria do cartão do PAS

A página DEVE exibir o cartão de turma do PAS com fundo de cor própria, aplicada a
todo o cartão e aos blocos dentro dele, para distingui-lo à primeira vista do cartão
do vestibular, que continua neutro. A cor NÃO PODE ser o verde de aprovado nem a cor
dos elementos interativos.

#### Scenario: PAS e vestibular na mesma consulta

- **WHEN** a consulta devolve um candidato do vestibular e uma turma do PAS
- **THEN** o cartão do PAS tem fundo índigo e o do vestibular, fundo neutro
- **AND** as linhas de etapa do PAS aparecem num tom de índigo, e não no cinza dos
  blocos do vestibular

#### Scenario: Rótulo do PAS na cor do cartão

- **WHEN** a página exibe uma turma do PAS
- **THEN** o rótulo `PAS ...` aparece em índigo

#### Scenario: Aprovado dentro do cartão do PAS

- **WHEN** a Etapa 3 de uma turma traz uma opção aprovada
- **THEN** essa opção continua com o verde de aprovado, distinguível das etapas e das
  opções em lista de espera

#### Scenario: PAS no modo escuro

- **WHEN** o iPhone está em modo escuro e a página exibe uma turma do PAS
- **THEN** o cartão do PAS tem fundo índigo escuro, distinguível do cartão do
  vestibular, com texto legível

### Requirement: Ocultar cartão com o gesto

Arrastar um cartão para a esquerda DEVE ocultá-lo da lista sem pedir confirmação,
desde que o arrasto passe de um limite de distância ou seja um movimento rápido. Um
arrasto que não chega a isso DEVE devolver o cartão ao lugar. O gesto vale para os
cartões do vestibular e do PAS.

#### Scenario: Arrasto longo

- **WHEN** o usuário arrasta um cartão para a esquerda por mais de um terço da sua
  largura e solta
- **THEN** o cartão sai da lista sem pedir confirmação
- **AND** os cartões de baixo sobem para ocupar o espaço

#### Scenario: Movimento rápido

- **WHEN** o usuário faz um movimento rápido e curto para a esquerda sobre um cartão
- **THEN** o cartão sai da lista

#### Scenario: Arrasto curto

- **WHEN** o usuário arrasta um cartão um pouco para a esquerda e solta antes do
  limite
- **THEN** o cartão volta ao lugar e continua na lista

#### Scenario: Indicação durante o arrasto

- **WHEN** o usuário está arrastando um cartão para a esquerda
- **THEN** aparece atrás do cartão um fundo vermelho com `Ocultar`
- **AND** a indicação muda ao passar do limite, mostrando que soltar ali oculta o
  cartão

#### Scenario: Rolagem vertical preservada

- **WHEN** o usuário arrasta o dedo na vertical sobre um cartão
- **THEN** a lista rola normalmente e o cartão não se move para os lados

#### Scenario: Arrasto não abre hint

- **WHEN** o usuário começa o arrasto sobre o ícone de redação e solta
- **THEN** o hint `Redação` não abre

### Requirement: Ocultar cartão sem gesto

Com mouse ou trackpad, cada cartão DEVE trazer um ícone `Ocultar` que faz o mesmo
que o gesto. O ícone DEVE ter hint e ser anunciado por leitores de tela como
`Ocultar`. Em telas de toque o ícone NÃO DEVE aparecer.

#### Scenario: Ocultar no desktop

- **WHEN** o usuário clica no ícone `Ocultar` de um cartão no desktop
- **THEN** o cartão sai da lista, como no gesto

#### Scenario: Hint do ícone

- **WHEN** o usuário passa o mouse sobre o ícone `Ocultar`
- **THEN** a página mostra o hint `Ocultar`

#### Scenario: iPhone sem o ícone

- **WHEN** a página é aberta no iPhone
- **THEN** os cartões não exibem o ícone `Ocultar`

### Requirement: Desfazer ocultação

Depois de ocultar um cartão, a página DEVE oferecer por alguns segundos um aviso com
a ação `Desfazer`, que devolve à lista o último cartão ocultado.

#### Scenario: Desfazer logo após ocultar

- **WHEN** o usuário oculta um cartão e toca em `Desfazer` no aviso
- **THEN** o cartão volta à lista, na posição em que estava

#### Scenario: Aviso some sozinho

- **WHEN** o usuário oculta um cartão e não toca no aviso
- **THEN** o aviso desaparece após alguns segundos e o cartão continua oculto

### Requirement: Duração dos cartões ocultos

Os cartões ocultos DEVEM continuar ocultos enquanto o usuário edita a busca, e DEVEM
voltar quando o campo de busca fica vazio ou a página é recarregada. A página NÃO
DEVE guardar os ocultos no aparelho.

#### Scenario: Busca refinada

- **WHEN** o usuário oculta um homônimo na busca `pedro h` e continua digitando até
  `pedro henrique`
- **THEN** o homônimo oculto não reaparece

#### Scenario: Busca limpa

- **WHEN** o usuário ocultou cartões e toca no botão de limpar a busca
- **AND** digita de novo o mesmo nome
- **THEN** todos os cartões aparecem, inclusive os que estavam ocultos

#### Scenario: Texto apagado

- **WHEN** o usuário ocultou cartões e apaga todo o texto do campo
- **THEN** os cartões ocultos voltam a valer para a próxima busca

#### Scenario: Página recarregada

- **WHEN** o usuário ocultou cartões e reabre a página pela Tela de Início
- **THEN** nenhum cartão está oculto

#### Scenario: Mesma inscrição em outra edição

- **WHEN** o usuário oculta o candidato de inscrição `2615874` do Inverno 2026
- **THEN** um candidato de mesmo nome em outra edição continua visível

### Requirement: Todos os resultados ocultos

Quando todos os candidatos encontrados por uma busca estão ocultos, a página DEVE
dizer isso e orientar a limpar a busca, em vez de informar que nada foi encontrado.

#### Scenario: Último cartão ocultado

- **WHEN** a busca encontrou três candidatos e o usuário oculta os três
- **THEN** a página informa que todos os resultados desta busca foram ocultados
- **AND** orienta a limpar a busca para vê-los de novo
- **AND** não diz que nada foi encontrado

### Requirement: Não indexação por buscadores

O servidor DEVE pedir aos buscadores que não indexem nem rastreiem a página: DEVE
publicar um `robots.txt` que proíbe o rastreamento de todo o site e DEVE marcar todas
as respostas com `X-Robots-Tag: noindex, nofollow`. Isso vale também fora da
hospedagem.

#### Scenario: robots.txt

- **WHEN** um cliente pede `/robots.txt`
- **THEN** recebe `text/plain` com `User-agent: *` e `Disallow: /`

#### Scenario: Cabeçalho nas respostas

- **WHEN** um cliente pede a página, um arquivo estático ou uma rota da API
- **THEN** a resposta traz o cabeçalho `X-Robots-Tag: noindex, nofollow`

#### Scenario: Rota inexistente

- **WHEN** um cliente pede uma rota que não existe
- **THEN** a resposta de erro também traz o cabeçalho `X-Robots-Tag`
