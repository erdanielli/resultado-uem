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

Sobe a página, servida **somente em 127.0.0.1** (outros hosts da rede não alcançam):

```
python3 -m resultado_uem servir            # porta 8000; use --porta N para trocar
```

Abra <http://127.0.0.1:8000/> no navegador e digite o nome (acentos e pequenos
erros de digitação não importam). O seletor ao lado do campo começa em "Todas as
edições" e lista as edições carregadas, da mais recente para a mais antiga, com a
quantidade de inscrições de cada uma; escolher uma edição refaz a busca só nela. Cada
candidato aparece num bloco por edição e inscrição, identificado pelo título da
edição (p. ex. "Inverno 2025"); o mesmo nome em várias edições gera vários blocos,
da edição mais recente para a mais antiga. Sem dados extraídos, a página avisa que é
preciso executar a coleta e a extração.

Os dados (cache de PDFs e banco) ficam em `dados/`, fora do git; defina
`RESULTADO_UEM_DADOS=/outro/caminho` para mudar o local.

## Testes

```
python3 -m unittest discover -s tests -t .
```
