# Design

## Context

Ver `proposal.md` (Why) para a motivação e `specs/` para os requisitos.

Estado atual relevante:

```
 dados/                       fora do git (.gitignore), ~86 MB
   cache/<EDICAO>/...pdf      840 PDFs, 33 MB, modo 600 (mkstemp em coleta.py)
   resultado.sqlite           55 MB, reconstruível do cache sem rede
 config.py   DIR_DADOS = $RESULTADO_UEM_DADOS ou <raiz>/dados
 cli.py      main() chama checar_ambiente() (exige pdftotext) em TODO comando
             coletar | extrair | servir --host (padrão 127.0.0.1) --porta 8000
 coleta.py   coletar(edicao) SEMPRE busca o índice na rede; só pula PDFs já em cache;
             cria a pasta da edição mesmo quando alguma lista falha
 cli.py      executar_extracao(edicoes, conn, dir_cache) recebe a conexão pronta
 db.py       VERSAO_ESQUEMA = 2; banco de esquema antigo é recriado vazio
 servidor.py HTTPServer, uma requisição por vez; abre o banco e monta o índice ao subir
```

Medições nesta máquina (Fedora, poppler do sistema): extração completa das dez
edições em ~45 s, pico de ~50 MB de RSS.

O repositório `erdanielli/resultado-uem` é público. Por isso commitar os PDFs, ou
publicá-los como asset de release, republicaria as listas (com nomes de menores) num
lugar permanente. Essa opção foi descartada.

## Goals / Non-Goals

**Goals:**

- Um deploy que só muda página ou servidor sobe em segundos, sem tocar no cache nem
  no banco.
- A lógica de boot (coletar faltantes, decidir reextração, trocar o banco) fica em
  Python, testável com `unittest` e diretórios temporários, e não num script shell.
- O comportamento local (`servir` sem argumentos) não muda.

**Non-Goals:**

- Servir o banco antigo enquanto a reextração roda (recarga a quente). A página fica
  fora do ar durante a reextração, que só acontece quando a extração muda.
- Rodar o contêiner como usuário não-root.
- Executar o contêiner localmente como fluxo de desenvolvimento oficial (funciona,
  mas o fluxo local continua sendo `python -m resultado_uem`).

## Decisions

### 1. Dados num volume Fly, não na imagem

```
 GitHub (main) --Actions--> testes --> flyctl deploy --remote-only
                                              |
                                              v
                                      imagem: python + poppler + pacote
                                              |
 Fly Machine (gru) ---------------------------+
   /dados  <- volume "dados" (1 GB)
     cache/          seed único a partir do disco local
     resultado.sqlite
     resultado.versao
   boot: preparar ; servir --host 0.0.0.0 --porta 8080
```

`RESULTADO_UEM_DADOS=/dados` vai no `[env]` do `fly.toml`. O `.dockerignore` exclui
`dados/`, `.git`, `.venv`, `.idea`, `openspec/` e `__pycache__`.

Alternativas descartadas:
- **Assar o cache na imagem e extrair no build**: o CI não tem os PDFs.
- **Bucket privado (Tigris/S3) baixado no CI**: dá máquinas sem estado, mas acrescenta
  um serviço, um secret e um upload a manter, para um app de uma máquina só.
- **Commitar ou publicar como release**: o repositório é público (ver Context).

### 2. Subcomando `preparar`, separado de `servir`

`python -m resultado_uem preparar` faz o trabalho do boot e devolve 0 ou 1. O `CMD`
do contêiner é:

```
sh -c 'python -m resultado_uem preparar; exec python -m resultado_uem servir --host 0.0.0.0 --porta 8080'
```

O `;`, em vez de `&&`, é intencional: falha na preparação não impede a página de
subir com o que houver, como exige a spec. `exec` faz o servidor receber os sinais
de parada do Fly.

Alternativa descartada: uma flag `servir --preparar`. Ela mistura dois códigos de
saída e dificulta testar a preparação isoladamente.

### 3. Preparação passo a passo

```
 preparar
   |
   +-- apaga resultado.sqlite.novo esquecido de um boot interrompido
   |
   +-- cache sem nenhuma pasta de edição? --sim--> aviso "volume sem seed"; FIM (0)
   |
   +-- para cada edição do CATALOGO sem pasta em cache/:
   |       coletar(edicao)   erro --> aviso no stderr, segue
   |
   +-- versao_extracao() == conteúdo de resultado.versao
   |   e resultado.sqlite existe? --sim--> FIM (0)
   |
   +-- conectar(resultado.sqlite.novo); executar_extracao(CATALOGO, conn, cache)
   |       código != 0 --> apaga .novo, mantém banco e versão; FIM (1)
   |
   +-- os.replace(.novo, resultado.sqlite)
   +-- grava resultado.versao (escrita atômica)            FIM (0)
```

- **Critério "sem pasta" para coletar.** `coletar` sempre busca o índice na rede. Usar
  "pasta ausente" garante que as edições do seed nunca toquem a rede no boot. O custo
  é que uma edição nova com coleta parcial (a pasta foi criada, alguma lista falhou)
  não é retomada sozinha; ver Riscos.
- **Extração completa num arquivo novo**, em vez de reextrair por cima do banco em
  uso. Os 45 a 120 s não importam no boot, e a troca por `os.replace` é atômica: o
  banco em uso nunca fica pela metade.
- **A extração no boot usa `executar_extracao` direto com uma conexão para o
  `.novo`**, sem mudar o subcomando `extrair` nem `config.CAMINHO_BANCO`.
- **O marcador é gravado depois do `replace`.** Se a máquina cair entre os dois, o
  próximo boot reextrai à toa, mas fica correto.

### 4. Versão da extração = hash dos fontes + versão do poppler

`versao_extracao()` calcula o SHA-256 dos bytes de `extracao.py`, `extracao_pas.py`,
`normaliza.py`, `db.py` e `config.py` (que guarda o catálogo), lidos do pacote
instalado, mais a saída de `pdftotext -v`.

- Incluir o poppler faz uma troca de imagem base que muda o `pdftotext` reextrair, já
  que o layout do texto pode mudar entre versões.
- Calcular em tempo de execução, e não por `ARG` no build, mantém a função testável e
  sem dependência do CI.

Alternativas descartadas:
- **SHA do commit**: reextrairia a cada push, inclusive nos que só mexem na página.
- **Só `VERSAO_ESQUEMA`**: não detecta correção de parser nem edição nova.

### 5. Imagem

`python:3.12-slim-bookworm`, `apt-get install --no-install-recommends poppler-utils`
e `pip install --no-cache-dir .` (o `pyproject.toml` já empacota `pagina.html`,
`icone.png` e `manifest.json`). Roda como root. O volume monta como root, os PDFs do
seed são `600`, e a Machine é uma VM isolada; um usuário dedicado exigiria `chown` no
boot sem ganho real.

### 6. `fly.toml`

- `app = "resultado-uem"` (página em `https://resultado-uem.fly.dev/`); se o nome
  estiver ocupado no `fly launch`, só ele e a URL mudam.
- `primary_region = "gru"`; `[mounts] source = "dados", destination = "/dados"`.
- `[http_service]`: `internal_port = 8080`, `force_https = true`,
  `auto_stop_machines = "stop"`, `auto_start_machines = true`,
  `min_machines_running = 0`.
- Health check HTTP em `GET /api/status`, com `grace_period` largo (5 min) para
  cobrir uma reextração.
- `[[vm]]`: `shared-cpu-1x`, 256 MB. Se o RSS do servidor com o índice carregado
  passar de ~180 MB, o valor sobe para 512 MB (há tarefa de medição).

### 7. CI

Um workflow `.github/workflows/deploy.yml`, `on: push: branches: [main]`, com
`concurrency: { group: deploy-fly, cancel-in-progress: false }`.

- Job `testes`: `ubuntu-latest`, `setup-python` 3.12, `apt-get install poppler-utils`,
  `pip install -r requirements.txt` e
  `python -m unittest discover -s tests -t .`.
- Job `deploy`, com `needs: testes`: `superfly/flyctl-actions/setup-flyctl` e
  `flyctl deploy --remote-only`, com `FLY_API_TOKEN`. O token é gerado com
  `fly tokens create deploy`, que limita o acesso a esse app.

### 8. Não indexação

`servidor.py` ganha a rota `/robots.txt` (`User-agent: *` / `Disallow: /`) e o
cabeçalho `X-Robots-Tag: noindex, nofollow` em `_enviar`, por onde passam todas as
respostas, inclusive 404 e JSON. Vale também localmente, onde não faz diferença.

## Risks / Trade-offs

- **O poppler do Debian extrai diferente do Fedora** e a extração falha no primeiro
  boot. → Tarefa de rodar `preparar` no contêiner localmente, com uma cópia do cache,
  antes do primeiro deploy. Se falhar, o banco anterior continua (ou a página avisa
  que não há dados), e o erro aparece em `fly logs`.
- **Indisponibilidade de 1 a 2 min nos deploys que reextraem**, porque `servir` só
  sobe depois. → Aceito: é raro (só quando a extração ou o catálogo mudam) e o uso é
  pessoal. A recarga a quente fica como Non-Goal.
- **Auto stop parar a máquina no meio da reextração.** → A troca atômica preserva o
  banco anterior e o próximo boot recomeça. Se virar problema,
  `min_machines_running = 1` resolve, com custo de manter a máquina ligada.
- **Coleta parcial de edição nova não é retomada no boot** (a pasta já existe). →
  O aviso vai para o log, e o README documenta
  `fly ssh console -C "python -m resultado_uem coletar --edicao X"` seguido de
  `fly machine restart`.
- **O primeiro deploy acontece antes do seed.** → Volume vazio não coleta (requisito
  "Volume vazio não coleta"); a página sobe avisando que não há dados até o seed.
- **Volume é ponto único de falha.** → O Fly tira snapshots diários do volume, e o
  cache local continua sendo a referência; um volume novo é semeado de novo.
- **Página pública com nomes de menores.** → Escolha explícita (ver proposal).
  `noindex` reduz a exposição a buscadores; nomes buscados continuam fora do log.

## Migration Plan

1. Implementar e testar localmente: `preparar`, robots e `X-Robots-Tag`, depois
   `docker build` e um teste do contêiner com a cópia do cache.
2. `fly launch --no-deploy` (gera ou ajusta o app), depois
   `fly volumes create dados --region gru --size 1`.
3. Primeiro `fly deploy` manual: a página sobe vazia ("nenhuma edição carregada").
4. Seed: `tar czf cache.tgz -C dados cache`, depois `fly ssh sftp shell` com
   `put cache.tgz /dados/cache.tgz`, depois
   `fly ssh console -C "tar xzf /dados/cache.tgz -C /dados"`, apagar o `.tgz` e
   `fly machine restart`. O boot extrai, e a página passa a responder com as dez
   edições.
5. `fly tokens create deploy`, criar o secret `FLY_API_TOKEN` no GitHub e fazer o merge
   do workflow. A partir daí, cada push na `main` publica.

Rollback: `fly releases` e `fly deploy --image <imagem anterior>`. O banco segue a
regra de versão: se a imagem anterior tem outra `versao_extracao`, o boot reextrai
para ela. Desligar o site: `fly scale count 0`.
