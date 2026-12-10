# Proposal

## Why

A consulta só funciona com o servidor rodando nesta máquina e o iPhone na mesma rede.
Hospedada no Fly.io, ela fica disponível de qualquer lugar, e cada push na `main`
publica a versão nova sem passo manual. Os 840 PDFs já baixados (33 MB, fora do git)
precisam ser reaproveitados: o deploy não deve depender deles no repositório nem
baixá-los outra vez da UEM.

## What Changes

- Imagem de contêiner (`Dockerfile`) só com código, Python e `poppler-utils`. Nenhum
  dado vai para a imagem; `dados/` fica no `.dockerignore`.
- Os dados (cache de PDFs e `resultado.sqlite`) ficam num volume do Fly montado em
  `/dados`, apontado por `RESULTADO_UEM_DADOS`. O cache local é enviado uma única
  vez para o volume (seed), por um procedimento documentado no README.
- Novo passo de preparação no boot do contêiner, antes de servir:
  - coleta só as edições do catálogo que ainda não têm pasta no cache. Uma falha de
    rede vira aviso e não impede a página de subir. Com o volume ainda vazio (sem
    seed), não coleta nada, para não baixar de novo o que está no disco local;
  - reextrai o banco só quando muda a versão do código de extração, gravando num
    arquivo novo e trocando-o pelo antigo apenas se a extração terminar sem erro.
- O contêiner serve com `--host 0.0.0.0`, de forma explícita. A página fica
  **pública**, sem autenticação, em `https://<app>.fly.dev/`.
- A página pede aos buscadores que não a indexem (`/robots.txt` e cabeçalho
  `X-Robots-Tag: noindex`). Isso não é proteção, só evita que os nomes apareçam em
  resultados de busca.
- GitHub Actions: a cada push na `main`, roda os testes e, se passarem, faz o deploy
  no Fly (`flyctl deploy --remote-only`).
- Edição nova passa a ser "incluir no catálogo e dar push": o boot coleta a edição e
  reextrai o banco.

Fora de escopo nesta change:

- Autenticação ou qualquer restrição de acesso à página hospedada.
- Mais de uma máquina ou região; deploy sem indisponibilidade (com um volume, a
  máquina é única e reinicia a cada deploy).
- Backup do volume além dos snapshots automáticos do Fly. O cache local continua
  sendo a cópia de referência dos PDFs.
- Domínio próprio.

## Capabilities

### New Capabilities

- `hospedagem`: execução da consulta em contêiner no Fly.io com dados em volume,
  preparação no boot (coleta das edições faltantes e reextração por versão) e deploy
  contínuo a partir da `main`.

### Modified Capabilities

- `pagina-consulta`: a página passa a pedir que buscadores não a indexem. O
  requisito "Execução local por padrão" não muda: o padrão do CLI continua
  `127.0.0.1`, e o contêiner indica `0.0.0.0` explicitamente.

## Impact

- **Arquivos novos**: `Dockerfile`, `.dockerignore`, `fly.toml`,
  `.github/workflows/deploy.yml`, módulo de preparação do boot em `resultado_uem/` e
  seus testes.
- **Código**: `cli.py` (subcomando de preparação), `servidor.py` (`/robots.txt` e
  `X-Robots-Tag`), `README.md` (hospedagem, seed do volume, ressalva sobre
  `0.0.0.0` no contêiner).
- **Infra**: app e volume no Fly (região `gru`), secret `FLY_API_TOKEN` no GitHub.
- **Dependências**: nenhuma nova em Python. O CI usa as actions oficiais do Fly.
- **Privacidade**: qualquer pessoa na internet pode consultar nomes, inclusive de
  alunos do PAS, boa parte menores de idade nas Etapas 1 e 2. Os dados vêm de listas
  públicas da UEM; nomes buscados continuam fora do log. Essa exposição foi uma
  escolha explícita desta change.
