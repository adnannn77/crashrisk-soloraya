<script>
	/** @type {{ pesan?: string | null }} */
	let { pesan = null } = $props();
</script>

<div class="gagal" role="alert">
	<span class="tanda">!</span>
	<div>
		<h2>Data belum bisa dimuat</h2>
		<p>{pesan ?? 'Data statistik tidak tersedia.'}</p>
		<p class="petunjuk">
			Pastikan backend berjalan: <code class="kode">.venv/bin/python -m uvicorn main:app --port 8000</code>
			di dalam folder <code class="kode">backend/</code>, lalu muat ulang halaman.
		</p>
	</div>
</div>

<style>
	.gagal {
		display: flex;
		gap: 1rem;
		padding: 1.25rem 1.4rem;
		border-radius: 16px;
		background: #fff1f3;
		border: 1px solid #f6c2cb;
		color: #7a1f33;
	}
	.tanda {
		display: grid;
		place-items: center;
		width: 34px;
		height: 34px;
		flex-shrink: 0;
		border-radius: 50%;
		background: #d63a6b;
		color: #fff;
		font-weight: 700;
	}
	h2 {
		margin: 0 0 0.25rem;
		font-size: 1.05rem;
	}
	p {
		margin: 0 0 0.5rem;
		font-size: 0.9rem;
	}
	.petunjuk {
		margin: 0;
		font-size: 0.82rem;
	}
</style>
