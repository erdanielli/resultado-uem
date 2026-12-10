# resultado-uem

Busca local de candidatos nos resultados do vestibular da UEM (Inverno 2023 a 2026, Verão 2023 a 2025).

## Requisitos

- Python 3.12+
- `pdftotext` (pacote `poppler-utils`) no PATH
- `rapidfuzz` (`pip install -r requirements.txt`)

## Coleta

Baixa as listas de curso das sete edições (INV/VER 2023 a 2025 e INV 2026) para
`dados/cache/<edição>/` (idempotente; reexecutar só baixa o que falta). Se o índice de
uma edição falha, as demais seguem e o comando termina com erro:

```
python3 -m resultado_uem coletar
python3 -m resultado_uem coletar --edicao VER_2024    # só uma edição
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
```

## Consulta

Sobe a página, por padrão **somente em 127.0.0.1** (outros aparelhos da rede não alcançam):

```
python3 -m resultado_uem servir            # porta 8000; use --porta N para trocar
```

Abra <http://127.0.0.1:8000/> no navegador e digite o nome (acentos e pequenos
erros de digitação não importam). Os resultados vêm sempre de todas as edições, da
mais recente para a mais antiga. Cada candidato aparece num cartão por edição e
inscrição, com a edição como `01/AAAA` (Inverno) ou `02/AAAA` (Verão); toque ou passe o
mouse nos ícones para ver o significado. Sem dados extraídos, a página avisa que é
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
