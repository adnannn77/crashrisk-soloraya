import { ambilKesehatan } from '$lib/api.js';

// Aplikasi ini murni_CLIENT_SIDE: seluruh data datang dari backend FastAPI
// yang jalan di port terpisah, dan `adapter-auto` belum punya target deploy.
// Dengan `ssr = false`, semua `load` di bawah dijamin dieksekusi di browser
// sehingga `fetch` tidak pernah mencoba menembak API dari server SvelteKit.
export const ssr = false;
export const prerender = false;

// Hanya untuk indikator status sistem di sidebar. Memakai endpoint kesehatan yang
// sudah ada (sama seperti halaman Prediksi), dan tidak pernah menggagalkan halaman.
/** @type {import('./$types').LayoutLoad} */
export async function load() {
	try {
		const kesehatan = await ambilKesehatan();
		return { sistem: { terhubung: true, modelSiap: Boolean(kesehatan.model_loaded) } };
	} catch {
		return { sistem: { terhubung: false, modelSiap: false } };
	}
}
