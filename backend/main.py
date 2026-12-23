# -*- coding: utf-8 -*-
"""API FastAPI untuk klasifikasi risiko kecelakaan Solo Raya.

Artefak berasal dari notebook Colab (CRASHRISK). Urutan fitur harus sama
dengan Colab: [tfidf, polres * bobot, bulan_sin/cos].

Jalankan:
    .venv/bin/python -m uvicorn main:app --reload --port 8000
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from scipy.sparse import csr_matrix, hstack

KARRASER_ARTIFAK = Path(__file__).resolve().parent / "artifacts"
NAMA_BULAN = [
    "Januari", "Februari", "Maret", "April", "Mei", "Juni",
    "Juli", "Agustus", "September", "Oktober", "November", "Desember",
]

# Sama persis dengan `ganti_nama` di CELL 3 Colab.
ALIAS_POLRES = {
    "KOTA SURAKARTA": "SURAKARTA",
    "SURAKARTA KOTA": "SURAKARTA",
    "SOLO": "SURAKARTA",
}

# CSV selain dataset yang mungkin ikut terdownload dari Colab.
BUKAN_DATASET = {"cluster_profile.csv", "uji_pengaruh_polres.csv", "perbandingan_algoritma.csv"}

SARAN = {
    "Rendah": "Pemantauan rutin.",
    "Sedang": "Pantau rutin dan lakukan patroli pada jam padat.",
    "Tinggi": (
        "Perketat patroli dan tambah fasilitas keselamatan "
        "(rambu, zebra cross, penerangan)."
    ),
}

app = FastAPI(
    title="CrashRisk API",
    description=(
        "Klasifikasi tingkat risiko kecelakaan lalu lintas "
        "untuk 7 Polres Solo Raya (KMeans, 3 cluster)."
    ),
    version="1.1.0",
)

# Dev server SvelteKit jalan di 5173 dan tidak diproxy, jadi CORS wajib.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --------------------------------------------------------------------------
# Pemuatan data dan model (sekali di level modul, bukan per-request)
# --------------------------------------------------------------------------

def _cari_dataset() -> Path:
    kandidat = [
        p for p in KARRASER_ARTIFAK.glob("*.csv")
        if p.name not in BUKAN_DATASET
    ]
    if not kandidat:
        raise FileNotFoundError(f"Dataset .csv tidak ditemukan di {KARRASER_ARTIFAK}")
    return kandidat[0]


_dropdown: dict[str, list[str]] = json.loads(
    (KARRASER_ARTIFAK / "dropdown_options.json").read_text("utf-8")
)
POLRES_SAH: list[str] = [p.strip().upper() for p in _dropdown["polres_list"]]
TIPE_SAH: list[str] = _dropdown["tipe_kejadian_list"]

# Pembersihan data meniru CELL 3-5 Colab.
_mentah = pd.read_csv(_cari_dataset(), encoding="utf-8-sig")
_mentah.columns = [c.strip().lower() for c in _mentah.columns]
if "polda" in _mentah.columns:
    _polda = _mentah["polda"].astype(str).str.strip().str.upper()
    _mentah = _mentah[_polda.str.contains("JATENG|JAWA TENGAH", na=False)].copy()
_mentah["polres"] = (
    _mentah["polres"].astype(str).str.strip().str.upper().replace(ALIAS_POLRES)
)
_mentah["tipe_laka_lantas"] = _mentah["tipe_laka_lantas"].astype(str).str.strip()
_mentah["tahun"] = pd.to_numeric(_mentah["tahun"], errors="coerce")
_mentah["bulan"] = pd.to_numeric(_mentah["bulan"], errors="coerce")
_mentah["jumlah"] = pd.to_numeric(_mentah["jumlah"], errors="coerce").fillna(0)
_mentah = _mentah.dropna(subset=["bulan", "polres", "tipe_laka_lantas"])
_mentah["tahun"] = _mentah["tahun"].astype("Int64")
_mentah["bulan"] = _mentah["bulan"].astype(int)
SOLO: pd.DataFrame = _mentah[_mentah["polres"].isin(POLRES_SAH)].copy()

AGREGAT: pd.DataFrame = (
    SOLO.groupby(["polres", "tipe_laka_lantas", "bulan"], as_index=False)["jumlah"]
    .sum()
)

# Peringatan dini: polres di dropdown yang tidak ada di data.
POLRES_HILANG: list[str] = sorted(set(POLRES_SAH) - set(SOLO["polres"].unique()))
if POLRES_HILANG:
    print(f"PERINGATAN: polres di dropdown tapi tidak ada di data: {POLRES_HILANG}")

PROFIL: pd.DataFrame = pd.read_csv(KARRASER_ARTIFAK / "cluster_profile.csv")

_kmeans = _ohe = _tfidf = _scaler = None
_config: dict[str, Any] = {}
_risk_lookup: dict[str, str] = {}
_risk_fallback: dict[str, str] = {}
GALAT_MODEL: str | None = None

try:
    _kmeans = joblib.load(KARRASER_ARTIFAK / "kmeans.pkl")
    _ohe = joblib.load(KARRASER_ARTIFAK / "ohe.pkl")
    _tfidf = joblib.load(KARRASER_ARTIFAK / "tfidf.pkl")
    _scaler = joblib.load(KARRASER_ARTIFAK / "scaler.pkl")
    _config = json.loads((KARRASER_ARTIFAK / "model_config.json").read_text("utf-8"))
    _risk = json.loads((KARRASER_ARTIFAK / "risk_lookup.json").read_text("utf-8"))
    _risk_lookup = _risk["lookup"]
    _risk_fallback = _risk["fallback"]

    _lebar = len(_tfidf.vocabulary_) + 2
    if _config.get("use_polres", True):
        _lebar += len(_ohe.categories_[0])
    if _kmeans.n_features_in_ != _lebar:
        raise ValueError(
            f"Lebar fitur model {_kmeans.n_features_in_}, rantai fitur {_lebar}. "
            "Artefak tidak cocok satu sama lain."
        )
except Exception as exc:  # noqa: BLE001
    GALAT_MODEL = f"{type(exc).__name__}: {exc}"
    _kmeans = _ohe = _tfidf = _scaler = None


def _siap() -> bool:
    return None not in (_kmeans, _ohe, _tfidf, _scaler)


# --------------------------------------------------------------------------
# Skema
# --------------------------------------------------------------------------

class PermintaanPrediksi(BaseModel):
    """Input prediksi. `tahun` sengaja tidak ada: model tidak memakainya."""

    polres: str = Field(description="Nama Polres Solo Raya")
    tipe_laka_lantas: str = Field(description="Jenis kecelakaan")
    bulan: int = Field(ge=1, le=12, description="Bulan 1-12")


# --------------------------------------------------------------------------
# Endpoint
# --------------------------------------------------------------------------

@app.get("/api/health")
def kesehatan() -> dict[str, Any]:
    """Status layanan. Selalu 200, termasuk saat model gagal dimuat."""
    return {
        "status": "ok",
        "model_loaded": _siap(),
        "model_error": GALAT_MODEL,
        "jumlah_baris_solo": len(SOLO),
        "jumlah_kombinasi": len(AGREGAT),
        "polres_tanpa_data": POLRES_HILANG,
    }


@app.get("/api/dropdown")
def dropdown() -> dict[str, list[str]]:
    """Opsi isi dropdown, persis sama dengan cakupan data Solo Raya."""
    return {
        "polres_list": POLRES_SAH,
        "tipe_kejadian_list": TIPE_SAH,
    }


@app.get("/api/tahun")
def tahun() -> list[dict[str, Any]]:
    """Tahun yang tersedia di dataset."""
    per_tahun = SOLO.groupby("tahun")["jumlah"].sum().sort_index()
    return [
        {"tahun": int(t), "total": int(v)} for t, v in per_tahun.items()
    ]


@app.get("/api/cluster")
def cluster() -> list[dict[str, Any]]:
    """Profil tiap cluster beserta label risikonya."""
    return PROFIL.to_dict(orient="records")


@app.get("/api/statistik")
def statistik() -> dict[str, Any]:
    """Agregat untuk dashboard."""
    # reindex(POLRES_SAH) menjamin ke-7 polres selalu ada. Polres tanpa data
    # tampil 0, bukan membuat endpoint crash dengan KeyError.
    per_polres = (
        SOLO.groupby("polres")["jumlah"].agg(["sum", "mean", "count"])
        .reindex(POLRES_SAH)
        .fillna(0)
    )
    per_bulan = AGREGAT.groupby("bulan")["jumlah"].sum().reindex(range(1, 13), fill_value=0)
    per_tahun = SOLO.groupby("tahun")["jumlah"].sum().sort_index()
    per_tipe = AGREGAT.groupby("tipe_laka_lantas")["jumlah"].sum().sort_values(
        ascending=False
    )

    # `tren_bulanan` dikembalikan sebagai grid PENUH tahun x 12 bulan supaya
    # sumbu-x chart stabil; `periode_tersedia` memberi tahu bulan mana yang
    # benar-benar ada isinya.
    tahun_tersedia = [int(t) for t in per_tahun.index]
    idx_lengkap = pd.MultiIndex.from_product(
        [tahun_tersedia, range(1, 13)], names=["tahun", "bulan"]
    )
    tren = SOLO.groupby(["tahun", "bulan"])["jumlah"].sum().reindex(idx_lengkap, fill_value=0)
    periode_tersedia = [
        {
            "tahun": int(t),
            "bulan_tersedia": sorted(int(b) for b in SOLO[SOLO["tahun"] == t]["bulan"].unique()),
            "jumlah_bulan": int(SOLO[SOLO["tahun"] == t]["bulan"].nunique()),
        }
        for t in per_tahun.index
    ]

    # Matriks polres x bulan untuk heatmap. Baris selalu 7, kolom selalu 12.
    heatmap = []
    for nama in POLRES_SAH:
        baris = AGREGAT[AGREGAT["polres"] == nama].groupby("bulan")["jumlah"].sum()
        heatmap.append(
            {"polres": nama, "nilai": [int(baris.get(b, 0)) for b in range(1, 13)]}
        )

    return {
        "total_kejadian": int(SOLO["jumlah"].sum()),
        "total_kombinasi": len(AGREGAT),
        "jumlah_polres": len(POLRES_SAH),
        "jumlah_tipe": len(TIPE_SAH),
        "rata2_per_kombinasi": round(float(AGREGAT["jumlah"].mean()), 2),
        "jumlah_maks": int(AGREGAT["jumlah"].max()),
        "per_polres": [
            {
                "polres": nama,
                "total": int(per_polres.loc[nama, "sum"]),
                "rata2": round(float(per_polres.loc[nama, "mean"]), 2),
                "jumlah_kombinasi": int(per_polres.loc[nama, "count"]),
            }
            for nama in POLRES_SAH
        ],
        "per_bulan": [
            {"bulan": int(b), "nama_bulan": NAMA_BULAN[b - 1], "total": int(v)}
            for b, v in per_bulan.items()
        ],
        "per_tahun": [
            {"tahun": int(t), "total": int(v)} for t, v in per_tahun.items()
        ],
        "tren_bulanan": [
            {"tahun": int(t), "bulan": int(b), "total": int(v)}
            for (t, b), v in tren.items()
        ],
        "periode_tersedia": periode_tersedia,
        "top_tipe": [
            {"tipe_laka_lantas": str(k), "total": int(v)}
            for k, v in per_tipe.head(10).items()
        ],
        "heatmap": heatmap,
    }


@app.get("/api/statistik/polres/{nama}")
def statistik_polres(nama: str) -> dict[str, Any]:
    """Detail satu polres: sebaran bulan, tahun, dan tipe kejadian."""
    kunci = nama.strip().upper()
    if kunci not in POLRES_SAH:
        raise HTTPException(
            status_code=404,
            detail=f"Polres '{nama}' tidak dikenal. Pilihan: {', '.join(POLRES_SAH)}",
        )

    subset = SOLO[SOLO["polres"] == kunci]
    if subset.empty:
        raise HTTPException(
            status_code=404,
            detail=f"Polres '{kunci}' ada di dropdown tapi tidak punya data.",
        )

    per_bulan = subset.groupby("bulan")["jumlah"].sum().reindex(range(1, 13), fill_value=0)
    per_tahun = subset.groupby("tahun")["jumlah"].sum().sort_index()
    per_tipe = subset.groupby("tipe_laka_lantas")["jumlah"].sum().sort_values(
        ascending=False
    )

    return {
        "polres": kunci,
        "total_kejadian": int(subset["jumlah"].sum()),
        "rata2_per_kombinasi": round(float(per_tipe.mean()), 2),
        "jumlah_tipe": len(per_tipe),
        "per_bulan": [
            {"bulan": int(b), "nama_bulan": NAMA_BULAN[b - 1], "total": int(v)}
            for b, v in per_bulan.items()
        ],
        "per_tahun": [
            {"tahun": int(t), "total": int(v)} for t, v in per_tahun.items()
        ],
        "top_tipe": [
            {"tipe_laka_lantas": str(k), "total": int(v)}
            for k, v in per_tipe.head(10).items()
        ],
    }


@app.post("/api/prediksi")
def prediksi(permintaan: PermintaanPrediksi) -> dict[str, Any]:
    """Prediksi tingkat risiko untuk satu kombinasi (polres, tipe, bulan).

    Meniru `prediksi()` di CELL 11b Colab. Mengembalikan 503 kalau model
    belum siap, dan tidak pernah menebak label.
    """
    if not _siap():
        raise HTTPException(
            status_code=503,
            detail=(
                "Model belum siap, artefak gagal dimuat. "
                "Salin ulang artefak dari Colab ke backend/artifacts/. "
                f"Detail: {GALAT_MODEL}"
            ),
        )

    polres = permintaan.polres.strip().upper()
    tipe = permintaan.tipe_laka_lantas.strip()
    if polres not in POLRES_SAH:
        raise HTTPException(status_code=422, detail=f"Polres '{polres}' tidak dikenal.")
    if tipe not in TIPE_SAH:
        raise HTTPException(status_code=422, detail=f"Tipe kejadian '{tipe}' tidak dikenal.")

    sudut = 2 * np.pi * permintaan.bulan / 12
    # Kolom harus bernama, kalau tidak StandardScaler akan mengeluh saat transform.
    x_num = _scaler.transform(
        pd.DataFrame({"bulan_sin": [np.sin(sudut)], "bulan_cos": [np.cos(sudut)]})
    )

    # Urutan WAJIB sama dengan susun_fitur() di Colab: tfidf, polres, bulan.
    blok = [_tfidf.transform([tipe])]
    if _config.get("use_polres", True):
        bobot = float(_config.get("bobot_polres", 1.0))
        blok.append(_ohe.transform(pd.DataFrame({"polres": [polres]})) * bobot)
    blok.append(csr_matrix(x_num))
    matriks = hstack(blok).tocsr()

    nomor = int(_kmeans.predict(matriks)[0])
    label = _risk_lookup.get(f"{nomor}|{polres}", _risk_fallback.get(str(nomor), "Tidak diketahui"))

    return {
        "polres": polres,
        "tipe_laka_lantas": tipe,
        "bulan": permintaan.bulan,
        "cluster": nomor,
        "label_risiko": label,
        "saran": SARAN.get(label, ""),
    }