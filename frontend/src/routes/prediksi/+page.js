import { ambilDropdown, ambilKesehatan, GalatApi } from '$lib/api.js';

/** @type {import('./$types').PageLoad} */
export async function load() {
	try {
		const [dropdown, kesehatan] = await Promise.all([ambilDropdown(), ambilKesehatan()]);
		return {
			polres: dropdown.polres_list,
			tipe: dropdown.tipe_kejadian_list,
			modelSiap: kesehatan.model_loaded,
			galat: null
		};
	} catch (/** @type {unknown} */ e) {
		const pesan = e instanceof GalatApi ? e.message : 'Terjadi kesalahan yang tidak terduga.';
		return { polres: [], tipe: [], modelSiap: false, galat: pesan };
	}
}
