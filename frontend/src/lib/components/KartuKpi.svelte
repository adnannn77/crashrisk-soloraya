<script>
	/** @type {{ judul: string, nilai: string, catatan?: string, warna?: string }} */
	let { judul, nilai, catatan = '', warna = '#0f172a' } = $props();
</script>

<div class="kartu">
	<p class="judul">{judul}</p>
	<p class="nilai" style="color:{warna}">{nilai}</p>
	{#if catatan}
		<p class="catatan">{catatan}</p>
	{/if}
</div>

<style>
	.kartu {
		background: #fff;
		border: 1px solid #e2e8f0;
		border-radius: 10px;
		padding: 1rem 1.1rem;
		display: flex;
		flex-direction: column;
		gap: 0.25rem;
		min-width: 0;
	}
	.judul {
		margin: 0;
		font-size: 0.75rem;
		text-transform: uppercase;
		letter-spacing: 0.04em;
		color: #64748b;
	}
	.nilai {
		margin: 0;
		font-size: 1.6rem;
		font-weight: 700;
		line-height: 1.2;
	}
	.catatan {
		margin: 0;
		font-size: 0.75rem;
		color: #94a3b8;
	}
</style>
