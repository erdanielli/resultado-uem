# Tasks

Os números citados nas verificações foram medidos sobre a edição completa do Inverno
2026 e estão registrados em `design.md` — Context. Eles são o critério de regressão da
extração.

## 1. Estrutura do projeto

- [x] 1.1 Criar a estrutura do projeto Python (pacote, ponto de entrada, configuração
  de testes) e verificar que a suíte de testes vazia executa com sucesso
- [x] 1.2 Declarar as dependências (`rapidfuzz`) e registrar o requisito externo
  `pdftotext`, verificando que uma checagem de ambiente falha com mensagem clara
  quando o `pdftotext` não está no PATH
- [x] 1.3 Definir o diretório de cache de PDFs e o caminho do banco SQLite, e
  adicioná-los ao `.gitignore`, verificando que `git status` fica limpo depois de uma
  execução que os cria

## 2. Coleta dos PDFs

- [x] 2.1 Implementar a descoberta das listas de uma edição a partir da página de
  índice e verificar, em teste com a página do Inverno 2026 como fixture, que 84
  listas são descobertas
- [x] 2.2 Implementar o download com cache local por edição e verificar em teste que a
  segunda execução não emite nenhuma requisição
- [x] 2.3 Tratar falha por lista individual sem gravar arquivo truncado e verificar em
  teste que uma resposta inválida deixa as demais listas coletadas e é relatada ao final
- [x] 2.4 Fazer a coleta real do Inverno 2026 e verificar que o cache contém 84 PDFs e
  cerca de 3,8 MB
- [x] 2.5 Documentar o comando de coleta no README e verificar que o comando
  documentado roda exatamente como escrito

## 3. Extração dos resultados

- [x] 3.1 Definir o esquema SQLite de edição, curso e resultado conforme
  `design.md` — Modelo de dados, e verificar que a criação do banco vazio e uma
  consulta a cada tabela funcionam
- [x] 3.2 Implementar a leitura do cabeçalho do curso (código, nome, turno, campus,
  vagas por cota) e verificar em teste os três casos difíceis registrados na spec:
  turno composto (`Vespertino e Noturno`), campus com espaço (`Cidade Gaúcha`) e nome
  de curso que contém hífen
- [x] 3.3 Implementar a leitura da linha de candidato, **tratando a coluna de empate
  sem título entre escore final e classificação**, e verificar em teste que uma linha
  com `*` produz empate marcado, classificação correta e situação sem o marcador
- [x] 3.4 Implementar a decomposição da situação em resultado, opção, cota e cota de
  origem, preservando o texto original, e verificar em teste os quatro casos da spec:
  `Ap.Univ-1`, `Ct.Soc.Neg-2`, `L.Espera 3a. Op. (Ct.PcD)` e `Ap.Univ-1**<-Ct.PcD`
- [x] 3.5 Fazer a extração interromper com erro identificando arquivo e linha quando
  uma linha de candidato ou uma situação não é reconhecida, e verificar em teste que
  uma linha corrompida levanta erro em vez de ser descartada
- [x] 3.6 Tornar a extração repetível sobre a mesma edição e verificar em teste que
  duas execuções consecutivas resultam na mesma contagem, sem duplicatas
- [x] 3.7 Adicionar o teste de regressão da edição completa e verificar que ele
  confirma 25.974 resultados, 10.570 inscrições, 10.562 nomes, 84 cursos, 23 empates,
  1.114 aprovados, 24.860 em lista de espera e 55 vagas remanejadas
- [x] 3.8 Documentar o comando de extração no README e verificar que o comando
  documentado roda exatamente como escrito

## 4. Busca por nome

- [x] 4.1 Implementar a normalização de nome (remoção de acentos, maiúsculas, colapso
  de espaços) e verificar em teste que `Ana Beatriz Gonçalves` e `ana beatriz
  goncalves` produzem a mesma forma normalizada
- [x] 4.2 Implementar a pontuação por tokens conforme `design.md` — Pontuação por
  tokens, e verificar em teste que `adriana frota` classifica `ADRIANA SANTOS FROTA`
  **acima** de `RHAYRA ADRIANA OLIVEIRA BALESTRIM`, que o `WRatio` padrão empata
- [x] 4.3 Implementar a busca sobre os nomes distintos carregados em memória e
  verificar em teste que os três casos de erro de digitação da spec acertam em primeiro
  lugar: `ANA BEATRIS RANGEL GONSALVES`, `aron de oliveira de souza` e
  `adriana santso frota`
- [x] 4.4 Aplicar limiar de similaridade e limite de resultados, calibrando-os contra a
  edição real, e verificar em teste que uma consulta sem correspondência devolve lista
  vazia em vez de acertos distantes
- [x] 4.5 Recusar consulta vazia ou curta demais informando o motivo, e verificar em
  teste que nenhum resultado é devolvido nos dois casos
- [x] 4.6 Expandir cada nome encontrado para os candidatos correspondentes agrupados
  por `(edicao, inscricao)` e verificar em teste que `PEDRO HENRIQUE DE SOUZA` devolve
  três candidatos distintos, com inscrições diferentes
- [x] 4.7 Verificar que uma busca sobre os 10.562 nomes do Inverno 2026 responde em
  menos de 300 ms

## 5. Página de consulta

- [x] 5.1 Servir a página e o endpoint de busca ligados apenas à interface local, e
  verificar que uma requisição vinda de outro endereço da máquina não é atendida
- [x] 5.2 Implementar o campo de nome e a listagem dos candidatos por proximidade, e
  verificar no navegador que uma consulta com acerto exibe os candidatos em ordem
- [x] 5.3 Implementar o bloco por candidato com nome e inscrição, agrupando as opções
  de curso na ordem da opção declarada, e verificar no navegador que
  `PEDRO HENRIQUE DE SOUZA` aparece como três blocos separados
- [x] 5.4 Exibir a situação em texto legível a partir dos campos decompostos, com a
  aprovação visualmente distinta da lista de espera, e verificar no navegador que
  nenhum código abreviado como `Ap.Univ-1` aparece na tela
- [x] 5.5 Exibir curso, turno, campus, notas, escore final e classificação de cada
  opção, sinalizando empate no escore final, e verificar no navegador contra um dos 23
  candidatos com empate
- [x] 5.6 Tratar consulta sem resultados, estado inicial com a edição e a contagem de
  candidatos, e ausência de dados extraídos, verificando no navegador as três
  mensagens
- [x] 5.7 Documentar no README como subir a página e abri-la, e verificar que as
  instruções funcionam a partir de um banco recém-extraído

## 6. Verificação integrada

- [x] 6.1 Executar o percurso completo em ambiente limpo — coleta, extração e consulta
  a partir de cache e banco inexistentes — e verificar que a busca por um candidato
  conhecido do Inverno 2026 retorna seus cursos e situações corretos
- [x] 6.2 Executar `openspec validate add-busca-candidato-inv-2026` e verificar que
  passa. Não usar `--strict`: as specs deste projeto são escritas em português com
  `DEVE`, e o `--strict` só reclama da ausência das palavras `SHALL`/`MUST`, que é
  convenção de specs em inglês
