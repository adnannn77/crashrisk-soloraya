<script>
	import { formatAngka } from '$lib/api.js';

	/**
	 * @typedef {Object} Batang
	 * @property {string} label
	 * @property {number} nilai
	 * @property {string} [warna]
	 */

	/** @type {{ data: Batang[], satuan?: string, lebar?: number, tinggiBaris?: number, maks?: number }} */
	let {
		data,
		satuan = '',
		lebar = 560,
		tinggiBaris = 30,
		maks = 0
	} = $props();

	const tinggi = $derived(data.length * tinggiBaris + 24);
	const nilaiMaks = $derived(maks > 0 ? maks : Math.max(1, ...data.map((d) => d.nilai)));
	const lebarNilai = 92;
	const lebarBatang = $derived(lebar - lebarNilai - 8);
</script>

<div class="bagan">
	<svg
		viewBox="0 0 {lebar} {tinggi}"
		role="img"
		aria-label="Diagram batang perbandingan jumlah"
	>
		{#each data as d, i (i)}
			{@const y = i * tinggiBaris + 6}
			{@const panjang = Math.max(2, (d.nilai / nilaiMaks) * lebarBatang)}
			<text x="0" y={y + tinggiBaris / 2} dominant-baseline="middle" class="label">
				{i}
			</text>
			<rect
				x={lebarNilai}
				y={y + 4}
				width={panjang}
				height={tinggiBaris - 12}
				rx="3"
				fill={d.warna ?? '#2563eb'}
			/>
			<text
				x={lebarNilai + panjang + 6}
				y={y + tinggiBaris / 2}
				dominant-baseline="middle"
				class="nilai"
			>
				{formatAngka(d.nilai)}{satuan}
			</text>
		{/each}
	</svg>
</div>

<style>
	.bagan {
		overflow-x: auto;
	}
	svg {
		width: 100%;
		min-width: 380px;
		height: auto;
	}
	.label {
		font-size: 11px;
		fill: #475569;
		text-anchor: start;
	}
	.nilai {
		font-size: 11px;
		fill: #0f172a;
		font-weight: 600;
		text-anchor: start;
	}
</style>
