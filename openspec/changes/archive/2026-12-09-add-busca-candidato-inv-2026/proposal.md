# Proposal

## Why

A UEM publica os resultados do vestibular apenas como PDFs separados por curso: no
Inverno 2026 são 84 arquivos e 605 páginas. Para saber onde um candidato ficou é
preciso adivinhar o curso e abrir o PDF certo, e a busca do leitor de PDF só casa
texto exato — um acento errado ou um "Souza" no lugar de "Sousa" não encontra nada.

Esta change entrega uma ferramenta local que responde "onde esse candidato ficou?"
a partir do nome digitado de forma aproximada, cobrindo uma única edição
(Inverno 2026) de ponta a ponta.

## What Changes

- Coleta das 84 listas de curso do Inverno 2026 a partir das páginas de índice
  publicadas, com cache local dos PDFs para que o reprocessamento não dependa da rede.
- Extração das 25.974 linhas de candidato em registros estruturados, incluindo a
  decomposição da situação (resultado, opção, cota, cota de origem) e do nome do
  curso (nome, turno, campus).
- Busca por nome tolerante a acentuação, erros de digitação e nome parcial.
- Página local que agrupa os resultados por candidato, identificando cada um pelo
  número de inscrição.

Fora de escopo nesta change:

- As outras edições (Verão, demais anos de Inverno) e o PAS, cujo PDF tem outro
  formato de colunas. A modelagem deve acomodá-las, mas nada delas é implementado aqui.
- Qualquer forma de publicação ou acesso remoto. A ferramenta roda apenas na máquina
  do usuário.

## Capabilities

### New Capabilities

- `coleta-pdfs`: descoberta das listas publicadas de uma edição a partir das páginas
  de índice da CVU e manutenção de um cache local dos PDFs, de forma idempotente.
- `extracao-resultados`: conversão do texto dos PDFs em registros estruturados de
  candidato, curso e edição, com a gramática da coluna de situação.
- `busca-candidato`: localização de candidatos por nome aproximado, com normalização,
  pontuação e ordenação dos acertos.
- `pagina-consulta`: a interface local de consulta, incluindo o agrupamento dos
  resultados por candidato e o que cada resultado exibe.

### Modified Capabilities

Nenhuma. O projeto ainda não tem specs.

## Impact

- **Código**: projeto novo, hoje vazio. Toda a estrutura é criada por esta change.
- **Dependências**: `pdftotext` (poppler, já presente no sistema) para extrair o texto
  dos PDFs; `rapidfuzz` para a comparação de nomes; `sqlite3` da biblioteca padrão
  para o armazenamento.
- **Dados**: um arquivo SQLite local e um diretório de cache de PDFs (~3,8 MB para
  esta edição), ambos reconstrutíveis e fora do controle de versão.
- **Privacidade**: os dados são públicos, mas um índice buscável por nome concentra o
  que hoje está disperso em 84 PDFs. A ferramenta é local por decisão de projeto, e
  nada nesta change expõe a busca em rede.
