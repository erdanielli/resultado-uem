# Proposal

## Why

A ferramenta cobre só o Inverno 2026, mas a CVU/UEM publica no mesmo formato outras
seis edições do vestibular (Inverno e Verão de 2023 a 2025). Quem procura um
candidato quase sempre quer saber "em que edição e onde ele ficou": 13.372 dos
40.459 nomes distintos aparecem em mais de uma edição. Hoje a coleta dessas edições
nem começa, porque o índice antigo publica os links num formato que o coletor não
reconhece.

## What Changes

- Catálogo explícito das edições suportadas: INV/VER 2023, INV/VER 2024,
  INV/VER 2025 e INV 2026. `coletar` e `extrair` sem argumento processam o
  catálogo inteiro, e `--edicao X` continua processando uma edição só.
- A coleta passa a reconhecer os links de lista sem aspas (`href=LG049021.pdf`)
  usados nos índices de 2023 a 2025.
- A extração passa a reconhecer duas variantes medidas nas edições antigas:
  - o marcador de empate colado ao escore final (`265.8*`, 2 linhas no INV 2023);
  - a vaga aproveitada da própria concorrência universal (`Ap.Univ-3**<-Ap.Univ`,
    1 linha em cada uma de VER 2023, INV 2025 e VER 2025).
- As contagens medidas de cada edição viram testes de regressão, como já acontece
  com o Inverno 2026.
- A busca passa a aceitar um filtro de edição, aplicado antes do limite de
  resultados.
- A página ganha um seletor de edição ("Todas as edições" por padrão), mostra
  quais edições estão carregadas, identifica a edição de cada candidato pelo título
  ("Inverno 2025") e ordena as edições da mais recente para a mais antiga.

Fora de escopo nesta change:

- O PAS, cujo PDF tem outro formato de colunas.
- Edições anteriores a 2023, que não estão publicadas no endereço de resultados
  usado pela coleta.
- Ligar candidatos entre edições. A inscrição recomeça a cada edição, então o mesmo
  nome em duas edições continua aparecendo em dois blocos separados.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `coleta-pdfs`: descoberta de listas a partir de índices com links sem aspas, e
  coleta de todas as edições do catálogo.
- `extracao-resultados`: empate colado ao escore, aproveitamento de vaga da própria
  concorrência universal, e as contagens de referência de cada edição.
- `busca-candidato`: filtro por edição e tempo de resposta sobre todas as edições.
- `pagina-consulta`: seletor de edição, página inicial com várias edições, edição
  identificada pelo título em cada bloco, e texto do aproveitamento de vaga.

## Impact

- **Código**: `config.py` (catálogo e ordem das edições), `coleta.py` (regex de
  links), `extracao.py` (duas variantes), `busca.py` (filtro antes do limite),
  `servidor.py` e `pagina.html` (seletor e status), `apresentacao.py` (texto),
  `cli.py` (processar o catálogo), `README.md`.
- **API local**: `/api/busca` ganha o parâmetro `edicao`, e `/api/status` passa a
  listar as edições carregadas. A página é a única consumidora.
- **Dados**: o cache cresce de 3,8 MB para cerca de 23 MB (588 PDFs), e o banco
  passa de 25.974 para 152.106 registros. Tudo continua reconstruível e fora do git.
- **Dependências**: nenhuma nova.
- **Privacidade**: o índice buscável passa a reunir sete edições. A restrição de
  acesso apenas local continua valendo sem mudança.
