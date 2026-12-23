<script>
	import KartuStat from './komponen/KartuStat.svelte';
	import KeadaanGagal from './komponen/KeadaanGagal.svelte';
	import LegendaRisiko from './komponen/LegendaRisiko.svelte';
	import IlustrasiJalan from './komponen/IlustrasiJalan.svelte';
	import Ikon from './komponen/Ikon.svelte';
	import GrafikBatang from '$lib/components/GrafikBatang.svelte';
	import GrafikGaris from '$lib/components/GrafikGaris.svelte';
	import PetaPanas from '$lib/components/PetaPanas.svelte';
	import { formatAngka, warnaRisiko } from '$lib/api.js';

	let { data } = $props();

	const s = $derived(data.statistik);

	// Peringkat polres: urutan sama dengan grafik "Total Kejadian per Polres".
	const polresUrut = $derived(s ? [...s.per_polres].sort((a, b) => b.total - a.total) : []);
	const totalKombinasiCluster = $derived(
		(data.cluster ?? []).reduce((jumlah, c) => jumlah + c.jumlah_kombinasi, 0)
	);
</script>

{#if !s}
	<div class="judul-halaman">
		<h1>Beranda</h1>
	</div>
	<KeadaanGagal pesan={data.galat} />
{:else}
	<section class="sambutan">
		<div class="teks">
			<p class="label">Dashboard Solo Raya</p>
			<h1>Selamat datang di CrashRisk</h1>
			<p>
				CrashRisk membantu membaca pola kecelakaan lalu lintas di 7 Polres Solo Raya. Data
				dikelompokkan dengan KMeans menjadi tingkat risiko <strong>rendah, sedang, dan tinggi</strong>
				per polres, jenis kecelakaan, dan bulan.
			</p>
			<p class="sumber">
				Ringkasan 1.572 baris data Solo Raya dari 36.427 baris nasional.
			</p>
			<div class="aksi">
				<a class="tombol" href="/prediksi">Coba Prediksi Risiko <Ikon nama="panah" ukuran={17} /></a>
				<a class="tombol sekunder" href="/laporan">Lihat Laporan</a>
			</div>
		</div>
		<div class="gambar"><IlustrasiJalan /></div>
	</section>

	<div class="kpi" aria-label="Statistik utama">
		<KartuStat judul="Total Kejadian" nilai={formatAngka(s.total_kejadian)} catatan="7 Polres Solo Raya" ikon="kejadian" nada="merah" />
		<KartuStat judul="Kombinasi Unik" nilai={formatAngka(s.total_kombinasi)} catatan="polres × tipe × bulan" ikon="kombinasi" nada="biru" />
		<KartuStat judul="Rata-rata per Kombinasi" nilai={formatAngka(s.rata2_per_kombinasi, 2)} catatan="kejadian" ikon="rata" nada="oranye" />
		<KartuStat judul="Jumlah Polres" nilai={formatAngka(s.jumlah_polres)} catatan="satuan wilayah" ikon="polres" nada="ungu" />
		<KartuStat judul="Jenis Kejadian" nilai={formatAngka(s.jumlah_tipe)} catatan="tipe kecelakaan" ikon="jenis" nada="hijau" />
	</div>

	<div class="baris dua-satu">
		<section class="kartu">
			<div class="kartu-kepala">
				<h2>Tren Kejadian Bulanan</h2>
				<span class="satuan">Jumlah kejadian per bulan, per tahun</span>
			</div>
			<p class="keterangan">
				Bulan tanpa data tidak disambung garisnya. Tahun berjalan hanya terisi sampai bulan
				terakhir yang tersedia di dataset.
			</p>
			<div class="grafik"><GrafikGaris deret={data.deret} /></div>
		</section>

		<section class="kartu">
			<div class="kartu-kepala">
				<h2>Ringkasan Risiko</h2>
				<span class="satuan">Hasil pengelompokan model</span>
			</div>
			<ul class="ringkas">
				{#each data.cluster as c (c.cluster)}
					{@const persen = totalKombinasiCluster > 0 ? (c.jumlah_kombinasi / totalKombinasiCluster) * 100 : 0}
					<li>
						<div class="ringkas-atas">
							<span class="lencana" style="background:{warnaRisiko(c.label_risiko)}">{c.label_risiko}</span>
							<span class="ringkas-angka">{formatAngka(c.jumlah_kombinasi)} kombinasi</span>
						</div>
						<div class="batang"><i style="width:{persen}%; background:{warnaRisiko(c.label_risiko)}"></i></div>
						<span class="ringkas-catatan">
							Rata-rata {formatAngka(c.rata2_kejadian, 2)} kejadian · {c.polres_dominan}
						</span>
					</li>
				{/each}
			</ul>
			<LegendaRisiko />
			<a class="tombol sekunder lebar" href="/prediksi">Prediksi kombinasi tertentu</a>
		</section>
	</div>

	<div class="baris dua-dua">
		<section class="kartu">
			<div class="kartu-kepala">
				<h2>Total Kejadian per Polres</h2>
				<span class="satuan">Jumlah kejadian</span>
			</div>
			<div class="grafik">
				<GrafikBatang
					data={[...s.per_polres]
						.sort((a, b) => b.total - a.total)
						.map((p) => ({ label: p.polres, nilai: p.total }))}
				/>
			</div>
		</section>

		<section class="kartu">
			<div class="kartu-kepala">
				<h2>Polres dengan Kejadian Tertinggi</h2>
				<a class="tautan" href="/data-kecelakaan">Lihat semua</a>
			</div>
			<div class="tabel-bungkus">
				<table class="tabel">
					<thead>
						<tr>
							<th>No</th>
							<th>Polres</th>
							<th class="angka">Kejadian</th>
							<th class="angka">Porsi</th>
						</tr>
					</thead>
					<tbody>
						{#each polresUrut as p, i (p.polres)}
							<tr>
								<td><span class="no">{i + 1}</span></td>
								<td class="tebal">{p.polres}</td>
								<td class="angka">{formatAngka(p.total)}</td>
								<td class="angka">{formatAngka((p.total / s.total_kejadian) * 100, 1)}%</td>
							</tr>
						{/each}
					</tbody>
				</table>
			</div>
		</section>

	</div>

	<section class="kartu bawah">
		<div class="kartu-kepala">
			<h2>10 Jenis Kecelakaan Terbanyak</h2>
			<span class="satuan">Jumlah kejadian</span>
		</div>
		<div class="grafik">
			<GrafikBatang
				data={s.top_tipe.map((t) => ({
					label: t.tipe_laka_lantas.length > 34
						? t.tipe_laka_lantas.slice(0, 32) + '…'
						: t.tipe_laka_lantas,
					nilai: t.total
				}))}
				lebar={620}
			/>
		</div>
	</section>

	<section class="kartu bawah">
		<div class="kartu-kepala">
			<h2>Peta Panas: Polres × Bulan</h2>
			<span class="satuan">Jumlah kejadian per sel</span>
		</div>
		<p class="keterangan">Jumlah kejadian per kombinasi polres dan bulan. Arahkan kursor ke sel untuk angka pasti.</p>
		<div class="grafik"><PetaPanas baris={s.heatmap} /></div>
	</section>

	<section class="kartu bawah">
		<div class="kartu-kepala">
			<h2>Profil Cluster</h2>
			<span class="satuan">Label dari peringkat rata-rata kejadian</span>
		</div>
		<p class="keterangan">
			Label risiko diturunkan dari peringkat rata-rata kejadian tiap cluster, bukan dari
			nomor cluster — nomor cluster bisa tertukar kalau model dilatih ulang.
		</p>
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
								<span class="lencana" style="background:{warnaRisiko(c.label_risiko)}">
									{c.label_risiko}
								</span>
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
	</section>
{/if}

<style>
	.sambutan {
		display: grid;
		grid-template-columns: minmax(0, 1.5fr) minmax(0, 1fr);
		gap: 1.5rem;
		align-items: center;
		margin-bottom: 1.25rem;
		padding: 1.8rem 2rem;
		border-radius: 20px;
		background: linear-gradient(120deg, #eaf1ff, #f6f9ff 70%);
		border: 1px solid #d5e1fb;
	}
	.label {
		margin: 0 0 0.4rem;
		font-size: 0.74rem;
		font-weight: 700;
		text-transform: uppercase;
		letter-spacing: 0.1em;
		color: var(--biru);
	}
	.sambutan h1 {
		margin: 0 0 0.6rem;
		font-size: 1.9rem;
		line-height: 1.2;
		letter-spacing: -0.015em;
	}
	.sambutan p {
		margin: 0 0 0.6rem;
		color: var(--teks-sedang);
		max-width: 60ch;
	}
	.sambutan .sumber {
		font-size: 0.85rem;
		color: var(--teks-redup);
	}
	.aksi {
		display: flex;
		flex-wrap: wrap;
		gap: 0.6rem;
		margin-top: 1rem;
	}
	.gambar {
		max-width: 420px;
		justify-self: end;
		width: 100%;
	}
	.kpi {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(165px, 1fr));
		gap: 0.9rem;
		margin-bottom: 1.25rem;
	}
	.baris {
		display: grid;
		gap: 1.25rem;
		margin-bottom: 1.25rem;
		align-items: stretch;
	}
	.dua-satu {
		grid-template-columns: minmax(0, 2fr) minmax(280px, 1fr);
	}
	.dua-dua {
		grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
	}
	.bawah {
		margin-bottom: 1.25rem;
	}
	.ringkas {
		list-style: none;
		margin: 0 0 1rem;
		padding: 0;
		display: grid;
		gap: 0.95rem;
	}
	.ringkas-atas {
		display: flex;
		align-items: center;
		justify-content: space-between;
		gap: 0.5rem;
		margin-bottom: 0.35rem;
	}
	.ringkas-angka {
		font-size: 0.82rem;
		font-weight: 600;
		color: var(--teks-sedang);
	}
	.batang {
		height: 8px;
		border-radius: 99px;
		background: #edf1fa;
		overflow: hidden;
	}
	.batang i {
		display: block;
		height: 100%;
		border-radius: 99px;
	}
	.ringkas-catatan {
		display: block;
		margin-top: 0.3rem;
		font-size: 0.75rem;
		color: var(--teks-redup);
	}
	.lebar {
		display: flex;
		width: 100%;
		margin-top: 1rem;
	}
	.tautan {
		font-size: 0.82rem;
		font-weight: 600;
		color: var(--biru);
		text-decoration: none;
	}
	.tautan:hover {
		text-decoration: underline;
	}
	.no {
		display: inline-grid;
		place-items: center;
		min-width: 28px;
		height: 28px;
		border-radius: 8px;
		background: var(--biru-muda);
		color: var(--biru);
		font-size: 0.78rem;
		font-weight: 700;
	}
	.tebal {
		font-weight: 600;
		color: var(--teks);
	}

	@media (max-width: 1180px) {
		.dua-satu,
		.dua-dua {
			grid-template-columns: minmax(0, 1fr);
		}
	}
	@media (max-width: 560px) {
		.kpi {
			grid-template-columns: minmax(0, 1fr);
		}
	}
	@media (max-width: 760px) {
		.sambutan {
			grid-template-columns: minmax(0, 1fr);
			padding: 1.3rem 1.2rem;
		}
		.gambar {
			justify-self: center;
			max-width: 320px;
		}
		.sambutan h1 {
			font-size: 1.5rem;
		}
	}
</style>
