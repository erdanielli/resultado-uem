# Tasks

As contagens citadas nas verificações foram medidas sobre as sete edições completas e
estão nos cenários de `specs/extracao-resultados/spec.md`. Elas são o critério de
regressão da extração.

## 1. Catálogo de edições

- [x] 1.1 Adicionar a `config.py` o catálogo das sete edições (INV/VER 2023 a 2025 e
  INV 2026) com a ordem cronológica `(ano, INV antes de VER)`, e verificar em teste
  que a ordem do mais recente ao mais antigo é INV_2026, VER_2025, INV_2025, VER_2024,
  INV_2024, VER_2023, INV_2023, e que nenhuma edição do PAS está no catálogo

## 2. Coleta

- [x] 2.1 Aceitar links de lista com aspas duplas, simples ou sem aspas, e verificar
  em teste, com o `listao.html` do Inverno 2025 como fixture nova (ISO-8859-1, sem
  aspas), que 83 listas são descobertas, e que a fixture do Inverno 2026 continua
  dando 84
- [x] 2.2 Fazer `coletar` sem `--edicao` percorrer o catálogo, relatando cada edição
  e seguindo para as demais quando o índice de uma falha, e verificar em teste com
  `fetch` falso que uma edição indisponível é relatada, as outras são coletadas e o
  código de saída é de erro
- [x] 2.3 Fazer a coleta real das seis edições novas e verificar as quantidades de PDFs
  no cache: 80, 86, 76, 89, 83 e 90
- [x] 2.4 Atualizar o README (coleta de todas as edições e `--edicao` para uma só) e
  verificar que os comandos documentados rodam exatamente como escritos

## 3. Extração

- [x] 3.1 Aceitar o marcador de empate colado ao escore final e verificar em teste
  unitário com a linha literal (`265.8*`) que o escore final é 265.8, o empate fica
  marcado e a classificação é 7
- [x] 3.2 Aceitar `Ap.Univ` como origem da vaga, mapeada para `universal`, e
  verificar em teste unitário que `Ap.Univ-3**<-Ap.Univ` dá aprovado, 3ª opção, cota
  universal e origem universal, e que uma origem desconhecida continua sendo erro
- [x] 3.3 Fazer `extrair` sem `--edicao` percorrer o catálogo, com uma transação por
  edição, relatando edições sem cache e edições que falham, e verificar em teste que
  a falha de uma edição deixa intactos os dados já gravados dela e das demais
- [x] 3.4 Adicionar testes de regressão por edição (registros, inscrições, cursos,
  empates, aprovados, lista de espera e cota de origem), que só rodam com o cache
  daquela edição completo, e verificar que todos passam sobre o cache real, inclusive
  o total de 152.106 registros
- [x] 3.5 Atualizar o README (extração de todas as edições) e verificar que o comando
  documentado roda exatamente como escrito

## 4. Busca

- [x] 4.1 Guardar no índice as edições de cada nome e aplicar o filtro de edição antes
  da pontuação e do limite, e verificar em teste que uma consulta com mais acertos
  que o limite nas edições juntas devolve, com filtro, apenas acertos da edição e
  até o limite
- [x] 4.2 Recusar edição não carregada com motivo e verificar em teste
- [x] 4.3 Ordenar candidatos com a mesma nota da edição mais recente para a mais antiga
  (no mesmo ano, Verão antes de Inverno) e filtrar a expansão pela edição, e verificar
  em teste com um nome presente em três edições
- [x] 4.4 Verificar com o banco real das sete edições que uma busca sem filtro responde
  em menos de 300 ms

## 5. Página e API local

- [x] 5.1 Fazer `/api/status` devolver as edições carregadas na ordem do catálogo, com
  código, título e quantidade de inscrições, e `/api/busca` aceitar `edicao` e incluir
  o título da edição em cada candidato, e verificar em `test_servidor.py`
- [x] 5.2 Ajustar o texto da situação para a origem universal ("vaga não preenchida da
  concorrência universal") mantendo "vaga remanejada da cota X" para as cotas, e
  verificar em teste
- [x] 5.3 Adicionar à página o seletor ("Todas as edições" por padrão, depois as
  edições carregadas com suas inscrições), refazendo a busca ao trocar a edição,
  exibir o título da edição no bloco e informar quantas edições estão carregadas, e
  verificar no navegador com o banco real
- [x] 5.4 Atualizar o README (consulta com seletor de edição) e verificar a descrição
  contra a página em execução

## 6. Verificação integrada

- [x] 6.1 A partir de um diretório de dados vazio, rodar `coletar`, `extrair` e
  `servir` conforme o README e verificar na página que um nome presente em várias
  edições aparece em um bloco por edição, na ordem da mais recente, e que o seletor
  restringe os resultados
