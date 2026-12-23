<script>
	import { NAMA_BULAN } from '$lib/api.js';

	/**
	 * @typedef {Object} Deret
	 * @property {number} tahun
	 * @property {number[]} nilai 12 nilai, indeks 0 = Januari
	 * @property {number[]} tersedia bulan yang benar-benar punya data
	 */

	/** @type {{ deret: Deret[], lebar?: number, tinggi?: number }} */
	let { deret, lebar = 640, tinggi = 260 } = $props();

	const padKiri = 44;
	const padBawah = 28;
	const padAtas = 12;
	const lebarPlot = $derived(lebar - padKiri - 8);
	const tinggiPlot = $derived(tinggi - padAtas - padBawah);

	const palet = ['#2563eb', '#dc2626', '#16a34a', '#d97706'];

	const nilaiMaks = $derived(
		Math.max(1, ...deret.flatMap((d) => d.nilai.filter((n) => n > 0)))
	);

	/** @param {number} indeks 0-11 */
	function xUntuk(indeks) {
		return padKiri + (indeks / 11) * lebarPlot;
	}

	/** @param {number} nilai */
	function yUntuk(nilai) {
		return padAtas + tinggiPlot - (nilai / nilaiMaks) * tinggiPlot;
	}

	/**
	 * Ruas garis hanya dibuat di antara bulan yang dua-duanya punya data,
	 * supaya bulan yang belum ada (mis. 2026 baru sampai Mei) tidak
	 * disambung oleh garis yang menyesatkan.
	 *
	 * @param {Deret} d
	 * @returns {Array<{ x: number, y: number }>}
	 */
	function titikTersambung(d) {
		/** @type {Array<{ x: number, y: number }>} */
		const titik = [];
		for (let i = 0; i < 12; i += 1) {
			if (!d.tersedia.includes(i + 1) || d.nilai[i] <= 0) continue;
			titik.push({ x: xUntuk(i), y: yUntuk(d.nilai[i]) });
		}
		return titik;
	}

	const garis = $derived(deret.map(titikTersambung));
	const tik = $derived(Array.from({ length: 5 }, (_, i) => (nilaiMaks / 4) * i).reverse());
</script>

<div class="bagan">
	<svg viewBox="0 0 {lebar} {tinggi}" role="img" aria-label="Grafik garis tren kejadian bulanan">
		<!-- Garis kisi + label sumbu Y -->
		{#each tik as t, i (i)}
			{@const y = padAtas + (tinggiPlot / 4) * i}
			<line x1={padKiri} y1={y} x2={padKiri + lebarPlot} y2={y} class="kisi" />
			<text x={padKiri - 8} y={y} text-anchor="end" dominant-baseline="middle" class="sumbu">
				{Math.round(t)}
			</text>
		{/each}

		<!-- Label bulan -->
		{#each NAMA_BULAN as nama, i (nama)}
			<text
				x={xUntuk(i)}
				y={tinggi - padBawah + 16}
				text-anchor="middle"
				class="sumbu"
			>
				{nama}
			</text>
		{/each}

		<!-- Satu garis per tahun -->
		{#each garis as titik, s (deret[s]?.tahun)}
			{#if titik.length > 1}
				<polyline
					points={titik.map((p) => `${p.x},${p.y}`).join(' ')}
					fill="none"
					stroke={palet[s % palet.length]}
					stroke-width="2.5"
					stroke-linejoin="round"
				/>
			{/if}
			{#each titik as p (p.x)}
				<circle cx={p.x} cy={p.y} r="3.5" fill={palet[s % palet.length]} />
			{/each}
		{/each}
	</svg>

	<div class="kunci">
		{#each deret as d, s (d.tahun)}
			<span class="butir">
				<i style="background:{palet[s % palet.length]}"></i>
				{d.tahun}
				{#if d.tersedia.length < 12}
					<em>(s.d. {d.tersedia.length} bulan)</em>
				{/if}
			</span>
		{/each}
	</div>
</div>

<style>
	.bagan {
		overflow-x: auto;
	}
	svg {
		width: 100%;
		min-width: 420px;
		height: auto;
	}
	.kisi {
		stroke: #e2e8f0;
		stroke-width: 1;
	}
	.sumbu {
		font-size: 10px;
		fill: #64748b;
	}
	.kunci {
		display: flex;
		flex-wrap: wrap;
		gap: 1rem;
		margin-top: 0.5rem;
		font-size: 0.8rem;
		color: #475569;
	}
	.butir {
		display: inline-flex;
		align-items: center;
		gap: 0.35rem;
	}
	.butir i {
		width: 12px;
		height: 3px;
		border-radius: 2px;
	}
	.butir em {
		color: #94a3b8;
		font-style: normal;
	}
</style>
