# Spec Delta

## ADDED Requirements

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
