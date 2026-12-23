<script>
	import { page } from '$app/state';
	import { goto } from '$app/navigation';
	import KeadaanGagal from '../komponen/KeadaanGagal.svelte';
	import TabelPeringkat from '../komponen/TabelPeringkat.svelte';
	import Ikon from '../komponen/Ikon.svelte';
	import { formatAngka } from '$lib/api.js';

	let { data } = $props();

	const s = $derived(data.statistik);

	let q = $state('');
	/** @type {'semua' | 'polres' | 'jenis'} */
	let tampil = $state('semua');

	// Kata kunci awal bisa datang dari kolom pencarian di header (?q=...).
	$effect(() => {
		q = page.url.searchParams.get('q') ?? '';
	});

	const barisPolres = $derived(
		s ? s.per_polres.map((/** @type {{ polres: string, total: number }} */ p) => ({ nama: p.polres, total: p.total })) : []
	);
	const barisJenis = $derived(
		s ? s.top_tipe.map((/** @type {{ tipe_laka_lantas: string, total: number }} */ t) => ({ nama: t.tipe_laka_lantas, total: t.total })) : []
	);

	/** @param {string} nilai */
	function ubahCari(nilai) {
		q = nilai;
		// Samakan dengan alamat halaman tanpa menambah riwayat browser.
		goto(nilai.trim() ? `?q=${encodeURIComponent(nilai.trim())}` : '?', {
			replaceState: true,
			keepFocus: true,
			noScroll: true
		});
	}
</script>

<div class="judul-halaman">
	<h1>Data Kecelakaan</h1>
	<p class="subjudul">
		Jumlah kejadian per polres dan per jenis kecelakaan. Klik judul kolom untuk mengurutkan,
		atau ketik di kolom pencarian untuk menyaring.
	</p>
</div>

{#if !s}
	<KeadaanGagal pesan={data.galat} />
{:else}
	<div class="alat kartu">
		<label class="cari-lokal">
			<Ikon nama="cari" ukuran={18} />
			<input
				type="search"
				value={q}
				oninput={(e) => ubahCari(e.currentTarget.value)}
				placeholder="Cari polres atau jenis kecelakaan…"
				aria-label="Cari polres atau jenis kecelakaan"
			/>
		</label>
		<label class="pilih">
			<span>Tampilkan</span>
			<select bind:value={tampil}>
				<option value="semua">Semua data</option>
				<option value="polres">Per polres</option>
				<option value="jenis">Per jenis kecelakaan</option>
			</select>
		</label>
		<span class="total">Total {formatAngka(s.total_kejadian)} kejadian</span>
	</div>

	{#if tampil !== 'jenis'}
		<section class="kartu blok">
			<div class="kartu-kepala">
				<h2>Per Polres</h2>
				<span class="satuan">{s.jumlah_polres} polres · jumlah kejadian</span>
			</div>
			<TabelPeringkat kolomNama="Polres" baris={barisPolres} totalSemua={s.total_kejadian} {q} />
		</section>
	{/if}

	{#if tampil !== 'polres'}
		<section class="kartu blok">
			<div class="kartu-kepala">
				<h2>Per Jenis Kecelakaan</h2>
				<span class="satuan">10 jenis terbanyak dari {s.jumlah_tipe} jenis</span>
			</div>
			<TabelPeringkat kolomNama="Jenis kecelakaan" baris={barisJenis} totalSemua={s.total_kejadian} {q} />
		</section>
	{/if}

	<p class="catatan">
		Data yang tersedia dari sistem berupa jumlah kejadian per polres dan jenis kecelakaan.
		Rincian per kejadian, lokasi, dan korban belum disediakan oleh API.
	</p>
{/if}

<style>
	.alat {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: 0.8rem 1.2rem;
		margin-bottom: 1.25rem;
		padding: 0.9rem 1.1rem;
	}
	.cari-lokal {
		flex: 1 1 280px;
		display: flex;
		align-items: center;
		gap: 0.6rem;
		height: 42px;
		padding: 0 0.9rem;
		border: 1px solid var(--garis);
		border-radius: 12px;
		background: #f8faff;
		color: var(--teks-redup);
	}
	.cari-lokal:focus-within {
		border-color: var(--biru);
		box-shadow: 0 0 0 3px rgb(37 99 235 / 0.15);
	}
	.cari-lokal input {
		flex: 1;
		min-width: 0;
		border: 0;
		outline: 0;
		background: transparent;
		font: inherit;
		font-size: 0.9rem;
		color: var(--teks);
	}
	.pilih {
		display: flex;
		align-items: center;
		gap: 0.6rem;
		font-size: 0.82rem;
		font-weight: 600;
		color: var(--teks-redup);
	}
	select {
		height: 42px;
		padding: 0 0.8rem;
		border: 1px solid var(--garis);
		border-radius: 12px;
		background: #fff;
		font: inherit;
		font-size: 0.9rem;
		color: var(--teks);
	}
	.total {
		margin-left: auto;
		font-size: 0.85rem;
		font-weight: 600;
		color: var(--biru);
	}
	.blok {
		margin-bottom: 1.25rem;
	}
	.catatan {
		font-size: 0.8rem;
		color: var(--teks-redup);
	}
</style>
