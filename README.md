# resultado-uem

Busca local de candidatos nos resultados do vestibular da UEM (Inverno e Verão, 2023 a 2026) e do PAS (2023 a 2026).

## Requisitos

- Python 3.12+
- `pdftotext` (pacote `poppler-utils`) no PATH
- `rapidfuzz` (`pip install -r requirements.txt`)

## Coleta

Baixa as listas de curso das doze edições (INV/VER 2023 a 2026 e PAS 2023 a
2026) para `dados/cache/<edição>/` (idempotente; reexecutar só baixa o que falta). Se o
índice de uma edição falha, as demais seguem e o comando termina com erro. Uma edição
do PAS vai para as subpastas `etapa1/`, `etapa2/` (um PDF cada) e `etapa3/` (uma lista
por curso, descoberta no listão da Etapa 3). Os PDFs das Etapas 1 e 2 são procurados no
índice da edição e, como no PAS 2026, na página própria de cada etapa:

```
python3 -m resultado_uem coletar
python3 -m resultado_uem coletar --edicao VER_2024    # só uma edição
python3 -m resultado_uem coletar --edicao PAS_2025    # só uma edição do PAS
```

O que já está no cache não é baixado de novo. Se a UEM corrigir um PDF, apague o arquivo
(ou a pasta da edição) e refaça a coleta e a extração:

```
rm -r dados/cache/VER_2026
python3 -m resultado_uem coletar --edicao VER_2026
python3 -m resultado_uem extrair --edicao VER_2026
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

Uma linha repetida na lista de um curso, igual à anterior em tudo menos na
classificação, é ignorada e relatada (vale a primeira; o comando não termina com erro).
Ocorre uma vez, na `LG065601.pdf` do Verão 2026. Qualquer outra repetição de inscrição
interrompe a edição, com arquivo, página e inscrição.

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

## Contêiner

A consulta também roda num contêiner Docker, na própria máquina. A imagem traz o código e
o `pdftotext`, mas nenhum PDF nem banco: os dados são os da pasta `dados/`.

```
docker build -t resultado-uem:local .
mkdir -p dados
docker run --rm --name resultado-uem --user "$(id -u):$(id -g)" \
  -p 127.0.0.1:8080:8080 -v "$PWD/dados:/dados" resultado-uem:local
```

Abra <http://127.0.0.1:8080/>. Para parar, `docker stop resultado-uem` em outro terminal.

- `-p 127.0.0.1:8080:8080` deixa a página só nesta máquina. **Não use `-p 8080:8080`**,
  que a abre para toda a rede.
- `--user` faz o banco e os PDFs novos ficarem com o seu usuário, e não com o root.
- Em sistemas com SELinux aplicado aos contêineres, como o Podman no Fedora, a pasta
  montada pode ser negada; use `-v "$PWD/dados:/dados:z"`.
- **O contêiner e o uso direto compartilham `dados/`** e o mesmo banco: não rode
  `extrair` fora do contêiner enquanto ele estiver no ar.

### Uso pelo iPhone

Troque `127.0.0.1` pelo IP da máquina na rede local e abra
`http://192.168.1.250:8080/` no Safari:

```
docker run --rm --name resultado-uem --user "$(id -u):$(id -g)" \
  -p 192.168.1.250:8080:8080 -v "$PWD/dados:/dados" resultado-uem:local
```

Valem os avisos da seção [Consulta](#consulta) sobre expor a página na rede.

### Subida e edição nova

Ao subir, `python -m resultado_uem preparar` coleta só as edições do catálogo que ainda
não têm pasta no cache e reextrai o banco apenas se o código de extração (ou o
`pdftotext`) mudou. A página responde depois disso. Se a extração falha, o banco anterior
continua e o erro aparece na saída do contêiner.

Com `dados/` vazia nada é coletado. Faça a primeira coleta antes:

```
docker run --rm --user "$(id -u):$(id -g)" -v "$PWD/dados:/dados" resultado-uem:local \
  python -m resultado_uem coletar
```

Para uma edição nova, inclua-a em `config.CATALOGO`, reconstrua a imagem e suba de novo.
Se a coleta ficar incompleta, repita-a e extraia a edição, com o contêiner parado:

```
docker run --rm --user "$(id -u):$(id -g)" -v "$PWD/dados:/dados" resultado-uem:local \
  sh -c "python -m resultado_uem coletar --edicao VER_2026 && python -m resultado_uem extrair --edicao VER_2026"
```
