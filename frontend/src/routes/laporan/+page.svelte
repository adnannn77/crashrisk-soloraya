<script>
	import KeadaanGagal from '../komponen/KeadaanGagal.svelte';
	import TabelPeringkat from '../komponen/TabelPeringkat.svelte';
	import LegendaRisiko from '../komponen/LegendaRisiko.svelte';
	import Ikon from '../komponen/Ikon.svelte';
	import GrafikGaris from '$lib/components/GrafikGaris.svelte';
	import { formatAngka, warnaRisiko } from '$lib/api.js';

	let { data } = $props();

	const s = $derived(data.statistik);
	const tanggal = new Date().toLocaleDateString('id-ID', {
		day: 'numeric',
		month: 'long',
		year: 'numeric'
	});

	const barisPolres = $derived(
		s ? s.per_polres.map((/** @type {{ polres: string, total: number }} */ p) => ({ nama: p.polres, total: p.total })) : []
	);
	const barisJenis = $derived(
		s ? s.top_tipe.map((/** @type {{ tipe_laka_lantas: string, total: number }} */ t) => ({ nama: t.tipe_laka_lantas, total: t.total })) : []
	);

	/** @param {unknown} nilai */
	const sel = (nilai) => `"${String(nilai).replaceAll('"', '""')}"`;

	/** Unduh CSV dari data yang sama persis dengan yang tampil di layar. */
	function unduhCsv() {
		if (!s) return;
		const baris = [
			['Laporan CrashRisk — Risiko Kecelakaan Solo Raya'],
			['Tanggal laporan', tanggal],
			[],
			['RINGKASAN'],
			['Total kejadian', s.total_kejadian],
			['Kombinasi unik', s.total_kombinasi],
			['Rata-rata per kombinasi', s.rata2_per_kombinasi],
			['Jumlah polres', s.jumlah_polres],
			['Jenis kejadian', s.jumlah_tipe],
			[],
			['TOTAL KEJADIAN PER POLRES'],
			['Polres', 'Jumlah kejadian'],
			...[...s.per_polres].sort((a, b) => b.total - a.total).map((p) => [p.polres, p.total]),
			[],
			['10 JENIS KECELAKAAN TERBANYAK'],
			['Jenis kecelakaan', 'Jumlah kejadian'],
			...s.top_tipe.map((/** @type {{ tipe_laka_lantas: string, total: number }} */ t) => [t.tipe_laka_lantas, t.total]),
			[],
			['PROFIL CLUSTER'],
			['Cluster', 'Label risiko', 'Kombinasi', 'Total kejadian', 'Rata-rata kejadian', 'Bulan dominan', 'Polres dominan'],
			...data.cluster.map((/** @type {any} */ c) => [
				c.cluster,
				c.label_risiko,
				c.jumlah_kombinasi,
				c.total_kejadian,
				c.rata2_kejadian,
				c.bulan_dominan,
				c.polres_dominan
			])
		];
		const isi = '﻿' + baris.map((b) => b.map(sel).join(',')).join('\r\n');
		const url = URL.createObjectURL(new Blob([isi], { type: 'text/csv;charset=utf-8' }));
		const a = document.createElement('a');
		a.href = url;
		a.download = 'laporan-crashrisk.csv';
		a.click();
		URL.revokeObjectURL(url);
	}
</script>

<div class="judul-halaman kepala-laporan">
	<div>
		<h1>Laporan</h1>
		<p class="subjudul">
			Ringkasan data kecelakaan Solo Raya dalam satu halaman. Tanggal laporan: {tanggal}.
		</p>
	</div>
	{#if s}
		<div class="aksi tanpa-cetak">
			<button type="button" class="tombol sekunder" onclick={() => window.print()}>
				<Ikon nama="cetak" ukuran={17} /> Cetak / Simpan PDF
			</button>
			<button type="button" class="tombol" onclick={unduhCsv}>
				<Ikon nama="unduh" ukuran={17} /> Unduh CSV
			</button>
		</div>
	{/if}
</div>

{#if !s}
	<KeadaanGagal pesan={data.galat} />
{:else}
	<section class="kartu blok">
		<div class="kartu-kepala"><h2>1. Ringkasan</h2></div>
		<dl class="ringkasan">
			<div><dt>Total kejadian</dt><dd>{formatAngka(s.total_kejadian)}</dd></div>
			<div><dt>Kombinasi unik</dt><dd>{formatAngka(s.total_kombinasi)}</dd></div>
			<div><dt>Rata-rata per kombinasi</dt><dd>{formatAngka(s.rata2_per_kombinasi, 2)}</dd></div>
			<div><dt>Jumlah polres</dt><dd>{formatAngka(s.jumlah_polres)}</dd></div>
			<div><dt>Jenis kejadian</dt><dd>{formatAngka(s.jumlah_tipe)}</dd></div>
		</dl>
	</section>

	<section class="kartu blok">
		<div class="kartu-kepala">
			<h2>2. Tren Kejadian Bulanan</h2>
			<span class="satuan">Jumlah kejadian per bulan</span>
		</div>
		<p class="keterangan">
			Bulan tanpa data tidak disambung garisnya. Tahun berjalan hanya terisi sampai bulan
			terakhir yang tersedia di dataset.
		</p>
		<div class="grafik"><GrafikGaris deret={data.deret} /></div>
	</section>

	<section class="kartu blok">
		<div class="kartu-kepala">
			<h2>3. Kejadian per Polres</h2>
			<span class="satuan">Jumlah kejadian</span>
		</div>
		<TabelPeringkat kolomNama="Polres" baris={barisPolres} totalSemua={s.total_kejadian} perHalaman={50} />
	</section>

	<section class="kartu blok">
		<div class="kartu-kepala">
			<h2>4. Jenis Kecelakaan Terbanyak</h2>
			<span class="satuan">10 jenis teratas</span>
		</div>
		<TabelPeringkat kolomNama="Jenis kecelakaan" baris={barisJenis} totalSemua={s.total_kejadian} perHalaman={50} />
	</section>

	<section class="kartu blok">
		<div class="kartu-kepala">
			<h2>5. Profil Cluster & Tingkat Risiko</h2>
			<span class="satuan">Label dari peringkat rata-rata kejadian</span>
		</div>
		<div class="tabel-bungkus">
			<table class="tabel">
				<thead>
					<tr>
						<th>Cluster</th>
						<th>Label risiko</th>
						<th class="angka">Kombinasi</th>
						<th class="angka">Total</th>
						<th class="angka">Rata-rata</th>
						<th>Bulan dominan</th>
						<th>Polres dominan</th>
					</tr>
				</thead>
				<tbody>
					{#each data.cluster as c (c.cluster)}
						<tr>
							<td class="angka">{c.cluster}</td>
							<td>
								<span class="lencana" style="background:{warnaRisiko(c.label_risiko)}">{c.label_risiko}</span>
							</td>
							<td class="angka">{formatAngka(c.jumlah_kombinasi)}</td>
							<td class="angka">{formatAngka(c.total_kejadian)}</td>
							<td class="angka">{formatAngka(c.rata2_kejadian, 2)}</td>
							<td>{c.bulan_dominan}</td>
							<td>{c.polres_dominan}</td>
						</tr>
					{/each}
				</tbody>
			</table>
		</div>
		<div class="legenda-bawah"><LegendaRisiko /></div>
	</section>
{/if}

<style>
	.kepala-laporan {
		display: flex;
		flex-wrap: wrap;
		align-items: flex-end;
		justify-content: space-between;
		gap: 1rem;
	}
	.aksi {
		display: flex;
		flex-wrap: wrap;
		gap: 0.6rem;
	}
	.blok {
		margin-bottom: 1.25rem;
	}
	.ringkasan {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
		gap: 0.8rem;
		margin: 0;
	}
	.ringkasan div {
		padding: 0.8rem 1rem;
		border-radius: 12px;
		background: #f6f8fd;
		border: 1px solid var(--garis);
	}
	dt {
		font-size: 0.75rem;
		font-weight: 600;
		color: var(--teks-redup);
	}
	dd {
		margin: 0.1rem 0 0;
		font-size: 1.45rem;
		font-weight: 700;
		font-variant-numeric: tabular-nums;
	}
	.legenda-bawah {
		margin-top: 1rem;
	}
</style>
