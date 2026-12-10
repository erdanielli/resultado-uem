# Tasks

A referência visual é o artboard **E · Sem filtro, mais recente primeiro** do canvas
"Protótipos Resultado UEM".

## 1. Servidor na rede local

- [x] 1.1 Adicionar `--host` (padrão `127.0.0.1`) a `servir` e repassá-lo a
  `criar_servidor`, e verificar em `test_cli.py`, com `criar_servidor` falso, que o
  padrão continua `127.0.0.1` e que `--host 192.168.1.250` chega ao servidor
- [x] 1.2 Ajustar a mensagem de subida conforme o design (loopback com "somente nesta
  máquina"; IP específico com a URL e "rede local"; `0.0.0.0` com "todas as
  interfaces"), e verificar os três casos em `test_cli.py`
- [x] 1.3 Verificar que `test_somente_loopback` continua passando sem alteração
  (padrão inalterado) e que nenhum IP de rede aparece fixo no código
  (`grep -rn "192.168" resultado_uem` vazio)
- [x] 1.4 Documentar no README o uso pelo iPhone (`servir --host <IP da LAN>`, abrir
  `http://<IP>:8000/` no Safari, consequência de `127.0.0.1` não responder) e
  verificar que o comando documentado sobe o servidor exatamente como escrito

## 2. Busca sem filtro, mais recente primeiro

- [x] 2.1 Remover o parâmetro `edicao` de `Indice.buscar`, `expandir`, `consultar`,
  `Estado.buscar` e `/api/busca` (e `edicoes_do_nome`, se ficar sem uso), apagar os
  testes do filtro (`test_busca.py` e `test_servidor.py`), e verificar que
  `/api/busca?q=...&edicao=VER_2024` devolve candidatos das duas edições carregadas
- [x] 2.2 Ordenar os candidatos em `consultar` por edição mais recente, depois nota,
  nome e inscrição, mantendo a escolha do limite pela nota, e verificar em
  `test_busca.py` (banco em memória) os cenários do delta: ordem INV 2026, VER 2024,
  INV 2023; VER 2025 antes de INV 2025; nome parecido de 2026 antes de idêntico de
  2023; idêntico antes de parecido na mesma edição
- [x] 2.3 Verificar que os testes de tolerância a erros e de tempo de resposta
  (sete edições, < 300 ms) continuam passando

## 3. Dados para a página

- [x] 3.1 Adicionar `Edicao.rotulo` (`01/AAAA` para INV, `02/AAAA` para VER) e
  verificar em `test_config.py` que `INV_2026 -> 01/2026`, `VER_2025 -> 02/2025` e
  que `titulo` continua `Inverno 2026`
- [x] 3.2 Incluir `rotulo` em cada edição de `/api/status` (calculado do código, não
  do banco) e `edicao_rotulo` em cada candidato de `/api/busca`, e verificar em
  `test_servidor.py` os valores `01/2026` e `02/2024` junto dos títulos atuais
- [x] 3.3 Incluir `cota_rotulo` e `origem_rotulo` em cada opção (mapas curtos em
  `apresentacao.py`, mantendo `situacao`), e verificar em teste os cinco rótulos de
  cota, a origem por cota (`Social`) e a origem pela concorrência universal
  (`Universal`)

## 4. Página no visual do protótipo E

- [x] 4.1 Reescrever a estrutura e o CSS de `pagina.html` com os tokens do design
  (claro e escuro), cabeçalho fixo translúcido com título e busca, sem seletor de
  edição; verificar no navegador em 390px e no desktop, nos dois modos, comparando
  com o artboard E
- [x] 4.2 Adicionar o sprite SVG do Lucide com os ícones da tabela do design e o
  aviso de licença ISC, e verificar que a página não faz nenhuma requisição externa
  (aba de rede do navegador só mostra o servidor local)
- [x] 4.3 Renderizar o cartão do candidato (nome, inscrição, edição `01/AAAA`) e o
  bloco de cada opção (selo, situação em destaque, `Nª opção · cota`, chip de
  origem, curso, ícone(s) de turno, campus só fora de Maringá, quatro blocos de
  notas com vírgula decimal, classificação verde quando aprovado, empate no bloco
  da classificação, ausente em bloco único), e verificar com candidatos reais:
  aprovado, lista de espera, vaga remanejada, vaga não preenchida da universal,
  empate, ausente e um curso fora de Maringá
- [x] 4.4 Implementar o hint único (mouse, toque, teclado; fecha ao tocar fora,
  rolar ou Esc) com `aria-label` em cada botão de ícone, e verificar no desktop
  (hover e Tab) e em emulação de toque que o hint mostra a palavra certa e não
  aparece tooltip nativo duplicado
- [x] 4.5 Mensagens: busca vazia só com `N edições carregadas, de X a Y`; sem total
  de resultados; menos de 3 letras, sem resultado, sem dados e servidor fora do ar
  no novo visual; verificar cada uma (sem banco, consulta curta, consulta sem
  resultado, servidor derrubado com a página aberta)
- [x] 4.6 Verificar que `test_servidor.py` continua passando com a página nova

## 5. iPhone e Tela de Início

- [x] 5.1 Adicionar `viewport-fit=cover`, padding de safe area, atributos do campo
  (`autocorrect`, `autocapitalize`, `spellcheck`, `enterkeyhint`, `inputmode`),
  fonte de 17px no campo e `blur()` ao rolar, e verificar em teste que a página
  servida contém esses atributos
- [x] 5.2 Criar `icone.svg` e gerar `icone.png` 180x180 com ImageMagick, e verificar
  as dimensões com `magick identify`; registrar o comando de geração no README
- [x] 5.3 Criar `manifest.json` (nome, `short_name` "UEM", `display: standalone`,
  cores, ícone) e as metatags Apple em `pagina.html`, servir `/icone.png` e
  `/manifest.json` por lista fixa em `servidor.py`, incluir os arquivos em
  `package-data`, e verificar em `test_servidor.py` os tipos `image/png` e
  `application/manifest+json`, e que `/../db.py` e `/pagina.html` dão 404

## 6. Verificação no aparelho

- [x] 6.1 Subir com `servir --host 192.168.1.250` e, num iPhone da mesma rede,
  verificar: busca funciona, resultados da edição mais recente primeiro, nome sem
  autocorreção, foco sem zoom, hint abre ao tocar, modo escuro segue o sistema
- [x] 6.2 Adicionar à Tela de Início e verificar: ícone e nome "UEM" no atalho, abre
  em tela cheia sem barra do Safari, conteúdo livre do notch e da barra inferior
- [x] 6.3 Rodar a suíte completa (`python -m unittest`) e verificar que tudo passa

## Workflow follow-up

- Arquivar a change depois da verificação no aparelho.
