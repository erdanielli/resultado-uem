# resultado-uem

Busca local de candidatos nos resultados do vestibular da UEM (Inverno 2023 a 2026, Verão 2023 a 2025) e do PAS (2023 a 2025).

## Requisitos

- Python 3.12+
- `pdftotext` (pacote `poppler-utils`) no PATH
- `rapidfuzz` (`pip install -r requirements.txt`)

## Coleta

Baixa as listas de curso das dez edições (INV/VER 2023 a 2025, INV 2026 e PAS 2023 a
2025) para `dados/cache/<edição>/` (idempotente; reexecutar só baixa o que falta). Se o
índice de uma edição falha, as demais seguem e o comando termina com erro. Uma edição
do PAS vai para as subpastas `etapa1/`, `etapa2/` (um PDF cada) e `etapa3/` (uma lista
por curso, descoberta no listão da Etapa 3):

```
python3 -m resultado_uem coletar
python3 -m resultado_uem coletar --edicao VER_2024    # só uma edição
python3 -m resultado_uem coletar --edicao PAS_2025    # só uma edição do PAS
```

## Extração

Lê os PDFs do cache (sem rede) e grava `dados/resultado.sqlite`, uma transação por
edição. Reexecutar substitui os dados da edição, sem duplicar. Linha ou situação não
reconhecida interrompe aquela edição com erro (arquivo, página e texto) sem gravar
nada dela; as demais edições seguem e o comando termina com erro. Edição ainda não
coletada é relatada:

```
python3 -m resultado_uem extrair
python3 -m resultado_uem extrair --edicao VER_2024    # só uma edição
python3 -m resultado_uem extrair --edicao PAS_2025    # só uma edição do PAS
```

No PAS, as três etapas de uma edição formam uma só transação, e a aritmética publicada
é conferida em cada linha (objetivas + redação = total da etapa; escore final =
2·E3 + 2·E2 + E1). As notas de E1/E2 citadas na Etapa 3 são comparadas com as dos PDFs
dessas etapas já gravadas; por isso a extração padrão percorre o catálogo em ordem
cronológica. Qualquer divergência interrompe a edição. Listas sem cabeçalho nem
candidato (como a `LG3051501.pdf` do PAS 2023) são relatadas e ignoradas.

O esquema do banco mudou (versão 2): na primeira execução depois da atualização o banco
existente é recriado vazio. Rode `extrair` de novo, sem rede, para reconstruí-lo a
partir do cache.

## Consulta

Sobe a página, por padrão **somente em 127.0.0.1** (outros aparelhos da rede não alcançam):

```
python3 -m resultado_uem servir            # porta 8000; use --porta N para trocar
```

Abra <http://127.0.0.1:8000/> no navegador e digite o nome (acentos e pequenos
erros de digitação não importam). Os resultados vêm sempre de todas as edições, da
mais recente para a mais antiga. Cada candidato aparece num cartão por edição e
inscrição, com a edição como `01/AAAA` (Inverno) ou `02/AAAA` (Verão); toque ou passe o
mouse nos ícones para ver o significado. O PAS aparece num cartão de turma por
inscrição (que se mantém nas três etapas), com o rótulo `PAS 2023–2025`, uma linha por
etapa (objetivas, redação e total; na Etapa 3 também o escore final e as opções de
curso). A busca acha a turma por qualquer grafia do nome publicada nas etapas, e o
PAS nunca é ligado ao vestibular, nem pelo nome. O índice de nomes inclui os alunos do
PAS, boa parte menores de idade nas Etapas 1 e 2: o acesso continua local por padrão.
Sem dados extraídos, a página avisa que é
preciso executar a coleta e a extração.

### Uso pelo iPhone

Descubra o IP da máquina na rede local (por exemplo `hostname -I`) e suba o servidor
nesse endereço:

```
python3 -m resultado_uem servir --host 192.168.1.250
```

No Safari do iPhone, na mesma rede, abra `http://192.168.1.250:8000/`. Em
"Compartilhar > Adicionar à Tela de Início" a página vira um atalho "UEM", aberto em
tela cheia.

Ligado só ao IP da rede, o servidor **deixa de responder em 127.0.0.1** na própria
máquina; use o mesmo IP no navegador dela. `--host 0.0.0.0` atende todas as
interfaces e não é recomendado. Qualquer aparelho da rede consegue consultar nomes
enquanto o servidor estiver assim; os dados vêm de listas públicas da UEM.

Os dados (cache de PDFs e banco) ficam em `dados/`, fora do git; defina
`RESULTADO_UEM_DADOS=/outro/caminho` para mudar o local.

### Ícone da Tela de Início

`resultado_uem/icone.svg` é a fonte; `icone.png` (180x180, exigido pelo iOS) é gerado
com ImageMagick e versionado:

```
cd resultado_uem && magick icone.svg -resize 180x180 icone.png
```

## Testes

```
python3 -m unittest discover -s tests -t .
```

## Hospedagem no Fly.io

A consulta roda num contêiner (`Dockerfile`) com os dados num volume Fly montado em
`/dados` (`RESULTADO_UEM_DADOS`). A imagem não traz PDFs nem banco.

**Atenção: a página hospedada é pública, sem autenticação.** No contêiner o servidor
sobe com `--host 0.0.0.0` de forma intencional (o padrão local continua `127.0.0.1`).
Ela pede `noindex` aos buscadores (`/robots.txt` e `X-Robots-Tag`), o que não é
proteção de acesso. Os nomes buscados não vão para o log.

### Primeira vez

```
fly apps create resultado-uem
fly volumes create dados --region gru --size 1
fly deploy --ha=false                     # sobe vazio: "nenhuma edição foi carregada"
```

### Seed do cache (uma vez)

```
tar czf cache.tgz -C dados cache
fly ssh sftp put cache.tgz /dados/cache.tgz
fly ssh console -C "tar xzf /dados/cache.tgz -C /dados"
fly ssh console -C "rm /dados/cache.tgz"
fly machine restart <id da máquina>    # id em "fly machine list"
```

No boot, `preparar` extrai o banco do cache (1 a 2 min) e a página passa a responder.

### Boot, edição nova e rollback

- Durante a reextração o health check do Fly pode acusar falha (o servidor só sobe depois do
  `preparar`; o `grace_period` vale no máximo 1 minuto). É esperado.
- A cada boot, `python -m resultado_uem preparar` coleta só as edições do catálogo sem
  pasta no cache e reextrai o banco apenas se o código de extração (ou o `pdftotext`)
  mudou. Se a extração falha, o banco anterior continua e o erro vai para `fly logs`.
- Edição nova: inclua-a em `config.CATALOGO` e dê push na `main`. Se a coleta ficar
  parcial: `fly ssh console -C "python -m resultado_uem coletar --edicao X"` e
  `fly machine restart`.
- Rollback: `fly releases` e `fly deploy --image <imagem anterior>`. Desligar o site:
  `fly scale count 0`.

### Deploy contínuo

Push na `main` roda os testes e, se passarem, faz `flyctl deploy --remote-only`
(`.github/workflows/deploy.yml`; secret `FLY_API_TOKEN`, gerado com
`fly tokens create deploy`). Outras branches não publicam. O resultado aparece na aba
Actions do GitHub e em `fly logs`.
