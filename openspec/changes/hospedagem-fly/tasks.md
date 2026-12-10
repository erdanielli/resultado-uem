# Tasks

## 1. Não indexação

- [x] 1.1 Adicionar `X-Robots-Tag: noindex, nofollow` em `_enviar` (`servidor.py`) e
  verificar em `test_servidor.py` que `/`, `/icone.png`, `/api/status`, `/api/busca`
  e uma rota inexistente (404) trazem o cabeçalho
- [x] 1.2 Adicionar a rota `/robots.txt` (`text/plain`, `User-agent: *` e
  `Disallow: /`) e verificar o corpo e o tipo em `test_servidor.py`

## 2. Preparação do boot

- [x] 2.1 Criar `versao_extracao()` (SHA-256 de `extracao.py`, `extracao_pas.py`,
  `normaliza.py`, `db.py` e `config.py`, mais a saída de `pdftotext -v`) e verificar
  em teste que ela é estável entre chamadas e muda quando a saída simulada do
  `pdftotext` muda
- [x] 2.2 Implementar a coleta das edições sem pasta em cache, com `fetch` injetável,
  e verificar em teste: cache vazio não chama `fetch`; com dez pastas e um catálogo
  de onze, só a décima primeira é coletada; uma falha de `fetch` vira aviso e não
  interrompe a preparação
- [x] 2.3 Implementar a decisão de reextrair e a troca atômica (apagar `.novo`
  esquecido, extrair em `resultado.sqlite.novo`, `os.replace`, gravar
  `resultado.versao` por último) e verificar em teste com cache de fixtures: banco
  ausente extrai; versão igual não extrai (banco intocado, mesmo `mtime`); versão
  diferente reextrai; extração com erro mantém o banco e a versão anteriores e remove
  o `.novo`
- [x] 2.4 Adicionar o subcomando `preparar` ao `cli.py` (sem `--edicao`, sempre o
  catálogo, dados de `RESULTADO_UEM_DADOS`), com mensagens no stdout e avisos no
  stderr, e verificar em `test_cli.py` os códigos de saída 0 (nada a fazer / sucesso)
  e 1 (extração falhou)
- [x] 2.5 Rodar `RESULTADO_UEM_DADOS=<cópia do cache no scratchpad> python3 -m
  resultado_uem preparar` duas vezes e verificar que a primeira extrai as dez edições
  e a segunda termina em segundos sem reextrair

## 3. Imagem de contêiner

- [x] 3.1 Criar `.dockerignore` (`dados/`, `.git`, `.venv`, `.idea`, `openspec/`,
  `tests/`, `__pycache__`) e o `Dockerfile` (`python:3.12-slim-bookworm`,
  `poppler-utils`, `pip install .`, `ENV RESULTADO_UEM_DADOS=/dados`, `EXPOSE 8080` e o
  `CMD` `preparar; exec servir --host 0.0.0.0 --porta 8080`), e verificar com
  `docker build` que a imagem não contém `dados/` (`docker run --rm <img> ls /` sem
  `cache` fora de `/dados`, e tamanho sem os ~86 MB de dados)
- [x] 3.2 Rodar o contêiner com um volume vazio e verificar que nenhuma requisição sai
  para `vestibular.uem.br` (por exemplo com `--network none` e uma porta publicada)
  e que `/api/status` informa que nenhuma edição foi carregada
- [x] 3.3 Rodar o contêiner com uma cópia do cache montada em `/dados` e verificar
  que a extração com o poppler do Debian termina sem erro nas dez edições, que a busca
  por um nome conhecido funciona em `http://127.0.0.1:8080/` e que um segundo `docker
  run` sobe sem reextrair. Anotar o RSS do servidor com o índice carregado
  (`docker stats`)

## 4. Fly.io

- [x] 4.1 Criar o `fly.toml` conforme o design (`app = "resultado-uem"`, região `gru`, mount `dados` em
  `/dados`, `internal_port = 8080`, `force_https`, auto stop/start,
  `min_machines_running = 0`, health check em `/api/status` com `grace_period` de
  5 min, `shared-cpu-1x` com a memória decidida pela medição de 3.3) e verificar com
  `fly config validate`
- [x] 4.2 Documentar no README a seção de hospedagem: criação do app e do volume,
  primeiro deploy, seed do cache (`tar`, `fly ssh sftp`, `tar x`, `fly machine
  restart`), edição nova (catálogo + push; coleta parcial com `fly ssh console`),
  rollback, e a ressalva de que no contêiner `0.0.0.0` é intencional e a página é
  pública. Verificar que os comandos de seed estão escritos exatamente como foram
  usados em 4.3
- [x] 4.3 Criar o app e o volume, fazer o primeiro `fly deploy` e o seed, e verificar
  em `https://resultado-uem.fly.dev/` que a busca retorna candidatos das dez edições e que
  `fly logs` mostra a extração de um boot só; reiniciar a máquina e verificar no log
  que não houve reextração

## 5. Deploy contínuo

- [x] 5.1 Criar `.github/workflows/deploy.yml` (push na `main`; job `testes` com
  Python 3.12, `poppler-utils` e `unittest`; job `deploy` com `needs: testes`,
  `setup-flyctl` e `flyctl deploy --remote-only`; `concurrency` sem cancelamento) e
  verificar que o job `testes` passa no runner do GitHub
- [x] 5.2 Gerar o token com `fly tokens create deploy`, gravá-lo como secret
  `FLY_API_TOKEN` no GitHub, e verificar com um push na `main` que só muda a página
  que o deploy termina e que o log da máquina mostra a subida sem reextração
- [x] 5.3 Verificar que um push em outra branch não dispara deploy, e documentar no
  README o fluxo "push na main publica" e onde ver o resultado (aba Actions,
  `fly logs`)

## Workflow follow-up

- Arquivar a change depois que o site estiver no ar e os pushes publicarem sozinhos.
