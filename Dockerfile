FROM python:3.12-slim-bookworm

RUN apt-get update \
    && apt-get install -y --no-install-recommends poppler-utils \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY pyproject.toml README.md ./
COPY resultado_uem ./resultado_uem
RUN pip install --no-cache-dir .

# dados (cache de PDFs e banco) vivem na pasta montada, nunca na imagem
ENV RESULTADO_UEM_DADOS=/dados
EXPOSE 8080

# ';' de propósito: falha na preparação não impede a página de subir.
# 0.0.0.0 é intencional: quem limita o acesso é a publicação da porta (ver README).
CMD ["sh", "-c", "python -m resultado_uem preparar; exec python -m resultado_uem servir --host 0.0.0.0 --porta 8080"]
