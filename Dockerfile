# Base image ramping
FROM python:3.12-slim

# Metadata
LABEL maintainer="Kiki Irfansyah"
LABEL description="Scraper harga emas Indonesia (logam-mulia-api)"

# Non-root user untuk keamanan
RUN useradd -m -u 1000 scraper

WORKDIR /app

# Install dependency dulu (biar layer ini ke-cache selama requirements tak berubah)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy script
COPY scrape_emas.py .

# Folder output di dalam container (nanti di-mount ke host)
RUN mkdir -p /app/output && chown -R scraper:scraper /app

USER scraper

# Simpan hasil ke /app/output supaya rapi saat di-mount
WORKDIR /app/output

# Default: tampilkan daftar sumber. Bisa dioverride saat docker run.
ENTRYPOINT ["python", "/app/scrape_emas.py"]
CMD ["--list"]
