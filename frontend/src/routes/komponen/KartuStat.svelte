<script>
	import Ikon from './Ikon.svelte';

	/** @type {{ judul: string, nilai: string, catatan?: string, ikon: string, nada?: 'biru' | 'merah' | 'oranye' | 'ungu' | 'hijau' }} */
	let { judul, nilai, catatan = '', ikon, nada = 'biru' } = $props();
</script>

<div class="stat {nada}">
	<span class="lencana-ikon"><Ikon nama={ikon} ukuran={20} /></span>
	<div class="isi">
		<span class="judul">{judul}</span>
		<strong class="nilai">{nilai}</strong>
		{#if catatan}<span class="catatan">{catatan}</span>{/if}
	</div>
</div>

<style>
	.stat {
		display: flex;
		align-items: center;
		gap: 0.75rem;
		padding: 0.95rem 0.95rem;
		border-radius: 16px;
		background: var(--pastel);
		min-width: 0;
	}
	.biru {
		--pastel: #e6eeff;
		--tegas: #2563eb;
	}
	.merah {
		--pastel: #ffe7ee;
		--tegas: #d63a6b;
	}
	.oranye {
		--pastel: #ffefdc;
		--tegas: #d9780f;
	}
	.ungu {
		--pastel: #eee8ff;
		--tegas: #6f45e8;
	}
	.hijau {
		--pastel: #def5ef;
		--tegas: #0d8f7c;
	}
	.lencana-ikon {
		display: grid;
		place-items: center;
		width: 40px;
		height: 40px;
		flex-shrink: 0;
		border-radius: 13px;
		background: #fff;
		color: var(--tegas);
		box-shadow: 0 1px 3px rgb(15 27 61 / 0.08);
	}
	.isi {
		display: flex;
		flex-direction: column;
		min-width: 0;
	}
	.judul {
		font-size: 0.8rem;
		font-weight: 600;
		color: #42506e;
	}
	.nilai {
		font-size: 1.5rem;
		line-height: 1.2;
		font-weight: 700;
		color: #0f1b3d;
		font-variant-numeric: tabular-nums;
	}
	.catatan {
		font-size: 0.75rem;
		color: #5b6987;
	}
</style>
