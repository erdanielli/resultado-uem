# Proposal

## Why

A UEM publicou em 22/12/2026 os resultados do Vestibular de Verão 2026 e do PAS 2026,
e a consulta ainda para no Inverno 2026. Incluir as duas edições no catálogo não basta:
o índice do PAS mudou de estrutura, e uma lista do Verão 2026 traz um candidato
repetido que hoje derruba a extração inteira.

A hospedagem no Fly.io também acaba: o período de teste terminou, o site já está fora do
ar e não haverá créditos para o projeto. O uso volta a ser só local, direto ou num
contêiner Docker.

## What Changes

- O catálogo passa a incluir o Verão 2026 e o PAS 2026, num total de doze edições.
- A coleta do PAS passa a aceitar também o índice novo, em que os PDFs das Etapas 1 e 2
  ficam em páginas próprias (`etapa1_index.html` e `etapa2_index.html`), e não mais no
  índice da edição. As edições de 2023 a 2025 continuam sendo descobertas como antes.
- Uma linha repetida na lista de um curso, igual à anterior em tudo menos na
  classificação, passa a ser ignorada e relatada. Vale a primeira. Ocorre uma vez no
  Verão 2026, em `LG065601.pdf` (Engenharia Ambiental), nas posições 10 e 11.
- Qualquer outra repetição de inscrição interrompe só aquela edição, com erro que
  identifica arquivo, página e inscrição. Hoje ela encerra o comando com um erro do
  banco e impede a extração das edições seguintes.
- As contagens de referência passam a cobrir as duas edições novas.
- **BREAKING**: sai a hospedagem no Fly.io, com `fly.toml`, o job de deploy do GitHub e a
  seção do README. Os pushes continuam rodando os testes.
- O contêiner continua, agora para uso local, com os comandos no README. Ele usa a pasta
  `dados/` da máquina, coleta as edições que faltam ao subir e, pelo comando documentado,
  atende só a própria máquina.

Fora de escopo nesta change:

- Baixar de novo listas já coletadas. Se a UEM corrigir um PDF depois da coleta, o
  cache continua com a versão antiga até o arquivo ser apagado à mão.
- Descobrir edições novas automaticamente. O catálogo continua mantido à mão.
- Apagar o app e o volume no painel do Fly e o secret `FLY_API_TOKEN` no GitHub. São
  passos do usuário, fora do repositório.
- Mudanças na página. Rótulos, ordem e status inicial já saem do catálogo e dos dados.

## Capabilities

### New Capabilities

- `conteiner-local`: consulta num contêiner na própria máquina, com os dados fora da
  imagem e a preparação feita ao subir. Herda de `hospedagem` o que não depende do Fly.

### Modified Capabilities

- `coleta-pdfs`: o catálogo ganha duas edições, e a descoberta das Etapas 1 e 2 do PAS
  aceita as duas estruturas de índice.
- `extracao-resultados`: tratamento de linha repetida na lista de um curso e contagens
  de referência do Verão 2026 e do PAS 2026.
- `busca-candidato`: tempo de resposta sobre o conjunto maior de nomes.
- `hospedagem`: removida por inteiro. O que continua valendo passa a `conteiner-local`.

## Impact

- **Código**: `config.py` (catálogo), `coleta.py` (descoberta do PAS), `extracao.py` e
  `extracao_pas.py` (linha repetida), `cli.py` (relato), `README.md`.
- **Testes**: fixtures das páginas novas e contagens em `tests/test_edicoes.py`.
- **Dados**: o cache ganha 185 PDFs (94 do Verão e 91 do PAS). O banco ganha 24.430
  registros de candidato-curso e 16.931 das Etapas 1 e 2. A busca passa de 68.488 para
  80.055 nomes distintos.
- **Esquema, API e dependências**: sem mudança.
- **Contêiner e CI**: sai `fly.toml`; `.github/workflows/deploy.yml` vira um workflow só de
  testes; mudam comentários e mensagens de `Dockerfile`, `preparo.py` e `cli.py`.
