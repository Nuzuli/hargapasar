import pytest

from hargapasar.cli import (
    HargaError,
    baca_csv,
    baca_json,
    format_rupiah,
    parse_harga,
    saring,
    tampil,
)


def test_parse_harga_format_indonesia():
    assert parse_harga(12500) == 12500
    assert parse_harga("Rp12.500") == 12500
    assert parse_harga("17.000,50") == 17000.50
    with pytest.raises(HargaError):
        parse_harga("gratis")
    with pytest.raises(HargaError):
        parse_harga(-100)


def test_baca_json_daftar_dan_ringkas():
    daftar = baca_json('[{"nama": "Beras", "harga": 12500, "satuan": "kg"}]')
    assert daftar[0]["nama"] == "Beras"
    assert daftar[0]["harga"] == 12500
    ringkas = baca_json('{"gula": 17000}')
    assert ringkas[0] == {
        "nama": "gula", "harga": 17000.0, "satuan": "", "pasar": "", "tanggal": "",
    }
    with pytest.raises(HargaError):
        baca_json('[{"nama": "Beras"}]')


def test_baca_csv():
    items = baca_csv("nama,harga,satuan,pasar\nBeras,Rp12.500,kg,Pasar A\nGula,17000,kg,\n")
    assert [i["nama"] for i in items] == ["Beras", "Gula"]
    assert items[0]["harga"] == 12500
    with pytest.raises(HargaError):
        baca_csv("barang,berapa\nBeras,12500\n")


def test_saring_dan_tampil():
    items = baca_json(
        '[{"nama": "Beras premium", "harga": 15000, "satuan": "kg"},'
        ' {"nama": "Gula pasir", "harga": 17000, "satuan": "kg"}]'
    )
    assert [i["nama"] for i in saring(items, "beras")] == ["Beras premium"]
    assert [i["nama"] for i in saring(items, maks=16000)] == ["Beras premium"]
    teks = tampil(items)
    assert "Rp15.000/kg" in teks
    assert "2 item" in teks
    assert format_rupiah(12500) == "Rp12.500"
