/**
 * Client API CrashRisk.
 *
 * Semua request ke backend FastAPI terkumpul di sini supaya_BASE_URL cuma
 * ada di satu tempat. Kalau nanti backend pindah port atau ada env var,
 * hanya baris `DASAR_API` yang perlu diubah.
 */

/** @type {string} */
export const DASAR_API = 'http://localhost:8000/api';

/** Nama bulan sesuai urutan kolom heatmap (1-12). */
export const NAMA_BULAN = [
	'Jan',
	'Feb',
	'Mar',
	'Apr',
	'Mei',
	'Jun',
	'Jul',
	'Agu',
	'Sep',
	'Okt',
	'Nov',
	'Des'
];

/** Warna label risiko, dipakai konsisten di semua halaman. */
export const WARNA_RISIKO = {
	Rendah: '#16a34a',
	Sedang: '#d97706',
	Tinggi: '#dc2626'
};

/**
 * Warna untuk sebuah label risiko. Sengaja pakai fungsi, bukan indeks
 * langsung `WARNA_RISIKO[label]`, supaya tipe `string` dari API tidak
 * melanggar index signature di mode `checkJs` + `strict`.
 *
 * @param {string} label
 * @returns {string}
 */
export function warnaRisiko(label) {
	/** @type {Record<string, string>} */
	const peta = WARNA_RISIKO;
	return peta[label] ?? '#64748b';
}

/** @typedef {{ polres: string, total: number, rata2: number, jumlah_kombinasi: number }} BarisPolres */

/** @typedef {{ bulan: number, nama_bulan: string, total: number }} BarisBulan */

/** @typedef {{ tahun: number, total: number }} BarisTahun */

/** @typedef {{ tahun: number, bulan: number, total: number }} TitikTren */

/** @typedef {{ tahun: number, bulan_tersedia: number[], jumlah_bulan: number }} Periode */

/** @typedef {{ tipe_laka_lantas: string, total: number }} BarisTipe */

/** @typedef {{ polres: string, nilai: number[] }} BarisPanas */

/**
 * @typedef {Object} Statistik
 * @property {number} total_kejadian
 * @property {number} total_kombinasi
 * @property {number} jumlah_polres
 * @property {number} jumlah_tipe
 * @property {number} rata2_per_kombinasi
 * @property {number} jumlah_maks
 * @property {BarisPolres[]} per_polres
 * @property {BarisBulan[]} per_bulan
 * @property {BarisTahun[]} per_tahun
 * @property {TitikTren[]} tren_bulanan
 * @property {Periode[]} periode_tersedia
 * @property {BarisTipe[]} top_tipe
 * @property {BarisPanas[]} heatmap
 */

/** @typedef {{ cluster: number, jumlah_kombinasi: number, total_kejadian: number, rata2_kejadian: number, bulan_dominan: string, polres_dominan: string, tipe_kejadian_dominan: string, label_risiko: string }} ProfilCluster */

/** @typedef {{ polres: string, tipe_laka_lantas: string, bulan: number, cluster: number, label_risiko: string, saran: string }} HasilPrediksi */

/**
 * Error dari backend yang pesannya layak ditampilkan ke pengguna.
 * `status` dipakai untuk membedakan 503 (model belum siap) dari error lain.
 */
export class GalatApi extends Error {
	/**
	 * @param {string} pesan
	 * @param {number} status
	 */
	constructor(pesan, status) {
		super(pesan);
		this.name = 'GalatApi';
		this.status = status;
	}
}

/**
 * Ambil JSON dari backend, ubah error FastAPI jadi GalatApi.
 *
 * @template T
 * @param {string} jalur
 * @param {RequestInit} [opsi]
 * @returns {Promise<T>}
 */
async function ambil(jalur, opsi) {
	let respons;
	try {
		respons = await fetch(`${DASAR_API}${jalur}`, opsi);
	} catch {
		throw new GalatApi(
			`Tidak bisa menghubungi backend di ${DASAR_API}. Pastikan server FastAPI berjalan.`,
			0
		);
	}

	if (!respons.ok) {
		/** @type {any} */
		let isi = null;
		try {
			isi = await respons.json();
		} catch {
			// Body bukan JSON (mis. error proxy). Pakai status saja.
		}
		const pesan =
			isi && typeof isi.detail === 'string'
				? isi.detail
				: `Permintaan gagal (HTTP ${respons.status})`;
		throw new GalatApi(pesan, respons.status);
	}

	return /** @type {T} */ (await respons.json());
}

/** @returns {Promise<{ polres_list: string[], tipe_kejadian_list: string[] }>} */
export const ambilDropdown = () => ambil('/dropdown');

/** @returns {Promise<Statistik>} */
export const ambilStatistik = () => ambil('/statistik');

/** @returns {Promise<ProfilCluster[]>} */
export const ambilCluster = () => ambil('/cluster');

/** @returns {Promise<{ status: string, model_loaded: boolean, model_error: string | null }>} */
export const ambilKesehatan = () => ambil('/health');

/**
 * @param {string} nama
 * @returns {Promise<Statistik & { polres: string }>}
 */
export const ambilStatistikPolres = (nama) =>
	ambil(`/statistik/polres/${encodeURIComponent(nama)}`);

/**
 * @param {{ polres: string, tipe_laka_lantas: string, bulan: number }} masukan
 * @returns {Promise<HasilPrediksi>}
 */
export const mintaPrediksi = (masukan) =>
	ambil('/prediksi', {
		method: 'POST',
		headers: { 'Content-Type': 'application/json' },
		body: JSON.stringify(masukan)
	});

/**
 * Format angka gaya Indonesia: 6883 -> "6.883", 4.378 -> "4,38".
 *
 * @param {number} angka
 * @param {number} [desimal]
 * @returns {string}
 */
export function formatAngka(angka, desimal = 0) {
	return new Intl.NumberFormat('id-ID', {
		minimumFractionDigits: desimal,
		maximumFractionDigits: desimal
	}).format(angka);
}
