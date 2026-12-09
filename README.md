# resultado-uem

Busca local de candidatos nos resultados do vestibular da UEM (Inverno 2026).

## Requisitos

- Python 3.12+
- `pdftotext` (pacote `poppler-utils`) no PATH
- `rapidfuzz` (`pip install -r requirements.txt`)

## Coleta

Baixa as 84 listas de curso para `dados/cache/INV_2026/` (idempotente; reexecutar
só baixa o que falta):

```
python3 -m resultado_uem coletar
```

## Extração

Lê os PDFs do cache (sem rede) e grava `dados/resultado.sqlite`. Reexecutar
substitui os dados da edição, sem duplicar. Linha ou situação não reconhecida
interrompe com erro (arquivo, página e texto) sem gravar nada:

```
python3 -m resultado_uem extrair
```

## Consulta

Sobe a página, servida **somente em 127.0.0.1** (outros hosts da rede não alcançam):

```
python3 -m resultado_uem servir            # porta 8000; use --porta N para trocar
```

Abra <http://127.0.0.1:8000/> no navegador e digite o nome (acentos e pequenos
erros de digitação não importam). Sem dados extraídos, a página avisa que é
preciso executar a coleta e a extração.

Os dados (cache de PDFs e banco) ficam em `dados/`, fora do git; defina
`RESULTADO_UEM_DADOS=/outro/caminho` para mudar o local.

## Testes

```
python3 -m unittest discover -s tests -t .
```
