## English

# CrashRisk

A web-based traffic accident risk prediction and mapping application for 7 Polres jurisdictions in Solo Raya (Karesidenan Surakarta) using K-Means Clustering.

### Features

- Executive dashboard with macro statistics, monthly trend chart, Polres ranking, and a 7 Polres x 12 months risk heatmap
- Interactive historical accident data table with filtering by Polres and accident type, plus quick search
- Real-time risk level prediction (Low, Medium, High) based on Polres, accident type, and month
- Summary report page with cluster profiles and export options (Print / Save PDF and Download CSV)

### Tech Stack

- Backend: Python, FastAPI, Uvicorn, scikit-learn, pandas
- Frontend: SvelteKit (Svelte 5), JavaScript (JSDoc), Bun, Vite
- Model: `KMeans` with `OneHotEncoder`, `TfidfVectorizer`, and cyclical month encoding (`StandardScaler`)

### Getting Started

Clone the repository:

```sh
git clone https://github.com/adnannn77/crashrisk-soloraya.git
cd crashrisk-soloraya
```

Run the backend server:

```sh
cd backend
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python -m uvicorn main:app --reload --port 8000
```

Run the frontend in a separate terminal:

```sh
cd frontend
bun install
bun run dev
```

Open `http://localhost:5173` in your browser while the backend is running on port `8000`.

---

## Bahasa Indonesia

# CrashRisk

Aplikasi web untuk prediksi dan pemetaan tingkat kerawanan kecelakaan lalu lintas di 7 wilayah hukum Polres Solo Raya (Karesidenan Surakarta) berbasis K-Means Clustering.

### Fitur

- Dasbor utama berisi statistik makro, grafik tren bulanan, peringkat Polres, dan peta panas (heatmap) 7 Polres x 12 bulan
- Tabel data historis kecelakaan dengan filter dinamis berdasarkan Polres dan jenis kecelakaan, serta pencarian cepat
- Simulasi prediksi tingkat risiko (Rendah, Sedang, Tinggi) berdasarkan kombinasi Polres, jenis kecelakaan, dan bulan
- Halaman laporan yang merangkum profil klaster beserta fitur Cetak / Simpan PDF dan Unduh CSV

### Tech Stack

- Backend: Python, FastAPI, Uvicorn, scikit-learn, pandas
- Frontend: SvelteKit (Svelte 5), JavaScript (JSDoc), Bun, Vite
- Model: `KMeans` dengan `OneHotEncoder`, `TfidfVectorizer`, dan encoding siklikal bulan (`StandardScaler`)

### Memulai

Clone repository ini:

```sh
git clone https://github.com/adnannn77/crashrisk-soloraya.git
cd crashrisk-soloraya
```

Jalankan server backend:

```sh
cd backend
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python -m uvicorn main:app --reload --port 8000
```

Jalankan frontend di terminal terpisah:

```sh
cd frontend
bun install
bun run dev
```

Buka `http://localhost:5173` di browser selama backend berjalan di port `8000`.

