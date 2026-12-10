# Tasks

As contagens citadas nas verificações foram medidas sobre as três edições do PAS
completas e estão nos cenários de `specs/extracao-resultados/spec.md`. Elas são o
critério de regressão da extração. Os testes com dados reais seguem o padrão de
`tests/test_edicoes.py` e são pulados quando o cache não tem a edição.

## 1. Catálogo e esquema

- [x] 1.1 Adicionar a `config.py` o tipo `PAS` (`id` `PAS_2025`, `titulo` `PAS 2025`,
  `ordem = (ano, 2)`) e o PAS 2023, 2024 e 2025 ao catálogo. Verificar em
  `tests/test_config.py` a ordem do mais recente ao mais antigo (PAS_2025, VER_2025,
  INV_2025, PAS_2024, ...), que `edicao_por_id("pas_2025")` funciona e que o catálogo
  tem dez edições, substituindo o teste que exigia catálogo sem PAS
- [x] 1.2 Em `db.py`: `opcao`/`cota` passam a aceitar NULL; adicionar `nota_e3`,
  `nota_e2`, `nota_e1` e `materias` em `resultado`; criar a tabela `pas_etapa` com
  índice em `nome_norm` e `inscricao`; e controlar a versão por `PRAGMA user_version = 2`,
  recriando as tabelas quando a versão gravada for menor. Verificar em teste que um
  banco com o esquema antigo é recriado vazio na versão 2 e que um banco na versão 2
  é preservado

## 2. Coleta do PAS

- [x] 2.1 Gravar fixtures do índice do PAS 2025, do `etapa3_index.html` do PAS 2023 e
  do PAS 2025, e do listão da Etapa 3 do PAS 2023 (`etapa3_listao.html`) e do PAS 2025
- [x] 2.2 Implementar a descoberta do PAS: PDFs `LG1nnn000`/`LG2nnn000` do índice e o
  link do listão alfabético seguido a partir de `etapa3_index.html`, gravando em
  `etapa1/`, `etapa2/` e `etapa3/`. Verificar em `tests/test_coleta.py`, com `fetch`
  falso sobre as fixtures, que o PAS 2025 dá 1 + 1 + 87 arquivos, que o PAS 2023 acha
  o listão em `etapa3_listao.html` com 78 listas, e que índice ou listão indisponível
  encerra a edição com erro citando a URL, sem tocar no cache
- [x] 2.3 Fazer `coletar --edicao PAS_2025` e `coletar` sem argumento cobrirem o PAS e
  verificar em `tests/test_cli.py` que uma edição do PAS indisponível não impede as
  demais
- [x] 2.4 Rodar a coleta real das três edições e verificar no cache 1 + 1 + 78, 1 + 1 + 81
  e 1 + 1 + 87 PDFs
- [x] 2.5 Atualizar a seção Coleta do README (PAS no catálogo, `--edicao PAS_2025`) e
  verificar que os comandos documentados rodam como escritos

## 3. Extração das Etapas 1 e 2

- [x] 3.1 Criar `extracao_pas.py` com o reconhecimento dos layouts E12 (por matéria e
  por objetivas) pela linha de títulos, a confirmação da etapa pelo título do PDF e a
  regra do nome terminando na sequência final de N números. Verificar em teste
  unitário com linhas literais dos dois layouts (matérias, objetivas, `AUS`, nome com
  acento e nome longo) e um título de coluna desconhecido, que precisa dar erro
- [x] 3.2 Implementar as verificações de linha (soma das matérias, objetivas +
  redação = total) com tolerância de 0,05 e verificar em teste unitário que uma linha
  com total alterado encerra com erro citando arquivo, página e texto
- [x] 3.3 Gravar E1/E2 em `pas_etapa` dentro da transação da edição. Verificar em
  `tests/test_edicoes.py` as contagens 10.528 / 11.002 / 11.172 (E1) e
  6.946 / 7.725 / 7.970 (E2), os 1.165 e 537 ausentes do PAS 2025, e que reextrair não
  duplica

## 4. Extração da Etapa 3

- [x] 4.1 Reconhecer os layouts E3 (por matéria e por objetivas), as notas de etapa e
  o escore final, com a verificação 2·E3 + 2·E2 + E1 = final. Verificar em teste
  unitário com linhas literais dos dois layouts, incluindo uma com `*` de empate
- [x] 4.2 Aceitar `VAGAS: 16` na linha do curso e `VAGAS: (...)` sem total (total =
  soma) e verificar em teste unitário com os dois cabeçalhos literais
- [x] 4.3 Reconhecer `APROVADO`, `AP.CT.<cota>` e `LISTA DE ESPERA` sem opção, e
  `Ct.Soc-3**<-Ct.Soc` com origem na própria cota. Verificar em teste unitário cada
  forma da spec e que uma forma desconhecida continua sendo erro
- [x] 4.4 Aceitar a lista sem cabeçalho e sem candidato como vazia (relatada), mantendo
  como erro o cabeçalho ausente com candidatos, e verificar com a `LG3051501.pdf` real
  e com um texto sintético
- [x] 4.5 Conferir as notas de E1/E2 citadas na E3 contra `pas_etapa` já gravada e
  verificar em teste que uma divergência sintética encerra a edição sem gravar nada,
  e que a extração cronológica das três edições reais confere sem divergência
- [x] 4.6 Verificar em `tests/test_edicoes.py` as contagens da E3 (registros,
  inscrições, cursos, aprovados, lista de espera e cota de origem de cada edição), o
  total do catálogo (152.106 do vestibular, 15.265 da E3 do PAS e 55.343 de E1/E2), e
  que a falha numa etapa preserva a edição inteira no banco
- [x] 4.7 Atualizar a seção Extração do README (banco recriado na primeira execução
  após a atualização) e verificar que `extrair` roda como documentado

## 5. Busca

- [x] 5.1 Incluir `pas_etapa` no `Indice.do_banco` e verificar em teste que o índice
  real tem 68.488 nomes distintos e que a busca responde em menos de 300 ms
- [x] 5.2 Montar a turma do PAS na expansão: todas as linhas da inscrição em qualquer
  etapa ou edição do PAS, deduplicada, com a proximidade da melhor grafia e o nome da
  etapa mais recente. Verificar em `tests/test_busca.py`, com banco sintético, os
  cenários de turma com três etapas, homônimos, sobrenome acrescentado e
  PAS × vestibular sem vínculo
- [x] 5.3 Ordenar vestibular e PAS pela chave `(edição mais recente, proximidade)` e
  verificar os cenários "PAS e vestibular do mesmo ano" e "Turma do PAS pela edição
  mais recente"

## 6. API e página

- [x] 6.1 Em `apresentacao.py`, serializar o item `tipo: "pas"` (rótulo pelas edições
  presentes, etapas com ano, E1/E2 vindas da E3 com `ano: null` e só o total) e omitir
  opção e cota ausentes em `situacao_texto`. Verificar em teste unitário os rótulos
  `PAS 2023–2025` e `PAS 2025`, a etapa sem PDF e os textos `Aprovado` + `Cota social`
  e `Lista de espera` sem opção
- [x] 6.2 Incluir o intervalo do PAS em `/api/status` e verificar em
  `tests/test_servidor.py` o texto com e sem PAS carregado
- [x] 6.3 Renderizar o cartão de turma em `pagina.html` (linhas de etapa, opções da E3,
  ausência, ícone e hint `Total da etapa`, hint `Programa de Avaliação Seriada`) e
  verificar no navegador, em largura de iPhone e em modo escuro, uma turma com três
  etapas, uma só com E3 de 2023, uma com ausência e um resultado misto PAS + vestibular
- [x] 6.4 Atualizar a seção Consulta do README (cartões do PAS, índice inclui alunos
  do PAS) e verificar a página contra o texto

## 7. Integração

- [x] 7.1 Rodar do zero `coletar`, `extrair` e `servir` sobre o cache completo, e
  verificar a suíte inteira (`python3 -m unittest discover -s tests -t .`) e uma busca
  real que devolva uma turma do PAS ao lado de candidatos do vestibular

## Workflow follow-up

- Sincronizar as specs e arquivar a change depois da implementação.
