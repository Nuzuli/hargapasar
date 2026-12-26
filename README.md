# hargapasar

Baca dan cari harga pasar dari file JSON/CSV milikmu sendiri, langsung dari terminal. Tanpa dependensi, jalan offline.

**Harga tidak pernah dikarang.** Semua angka berasal dari file yang kamu berikan — catat harga dari pasar langgananmu, lalu cari dan bandingkan dengan cepat. File `harga-contoh.json` hanya contoh format dengan data fiktif, bukan harga pasar sebenarnya.

## Pasang

```
pip install hargapasar
```

## Pakai

```
hargapasar harga.json            # tampilkan semua
hargapasar harga.csv beras       # cari nama barang
hargapasar harga.json --maks 20000 --urut harga
hargapasar harga.json --json     # keluaran JSON
```

Contoh keluaran:

```
Beras: Rp12.500/kg  (Pasar Contoh — data fiktif · 2026-01-01)

1 item · termurah Beras Rp12.500 · termahal Beras Rp12.500
```

## Format file

JSON, daftar item:

```json
[
  {"nama": "Beras", "harga": 12500, "satuan": "kg", "pasar": "Pasar A", "tanggal": "2026-01-01"}
]
```

JSON ringkas juga bisa: `{"beras": 12500, "gula": 17000}`

CSV dengan kolom `nama` dan `harga` (kolom `satuan`, `pasar`, `tanggal` opsional):

```
nama,harga,satuan,pasar,tanggal
Beras,Rp12.500,kg,Pasar A,2026-01-01
```

Harga boleh ditulis `12500`, `12.500`, atau `Rp12.500`.

## Lisensi

MIT
