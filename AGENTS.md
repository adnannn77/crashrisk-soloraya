# AGENTS.md — CrashRisk (Klasifikasi Risiko KecFMI Solo Raya)

Proyek tugas kuliah Data Mining. Prediksi tingkat risiko kecelakaan lalu lintas
pada 7 Polres Solo Raya memakai KMeans.

## Status repo (verifikasi 2026-09-27, setelah implementasi)

- **Belum ada git repo.** `git status` gagal. Inisialisasi dilakukan terpisah.
- Aplikasi sudah berjalan: backend FastAPI (7 endpoint) + frontend SvelteKit 3
  rute (`/`, `/prediksi`, `/metodologi`). `bun run check` = 0 error, build sukses.
- **Artefak model sudah diperbaiki** — lihat §Model. `.pkl` sekarang valid.

## Command

Backend (dari `backend/`, venv sudah ada di `backend/.venv/`):

```sh
.venv/bin/python -m uvicorn main:app --reload --port 8000   # API
.venv/bin/python smoke_test.py                               # 30 cek endpoint
.venv/bin/python train.py                                    # latih ulang model
```

Frontend (dari `frontend/`):

```sh
bun install
bun run dev              # vite dev, :5173
bun run check            # svelte-kit sync && svelte-check -> SATU-SATUNYA verifikasi
bun run build
```

- **Tidak ada test suite frontend.** `bun run check` adalah satu-satunya gerbang
  otomatis. Verifikasi backend pakai `smoke_test.py` (TestClient, tanpa server).
- **Jalankan kedua server bersamaan** — frontend butuh backend hidup, dan
  `vite.config.js` tidak punya `server.proxy` (CORS ditangani FastAPI).

## Model

`backend/artifacts/*.pkl` **sudah diperbaiki**. Semuanya rusak struktural
(`UnpicklingError: invalid load key` / `STACK_GLOBAL requires str`) sampai
`train.py` menulis ulang. Verified: 1.475 kombinasi, 6.883 kejadian, 69 fitur.

**Jangan hanya mengubah versi sklearn untuk memperbaiki pickle.** Kalau
`pickle.load` gagal dengan `invalid load key` / `STACK_GLOBAL`, file-nya rusak
bukan versinya — jalankan `train.py`.

### Kontrak fitur — urutan WAJIB (total 69)

1. `ohe.pkl` — `OneHotEncoder(handle_unknown='ignore', sparse_output=True)` atas
   `polres` → 7 kolom
2. `tfidf.pkl` — `TfidfVectorizer(max_features=60, ngram_range=(1,1), min_df=1,
   max_df=1.0)` atas `tipe_laka_lantas` → 60 kolom
3. `scaler.pkl` — `StandardScaler()` atas `[bulan_sin, bulan_cos]`, dengan
   `sin/cos(2π·bulan/12)` → 2 kolom
4. `kmeans.pkl` — `KMeans(n_clusters=4, random_state=42, n_init=10)`, `n_features_in_=69`

7 + 60 + 2 = 69. Tukar urutan = prediksi salah tanpa error. `main.py` punya
guard yang melempar `RuntimeError` kalau lebar fitur bukan 69.

**`tahun` BUKAN fitur** — diagregasi-away di `train.py` sebelum clustering.
Bukti: agregasi `(polres, tipe, bulan)` menghasilkan tepat 1.475 / 6.883,
identik dengan `cluster_profile.csv` asli, sedangkan data mentah 1.572 baris.
Jangan kirim `tahun` ke endpoint `/api/prediksi`.

**Label risiko dari PERINGKAT rata-rata kejadian, bukan nomor cluster.** Nomor
cluster 0–3 bisa tertukar kalau seed/data berubah; peringkat tidak. Cluster 0 dan
1 sama-sama `Tinggi` karena sebaran `jumlah` menumpuk di angka rendah.

## Gotcha backend

- `StandardScaler` dilatih dengan **nama kolom** (`bulan_sin`/`bulan_cos`), jadi
  saat predict harus kirim `pd.DataFrame` bertipe kolom, bukan array biasa.
  Kalau tidak, sklearn melempar warning "X does not have valid feature names".
- `/api/prediksi` **wajib** balas 503 kalau model gagal dimuat — jangan pernah
  mengembalikan label tebakan. Prediksi palsu lebih berbahaya dari error jelas.
- `tahun` dan `bulan` di CSV tersimpan sebagai float (`'2025.0'`, `'11.0'`).
  Parse int dulu.
- Teks `tipe_laka_lantas` adalah kalimat panjang. **Jangan** normalisasi
  kapitalisasi/whitespace saat inference — TF-IDF dilatih pada string apa adanya.
- `dropdown_options.json` hanya punya 2 key (`polres_list` 7, `tipe_kejadian_list`
  51). **Tidak ada** daftar tahun/bulan.

## Gotcha data: tahun tidak lengkap

Dataset hanya terisi sebagian: **2025 = 9 bulan (Apr–Des), 2026 = 5 bulan
(Jan–Mei)**. Karena itu `/api/statistik` mengembalikan `tren_bulanan` sebagai
grid PENUH 24 baris (2 tahun × 12 bulan) plus `periode_tersedia` yang menyebut
bulan mana yang benar-benar ada. `GrafikGaris.svelte` sengaja **tidak**
menyambung garis melewati bulan kosong — jangan diubah tanpa pikir, kalau tidak
grafik akan memplot data yang tidak ada.

## Gotcha frontend

- **JS + JSDoc, bukan TypeScript.** `checkJs` + `strict` aktif, dan `bun run check`
  benar-benar menggigit. Dua pola yang wajib:
  - `WARNA_RISIKO[label]` **gagal** typecheck (index signature). Pakai fungsi
    `warnaRisiko(label)` dari `$lib/api.js`.
  - Data dari `load` bisa `null`; pakai `{#if !s}` sebagai guard luar supaya
    TypeScript bisa me-narrow di seluruh blok `{:else}`.
- **Runes mode dipaksa on** di `vite.config.js:10`. Pakai `$state`/`$derived`/
  `$props`/`$effect`, bukan `export let`/`onMount`. `+layout.svelte` juga sudah
  pindah ke `import { page } from '$app/state'`.
- **`ssr = false` di `src/routes/+layout.js`** — seluruh app CSR. Seluruh data
  datang dari backend port 8000, jadi `load` harus jalan di browser. Kalau nanti
  dikasih adapter SSR, `fetch` relatif akan menembak server dan gagal.
- Base URL API ada di **satu tempat**: `DASAR_API` di `src/lib/api.js`. Belum ada
  env var. Ubah sana kalau port berubah.
- Chart **SVG/CSS handmade**, tanpa library chart. Kalau nanti ditambah
  dependensi chart, cek kompatibilitasnya dengan Svelte 5 lebih dulu.
- `.svelte-kit/` berisi hasil generate — **jangan diedit**. Edit config asli,
  lalu `bun run check` (= `svelte-kit sync`) untuk regenerate.
- `.npmrc` berisi `engine-strict=true` → mismatch versi Node **gagal install**.

## Referensi

- `implement.md` — spesifikasi + hasil verifikasi angka.
- `backend/smoke_test.py` — 30 assertion endpoint. Jalankan setelah ubah `main.py`.
- `../CRASHRISK_Klasifikasi.ipynb` **TIDAK** menggambarkan model ini (itu RF/NB/
  DT/KNN supervisi). Sumber kebenaran model adalah `train.py` + `artifacts/`.

## Konvensi

- **Bahasa Indonesia untuk kode, komentar, dan copy UI.** Identifier pun Bahasa
  Indonesia (kecuali terma pustaka/standar). Data dan nilai dropdown tetap
  Bahasa Indonesia apa adanya.
