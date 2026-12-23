<script>
	import Ikon from '../komponen/Ikon.svelte';
	import LegendaRisiko from '../komponen/LegendaRisiko.svelte';
	import { mintaPrediksi, GalatApi, warnaRisiko, NAMA_BULAN } from '$lib/api.js';

	let { data } = $props();

	/** @type {string} */
	let polres = $state('');
	/** @type {string} */
	let tipe = $state('');
	/** @type {number} */
	let bulan = $state(5);

	/** @type {import('$lib/api.js').HasilPrediksi | null} */
	let hasil = $state(null);
	/** @type {string} */
	let galat = $state('');
	/** @type {boolean} */
	let sibuk = $state(false);

	// Isi ulang pilihan begitu data dropdown tiba.
	$effect(() => {
		if (!polres && data.polres.length > 0) polres = data.polres[0];
		if (!tipe && data.tipe.length > 0) tipe = data.tipe[0];
	});

	const bolehKirim = $derived(polres !== '' && tipe !== '' && bulan >= 1 && bulan <= 12);

	/** @param {SubmitEvent} peristiwa */
	async function kirim(peristiwa) {
		peristiwa.preventDefault();
		if (!bolehKirim || sibuk) return;

		sibuk = true;
		galat = '';
		hasil = null;
		try {
			hasil = await mintaPrediksi({ polres, tipe_laka_lantas: tipe, bulan });
		} catch (/** @type {unknown} */ e) {
			galat = e instanceof GalatApi ? e.message : 'Terjadi kesalahan yang tidak terduga.';
		} finally {
			sibuk = false;
		}
	}
</script>

<div class="judul-halaman">
	<h1>Prediksi Risiko</h1>
	<p class="subjudul">
		Pilih satu kombinasi: polres, jenis kecelakaan, dan bulan. Model hanya memakai tiga
		variabel itu — <strong>tahun tidak memengaruhi hasil</strong>.
	</p>
</div>

{#if data.galat}
	<div class="notis notis-gagal" role="alert"><strong>Gagal memuat pilihan.</strong> {data.galat}</div>
{/if}

{#if !data.modelSiap && !data.galat}
	<div class="notis notis-peringatan" role="alert">
		<strong>Model belum siap.</strong> Artefak <code class="kode">.pkl</code> gagal dimuat di backend, jadi
		prediksi tidak bisa dihitung. Jalankan <code class="kode">backend/train.py</code> lalu muat ulang halaman.
	</div>
{/if}

<div class="tata-letak">
	<section class="kartu">
		<div class="kartu-kepala">
			<h2>Pilih Kombinasi</h2>
			<span class="satuan">Langkah 1 dari 2</span>
		</div>
		<form class="formulir" onsubmit={kirim}>
			<label for="polres">Polres</label>
			<select id="polres" bind:value={polres} disabled={data.polres.length === 0}>
				{#each data.polres as p (p)}
					<option value={p}>{p}</option>
				{/each}
			</select>

			<label for="tipe">Jenis Kecelakaan</label>
			<select id="tipe" bind:value={tipe} disabled={data.tipe.length === 0}>
				{#each data.tipe as t (t)}
					<option value={t}>{t}</option>
				{/each}
			</select>

			<span class="label" id="label-bulan">Bulan</span>
			<div class="bulan-pilih" id="bulan" role="group" aria-labelledby="label-bulan">
				{#each NAMA_BULAN as nama, i (nama)}
					<button
						type="button"
						class:aktif={bulan === i + 1}
						aria-pressed={bulan === i + 1}
						onclick={() => (bulan = i + 1)}
					>
						{nama}
					</button>
				{/each}
			</div>

			<button type="submit" class="tombol kirim" disabled={!bolehKirim || sibuk}>
				{#if sibuk}
					<span class="putar" aria-hidden="true"></span> Menghitung…
				{:else}
					<Ikon nama="prediksi" ukuran={18} /> Prediksi Risiko
				{/if}
			</button>
		</form>
	</section>

	<section class="kartu hasil-area" aria-live="polite">
		<div class="kartu-kepala">
			<h2>Hasil Prediksi</h2>
			<span class="satuan">Langkah 2 dari 2</span>
		</div>

		{#if sibuk}
			<div class="kosong"><span class="putar besar" aria-hidden="true"></span> Menghitung prediksi…</div>
		{:else if hasil}
			<div class="kartu-hasil">
				<div class="status" style="--warna:{warnaRisiko(hasil.label_risiko)}">
					<span class="status-label">Tingkat risiko</span>
					<strong class="status-nilai">{hasil.label_risiko}</strong>
					<span class="status-arti">
						{#if hasil.label_risiko === 'Tinggi'}
							Kombinasi ini masuk kelompok dengan rata-rata kejadian tertinggi.
						{:else if hasil.label_risiko === 'Sedang'}
							Kombinasi ini masuk kelompok dengan rata-rata kejadian menengah.
						{:else if hasil.label_risiko === 'Rendah'}
							Kombinasi ini masuk kelompok dengan rata-rata kejadian terendah.
						{/if}
					</span>
				</div>

				<div class="skala" role="img" aria-label="Skala risiko, hasil: {hasil.label_risiko}">
					{#each ['Rendah', 'Sedang', 'Tinggi'] as tingkat (tingkat)}
						<div class="skala-ruas" class:sekarang={hasil.label_risiko === tingkat}>
							<i style="background:{warnaRisiko(tingkat)}"></i>
							<span>{tingkat}</span>
						</div>
					{/each}
				</div>

				<dl>
					<div><dt>Polres</dt><dd>{hasil.polres}</dd></div>
					<div><dt>Jenis</dt><dd>{hasil.tipe_laka_lantas}</dd></div>
					<div><dt>Bulan</dt><dd>{NAMA_BULAN[hasil.bulan - 1]}</dd></div>
					<div><dt>Cluster</dt><dd>{hasil.cluster}</dd></div>
				</dl>
				<p class="saran"><strong>Saran:</strong> {hasil.saran}</p>
			</div>
		{:else if galat}
			<div class="notis notis-gagal tanpa-jarak" role="alert"><strong>Prediksi gagal.</strong> {galat}</div>
		{:else}
			<div class="kosong">
				<Ikon nama="prediksi" ukuran={34} />
				<p>Isi formulir di samping lalu tekan <strong>Prediksi Risiko</strong>.</p>
			</div>
		{/if}

		<div class="legenda-bawah"><LegendaRisiko /></div>
	</section>
</div>

<section class="kartu catatan">
	<div class="kartu-kepala"><h2>Cara Membaca Hasil</h2></div>
	<p>
		Model mengelompokkan setiap kombinasi polres + jenis + bulan menjadi satu dari empat
		cluster, lalu
		cluster itu dipetakan ke label risiko berdasarkan peringkat rata-rata jumlah kejadian:
		cluster terendah menjadi <strong>Rendah</strong>, kedua menjadi <strong>Sedang</strong>, dan
		dua tertinggi menjadi <strong>Tinggi</strong>.
	</p>
	<p>
		Nomor cluster (0–3) bersifat teknis dan bisa tertukar kalau model dilatih ulang dengan
		data atau seed berbeda. Yang bermakna adalah label risikonya.
	</p>
	<p>
		Bulan dimasukkan ke model secara <strong>siklikal</strong> (sinus dan kosinus), sehingga
		Desember dan Januari dianggap berdekatan — sesuai kenyataan pola lalu lintas, dan
		tidak akan tertangkap kalau bulan diperlakukan sebagai angka biasa.
	</p>
</section>

<style>
	.tata-letak {
		display: grid;
		grid-template-columns: minmax(300px, 420px) minmax(0, 1fr);
		gap: 1.25rem;
		align-items: start;
		margin-bottom: 1.25rem;
	}
	@media (max-width: 900px) {
		.tata-letak {
			grid-template-columns: minmax(0, 1fr);
		}
	}
	.formulir {
		display: flex;
		flex-direction: column;
		gap: 0.45rem;
	}
	label,
	.label {
		margin-top: 0.5rem;
		font-size: 0.8rem;
		font-weight: 600;
		color: var(--teks-sedang);
	}
	select {
		height: 44px;
		padding: 0 0.8rem;
		border: 1px solid #cdd8ee;
		border-radius: 10px;
		background: #fff;
		font: inherit;
		font-size: 0.92rem;
		color: var(--teks);
	}
	select:hover:not(:disabled) {
		border-color: var(--biru);
	}
	select:disabled {
		background: #f3f6fc;
		color: var(--teks-redup);
	}
	.bulan-pilih {
		display: grid;
		grid-template-columns: repeat(4, 1fr);
		gap: 0.4rem;
	}
	.bulan-pilih button {
		height: 38px;
		border: 1px solid #cdd8ee;
		border-radius: 10px;
		background: #fff;
		font: inherit;
		font-size: 0.85rem;
		color: var(--teks-sedang);
		cursor: pointer;
	}
	.bulan-pilih button:hover {
		border-color: var(--biru);
		background: var(--biru-muda);
	}
	.bulan-pilih button.aktif {
		background: var(--biru);
		border-color: var(--biru);
		color: #fff;
		font-weight: 600;
	}
	.kirim {
		margin-top: 1.1rem;
		height: 46px;
		width: 100%;
	}
	.putar {
		width: 16px;
		height: 16px;
		border: 2px solid rgb(255 255 255 / 0.4);
		border-top-color: #fff;
		border-radius: 50%;
		animation: putar 0.7s linear infinite;
	}
	.putar.besar {
		width: 28px;
		height: 28px;
		border-color: #cdd8ee;
		border-top-color: var(--biru);
	}
	@keyframes putar {
		to {
			transform: rotate(360deg);
		}
	}
	@media (prefers-reduced-motion: reduce) {
		.putar {
			animation-duration: 3s;
		}
	}
	.hasil-area {
		min-height: 360px;
	}
	.status {
		padding: 1rem 1.2rem;
		border-radius: 14px;
		background: color-mix(in srgb, var(--warna) 12%, white);
		border: 1px solid color-mix(in srgb, var(--warna) 35%, white);
		border-left: 6px solid var(--warna);
		margin-bottom: 1rem;
	}
	.status-label {
		display: block;
		font-size: 0.75rem;
		font-weight: 600;
		text-transform: uppercase;
		letter-spacing: 0.07em;
		color: var(--teks-redup);
	}
	.status-nilai {
		display: block;
		font-size: 2.3rem;
		line-height: 1.15;
		color: var(--warna);
	}
	.status-arti {
		display: block;
		font-size: 0.85rem;
		color: var(--teks-sedang);
	}
	.skala {
		display: grid;
		grid-template-columns: repeat(3, 1fr);
		gap: 0.4rem;
		margin-bottom: 1.1rem;
	}
	.skala-ruas {
		opacity: 0.45;
	}
	.skala-ruas.sekarang {
		opacity: 1;
	}
	.skala-ruas i {
		display: block;
		height: 8px;
		border-radius: 99px;
		margin-bottom: 0.3rem;
	}
	.skala-ruas span {
		font-size: 0.75rem;
		font-weight: 600;
		color: var(--teks-sedang);
	}
	dl {
		margin: 0 0 1rem;
		border-top: 1px solid var(--garis);
	}
	dl div {
		display: flex;
		gap: 0.8rem;
		padding: 0.6rem 0;
		border-bottom: 1px solid var(--garis);
		font-size: 0.9rem;
	}
	dt {
		width: 80px;
		flex-shrink: 0;
		color: var(--teks-redup);
		font-weight: 500;
	}
	dd {
		margin: 0;
		font-weight: 600;
	}
	.saran {
		margin: 0;
		padding: 0.8rem 1rem;
		border-radius: 12px;
		background: var(--biru-muda);
		color: var(--teks);
		font-size: 0.9rem;
	}
	.kosong {
		display: flex;
		flex-direction: column;
		align-items: center;
		justify-content: center;
		gap: 0.6rem;
		min-height: 220px;
		color: var(--teks-redup);
		text-align: center;
	}
	.kosong p {
		margin: 0;
		font-size: 0.92rem;
	}
	.tanpa-jarak {
		margin-bottom: 0;
	}
	.legenda-bawah {
		margin-top: 1.1rem;
		padding-top: 0.9rem;
		border-top: 1px solid var(--garis);
	}
	.catatan p {
		margin: 0 0 0.7rem;
		font-size: 0.9rem;
		color: var(--teks-sedang);
		max-width: 80ch;
	}
	.catatan p:last-child {
		margin-bottom: 0;
	}
</style>
