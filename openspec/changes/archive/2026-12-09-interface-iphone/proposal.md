# Proposal

## Why

A consulta hoje só abre no navegador da própria máquina e tem cara de formulário
genérico: rótulos por extenso em todo lugar, `<select>` cru e blocos com borda. O uso
real é no iPhone, na rede de casa, e lá a página precisa caber na tela, respeitar o
notch, não brigar com o corretor ortográfico e abrir com um toque, como um app.

## What Changes

- `servir` ganha a opção `--host`. O padrão continua `127.0.0.1`; com
  `--host 192.168.1.250` (ou outro IP da LAN) a página passa a atender a rede local.
  O endereço não fica gravado no projeto, e o terminal mostra a URL efetiva e deixa
  de dizer "somente nesta máquina" quando o host não é loopback.
- A página ganha visual de app iOS em cartões, validado no protótipo E (ver
  `design.md`): título, barra de busca arredondada, um cartão por candidato e, dentro
  dele, um bloco por opção com selo de situação, a palavra da situação em destaque e
  as notas em quatro blocos. Modo claro e escuro.
- Rótulos secundários viram ícones SVG embutidos na página: inscrição, edição, curso,
  turno, campus, objetivas, redação, escore final, classificação, empate, ausência e
  vaga remanejada. A palavra continua disponível num hint que abre ao tocar (iPhone)
  ou ao passar o mouse (desktop), e no `aria-label` para leitores de tela.
- A situação continua legível sem toque: `Aprovado` em destaque e, logo abaixo,
  `1ª opção · Universal`. Cotas aparecem como texto curto, nunca como ícone.
- Na página, a edição aparece como `01/AAAA` (Inverno, prova em julho) e `02/AAAA`
  (Verão, prova em dezembro); o nome por extenso fica no hint. CLI, banco e README
  continuam usando "Inverno 2025".
- **BREAKING (API local)**: o filtro de edição sai da página e da busca, e
  `/api/busca` deixa de aceitar `edicao`. Os resultados vêm sempre de todas as
  edições, da mais recente para a mais antiga; dentro de cada edição, do mais
  próximo ao menos próximo.
- A página deixa de mostrar o total de candidatos encontrados e o texto de
  instrução; a orientação fica no placeholder do campo. Com a busca vazia, ela
  informa as edições carregadas (`7 edições carregadas, de 01/2023 a 01/2026`).
- O campus só aparece quando não é Maringá, o campus principal.
- A página pode ser adicionada à Tela de Início do iPhone: abre em tela cheia, sem a
  barra do Safari, com ícone e nome curto próprios.
- Ajustes de uso no iPhone: áreas seguras (notch e barra inferior), sem autocorreção
  nem capitalização no campo de nome, teclado com botão de busca, teclado recolhido
  ao rolar os resultados.

Fora de escopo nesta change:

- Rodar como serviço do sistema (systemd) ou subir sozinho com a máquina.
- HTTPS, service worker e funcionamento offline: sem o servidor não há dados para
  consultar.
- Autenticação. A exposição é opcional, explícita e restrita à LAN escolhida.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `pagina-consulta`: execução local por padrão com exposição opcional à LAN; seletor
  de edição removido; resultados da edição mais recente para a mais antiga, sem
  total; página inicial sem texto de instrução; edição como `01/AAAA` / `02/AAAA`;
  situação em destaque com cota em texto; campus omitido quando é Maringá; rótulos
  secundários como ícones com hint acessível; instalação na Tela de Início; teclado
  do celular; modo claro e escuro.
- `busca-candidato`: filtro por edição removido; candidatos ordenados sempre da
  edição mais recente para a mais antiga, com a proximidade ordenando dentro da
  edição e escolhendo quais entram no limite.

## Impact

- **Código**: `pagina.html` (reescrita visual, ícones, hint, metatags),
  `busca.py` (sem filtro de edição; ordem por edição depois da escolha por
  proximidade), `servidor.py` (sem `edicao`, rotas do ícone e do manifesto, rótulo
  da edição no status), `apresentacao.py` (rótulo da edição e partes da situação no
  JSON), `config.py` (`Edicao.rotulo`), `cli.py` (`--host` e mensagem de subida),
  `pyproject.toml` (arquivos estáticos novos no pacote), `README.md` (uso no
  iPhone), testes de busca e de servidor que usam o filtro.
- **API local**: `/api/busca` perde o parâmetro `edicao`; `/api/status` e
  `/api/busca` ganham campos (rótulo da edição, cota e origem da cota). Novas rotas
  `/icone.png` e `/manifest.json`. A página continua sendo a única consumidora.
- **Dependências**: nenhuma nova. Os ícones são SVG de um conjunto aberto (Lucide,
  licença ISC) copiados para dentro da página; nada é carregado da internet.
- **Privacidade**: com `--host` apontando para a LAN, qualquer aparelho da rede pode
  consultar nomes. Os dados vêm de listas públicas da UEM, o padrão continua
  loopback e nomes buscados continuam fora do log.
