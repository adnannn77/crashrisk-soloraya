import { ambilStatistik, ambilCluster, GalatApi } from '$lib/api.js';

/** @type {import('./$types').PageLoad} */
export async function load() {
	try {
		const [statistik, cluster] = await Promise.all([ambilStatistik(), ambilCluster()]);

		// API mengembalikan `tren_bulanan` sebagai grid penuh tahun x 12 bulan.
		// Di sini diubah jadi satu deret per tahun supaya GrafikGaris tinggal
		// menggambar, sekaligus membawa bulan mana yang benar-benar terisi.
		const /** @type {Map<number, { tahun: number, nilai: number[], tersedia: number[] }>} */
			perTahun = new Map();

		for (const titik of statistik.tren_bulanan) {
			if (!perTahun.has(titik.tahun)) {
				perTahun.set(titik.tahun, {
					tahun: titik.tahun,
					nilai: Array(12).fill(0),
					tersedia: []
				});
			}
			const d = perTahun.get(titik.tahun);
			if (d && titik.total > 0) {
				d.nilai[titik.bulan - 1] = titik.total;
				d.tersedia.push(titik.bulan);
			}
		}

		return {
			statistik,
			cluster,
			deret: [...perTahun.values()],
			galat: null
		};
	} catch (/** @type {unknown} */ e) {
		const pesan = e instanceof GalatApi ? e.message : 'Terjadi kesalahan yang tidak terduga.';
		return {
			statistik: null,
			cluster: null,
			deret: [],
			galat: pesan
		};
	}
}
