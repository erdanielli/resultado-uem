# Proposal

## Why

A ferramenta só cobre o vestibular, mas a UEM também seleciona pelo PAS, a avaliação
seriada em três etapas, uma em cada ano do ensino médio. O PAS ficou de fora até
agora porque o formato é outro. Ele também traz algo que o vestibular não tem: a
inscrição de 9 dígitos se mantém nas três etapas. Com isso dá para mostrar a
trajetória de um candidato da Etapa 1 à Etapa 3 sem adivinhar quem é quem pelo nome.
Estão publicadas três edições (PAS 2023, 2024 e 2025), cada uma com as três etapas.

## What Changes

- O catálogo passa a incluir PAS 2023, PAS 2024 e PAS 2025. `coletar` e `extrair` sem
  argumento processam também o PAS, e `--edicao PAS_2025` processa uma edição só.
- A coleta de uma edição do PAS baixa o PDF único da Etapa 1, o PDF único da Etapa 2
  e as listas por curso da Etapa 3, descobertas no listão da Etapa 3. O listão
  muda de endereço entre 2023 (`etapa3_listao.html`) e 2024/2025 (`listao.html`).
- A extração interpreta os dois layouts das Etapas 1 e 2 (por matéria em 2023/2024,
  objetivas em 2025) e os dois layouts da Etapa 3. Todos são reduzidos a
  objetivas, redação e total por etapa. As notas por matéria ficam guardadas sem perda.
- A extração verifica a aritmética publicada: a soma das matérias dá as objetivas, a
  soma de objetivas e redação dá o total da etapa, o escore final é 2·E3 + 2·E2 + E1,
  e as notas de E1 e E2 citadas na Etapa 3 coincidem com as dos PDFs dessas etapas.
  Qualquer divergência interrompe a edição.
- A situação da Etapa 3 de 2023/2024 (`APROVADO`, `AP.CT.SOC`, `LISTA DE ESPERA`)
  passa a ser reconhecida. Ela não informa opção, e a lista de espera também não
  informa cota. Esses campos ficam vazios em vez de inventados.
- A busca agrupa os resultados do PAS por inscrição, reunindo as três etapas. O
  candidato é encontrado por qualquer das grafias de nome publicadas nas etapas.
- A página ganha um cartão de turma do PAS com uma linha por etapa e, na Etapa 3,
  as opções de curso com a situação, como no cartão do vestibular.

Fora de escopo nesta change:

- Ligar candidatos do PAS a candidatos do vestibular, inclusive pelo nome. O vínculo
  existe só dentro do PAS, onde a chave é a inscrição emitida pela UEM.
- Mostrar a nota por matéria na página. Ela fica no banco.
- PAS anteriores a 2023, que não estão publicados no endereço de resultados.
- O PAS 2026, que entra no catálogo à mão quando for publicado.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `coleta-pdfs`: o catálogo passa a conter o PAS, e a descoberta das listas de uma
  edição do PAS segue a estrutura própria dessa edição.
- `extracao-resultados`: interpretação das três etapas do PAS, verificações
  aritméticas, situação da Etapa 3 de 2023/2024 sem opção, e as contagens de
  referência de cada etapa.
- `busca-candidato`: agrupamento do PAS por inscrição entre etapas e edições, busca
  por qualquer grafia do nome, ordem do PAS entre as edições do vestibular, e tempo
  de resposta sobre o conjunto maior.
- `pagina-consulta`: cartão de turma do PAS, rótulo do PAS, etapa sem PDF próprio,
  situação sem opção ou cota, e status inicial com o PAS.

## Impact

- **Código**: `config.py` (edição do tipo PAS e sua ordem), `coleta.py` (descoberta
  por etapa), `extracao.py` (novos interpretadores e verificações), `db.py` (tabela
  das Etapas 1/2, notas por etapa na Etapa 3, `opcao`/`cota` opcionais), `busca.py`
  (agrupamento por inscrição no PAS), `apresentacao.py`, `servidor.py`, `pagina.html`,
  `cli.py`, `README.md`.
- **API local**: `/api/busca` passa a devolver cartões de turma do PAS ao lado dos
  candidatos do vestibular. A página é a única consumidora.
- **Dados**: o cache ganha 246 listas de Etapa 3 e 6 PDFs de Etapas 1/2. O banco ganha
  55.343 linhas de Etapas 1/2 e 15.265 linhas de Etapa 3. A busca passa de 40.459
  para 68.488 nomes distintos. Tudo continua reconstruível e fora do git.
- **Esquema**: muda de forma incompatível. Os dados atuais são reconstruídos com
  `extrair`, sem rede.
- **Dependências**: nenhuma nova.
- **Privacidade**: o índice passa a reunir também os estudantes do PAS, que em boa
  parte são menores de idade (Etapas 1 e 2). Os dados são públicos, e a restrição de
  acesso local continua valendo sem mudança, mas a trajetória por inscrição torna o
  agregado mais revelador do que cada lista isolada.
