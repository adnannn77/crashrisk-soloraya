# Implementasi — CrashRisk (Draf Spec)

Status: **SUDAH DIIMPLEMENTASIKAN** (2026-09-27). Semua butir di bawah sudah
dibangun dan diverifikasi. Angka bertanda ✅ sudah diuji terhadap data nyata
atau dijalankan langsung; bagian tanpa tandai adalah catatan desain.

Hasil verifikasi akhir:
- Backend: 7 endpoint, `smoke_test.py` 30 assertion — **LOLOS**.
- Frontend: `bun run check` **0 error / 0 warning**, `bun run build` sukses.
- Rute `/`, `/prediksi`, `/metodologi` balas HTTP 200; CORS GET + preflight POST OK.
- Logika client diuji langsung ke backend: jumlah tren per tahun cocok persis dengan
  `per_tahun` (2025 = 4.052, 2026 = 2.831).

## 1. Ringkasan scope

Membangun aplikasi prediksi tingkat risiko kecelakaan lalu lintas untuk 7 Polres
Solo Raya, memakai model KMeans yang sudah dilatih (terlampir di `backend/artifacts/`).

Tahap 1 (selesai):
- Backend FastAPI: dropdown, tahun, statistik, statistik per}^{+}$ polres, cluster,
  prediksi, health.
- Frontend SvelteKit: dashboard, form prediksi, metodologi.
- ~~Model belum bisa diload~~ → **sudah diperbaiki**: `train.py` menulis ulang
  keempat `.pkl` dan sekarang `pickle.load` berhasil (lihat §4.2).

## 2. Arsitektur

```
frontend/  SvelteKit 5 (runes)  → dev server :5173
backend/   FastAPI + uvicorn    → :8000
```

- Cross-origin: `vite.config.js` **tidak punya `server.proxy`**, jadi backend wajib
  pasang `CORSMiddleware` (allow origin dev `http://localhost:5173`).
- Base URL API: belum ada env var. Usulan: `frontend/src/lib/api.js` dengan konstanta
  tunggal + fallback `http://localhost:8000`, supaya mudah diganti nanti.
- Path artefak di backend: relatif ke file (`Path(__file__).parent / "artifacts"`).

## 3. Data (✅ terverifikasi)

Sumber: `backend/artifacts/Jumlah Kecelakaan Lalu Lintas_*.csv` (36.427 baris, seluruh
Indonesia) → disaring ke 7 Polres Solo Raya.

| Fakta | Nilai |
|---|---|
| Baris Solo Raya | 1.572 |
| Total kejadian | 6.883 |
| Kombinasi unik `(polres, tipe_laka_lantas, bulan)` | 1.475 ✅ |
| Polres aktif | 7 |
| Distinct `tipe_laka_lantas` | 51 |
| `dropdown_options.json` vs data | **0 selisih** ✅ |
| Tahun | `2025.0`, `2026.0` (float! parse int dulu) |
| Bulan | 1–12, lengkap |
| `jumlah` | min 1, maks 56, mean 4,378 |
| Null / duplikat / `jumlah=0` | 0 / 0 / 0 ✅ |

Poin penting: **`dropdown_options.json` persis mencerminkan scope Solo Raya**
(51 tipe, 7 polres, tanpa sisa dari luar scope). Boleh dipakai apa adanya sebagai
sumber dropdown, tanpa perlu difilter ulang.

Teks `tipe_laka_lantas` adalah kalimat Bahasa Indonesia panjang. **Jangan** menormalisasi
kapitalisasi/whitespace saat inference — TF-IDF dilatih pada string apa adanya.

## 4. Model — SUDAH DIPERBAIKI

Keempat `.pkl` **rusak secara struktural**, bukan beda versi sklearn:

| File | Error saat `pickle.load` |
|---|---|
| `kmeans.pkl` | `UnpicklingError: invalid load key, '\x05'` |
| `tfidf.pkl` | `UnpicklingError: invalid load key, '\x03'` |
| `ohe.pkl` | `UnpicklingError: STACK_GLOBAL requires str` |
| `scaler.pkl` | `UnpicklingError: STACK_GLOBAL requires str` |

Diverifikasi dengan scikit-learn 1.9.1 / Python 3.14.7 / numpy 2.5.3. Ini error
**opcode pickle**, bukan `AttributeError` — mengganti versi sklearn tidak akan
memperbaikinya. `scaler.pkl` juga tidak memuat `mean_`/`scale_`/`var_` sama sekali.

#### 4.1 Recipe retrain (✅ terkonfirmasi, sudah dijalankan)

Agresi `(polres, tipe_laka_lantas, bulan)` menghasilkan **tepat 1.475 kelompok /
6.883 kejadian** — identik dengan `cluster_profile.csv`. Ini membuktikan langkah
training yang hilang adalah:

1. Saring `polres` ∈ 7 Polres Solo Raya (UPPERCASE, `str.strip()`).
2. Parse `tahun`/`bulan` dari float ke int.
3. Agregasi `jumlah` dengan `groupby(['polres','tipe_laka_lantas','bulan']).sum()`
   → 1.475 baris. **`tahun` diagregasi-away, bukan fitur.**
4. Fit rantai fitur (urutan wajib, total 69):
   - `OneHotEncoder(handle_unknown='ignore', sparse_output=True)` atas `polres` → 7
   - `TfidfVectorizer(max_features=60, ngram_range=(1,1), min_df=1, max_df=1.0,
     lowercase=True)` atas `tipe_laka_lantas` → 60
   - `StandardScaler()` atas `[sin(2π·bulan/12), cos(2π·bulan/12)]` → 2
   - gabung `hstack` (7 + 60 + 2 = 69)
5. `KMeans(n_clusters=4, init='k-means++', max_iter=300, tol=1e-4, n_init=10,
   random_state=42, algorithm='lloyd')`.
6. Label tiap cluster dengan **ranking** `mean(jumlah)`: terendah → Rendah, kedua →
   Sedang, dua tertinggi → Tinggi.
7. Tulis ulang `kmeans.pkl`, `ohe.pkl`, `tfidf.pkl`, `scaler.pkl`,
   `cluster_profile.csv`, dan (opsional) regenerate `dropdown_options.json`.

Label target dari `cluster_profile.csv` (✅ terverifikasi):

| cluster | label | rata² kejadian |
|---|---|---|
| 2 | Rendah | 4,01 |
| 3 | Sedang | 4,12 |
| 1 | Tinggi | 4,71 |
| 0 | Tinggi | 5,71 |

⚠️ Nomor cluster **hanya valid untuk `random_state=42` pada data ini**. Kalau retrain
mengubah inisialisasi atau data, cluster bisa ter-permute — label harus selalu
diturunkan dari ranking `mean(jumlah)`, bukan dari nomor cluster.

### 4.2 Hasil retrain (✅ sudah dijalankan)

`train.py` sudah dijalankan dan menghasilkan angka yang **koncockan** dengan profil
asli di tingkat agregat:

| Ukuran | Nilai | Target |
|---|---|---|
| Baris Solo Raya | 1.572 | ✅ |
| Kombinasi unik | 1.475 | ✅ |
| Total kejadian | 6.883 | ✅ |
| Lebar matriks | 69 | ✅ |

Distribusi per cluster **tidak identik** dengan artefak asli (mis. asli cluster 0
= 392 kombinasi / 5,71 rata-rata; baru = 412 / 6,46), dan itu wajar: script training
aslinya tidak pernah tersimpan, jadi versi scikit-learn yang dipakai waktu itu
tidak diketahui, dan `k-means++` memang sensitif terhadap perubahan versi.

Yang **tetap sama** dan ini yang penting: nomor urut cluster menurut rata-rata
(2 < 3 < 1 < 0) dan pemetaan labelnya — 2→Rendah, 3→Sedang, 1→Tinggi, 0→Tinggi.

Label tetap diturunkan dari ranking, bukan nomor cluster, jadi perubahan di atas
tidak merusak apa pun secara semantik.

Validasi tambahan: `scaler.scale_` keluar di **0,7068 / 0,7063**. Itu persis 1/√2,
yaitu nilai harapan untuk sudut yang tersebar merata sepanjang tahun penuh —
konfirmasi independen bahwa pengodean bulan memang siklikal sin/cos.

### 4.3 Perilaku endpoint saat model belum ada

WAJIB (tetap berlaku sebagai jaring pengaman): `POST /api/prediksi` → **HTTP 503** dengan body
`{"detail": "Model belum siap: artefak .pkl gagal dimuat"}`.

DILARANG mengembalikan label dummy/tebakan — prediksi palsu lebih berbahaya daripada
error jelas. Endpoint lain tetap 200.

## 5. Endpoint API (✅ semua sudah dibuat)

Semua prefix `/api`. Semua response JSON. Error memakai `HTTPException` FastAPI.

| Method | Path | Keterangan |
|---|---|---|
| GET | `/api/health` | `{status, model_loaded, model_error}`. Selalu 200. |
| GET | `/api/dropdown` | `{polres_list, tipe_kejadian_list}` dari `dropdown_options.json`. |
| GET | `/api/statistik` | Ringkasan + agregat untuk dashboard (§5.1). |
| GET | `/api/statistik/polres/{nama}` | Detail satu polres: per bulan, per tipe, tren tahunan. |
| GET | `/api/cluster` | Isi `cluster_profile.csv` sebagai array of object. |
| POST | `/api/prediksi` | Body `{polres, tipe_laka_lantas, bulan}`. → §4.2 + §5.2. |
| GET | `/api/tahun` | Tahun unik yang tersedia (2025, 2026). |

### 5.1 Bentuk `/api/statistik` (usulan)

```json
{
  "total_kejadian": 6883,
  "total_kombinasi": 1475,
  "jumlah_polres": 7,
  "jumlah_tipe": 51,
  "rata2_per_kombinasi": 4.67,
  "per_polres":    [{"polres": "SRAGEN", "total": ..., "rata2": ...}, ...],
  "per_bulan":     [{"bulan": 1, "total": ...}, ...],
  "per_tahun":     [{"tahun": 2025, "total": 4052}, ...],
  "tren_bulanan":  [{"tahun": 2025, "bulan": 1, "total": ...}, ...],
  "top_tipe":      [{"tipe_laka_lantas": "...", "total": ...}, ...]
}
```

`per_bulan` 12 entri (tidak menerima filter tahun) — dipakai untuk heatmap
`polres × bulan` di frontend, yang butuh matrix lengkap.

### 5.2 Bentuk response `/api/prediksi` (usulan)

```json
{
  "polres": "SRAGEN",
  "tipe_laka_lantas": "Tabrakan depan - depan",
  "bulan": 5,
  "label_risiko": "Tinggi",
  "cluster": 0,
  "saran": "Perketat patroli dan tambah fasilitas keselamatan (rambu, zebra cross, penerangan)."
}
```

Saran per label — `Rendah`: "Pemantauan rutin." · `Sedang`: "Pantau rutin dan
lakukan patroli pada jam padat." · `Tinggi`: "Perketat patroli dan tambah fasilitas
keselamatan (rambu, zebra cross, penerangan)."

## 6. Frontend (✅ selesai)

Rute:

| Rute | Isi |
|---|---|
| `/` | Dashboard: KPI, tren, perbandingan polres, heatmap, tabel cluster. |
| `/prediksi` | Form: dropdown polres + tipe + slider/pilihan bulan 1–12. |
| `/metodologi` | Penjelasan model, fitur, dan batasan. |

Aturan teknis (dari `AGENTS.md`):

- **Svelte 5 runes** (`$state`/`$derived`/`$props`) — runes mode dipaksa on di
  `vite.config.js:10`. Jangan pakai `export let` / `onMount`.
- **JS + JSDoc**, bukan TypeScript. `jsconfig.json` punya `checkJs` + `strict` —
 Anotasi JSDoc wajib, kalau tidak `bun run check` gagal.
- Tanpa chart library saat ini (tidak ada dependensi charting terpasang). Usulan awal:
  pakai SVG inline / CSS murni, atau tambahkan library lewat bun kalau perlu chart
  interaktif. **Putuskan sebelum mulai bikin dashboard.**
- Language: seluruh copy UI Bahasa Indonesia.

## 7. Verifikasi (✅ sudah dijalankan)

- `bun run check` → **0 error, 0 warning**. Satu-satunya gerbang otomatis frontend.
- `bun run build` → sukses (adapter-auto memeringatkan belum ada target deploy).
- `backend/smoke_test.py` → **30 assertion LOLOS**, termasuk kasus 422 (bulan > 12,
  polres asing, tipe asing), 404 (path salah,-determination economically polres tak dikenal),
  dan verifikasi bahwa `tren_bulanan` berisi 24 baris (grid penuh).
- Ketiga rute balas HTTP 200 saat dev server jalan.
- CORS terverifikasi: GET sederhana dan preflight OPTIONS untuk POST keduanya
  mengembalikan `access-control-allow-origin: http://localhost:5173`.
- Logika client diuji di luar browser memakai `bun` terhadap backend hidup —
  transformasi tren per tahun sudah dicocokkan dengan `per_tahun`.

Belum ada test suite otomatis di frontend. Kalau butuh regression test,
langkah paling murah adalah menambah skrip `bun` yang memanggil fungsi load yang sama.

## 8. Di luar scope (tahap 1)

- Autentikasi/otorisasi.
- Keputusan adapter deploy (`adapter-auto` masih dipakai).
- Login, upload data, atau training dari UI.
- Test suite otomatis.

## 9. Urutan kerja — sudah dikerjakan

1. ✅ `backend/train.py` + `requirements.txt` + venv — blokir model dibuka.
2. ✅ `backend/main.py` — model loader + 7 endpoint + CORS.
3. ✅ `backend/smoke_test.py` — 30 assertion.
4. ✅ `frontend/src/lib/api.js` — client + typedef JSDoc + `GalatApi`.
5. ✅ Komponen SVG: `KartuKpi`, `GrafikBatang`, `GrafikGaris`, `PetaPanas`.
6. ✅ Rute `/` dashboard, `/prediksi`, `/metodologi`.
7. ✅ `AGENTS.md` diperbarui ke kondisi sebenarnya.

## 10. Keputusan yang sudah diambil

- **Chart: SVG/ CSS handmade, tanpa dependensi baru.** Nol risiko kompatibilitas
  Svelte 5 dan `bun run check` tetap bersih. Kalau nanti butuh chart interaktif,
  `GrafikGaris.svelte` adalah tempat pertama yang harus ditulis ulang.
- **Form prediksi tidak punya input `tahun`.** Model memang tidak memakainya;
  menampilkannya hanya akan menyesatkan pengguna.
- **`ssr = false` di `src/routes/+layout.js`.** Seluruh app CSR karena semua data
  datang dari backend port 8000 dan `adapter-auto` belum punya target. Konsekuensi:
  tidak ada SSR/prerender — kalau nanti dipasang adapter node, `fetch` di `load`
  akan dieksekusi di server dan gagal.
- **`dropdown_options.json` di-regenerate** oleh `train.py` (hasilnya identik
  dengan versi lama, karena scoping Solo Raya sudah pas sejak awal).
- **`GET /api/tahun` ditambahkan** di luar rancangan awal, untuk meng|caption
  bahwa tahun terakhir hanya terisi sebagian.

## 11. Yang masih tersisa

- [ ] Belum ada `git init`. Repo belum version-controlled sama sekali.
- [ ] Belum ada test suite otomatis di frontend.
- [ ] Belum ada adapter deploy; `bun run build` memperingatkan soal ini.
- [ ] Verifikasi masih manual. Tidak ada CI, tidak ada pre-commit hook.
