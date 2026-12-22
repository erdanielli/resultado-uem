# Tasks

As contagens citadas foram medidas em 22/12/2026 sobre as duas edições completas e estão
nos cenários de `specs/extracao-resultados/spec.md`. Os testes com dados reais seguem o
padrão de `tests/test_edicoes.py` e são pulados quando o cache não tem a edição.

## 1. Descoberta do PAS

- [x] 1.1 Gravar em `tests/fixtures/` o índice, `etapa1_index.html`,
  `etapa2_index.html`, `etapa3_index.html` e o listão do PAS 2026, e o listão do Verão
  2026. Verificar que os listões têm 89 e 94 links distintos para PDF
- [x] 1.2 Em `coleta.py`, procurar o PDF das Etapas 1 e 2 no índice e, sem nenhum,
  seguir `etapaN_index.html`. Verificar em `tests/test_coleta.py` que o PAS 2026 dá
  1 + 1 + 89 arquivos, que o PAS 2023 e o PAS 2025 dão o mesmo de antes sem pedir a
  página da etapa, e que o Verão 2026 dá 94
- [x] 1.3 Verificar em `tests/test_coleta.py` que página da etapa indisponível, página
  sem PDF e índice sem PDF nem link encerram com `ColetaErro` citando edição, etapa e
  endereço, sem tocar no cache

## 2. Linha repetida

- [x] 2.1 Criar em `extracao.py` a função que compara linhas da mesma inscrição e
  usá-la em `interpretar_texto`, com `repetidas` no resultado da lista e no relatório.
  Verificar em `tests/test_extracao.py`, com texto sintético, que a repetição igual
  mantém a primeira classificação e que nota, nome ou situação diferente dá
  `ExtracaoErro` com arquivo, página e inscrição
- [x] 2.2 Aplicar a mesma função em `interpretar_texto_e3` e tornar `ExtracaoErro`
  qualquer repetição em `interpretar_etapa12`. Verificar os três casos em
  `tests/test_extracao_pas.py`
- [x] 2.3 Imprimir cada linha ignorada em `executar_extracao`, sem o nome do candidato.
  Verificar em `tests/test_cli.py` o texto, a saída 0 com repetição igual e que uma
  repetição divergente não impede a extração das edições seguintes

## 3. Catálogo e contagens

- [x] 3.1 Adicionar `Edicao("VER", 2026)` e `Edicao("PAS", 2026)` ao `CATALOGO` e
  atualizar `tests/test_config.py`: doze edições, com PAS_2026, VER_2026 e INV_2026 no
  início da ordem do mais recente ao mais antigo
- [x] 3.2 Rodar `coletar` e verificar no cache 94 PDFs em `VER_2026` e 1 + 1 + 89 em
  `PAS_2026`, sem baixar de novo nenhuma das outras dez edições
- [x] 3.3 Rodar `extrair` e conferir as contagens das duas edições contra as specs. Se
  alguma divergir, comparar os PDFs com a medição original antes de mudar o número
- [x] 3.4 Atualizar `tests/test_edicoes.py`: contagens das duas edições, totais
  (168.281 do vestibular, 23.520 da E3 e 72.274 das Etapas 1 e 2), doze edições, 80.055
  nomes, a linha repetida relatada, e os nomes de teste que citam sete ou dez edições.
  Verificar que nenhum teste desse arquivo é pulado com o cache completo
- [x] 3.5 Atualizar no `README.md` as edições cobertas, o número de edições, a linha
  repetida na seção Extração e como refazer a coleta de uma edição corrigida pela UEM.
  Verificar que os comandos documentados rodam como escritos

## 4. Saída do Fly e contêiner local

- [x] 4.1 Apagar `fly.toml` e trocar `.github/workflows/deploy.yml` por `testes.yml`, só com
  o job de testes. Verificar que o YAML é válido e que nenhum arquivo em
  `.github/` cita `fly` ou `FLY_API_TOKEN`
- [x] 4.2 Ajustar os textos que falam de hospedagem em `Dockerfile`, `preparo.py` e
  `cli.py`, sem mudar o comportamento. Verificar que `tests/test_preparo.py` e
  `tests/test_cli.py` passam
- [x] 4.3 Trocar no `README.md` a seção do Fly pela do contêiner: construir, subir, parar,
  acesso pelo iPhone, `:z`, edição nova e o aviso sobre `dados/` compartilhada. Verificar
  que os comandos rodam como escritos e que o README não cita mais o Fly

## 5. Integração

- [x] 5.1 Rodar a suíte inteira (`python3 -m unittest discover -s tests -t .`) com o cache
  completo e verificar que passa
- [x] 5.2 Construir a imagem e subir o contêiner sobre uma cópia de `dados/` sem as duas
  edições novas. Verificar que só elas são coletadas, que o banco fica com doze edições,
  que reiniciar não extrai de novo, que a porta só atende em `127.0.0.1` e que os
  arquivos criados são do usuário da máquina
- [x] 5.3 Com o contêiner no ar, verificar no navegador o status inicial
  (`8 edições carregadas, de 01/2023 a 02/2026 · PAS 2023–2026`), um cartão `02/2026`,
  uma turma com o PAS 2026 e o candidato repetido com um só registro no curso

## Workflow follow-up

- Fazer o push na `main` quando o usuário autorizar, com a tarefa 4.1 já incluída. Antes
  dela, qualquer push ainda tenta o deploy.
- Usuário: apagar o app `resultado-uem` e o volume no painel do Fly, e o secret
  `FLY_API_TOKEN` no GitHub.
- Sincronizar as specs e arquivar a change depois da implementação.
