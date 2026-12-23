<script>
	import { NAMA_BULAN, formatAngka } from '$lib/api.js';

	/**
	 * @typedef {Object} Baris
	 * @property {string} polres
	 * @property {number[]} nilai 12 nilai, indeks 0 = Januari
	 */

	/** @type {{ baris: Baris[] }} */
	let { baris } = $props();

	const lebarSel = 42;
	const tinggiSel = 34;
	const lebarKiri = 118;
	const lebar = $derived(lebarKiri + 12 * lebarSel);
	const tinggi = $derived(baris.length * tinggiSel + 24);

	const nilaiMaks = $derived(Math.max(1, ...baris.flatMap((b) => b.nilai)));

	/**
	 * Warna intensitas 0-1 -> skala biru, diinterpolasi manual supaya
	 * tidak perlu dependensi warna tambahan.
	 *
	 * @param {number} nilai
	 * @returns {string}
	 */
	function warna(nilai) {
		if (nilai <= 0) return '#f1f5f9';
		const t = nilai / nilaiMaks;
		const putih = 255 - (255 - 37) * t;
		const hijau = 255 - (255 - 99) * t;
		const biru = 255 - (255 - 235) * t;
		return `rgb(${Math.round(putih)}, ${Math.round(hijau)}, ${Math.round(biru)})`;
	}

	/**
	 * @param {number} nilai
	 * @returns {string}
	 */
	function teksGelap(nilai) {
		return nilai / nilaiMaks > 0.55 ? '#ffffff' : '#1e293b';
	}
</script>

<div class="bagan">
	<svg viewBox="0 0 {lebar} {tinggi}" role="img" aria-label="Peta panas polres per bulan">
		{#each NAMA_BULAN as nama, b (nama)}
			<text
				x={lebarKiri + b * lebarSel + lebarSel / 2}
				y="12"
				text-anchor="middle"
				class="sumbu"
			>
				{nama}
			</text>
		{/each}

		{#each baris as b, i (b.polres)}
			{@const y = 20 + i * tinggiSel}
			<text x="0" y={y + tinggiSel / 2} dominant-baseline="middle" class="sumbu">
				{b.polres}
			</text>
			{#each b.nilai as nilai, m (m)}
				<rect
					x={lebarKiri + m * lebarSel}
					y={y}
					width={lebarSel - 2}
					height={tinggiSel - 2}
					rx="2"
					fill={warna(nilai)}
				>
					<title>{b.polres} - {NAMA_BULAN[m]}: {formatAngka(nilai)} kejadian</title>
				</rect>
				{#if nilai > 0}
					<text
						x={lebarKiri + m * lebarSel + (lebarSel - 2) / 2}
						y={y + (tinggiSel - 2) / 2}
						text-anchor="middle"
						dominant-baseline="middle"
						class="isi"
						fill={teksGelap(nilai)}
					>
						{formatAngka(nilai)}
					</text>
				{/if}
			{/each}
		{/each}
	</svg>
</div>

<style>
	.bagan {
		overflow-x: auto;
	}
	svg {
		width: 100%;
		min-width: 620px;
		height: auto;
	}
	.sumbu {
		font-size: 10px;
		fill: #475569;
	}
	.isi {
		font-size: 9px;
		font-weight: 600;
	}
</style>
