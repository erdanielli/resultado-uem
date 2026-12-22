# Spec Delta

## REMOVED Requirements

### Requirement: Imagem sem dados

**Reason**: O requisito não dependia do Fly e continua valendo no contêiner local.

**Migration**: `conteiner-local`, requisito "Imagem sem dados".

### Requirement: Seed do cache

**Reason**: Não há mais volume remoto para semear.

**Migration**: O contêiner monta a pasta `dados/` da máquina, que já tem o cache.

### Requirement: Volume vazio não coleta

**Reason**: O requisito não dependia do Fly e continua valendo no contêiner local.

**Migration**: `conteiner-local`, requisito "Diretório vazio não coleta".

### Requirement: Coleta das edições faltantes no boot

**Reason**: O requisito não dependia do Fly e continua valendo no contêiner local.

**Migration**: `conteiner-local`, requisito "Coleta das edições faltantes ao subir".

### Requirement: Reextração por versão

**Reason**: O requisito não dependia do Fly e continua valendo no contêiner local.

**Migration**: `conteiner-local`, requisito "Reextração por versão".

### Requirement: Banco antigo preservado em falha

**Reason**: O requisito não dependia do Fly e continua valendo no contêiner local.

**Migration**: `conteiner-local`, requisito "Banco antigo preservado em falha".

### Requirement: Acesso público explícito

**Reason**: A página deixa de ser publicada na internet.

**Migration**: `conteiner-local`, requisito "Contêiner atende só a própria máquina".

### Requirement: Deploy contínuo a partir da main

**Reason**: Não há mais para onde publicar.

**Migration**: Os testes continuam rodando a cada push na `main`, sem deploy.
