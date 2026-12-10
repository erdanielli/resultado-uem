# Spec Delta

## ADDED Requirements

### Requirement: Não indexação por buscadores

O servidor DEVE pedir aos buscadores que não indexem nem rastreiem a página: DEVE
publicar um `robots.txt` que proíbe o rastreamento de todo o site e DEVE marcar todas
as respostas com `X-Robots-Tag: noindex, nofollow`. Isso vale também fora da
hospedagem.

#### Scenario: robots.txt

- **WHEN** um cliente pede `/robots.txt`
- **THEN** recebe `text/plain` com `User-agent: *` e `Disallow: /`

#### Scenario: Cabeçalho nas respostas

- **WHEN** um cliente pede a página, um arquivo estático ou uma rota da API
- **THEN** a resposta traz o cabeçalho `X-Robots-Tag: noindex, nofollow`

#### Scenario: Rota inexistente

- **WHEN** um cliente pede uma rota que não existe
- **THEN** a resposta de erro também traz o cabeçalho `X-Robots-Tag`
