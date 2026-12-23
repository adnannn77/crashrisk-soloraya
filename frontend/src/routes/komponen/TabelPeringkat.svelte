<script>
	import { formatAngka } from '$lib/api.js';
	import Ikon from './Ikon.svelte';

	/**
	 * Tabel peringkat yang bisa diurutkan, dicari (lewat `q`), dan dipaginasi.
	 * Hanya menampilkan data yang diberikan induknya: tidak ada angka buatan.
	 * @type {{ kolomNama: string, baris: { nama: string, total: number }[], totalSemua: number, q?: string, perHalaman?: number }}
	 */
	let { kolomNama, baris, totalSemua, q = '', perHalaman = 10 } = $props();

	/** @type {'nama' | 'total'} */
	let kunci = $state('total');
	/** @type {'asc' | 'desc'} */
	let arah = $state('desc');
	let hal = $state(1);

	// Peringkat selalu dihitung dari jumlah kejadian terbesar, apa pun urutan tampilannya.
	const peringkat = $derived(
		new Map([...baris].sort((a, b) => b.total - a.total).map((b, i) => [b.nama, i + 1]))
	);

	const tersaring = $derived.by(() => {
		const kata = q.trim().toLowerCase();
		const hasil = kata ? baris.filter((b) => b.nama.toLowerCase().includes(kata)) : [...baris];
		hasil.sort((a, b) => {
			const selisih = kunci === 'nama' ? a.nama.localeCompare(b.nama, 'id') : a.total - b.total;
			return arah === 'asc' ? selisih : -selisih;
		});
		return hasil;
	});

	const jumlahHalaman = $derived(Math.max(1, Math.ceil(tersaring.length / perHalaman)));
	const halAktif = $derived(Math.min(hal, jumlahHalaman));
	const tampil = $derived(tersaring.slice((halAktif - 1) * perHalaman, halAktif * perHalaman));

	$effect(() => {
		q;
		hal = 1;
	});

	/** @param {'nama' | 'total'} k */
	function urutkan(k) {
		if (kunci === k) arah = arah === 'asc' ? 'desc' : 'asc';
		else {
			kunci = k;
			arah = k === 'nama' ? 'asc' : 'desc';
		}
		hal = 1;
	}

	/** @param {'nama' | 'total'} k */
	const ariaUrut = (k) => (kunci === k ? (arah === 'asc' ? 'ascending' : 'descending') : 'none');
</script>

<div class="tabel-bungkus">
	<table class="tabel">
		<thead>
			<tr>
				<th class="sempit">Peringkat</th>
				<th aria-sort={ariaUrut('nama')}>
					<button type="button" class="urut" onclick={() => urutkan('nama')}>
						{kolomNama} <Ikon nama="urut" ukuran={14} />
					</button>
				</th>
				<th class="angka" aria-sort={ariaUrut('total')}>
					<button type="button" class="urut kanan" onclick={() => urutkan('total')}>
						Jumlah kejadian <Ikon nama="urut" ukuran={14} />
					</button>
				</th>
				<th class="porsi-kolom">Porsi dari total</th>
			</tr>
		</thead>
		<tbody>
			{#each tampil as b (b.nama)}
				{@const persen = totalSemua > 0 ? (b.total / totalSemua) * 100 : 0}
				<tr>
					<td class="sempit"><span class="no">{peringkat.get(b.nama)}</span></td>
					<td class="nama">{b.nama}</td>
					<td class="angka">{formatAngka(b.total)}</td>
					<td class="porsi-kolom">
						<div class="porsi">
							<span class="batang"><i style="width:{Math.min(persen, 100)}%"></i></span>
							<span class="persen">{formatAngka(persen, 1)}%</span>
						</div>
					</td>
				</tr>
			{:else}
				<tr>
					<td colspan="4" class="kosong">
						Tidak ada data yang cocok dengan “{q}”.
					</td>
				</tr>
			{/each}
		</tbody>
	</table>
</div>

{#if jumlahHalaman > 1}
	<div class="halaman-nav tanpa-cetak">
		<span>Halaman {halAktif} dari {jumlahHalaman} · {tersaring.length} baris</span>
		<div>
			<button type="button" class="tombol sekunder kecil" disabled={halAktif <= 1} onclick={() => (hal = halAktif - 1)}>
				Sebelumnya
			</button>
			<button type="button" class="tombol sekunder kecil" disabled={halAktif >= jumlahHalaman} onclick={() => (hal = halAktif + 1)}>
				Berikutnya
			</button>
		</div>
	</div>
{/if}

<style>
	.sempit {
		width: 1%;
		white-space: nowrap;
	}
	.no {
		display: inline-grid;
		place-items: center;
		min-width: 28px;
		height: 28px;
		padding: 0 0.3rem;
		border-radius: 8px;
		background: var(--biru-muda);
		color: var(--biru);
		font-size: 0.78rem;
		font-weight: 700;
	}
	.nama {
		font-weight: 600;
		color: var(--teks);
	}
	.urut {
		display: inline-flex;
		align-items: center;
		gap: 0.3rem;
		padding: 0;
		border: 0;
		background: none;
		color: inherit;
		font: inherit;
		text-transform: inherit;
		letter-spacing: inherit;
		cursor: pointer;
	}
	.urut:hover {
		color: var(--biru);
	}
	.kanan {
		margin-left: auto;
	}
	.porsi-kolom {
		min-width: 170px;
	}
	.porsi {
		display: flex;
		align-items: center;
		gap: 0.6rem;
	}
	.batang {
		flex: 1;
		height: 8px;
		border-radius: 99px;
		background: var(--biru-muda);
		overflow: hidden;
	}
	.batang i {
		display: block;
		height: 100%;
		border-radius: 99px;
		background: var(--biru);
	}
	.persen {
		width: 3.2rem;
		text-align: right;
		font-size: 0.8rem;
		font-variant-numeric: tabular-nums;
		color: var(--teks-redup);
	}
	.kosong {
		padding: 1.8rem 1rem;
		text-align: center;
		color: var(--teks-redup);
	}
	.halaman-nav {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		justify-content: space-between;
		gap: 0.6rem;
		margin-top: 0.9rem;
		font-size: 0.82rem;
		color: var(--teks-redup);
	}
	.halaman-nav div {
		display: flex;
		gap: 0.4rem;
	}
</style>
