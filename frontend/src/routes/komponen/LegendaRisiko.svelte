<script>
	import { warnaRisiko } from '$lib/api.js';

	/** Keterangan mengikuti aturan pelabelan model: berdasarkan peringkat rata-rata kejadian cluster. */
	const butir = [
		{ label: 'Rendah', arti: 'rata-rata kejadian terendah' },
		{ label: 'Sedang', arti: 'rata-rata kejadian menengah' },
		{ label: 'Tinggi', arti: 'rata-rata kejadian tertinggi' }
	];
</script>

<ul class="legenda" aria-label="Legenda tingkat risiko">
	{#each butir as b (b.label)}
		<li>
			<span class="titik" style="background:{warnaRisiko(b.label)}"></span>
			<strong>{b.label}</strong>
			<span class="arti">{b.arti}</span>
		</li>
	{/each}
</ul>

<style>
	.legenda {
		display: flex;
		flex-wrap: wrap;
		gap: 0.5rem 1.2rem;
		margin: 0;
		padding: 0;
		list-style: none;
		font-size: 0.8rem;
		color: var(--teks-redup);
	}
	li {
		display: inline-flex;
		align-items: center;
		gap: 0.4rem;
	}
	strong {
		color: var(--teks);
	}
	.titik {
		width: 10px;
		height: 10px;
		border-radius: 50%;
	}
</style>
