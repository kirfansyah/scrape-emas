"""
Scraper Harga Emas Indonesia
=============================
Pakai logam-mulia-api (Cloudflare Worker) -> JSON konsisten, gratis, open source.
Repo: https://github.com/iamutaki/logam-mulia-api

Cara pakai:
  python scrape_emas.py                       # default: logammulia
  python scrape_emas.py --source galeri24     # sumber lain
  python scrape_emas.py --source logammulia --save   # simpan JSON + CSV
  python scrape_emas.py --list                # lihat daftar sumber
  python scrape_emas.py --source galeri24 --type ANTAM   # filter tipe

Butuh: requests  ->  pip install requests
"""

import argparse
import csv
import json
import sys
from datetime import datetime

import requests

BASE_URL = "https://logam-mulia-api.iamutaki.workers.dev"

# sumber yang tersedia (per dokumentasi repo)
SUMBER = [
    "anekalogam", "hargaemas-org", "lakuemas", "sakumas", "kursdolar",
    "cermati", "indogold", "hargaemas-net", "hargaemas-com", "treasury",
    "logammulia", "emasku", "hartadinataabadi", "galeri24", "sampoernagold",
    "bankbsi", "brankaslm", "pegadaian",
]


def ambil_harga(source: str, material_type: str = None, refresh: bool = False):
    """Ambil harga terbaru dari API. Return list of dict."""
    url = f"{BASE_URL}/api/prices/{source}"
    params = {}
    if refresh:
        params["refresh"] = "true"

    headers = {"User-Agent": "gold-scraper/2.0"}
    try:
        resp = requests.get(url, params=params, headers=headers, timeout=20)
        resp.raise_for_status()
        payload = resp.json()
    except requests.RequestException as e:
        print(f"[!] Gagal ambil dari API: {e}", file=sys.stderr)
        return []
    except ValueError:
        print("[!] Respons bukan JSON valid.", file=sys.stderr)
        return []

    if not payload.get("success", False):
        print(f"[!] API mengembalikan success=false untuk '{source}'.")
        return []

    data = payload.get("data", [])

    # filter opsional berdasarkan materialType (ANTAM, UBS, GALERI 24, dst)
    if material_type:
        mt = material_type.upper()
        data = [d for d in data if mt in str(d.get("materialType", "")).upper()]

    return data


def rupiah(n):
    try:
        return f"Rp{int(n):,}".replace(",", ".")
    except (ValueError, TypeError):
        return str(n)


def tampilkan(data, source):
    if not data:
        print("Tidak ada data.")
        return
    print(f"\n{'='*62}")
    print(f"  HARGA EMAS - {source.upper()}  |  {datetime.now():%d-%m-%Y %H:%M WIB}")
    print(f"{'='*62}")
    print(f"  {'Tipe':<12}{'Berat':>8}   {'Jual':>16}   {'Buyback':>16}")
    print(f"  {'-'*58}")
    for d in data:
        tipe = str(d.get("materialType", "-"))[:12]
        berat = f"{d.get('weight', '-')}{d.get('weightUnit', '')}"
        jual = rupiah(d.get("sellPrice", "-"))
        beli = rupiah(d.get("buybackPrice", "-")) if d.get("buybackPrice") else "-"
        print(f"  {tipe:<12}{berat:>8}   {jual:>16}   {beli:>16}")
    print(f"{'='*62}")
    tgl = data[0].get("recordedDate", "-")
    print(f"  Tanggal rekam: {tgl}  |  Total: {len(data)} item\n")


def simpan(data, source):
    stamp = datetime.now().strftime("%Y%m%d_%H%M")
    prefix = f"emas_{source}_{stamp}"

    with open(f"{prefix}.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"[+] Tersimpan: {prefix}.json")

    if data:
        keys = list(data[0].keys())
        with open(f"{prefix}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=keys)
            w.writeheader()
            w.writerows(data)
        print(f"[+] Tersimpan: {prefix}.csv")


def main():
    p = argparse.ArgumentParser(description="Scraper harga emas Indonesia")
    p.add_argument("--source", default="logammulia", help="sumber (lihat --list)")
    p.add_argument("--type", dest="mtype", default=None,
                   help="filter materialType: ANTAM / UBS / GALERI 24")
    p.add_argument("--refresh", action="store_true", help="lewati cache harian")
    p.add_argument("--save", action="store_true", help="simpan JSON + CSV")
    p.add_argument("--list", action="store_true", help="tampilkan daftar sumber")
    args = p.parse_args()

    if args.list:
        print("Sumber tersedia:")
        for s in SUMBER:
            print(f"  - {s}")
        return

    if args.source not in SUMBER:
        print(f"[!] Sumber '{args.source}' tidak dikenal. Pakai --list untuk lihat pilihan.")
        return

    print(f"[i] Mengambil harga emas dari '{args.source}'...")
    data = ambil_harga(args.source, material_type=args.mtype, refresh=args.refresh)
    tampilkan(data, args.source)

    if args.save and data:
        simpan(data, args.source)


if __name__ == "__main__":
    main()
