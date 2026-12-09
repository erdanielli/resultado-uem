# Design

## Context

Ver `proposal.md` — Why para a motivação, e as specs delta em `specs/` para os
requisitos.

O modelo de dados (`edicao -> curso -> resultado`) e a busca já foram desenhados para
várias edições: o índice varre `DISTINCT nome_norm` de todo o banco e o agrupamento
é por `(edicao, inscricao)`. O que impede as edições antigas de entrar está nas
pontas da pipeline e foi medido antes deste documento, com as seis edições baixadas
por completo para uma área temporária:

```
  edição    listas  código  índice (listao.html)
  INV_2023    80    LG049   ISO-8859-1, href=LG049021.pdf  (sem aspas)
  VER_2023    86    LG050   idem
  INV_2024    76    LG052   idem
  VER_2024    89    LG054   idem
  INV_2025    83    LG058   idem
  VER_2025    90    LG061   idem
  INV_2026    84    LG062   UTF-8, href="LG062021.pdf"
```

Edições anteriores a 2023 e o Verão 2026 respondem 404 no mesmo endereço.

**Coleta**: a regex de links exige aspas, então nenhuma lista de 2023 a 2025 é
descoberta.

**Extração**: rodando o interpretador atual sobre as 504 listas novas, a falha alta
parou em 4 das 6 edições. Uma varredura linha a linha, que não para no primeiro
erro, encontrou só 5 linhas não reconhecidas em cerca de 126 mil:

```
  INV_2023, 2 linhas:     ...  154.8   111.0   265.8*      7   L.Espera 1a. Op. (Univ)
                                                    ^ empate colado ao escore
  VER_2023, INV_2025,     ...  Ap.Univ-3**<-Ap.Univ
  VER_2025, 1 linha cada:                    ^ origem "Ap.Univ", não "Ct.*"
```

Com as duas variantes aceitas (aplicadas só no script de medição), as sete edições
extraem por completo: 152.106 registros, 40.459 nomes distintos. As contagens por
edição estão nos cenários de `extracao-resultados`.

**Busca**: sobre os 40.459 nomes, a busca sem filtro mediu 30–35 ms.

**Página**: `/api/status` escolhe uma edição com `LIMIT 1`, o bloco exibe o código
`INV_2025` e a ordem entre edições é alfabética (`INV_2023 < ... < VER_2023`).

## Goals / Non-Goals

**Goals:**

- Trazer as seis edições sem mudar o modelo de dados nem o algoritmo de pontuação.
- Manter a falha alta: as variantes novas são aceitas por nome, e não afrouxando a
  regex de um jeito que passaria a aceitar coisas que não deveria.

**Non-Goals:**

- Descobrir edições automaticamente no site.
- Qualquer mudança no PAS ou nas edições anteriores a 2023.

## Decisions

### Catálogo explícito em vez de sondar o site

`config.py` passa a ter a lista das sete edições. `coletar` e `extrair` sem
`--edicao` percorrem essa lista; com `--edicao`, processam só a indicada, como hoje.

*Alternativa considerada*: sondar `INV_<ano>`/`VER_<ano>` de 2023 até o ano seguinte
ao atual. Evita editar a lista quando sai uma edição nova, mas confunde "ainda não
publicada" (404) com falha de rede, e transforma uma edição futura num erro ou num
silêncio. Uma linha a mais duas vezes por ano é mais barata que essa ambiguidade.

### Ordem cronológica pela edição, não pelo código

A ordem é `(ano, INV antes de VER)`: o Inverno acontece no meio do ano e o Verão no
fim (`INV_2023 < VER_2023 < INV_2024 ...`). A ordem pelo prefixo `LGnnn` dá o mesmo
resultado nas sete edições, mas depende de um número interno da CVU que pula valores
(049, 050, 052, 054, 058, 061, 062) e não está no banco. O catálogo define essa ordem,
que vale para a busca, para o seletor e para `/api/status`.

### Links de lista: aspas opcionais

A regex passa a aceitar `href="X.pdf"`, `href='X.pdf'` e `href=X.pdf`. O HTML
continua sendo decodificado com `errors="replace"`: os nomes de arquivo são ASCII,
então a codificação ISO-8859-1 dos índices antigos não afeta a descoberta.

### As duas variantes de extração

- **Empate colado**: `(?:\s+(\*))?` vira `(?:\s*(\*))?`. O escore final continua
  exigindo o formato `\d+\.\d`, então o `*` só pode ser o marcador.
- **Origem `Ap.Univ`**: a legenda do PDF (`** Aproveitamento de vagas conforme a
  Portaria 001/2021-DAA`) e o curso 233 do INV 2025 mostram o significado: as 3ª
  opções preencheram as sobras de cada cota, e `<-Ap.Univ` é a sobra da própria
  concorrência universal. A origem passa a aceitar `Ap.Univ` mapeado para
  `universal`, como uma forma enumerada. Qualquer outra origem continua sendo erro.

*Alternativa considerada*: tornar `cota_origem` texto livre. Rejeitada porque a
gramática fechada é justamente o que detectou essa variante.

### Filtro de edição antes do limite

O `Indice` passa a guardar, para cada nome, o conjunto de edições em que ele aparece,
e `buscar(consulta, edicao=None)` descarta os nomes que não estão na edição antes de
pontuar. A expansão em candidatos (`expandir`) recebe a mesma edição e filtra no SQL.

```
  errado:  pontua 40 mil nomes --> top 20 --> filtra edição   (perde acertos)
  certo:   filtra edição --> pontua --> top 20
```

*Alternativa considerada*: um `Indice` por edição. Funciona, mas multiplica o
vocabulário em memória e ainda exigiria um índice global para "Todas as edições".

### Ordenação entre edições

A busca ordena pela nota do nome. Como todas as inscrições com o mesmo `nome_norm`
têm a mesma nota, o desempate entre elas é a edição, da mais recente para a mais
antiga, e depois a inscrição. Isso troca o `ORDER BY e.codigo` atual, alfabético,
pela ordem do catálogo.

### API local

- `/api/status` passa a devolver as edições carregadas, já na ordem do catálogo, cada
  uma com código, título e quantidade de inscrições distintas.
- `/api/busca?q=...&edicao=INV_2024`: `edicao` é opcional; ausente ou vazio significa
  todas as edições.
- Cada candidato devolvido traz também o título da edição.

A página é a única consumidora dessas rotas, então a mudança de formato não precisa
de compatibilidade.

### Texto do aproveitamento de vaga

`situacao_texto` distingue as origens: uma cota continua como "vaga remanejada da
cota X", e `universal` vira "vaga não preenchida da concorrência universal". Assim a
concorrência universal não é descrita como cota.

## Risks / Trade-offs

**Contagens medidas fora do código final** → As contagens vieram de um script de
medição com as duas correções aplicadas por fora. Mitigação: os testes de regressão
rodam o código real contra o cache completo e precisam reproduzir exatamente essas
contagens; se não reproduzirem, o defeito está na implementação, não na spec.

**Testes de contagem dependem do cache** → Os testes de contagem só rodam com as
edições coletadas, como já acontece com o Inverno 2026. Mitigação: as variantes novas
também ganham testes unitários com a linha literal, que rodam sem cache.

**Cache e banco maiores** → Cerca de 23 MB de PDFs e um banco seis vezes maior. A
busca segue em 30–35 ms e a subida do servidor carrega 40 mil nomes. Fica bem dentro
do interativo, e o FTS5 continua sendo o caminho registrado se um dia não estiver.

**Mais acertos por consulta** → Com 13.372 nomes em mais de uma edição, uma consulta
sem filtro pode trazer vários blocos do mesmo nome. Mitigação: o seletor, e a ordem
da edição mais recente para a mais antiga.

**Edição nova publicada** → Não entra sozinha. Mitigação: adicionar uma linha ao
catálogo, coletar e medir; a falha alta sinaliza um formato novo.

## Migration Plan

Basta rodar `coletar` e depois `extrair`. Como a extração é por edição e atômica, o
Inverno 2026 já gravado é substituído por ele mesmo. Para voltar atrás, basta
reverter o código; as edições extras no banco não atrapalham a versão anterior além
do status, e podem ser apagadas recriando o banco.
