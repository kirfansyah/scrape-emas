# Emas Scraper - Docker

Scraper harga emas Indonesia (logam-mulia-api), jalan sekali via `docker run`.

## Build

```bash
docker build -t emas-scraper .
```

## Jalankan

Lihat daftar sumber:
```bash
docker run --rm emas-scraper --list
```

Ambil harga (tampil di terminal):
```bash
docker run --rm emas-scraper --source logammulia
```

Ambil harga + simpan JSON/CSV ke folder saat ini:

Windows PowerShell:
```powershell
docker run --rm -v ${PWD}:/app/output emas-scraper --source galeri24 --type ANTAM --save
```

Windows CMD:
```cmd
docker run --rm -v %cd%:/app/output emas-scraper --source galeri24 --save
```

Linux/Mac:
```bash
docker run --rm -v "$(pwd)":/app/output emas-scraper --source pegadaian --save
```

## Argumen

- `--source NAMA`   sumber data (lihat `--list`)
- `--type ANTAM`    filter materialType (ANTAM / UBS / GALERI 24)
- `--refresh`       lewati cache harian
- `--save`          simpan JSON + CSV
- `--list`          daftar sumber

> Catatan: `--rm` menghapus container setelah selesai. `-v` mount folder host
> ke /app/output supaya file hasil `--save` muncul di komputermu.
