# Design

## Context

Ver `proposal.md` (Why) para a motivação e `specs/` para os requisitos.

Estado atual relevante:

```
 cli.py  servir --porta  ->  criar_servidor(banco, porta)        host fixo 127.0.0.1
                              imprime "somente nesta máquina"
 servidor.py  GET /              -> pagina.html (arquivo único, CSS e JS inline)
              GET /api/status    -> edicoes[{codigo, titulo, candidatos}]  título lido do BANCO
              GET /api/busca?q=&edicao=
                                 -> candidatos[{edicao, edicao_titulo, ..., opcoes[]}]
 busca.py  Indice.buscar(q, edicao) -> acertos por nome, nota desc, corte em LIMITE
           expandir(acertos, edicao) -> candidatos por (edicao, inscricao); a edição
                                        só desempata acertos de mesma nota
 apresentacao.py  situacao_texto() monta a frase inteira; o JSON não traz cota nem
                  origem separadas
 pyproject.toml  package-data = ["pagina.html"]
```

- `criar_servidor()` já aceita `host`; só o CLI não o repassa.
- `HTTPServer` atende uma requisição por vez, com HTTP/1.0 (conexão fechada a cada
  resposta). Para dois ou três aparelhos na LAN isso basta.
- Valores reais no banco: turnos `Integral`, `Matutino`, `Vespertino`, `Noturno`,
  `Vespertino e Noturno`; campi `Maringá` (450 cursos), `Umuarama`, `Cianorte`,
  `Goioerê`, `Ivaiporã`, `Cidade Gaúcha`; cotas `universal`, `social`,
  `social-negros`, `negros`, `pcd`.
- ImageMagick está disponível na máquina de desenvolvimento, mas não é dependência
  do projeto.
- O visual foi validado em protótipos interativos (canvas "Protótipos Resultado
  UEM", artboard **E · Sem filtro, mais recente primeiro**). A implementação segue o
  E; os artboards A a D ficam como histórico das alternativas.

## Goals / Non-Goals

**Goals:**

- Página única continua sem build, sem framework e sem recurso externo: tudo que o
  iPhone carrega vem do servidor local.
- O texto de situação e de cota continua sendo definido em Python
  (`apresentacao.py`), num lugar só; a página só compõe as partes.
- A ordem dos resultados é decidida na busca, e não na página, para que a API já
  devolva a ordem final.

**Non-Goals:**

- Detectar o IP da LAN automaticamente.
- Servidor concorrente (`ThreadingHTTPServer`) ou keep-alive.
- Atualização ao vivo, gestos de "puxar para atualizar" ou navegação entre telas.
- Paginação ou "carregar mais": o limite atual de nomes continua valendo.

## Decisions

### 1. `--host` em vez de `--rede`

`servir --host <endereço>` com padrão `127.0.0.1`, repassado a `criar_servidor`.
Ligar no IP da LAN (`192.168.1.250`) restringe a página àquela interface; `0.0.0.0`
continua possível, mas não é sugerido.

Mensagem de subida:

```
 loopback (127.x, ::1, localhost)  Consulta em http://127.0.0.1:8000/  (somente nesta máquina; Ctrl+C encerra)
 IP específico                     Consulta em http://192.168.1.250:8000/  (rede local; Ctrl+C encerra)
 0.0.0.0                           Consulta na porta 8000 em todas as interfaces (rede local; Ctrl+C encerra)
```

Alternativas: `--rede` ligando em `0.0.0.0` (expõe também VPN/Docker, e o usuário
já sabe o IP); IP em `config.py` (dado da rede do usuário, não do projeto).
Consequência aceita: ligado só no IP da LAN, `127.0.0.1` deixa de responder na
própria máquina.

### 2. Sem filtro de edição; ordem por edição depois da escolha por proximidade

O parâmetro `edicao` sai de `Indice.buscar`, `expandir`, `consultar`,
`Estado.buscar` e `/api/busca` (o servidor passa a ignorar o parâmetro se vier).
`Indice.edicoes_do_nome` deixa de ser necessário se nada mais o usar.

A ordem tem duas etapas:

```
 1. escolha   Indice.buscar: nota desc, corte em LIMITE de nomes   (inalterado)
 2. ordem     consultar: candidatos expandidos, ordenados por
              (edição mais recente primeiro, nota desc, nome, inscrição)
```

A proximidade continua decidindo quem entra no limite, então uma edição nova cheia
de nomes parecidos não expulsa um acerto exato de edição antiga; ela só decide a
posição. A chave de edição é `ordem_da_edicao` (já existente), invertida.

Alternativas: ordenar na página (a API devolveria uma ordem diferente da exibida, e
o teste da ordem ficaria em JS); ordenar por edição antes do corte (acertos exatos
de edições antigas poderiam sumir).

### 3. `Edicao.rotulo`, calculado do código

`config.Edicao` ganha `rotulo`: `"01/AAAA"` para `INV` e `"02/AAAA"` para `VER`.
`titulo` não muda, então CLI, banco e README seguem iguais e nada precisa ser
re-extraído.

- `/api/status`: cada edição ganha `rotulo`, calculado por
  `edicao_por_id(codigo).rotulo` (não vem do banco). A página usa a lista só para a
  mensagem da busca vazia: quantidade e intervalo (`7 edições carregadas, de
  01/2023 a 01/2026`), com o primeiro e o último rótulo da lista já ordenada.
- `/api/busca`: cada candidato ganha `edicao_rotulo`; `edicao_titulo` continua.
- O hint da edição é montado na página como `"Vestibular de " + edicao_titulo`.

### 4. Situação em partes no JSON

Cada opção ganha, além do `situacao` atual (frase completa, mantida):

```
 cota_rotulo    "Universal" | "Social" | "Social·Negros" | "Negros" | "PcD"
 origem_rotulo  null | "Social" | ... | "Universal"   (rótulo curto da cota de origem)
```

A página compõe `Aprovado` / `Lista de espera` (de `resultado`) em destaque e,
abaixo, `{opcao}ª opção · {cota_rotulo}`. Quando há origem, um chip com ícone de
troca e `da {origem_rotulo}`. O hint do selo e do chip de origem usa a frase
completa de `situacao`. Os mapas curtos ficam em `apresentacao.py`, ao lado de
`COTA_TEXTO`.

### 5. Ícones: Lucide em sprite SVG inline

Um `<svg hidden>` no início de `pagina.html` com `<symbol id="i-...">` copiados do
Lucide (licença ISC, aviso em comentário), usados por `<use href="#i-...">`. Traço
`currentColor`, então seguem o modo escuro e a cor do contexto.

```
 rótulo              ícone (Lucide)          hint
 ------------------  ----------------------  -------------------------------
 inscrição           hash                    Inscrição
 edição              calendar                Vestibular de Inverno 2025
 curso               graduation-cap          Curso
 turno               sun / sunrise / sunset  Integral / Matutino / Vespertino
                     / moon (Vesp.+Not.:     / Noturno / Vespertino e Noturno
                     sunset + moon)
 campus (não Mgá)    map-pin                 Campus
 objetivas           list-checks             Objetivas
 redação             pencil-line             Redação
 escore final        sigma                   Escore final
 classificação       trophy                  Classificação (· empate no escore final)
 empate              equal (no bloco da      (no hint da classificação)
                     classificação)
 ausente             user-x                  Ausente (sem notas)
 origem remanejada   arrow-left-right        frase completa de `situacao`
 aprovado            check (selo verde)      frase completa de `situacao`
 lista de espera     hourglass (selo cinza)  frase completa de `situacao`
 buscar / limpar     search / x              Buscar / Limpar
```

Dados continuam em texto ao lado do ícone (nome do curso, campus, notas,
classificação, número de inscrição). Turno é a exceção: o valor é a própria
palavra-chave, então vira só ícone, com o valor no hint. Turno desconhecido cai num
ícone `clock`.

O campus é omitido quando, normalizado (sem acento, minúsculo), é `maringa`. A
regra fica na página: é decisão de apresentação e o JSON continua trazendo o campus.

Alternativas: SF Symbols (licença restrita a apps das plataformas Apple); emoji
(coloridos, destoam e variam por sistema); fonte de ícones via CDN (dependência de
internet no celular).

### 6. Hint: um popover por toque, mouse e teclado

Cada ícone fica num `<button type="button" aria-label="Redação 8,0">` com o `<svg>`
e o valor dentro. Um único elemento `#hint` é posicionado junto ao botão ativo
(acima; alinhado à esquerda, ao centro ou à direita conforme o botão esteja perto de
uma borda):

```
 pointerenter (mouse)   -> mostra      pointerleave -> esconde
 click/tap              -> alterna     toque fora, rolagem, Esc -> esconde
 focus (teclado)        -> mostra      blur -> esconde
```

Sem atributo `title`, para não aparecer um tooltip nativo duplicado no desktop. A
delegação de eventos fica no contêiner de resultados, então os blocos
re-renderizados não precisam de listeners próprios.

Alternativa: atributo `popover` com CSS anchor positioning, ainda sem suporte amplo
no Safari do iPhone.

### 7. Visual do protótipo E

Tokens em `:root` com as cores de sistema do iOS, redefinidos em
`prefers-color-scheme: dark`, nos valores usados no protótipo (fundo `#F2F2F7` /
`#000`, cartão `#FFF` / `#1C1C1E`, bloco de opção `#F2F2F7` / `#242426`, rótulo
secundário `#6C6C70` / `#AEAEB2`, verde `#248A3D` sólido e `#1E7B34` em texto /
`#30D158`). Fonte `-apple-system, system-ui`.

```
 +------------------------------------------+
 | Resultado UEM                  (28px)    |  cabeçalho fixo, translúcido
 | ( [lupa] Nome do candidato        (x) )  |  busca 50px, cantos 25px
 |==========================================|
 | +--------------------------------------+ |
 | | ANA BEATRIZ MORAES                   | |  cartão, cantos 22px
 | | [#] 118902  [cal] 01/2026            | |
 | | +----------------------------------+ | |
 | | | (v)  Aprovado          (20px)    | | |  bloco verde claro
 | | |      1ª opção · Universal        | | |
 | | | [cap] Direito          [moon]    | | |  campus omitido: Maringá
 | | | [obj] [red] [sigma] [trofeu]     | | |  4 blocos; classificação
 | | | 58,7  9,5   68,2    22º          | | |  em verde se aprovado
 | | +----------------------------------+ | |
 | | | (ampulheta) Lista de espera ...  | | |  bloco cinza
 | +--------------------------------------+ |
 +------------------------------------------+
```

- Sem total de resultados e sem texto de instrução. Busca vazia: só `N edições
  carregadas, de X a Y`, centralizado em cinza. Menos de 3 letras e sem resultados:
  as mensagens atuais (`motivo` da API e "Nada foi encontrado…").
- Ausente: os três primeiros blocos viram um só, com `user-x` e `—`.
- Notas com vírgula decimal (`toLocaleString("pt-BR")`).

### 8. iPhone: metatags, safe area e teclado

- `viewport`: `width=device-width, initial-scale=1, viewport-fit=cover`; padding com
  `env(safe-area-inset-*)` no cabeçalho fixo e no fim da lista.
- Campo: `type="search" inputmode="search" enterkeyhint="search" autocorrect="off"
  autocapitalize="off" spellcheck="false"`, fonte de 17px (>= 16px evita o zoom no
  foco), placeholder "Nome do candidato". Enter dispara a busca imediatamente e
  recolhe o teclado.
- Rolagem da lista (`touchmove` no documento) chama `blur()` no campo.
- `-webkit-tap-highlight-color: transparent`; estados de toque com `:active`.

### 9. Tela de Início

```
 <meta name="apple-mobile-web-app-capable" content="yes">
 <meta name="mobile-web-app-capable" content="yes">
 <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
 <meta name="apple-mobile-web-app-title" content="UEM">
 <meta name="theme-color" ...>   (claro e escuro)
 <link rel="apple-touch-icon" href="/icone.png">
 <link rel="manifest" href="/manifest.json">
```

- `icone.svg` (fonte, versionado) e `icone.png` 180x180 (gerado uma vez com
  ImageMagick e versionado). O iOS não aceita SVG como `apple-touch-icon`, e gerar
  em tempo de execução traria dependência.
- `manifest.json` estático: `name` "Resultado UEM", `short_name` "UEM",
  `display: standalone`, `start_url: "/"`, cores e o ícone.
- `servidor.py` serve os arquivos de uma lista fixa `{"/icone.png": ...,
  "/manifest.json": ...}`, sem montar caminho a partir da URL (sem risco de path
  traversal). `pyproject.toml` inclui os arquivos novos em `package-data`.
- Sem service worker: em HTTP na LAN o Safari não o registra, e sem servidor não há
  dados mesmo.

## Risks / Trade-offs

- [Qualquer aparelho da LAN consulta nomes quando `--host` aponta para a rede] →
  padrão continua loopback, a exposição exige o endereço explícito, o terminal diz
  "rede local", e nomes buscados seguem fora do log.
- [Um nome só parecido numa edição nova aparece acima de um nome idêntico numa
  edição antiga] → decisão aceita; a proximidade ainda decide quem entra no limite,
  e cada cartão mostra a edição.
- [Sem filtro, um nome comum enche a tela com várias edições] → o limite de nomes
  continua valendo; a ordem põe no topo a edição que costuma interessar.
- [Ícones demais podem esconder o significado] → dados sempre visíveis em texto, a
  situação e a cota nunca dependem de hint, e todo ícone tem hint e `aria-label`.
- [Campus omitido pode confundir quem não conhece a UEM] → o uso é pessoal; os
  outros campi aparecem com ícone e nome.
- [Tela cheia (standalone) não tem botão de recarregar] → a página não tem estado de
  navegação; reabrir o app reinicia a consulta. Se o servidor estiver fora do ar,
  a página mostra a mensagem de erro de conexão em vez de ficar em "Carregando…".
- [`HTTPServer` atende uma requisição por vez] → aceitável para uso doméstico.
- [`apple-mobile-web-app-capable` é legado] → mantido junto com o `manifest.json`
  (`display: standalone`), que as versões recentes do iOS leem.
- [Ícone PNG versionado pode divergir do SVG] → o README registra o comando de
  geração.

## Migration Plan

Sem migração de dados. O banco atual continua válido, porque o rótulo é calculado do
código. A página é a única consumidora de `/api/busca`, então remover `edicao` não
quebra nada fora do projeto. Rollback é reverter o commit. Quem já adicionou o
atalho na Tela de Início precisa removê-lo e adicioná-lo de novo para trocar o ícone.

## Open Questions

- Desenho final do ícone. Proposta inicial: capelo branco sobre fundo azul
  `systemBlue`, cantos deixados para o iOS arredondar.
