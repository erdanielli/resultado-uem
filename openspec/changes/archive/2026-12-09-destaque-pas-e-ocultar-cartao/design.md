# Design

## Context

Ver `proposal.md` (Why) para a motivação e `specs/pagina-consulta/spec.md` para os
requisitos.

Estado atual relevante de `resultado_uem/pagina.html`:

```
 buscar()  --(debounce 200 ms a cada tecla)-->  fetch /api/busca  -->  render(dados)
 render()  --> $("saida").replaceChildren(...cartões)      // reconstrói tudo
 cartao(c)  vestibular: <section class="cand">  .op (var(--bloco))
 turma(t)   PAS:        <section class="cand">  .etapa (var(--bloco))
                                                  .op (var(--cartao))
                                                    .nota (var(--bloco))
 hint       listeners em document: pointerdown (capture), pointerover, click, focus
 teclado    touchmove em document recolhe o teclado
```

- Cada busca reconstrói a lista inteira. Remover um cartão só do DOM não basta:
  ele voltaria na próxima tecla.
- `/api/busca` já devolve chaves estáveis: `tipo`, `edicao` e `inscricao` no
  vestibular; `tipo` e `inscricao` no PAS.
- Todas as camadas de fundo dentro de um cartão leem `--cartao` e `--bloco`.

O comportamento foi validado num protótipo interativo (artifact "Protótipo Resultado
UEM", https://claude.ai/artifact/JEZpQfy4cYj3rgqqApHN3m). A implementação segue o
protótipo.

## Goals / Non-Goals

**Goals:**

- Continuar com página única, sem build, sem biblioteca de gestos e sem recurso
  externo.
- Mudar só a página: a API e o Python ficam como estão.

**Non-Goals:**

- Animações que imitem com exatidão o swipe do app Mail do iOS (botão revelado,
  vários estágios).
- Testes automatizados do gesto em navegador; a verificação é manual no iPhone e no
  desktop, como nas mudanças anteriores da página.

## Decisions

### Cor do PAS por redefinição de tokens no cartão

`.cand.pas { --cartao: var(--pas-cartao); --bloco: var(--pas-bloco); }`. Como as
etapas, as opções e as notas já usam `var(--cartao)` e `var(--bloco)`, todas as
camadas internas ficam índigo sem regras novas por camada, e `--ok-fundo` (verde de
aprovado) não é tocado. Os tokens novos (`--pas-cartao`, `--pas-bloco`,
`--pas-texto`) ganham valores para claro e escuro, ao lado dos outros:

| token | claro | escuro |
|---|---|---|
| `--pas-cartao` | `#EEEDFB` | `#1D1B33` |
| `--pas-bloco` | `#E1DFF7` | `#2A2749` |
| `--pas-texto` | `#4B49C7` | `#A5A3FF` |

O rótulo `PAS ...` usa `--pas-texto`. `turma()` passa a criar o cartão com a classe
`cand pas`.

Alternativas: faixa lateral colorida (mais discreta, e o usuário pediu o cartão
inteiro); regras de cor por camada (`.pas .etapa`, `.pas .op`, ...), que duplicariam
a hierarquia que os tokens já expressam. Índigo porque verde é aprovado, azul é o
`--acento` e laranja ou amarelo lembram alerta ou lista de espera.

### Ocultos num `Set` em memória, limpo com a busca vazia

`ocultos = new Set()` com chaves `v:<edicao>:<inscricao>` e `p:<inscricao>`.
`render()` filtra os candidatos pelo conjunto antes de montar os cartões. Quando
`buscar()` encontra o campo vazio (o mesmo ramo que hoje chama `inicio()`), o
conjunto é esvaziado e o aviso de desfazer é fechado.

A última resposta da API fica guardada, para que ocultar e desfazer chamem `render()`
sem nova requisição. Isso também devolve o cartão desfeito à sua posição original.

Alternativas: `localStorage` (permanente; exigiria uma tela para restaurar e foi
descartado na exploração); limpar a cada mudança de texto (o cartão voltaria ao
digitar a próxima letra).

### Estrutura: `.linha` envolve o cartão

Cada cartão passa a ser filho de um `<div class="linha">` que também contém o
`.fundo` vermelho (ícone `eye-off` e `Ocultar`, `aria-hidden`). O cartão se move por
`transform: translateX(...)` por cima do fundo. O fundo só fica visível durante o
arrasto, para que nenhum vermelho apareça nos cantos arredondados em repouso. A
margem entre os cartões passa do `.cand` para a `.linha`.

### Gesto com Pointer Events e trava de eixo

- `.cand` recebe `touch-action: pan-y`: o navegador cuida da rolagem vertical e
  entrega o movimento horizontal ao JS.
- Em `pointerdown` sobre um `.cand` começa um gesto "indeciso". Depois de 10 px: se
  o movimento for sobretudo vertical, o gesto é abandonado; se for horizontal (|dx| >
  1,2·|dy|), passa a "arrastando", chama `setPointerCapture` e fecha o hint.
- Para a esquerda o cartão segue o dedo; para a direita ele resiste (dx/6).
- Passar de 35% da largura marca a linha como `pronto`: fundo mais escuro e ícone
  maior.
- Ao soltar, oculta se passou do limite ou se a velocidade das últimas amostras for
  menor que −0,6 px/ms com pelo menos 40 px de arrasto. Senão o cartão volta com
  transição de mola. `pointercancel` sempre devolve o cartão.
- Para ocultar, o cartão sai (`translateX(-110%)`), depois a altura e as margens da
  `.linha` vão a zero. Em seguida a chave entra em `ocultos`, a lista é renderizada
  de novo e o aviso de desfazer abre.
- Com `prefers-reduced-motion`, nada disso é animado.

O mouse usa o mesmo caminho, o que permite testar o arrasto no desktop.

Alternativas: Touch Events (não cobrem mouse e exigiriam `preventDefault` em
`touchmove`, brigando com a rolagem); biblioteca de gestos (dependência externa numa
página que não tem nenhuma).

### Hint e clique depois do arrasto

Um listener de `click` em `window`, em captura e registrado antes dos do hint,
descarta o primeiro clique depois de um arrasto (flag válida por ~50 ms). Durante o
arrasto, `pointerover` não abre hint.

### Ícone `Ocultar` só com ponteiro fino

Um `botao("ocultar", "Ocultar", "Ocultar " + nome, icone("eye-off"))` fica no canto
superior direito do cartão. Ele só aparece sob `@media (hover: hover) and (pointer:
fine)`, que também reserva espaço à direita do `h2`. O clique chama a mesma rotina
de saída do gesto. O `<symbol id="i-eye-off">` (Lucide) entra no sprite da página.

### Aviso de desfazer

Um `#toast` fixo na base (respeitando `safe-area-inset-bottom`), com
`role="status"`, o texto `Cartão ocultado` e o botão `Desfazer`. Ele fecha sozinho
depois de 4 s. Guarda só a última chave ocultada: um novo swipe substitui o que o
aviso desfaz.

### Mensagem com todos ocultos

Em `render()`, se a API devolveu candidatos e todos estão em `ocultos`, a página
chama `aviso("Todos os resultados desta busca foram ocultados. Limpe a busca para
vê-los de novo.")`. A mensagem de nada encontrado continua reservada para a lista
vazia da API.

## Risks / Trade-offs

- [Swipe acidental ao rolar] → A trava de eixo exige movimento claramente
  horizontal, e o `Desfazer` cobre o erro que passar.
- [Safari, gesto de voltar pela borda] → No Safari, um arrasto que começa na borda
  da tela pode ser tratado como navegação. No app instalado na Tela de Início isso
  não acontece, e o gesto é feito sobre o cartão, longe da borda.
- [Busca que não muda o resultado] → Uma tecla nova refaz `render()`, mas o filtro
  pelo `Set` mantém o estado. Se o swipe estiver no meio quando a resposta chegar,
  a lista é reconstruída e o arrasto é abortado (o cartão volta). É aceitável.
- [Desfazer só do último] → Ocultar dois cartões em seguida deixa o primeiro sem
  desfazer. Limpar a busca devolve todos.
- [Contraste do índigo] → Os valores foram conferidos no protótipo nos dois modos.
  O texto principal continua com `--texto` e o secundário com `--suave`.
