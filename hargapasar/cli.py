"""hargapasar — baca dan cari harga pasar dari file JSON/CSV milik pengguna.

Harga tidak pernah dikarang: semua angka berasal dari file yang diberikan
pengguna. Tanpa file, tidak ada harga yang ditampilkan.
"""

import argparse
import csv
import json
import sys
from pathlib import Path


class HargaError(Exception):
    """Kesalahan data harga yang bisa dijelaskan ke pengguna."""


def parse_harga(nilai):
    """Ubah nilai harga (angka atau teks seperti 'Rp12.500') menjadi float."""
    if isinstance(nilai, bool):
        raise HargaError(f"harga tidak valid: {nilai!r}")
    if isinstance(nilai, (int, float)):
        harga = float(nilai)
    elif isinstance(nilai, str):
        teks = nilai.strip().lower().replace("rp", "").replace(" ", "")
        if not teks:
            raise HargaError("harga kosong")
        # Format Indonesia: titik = pemisah ribuan, koma = desimal.
        if "," in teks:
            teks = teks.replace(".", "").replace(",", ".")
        elif teks.count(".") >= 1 and all(
            len(bagian) == 3 for bagian in teks.split(".")[1:]
        ):
            teks = teks.replace(".", "")
        try:
            harga = float(teks)
        except ValueError:
            raise HargaError(f"harga tidak valid: {nilai!r}") from None
    else:
        raise HargaError(f"harga tidak valid: {nilai!r}")
    if harga < 0:
        raise HargaError(f"harga tidak boleh negatif: {nilai!r}")
    return harga


def _normalisasi(baris, sumber):
    if not isinstance(baris, dict):
        raise HargaError(f"{sumber}: setiap item harus berupa objek/kolom")
    nama = str(baris.get("nama", "")).strip()
    if not nama:
        raise HargaError(f"{sumber}: ada item tanpa nama")
    if "harga" not in baris or baris["harga"] in (None, ""):
        raise HargaError(f"{sumber}: item {nama!r} tanpa harga")
    return {
        "nama": nama,
        "harga": parse_harga(baris["harga"]),
        "satuan": str(baris.get("satuan", "") or "").strip(),
        "pasar": str(baris.get("pasar", "") or "").strip(),
        "tanggal": str(baris.get("tanggal", "") or "").strip(),
    }


def baca_json(teks):
    try:
        data = json.loads(teks)
    except json.JSONDecodeError as e:
        raise HargaError(f"JSON tidak valid: {e}") from None
    if isinstance(data, dict) and "harga" in data and isinstance(data["harga"], list):
        data = data["harga"]
    if isinstance(data, dict):
        # Bentuk ringkas: {"beras": 12500, "gula": 17000}
        data = [{"nama": nama, "harga": harga} for nama, harga in data.items()]
    if not isinstance(data, list):
        raise HargaError("JSON harus berupa daftar item harga")
    return [_normalisasi(item, "JSON") for item in data]


def baca_csv(teks):
    pembaca = csv.DictReader(teks.splitlines())
    if not pembaca.fieldnames:
        raise HargaError("CSV kosong")
    kolom = {k.strip().lower(): k for k in pembaca.fieldnames if k}
    if "nama" not in kolom or "harga" not in kolom:
        raise HargaError("CSV harus punya kolom 'nama' dan 'harga'")
    hasil = []
    for baris in pembaca:
        if not any((v or "").strip() for v in baris.values()):
            continue
        item = {k: baris.get(kolom[k], "") for k in kolom}
        hasil.append(_normalisasi(item, "CSV"))
    return hasil


def baca_file(path):
    p = Path(path)
    if not p.is_file():
        raise HargaError(f"file tidak ditemukan: {path}")
    teks = p.read_text(encoding="utf-8-sig")
    akhiran = p.suffix.lower()
    if akhiran == ".json":
        return baca_json(teks)
    if akhiran == ".csv":
        return baca_csv(teks)
    # Tanpa akhiran yang dikenal: coba JSON dulu, lalu CSV.
    try:
        return baca_json(teks)
    except HargaError:
        return baca_csv(teks)


def format_rupiah(harga):
    if harga == int(harga):
        teks = f"{int(harga):,}".replace(",", ".")
    else:
        teks = f"{harga:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"Rp{teks}"


def saring(items, kata=None, maks=None):
    hasil = items
    if kata:
        kata = kata.lower()
        hasil = [i for i in hasil if kata in i["nama"].lower()]
    if maks is not None:
        hasil = [i for i in hasil if i["harga"] <= maks]
    return hasil


def tampil(items):
    baris = []
    for i in items:
        satuan = f"/{i['satuan']}" if i["satuan"] else ""
        keterangan = " · ".join(x for x in (i["pasar"], i["tanggal"]) if x)
        akhir = f"  ({keterangan})" if keterangan else ""
        baris.append(f"{i['nama']}: {format_rupiah(i['harga'])}{satuan}{akhir}")
    if items:
        termurah = min(items, key=lambda i: i["harga"])
        termahal = max(items, key=lambda i: i["harga"])
        baris.append("")
        baris.append(
            f"{len(items)} item · termurah {termurah['nama']} "
            f"{format_rupiah(termurah['harga'])} · termahal {termahal['nama']} "
            f"{format_rupiah(termahal['harga'])}"
        )
    return "\n".join(baris)


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="hargapasar",
        description="Baca dan cari harga pasar dari file JSON/CSV milikmu sendiri. "
        "Harga tidak dikarang; semua dari file yang kamu berikan.",
    )
    parser.add_argument("file", help="file harga .json atau .csv")
    parser.add_argument(
        "kata", nargs="?", help="cari nama barang (sebagian kata juga bisa)"
    )
    parser.add_argument(
        "--maks", type=float, metavar="HARGA",
        help="hanya tampilkan harga sampai sebesar ini",
    )
    parser.add_argument(
        "--urut", choices=["nama", "harga"], default="nama",
        help="urutkan menurut nama (bawaan) atau harga termurah",
    )
    parser.add_argument("--json", action="store_true", help="keluaran JSON")
    args = parser.parse_args(argv)

    try:
        items = baca_file(args.file)
    except HargaError as e:
        print(f"hargapasar: {e}", file=sys.stderr)
        return 1
    items = saring(items, args.kata, args.maks)
    items.sort(key=lambda i: i["harga"] if args.urut == "harga" else i["nama"].lower())

    if args.json:
        print(json.dumps(items, ensure_ascii=False, indent=2))
    elif items:
        print(tampil(items))
    else:
        print("Tidak ada item yang cocok.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
