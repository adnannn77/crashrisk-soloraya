# -*- coding: utf-8 -*-
"""Smoke test semua endpoint memakai TestClient (tanpa server terpisah).

Jalankan:
    .venv/bin/python smoke_test.py
"""

from __future__ import annotations

from fastapi.testclient import TestClient

from main import app

klien = TestClient(app)
gagal: list[str] = []


def cek(nama: str, kondisi: bool, info: str = "") -> None:
    print(f"  {'OK  ' if kondisi else 'GAGAL'}  {nama}{'  -> ' + info if info else ''}")
    if not kondisi:
        gagal.append(nama)


print("\n=== GET /api/health ===")
r = klien.get("/api/health")
d = r.json()
print(" ", d)
cek("health 200", r.status_code == 200)
cek("model termuat", d["model_loaded"] is True)
cek("1.572 baris / 1.475 kombinasi",
    d["jumlah_baris_solo"] == 1572 and d["jumlah_kombinasi"] == 1475)

print("\n=== GET /api/dropdown ===")
r = klien.get("/api/dropdown")
d = r.json()
cek("dropdown 200", r.status_code == 200)
cek("7 polres", len(d["polres_list"]) == 7)
cek("51 tipe", len(d["tipe_kejadian_list"]) == 51)

print("\n=== GET /api/tahun ===")
r = klien.get("/api/tahun")
d = r.json()
print(" ", d)
cek("tahun 200", r.status_code == 200)
cek("total kejadian = 6.883", sum(x["total"] for x in d) == 6883)

print("\n=== GET /api/cluster ===")
r = klien.get("/api/cluster")
d = r.json()
cek("cluster 200", r.status_code == 200)
cek("4 cluster", len(d) == 4, f"label={[x['label_risiko'] for x in d]}")
cek("total kejadian cluster = 6.883", sum(x["total_kejadian"] for x in d) == 6883)

print("\n=== GET /api/statistik ===")
r = klien.get("/api/statistik")
d = r.json()
cek("statistik 200", r.status_code == 200)
cek("total 6.883", d["total_kejadian"] == 6883)
cek("1.475 kombinasi", d["total_kombinasi"] == 1475)
cek("per_bulan 12 entri", len(d["per_bulan"]) == 12)
cek("tren_bulanan grid penuh (2 tahun x 12)", len(d["tren_bulanan"]) == 24,
    f"{len(d['tren_bulanan'])}")
cek("heatmap 7 baris", len(d["heatmap"]) == 7)
cek("semua heatmap baris 12 kolom",
    all(len(x["nilai"]) == 12 for x in d["heatmap"]))
cek("periode_tersedia ada", len(d["periode_tersedia"]) == 2,
    str(d["periode_tersedia"]))
cek("sum per_bulan = total",
    sum(x["total"] for x in d["per_bulan"]) == d["total_kejadian"])
cek("sum per_polres = total",
    sum(x["total"] for x in d["per_polres"]) == d["total_kejadian"])

print("\n=== GET /api/statistik/polres/{nama} ===")
r = klien.get("/api/statistik/polres/sragen")
d = r.json()
cek("SRAGEN 200", r.status_code == 200)
cek("polres dinormalisasi", d["polres"] == "SRAGEN", d["polres"])
cek("per_bulan 12 entri", len(d["per_bulan"]) == 12)
r = klien.get("/api/statistik/polres/BANDAH")
cek("polres tak dikenal -> 404", r.status_code == 404)

print("\n=== POST /api/prediksi ===")
r = klien.post("/api/prediksi", json={
    "polres": "SRAGEN",
    "tipe_laka_lantas": "Tabrakan depan - depan",
    "bulan": 5,
})
d = r.json()
print(" ", d)
cek("prediksi 200", r.status_code == 200)
cek("ada label", d["label_risiko"] in {"Rendah", "Sedang", "Tinggi"})
cek("ada saran", bool(d["saran"]))
cek("cluster 0-3", d["cluster"] in {0, 1, 2, 3})

# Pakai nilai yang benar-benar ada di dropdown, bukan tebakan.
tipe_asli = klien.get("/api/dropdown").json()["tipe_kejadian_list"][0]
r = klien.post("/api/prediksi", json={
    "polres": "KLATEN",
    "tipe_laka_lantas": tipe_asli,
    "bulan": 11,
})
print(" ", r.json())
cek("prediksi kedua 200", r.status_code == 200, tipe_asli)

r = klien.post("/api/prediksi", json={
    "polres": "KLATEN", "tipe_laka_lantas": "Tipe Yang Tidak Ada", "bulan": 1,
})
cek("tipe asing -> 422", r.status_code == 422)

r = klien.post("/api/prediksi", json={
    "polres": "SRAGEN", "tipe_laka_lantas": "Tabrakan depan - depan", "bulan": 13,
})
cek("bulan 13 -> 422", r.status_code == 422)
r = klien.post("/api/prediksi", json={
    "polres": "JAKARTA", "tipe_laka_lantas": "Tabrakan depan - depan", "bulan": 5,
})
cek("polres asing -> 422", r.status_code == 422)
r = klien.get("/api/tidak-ada")
cek("path salah -> 404", r.status_code == 404)

print()
if gagal:
    print(f"{len(gagal)} PENGUJIAN GAGAL: {gagal}")
    raise SystemExit(1)
print("SEMUA PENGUJIAN LOLOS")
