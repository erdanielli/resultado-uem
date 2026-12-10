# Tasks

A referência visual e de comportamento é o artifact "Protótipo Resultado UEM"
(https://claude.ai/artifact/JEZpQfy4cYj3rgqqApHN3m). Tudo acontece em
`resultado_uem/pagina.html`.

## 1. Cor própria do cartão do PAS

- [x] 1.1 Adicionar os tokens `--pas-cartao`, `--pas-bloco` e `--pas-texto` (claro e
  escuro, valores do design), a regra `.cand.pas` que redefine `--cartao` e
  `--bloco`, a classe `pas` no cartão criado por `turma()` e a cor do rótulo `PAS
  ...`; verificar no navegador, nos modos claro e escuro, que o cartão do PAS fica
  índigo por inteiro (etapas, opções e notas), que o do vestibular continua neutro e
  que uma opção aprovada na Etapa 3 continua verde
- [x] 1.2 Estender `test_pagina_para_iphone` (ou criar um teste ao lado) em
  `test_servidor.py` para verificar que a página servida contém `--pas-cartao` e
  `.cand.pas`, e rodar o teste

## 2. Ocultos e mensagens

- [x] 2.1 Guardar a última resposta da busca e criar o `Set` de ocultos (chaves
  `v:<edicao>:<inscricao>` e `p:<inscricao>`); fazer `render()` filtrar os ocultos,
  esvaziar o conjunto quando a busca fica vazia e exibir a mensagem de todos
  ocultos; verificar no navegador, ocultando pelo console, que refinar a busca
  mantém os ocultos, que limpar a busca ou apagar o texto os devolve, que recarregar
  a página não mantém nada e que ocultar todos mostra a mensagem própria, e não a de
  nada encontrado
- [x] 2.2 Envolver cada cartão numa `.linha` com o `.fundo` vermelho (`eye-off` e
  `Ocultar`, `aria-hidden`), mover a margem do `.cand` para a `.linha`, e adicionar
  o `<symbol id="i-eye-off">` ao sprite; verificar que, em repouso, o espaçamento
  entre os cartões é o mesmo de antes e nenhum vermelho aparece nos cantos

## 3. Ocultar: gesto, ícone e desfazer

- [x] 3.1 Implementar a rotina de saída (cartão sai pela esquerda, a linha encolhe,
  a chave entra nos ocultos, a lista é renderizada de novo; sem animação com
  `prefers-reduced-motion`) e o aviso `Cartão ocultado · Desfazer` (4 s, desfaz só o
  último); verificar no navegador que `Desfazer` devolve o cartão à mesma posição e
  que, sem toque, o aviso some e o cartão continua oculto
- [x] 3.2 Implementar o gesto com Pointer Events (`touch-action: pan-y`, trava de
  eixo de 10 px, resistência para a direita, limite de 35%, flick de −0,6 px/ms com
  pelo menos 40 px, retorno com mola, `pointercancel` devolve o cartão); verificar
  com o mouse no desktop que um arrasto curto volta, um longo oculta e um flick
  oculta
- [x] 3.3 Descartar o clique seguinte a um arrasto e não abrir hint durante o
  arrasto; verificar que arrastar começando sobre o ícone de redação não abre o hint
  `Redação`, e que tocar no ícone sem arrastar continua abrindo
- [x] 3.4 Adicionar o ícone `Ocultar` no canto do cartão, visível só com
  `(hover: hover) and (pointer: fine)`, com hint e `aria-label`, chamando a mesma
  rotina de saída; verificar no desktop o hint `Ocultar` e a ocultação pelo clique
  e pelo teclado (Tab e Enter), e em emulação de toque que o ícone não aparece
- [x] 3.5 Verificar que `test_servidor.py` continua passando, inclusive a ausência
  de recursos externos na página

## 4. Verificação no aparelho

- [x] 4.1 Subir com `servir --host <IP da LAN>` e, no iPhone (Safari e app da Tela de
  Início), buscar um nome com homônimos e verificar: cartão do PAS índigo nos modos
  claro e escuro, rolagem vertical sem mexer os cartões, swipe longo e flick ocultam,
  swipe curto volta, `Desfazer` funciona, refinar a busca mantém os ocultos, limpar a
  busca devolve todos, nenhum ícone `Ocultar` visível
- [x] 4.2 Rodar a suíte completa (`python -m unittest`) e verificar que tudo passa

## Workflow follow-up

- Arquivar a change depois da verificação no aparelho.
