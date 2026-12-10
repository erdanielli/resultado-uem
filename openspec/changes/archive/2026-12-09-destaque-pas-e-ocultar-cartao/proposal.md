# Proposal

## Why

Hoje o cartão do PAS e o do vestibular têm o mesmo fundo branco, e só lendo o
conteúdo (linhas de etapa ou opções de curso) dá para saber qual é qual. Além disso,
uma busca por um nome comum devolve vários homônimos, e não há como tirar da tela
os que já foram descartados: a lista continua cheia enquanto se refina a busca.

## What Changes

- O cartão do PAS ganha cor própria: fundo índigo suave em todo o cartão, com os
  blocos internos (etapas, opções, notas) no mesmo tom, e o rótulo `PAS ...` em
  índigo. O cartão do vestibular continua neutro. O verde de aprovado não muda, e a
  cor funciona nos modos claro e escuro.
- Arrastar um cartão para a esquerda o oculta. Ao passar de cerca de um terço da
  largura (ou num movimento rápido), o cartão sai sozinho, sem confirmação; um
  arrasto curto devolve o cartão ao lugar. Durante o arrasto, um fundo vermelho com
  `Ocultar` mostra o que vai acontecer.
- Depois de ocultar, um aviso `Cartão ocultado · Desfazer` aparece por alguns
  segundos e traz o cartão de volta.
- Os cartões ocultos continuam ocultos enquanto a busca é editada e voltam quando o
  campo de busca fica vazio (botão limpar ou texto apagado) ou quando a página é
  recarregada. Nada é gravado no aparelho.
- Quando todos os resultados de uma busca estão ocultos, a página diz isso e orienta
  a limpar a busca, em vez de dizer que nada foi encontrado.
- Com mouse ou trackpad, cada cartão traz um ícone `Ocultar` no canto, com hint,
  que faz o mesmo que o gesto. Em telas de toque o ícone não aparece.
- Arrastar um cartão não abre o hint de ícone que estava sob o dedo, e a rolagem
  vertical da lista continua nativa.

Fora de escopo nesta change:

- Lembrar os ocultos entre sessões ou entre aparelhos.
- Uma lista de ocultos para restaurar um a um.
- Swipe para a direita ou outras ações por gesto.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `pagina-consulta`: cartão do PAS com cor própria; ocultar cartão por gesto ou
  ícone, com desfazer; ocultos válidos até a busca ficar vazia; mensagem quando
  todos os resultados estão ocultos.

## Impact

- **Código**: só `resultado_uem/pagina.html` (CSS e JS inline). Nenhuma mudança em
  Python.
- **API local**: nenhuma. As chaves dos ocultos usam campos que `/api/busca` já
  devolve (`tipo`, `edicao`, `inscricao`).
- **Dependências**: nenhuma nova. O ícone novo (`eye-off`) vem do mesmo conjunto
  Lucide já embutido na página.
- **Privacidade**: os ocultos ficam só na memória da página.
