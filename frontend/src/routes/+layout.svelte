<script>
	import { page, navigating } from '$app/state';
	import { goto } from '$app/navigation';
	import Ikon from './komponen/Ikon.svelte';

	let { children, data } = $props();

	/** @type {{ href: string, label: string, ikon: string }[]} */
	const menu = [
		{ href: '/', label: 'Beranda', ikon: 'beranda' },
		{ href: '/data-kecelakaan', label: 'Data Kecelakaan', ikon: 'tabel' },
		{ href: '/prediksi', label: 'Prediksi Risiko', ikon: 'prediksi' },
		{ href: '/laporan', label: 'Laporan', ikon: 'laporan' }
	];

	let menuBuka = $state(false);
	let kataCari = $state('');

	/** @param {string} href */
	const aktif = (href) =>
		href === '/' ? page.url.pathname === '/' : page.url.pathname.startsWith(href);

	// Tutup laci menu (layar kecil) setiap kali pindah halaman.
	$effect(() => {
		page.url.pathname;
		menuBuka = false;
	});

	/** @param {SubmitEvent} e */
	function cari(e) {
		e.preventDefault();
		const k = kataCari.trim();
		goto(k ? `/data-kecelakaan?q=${encodeURIComponent(k)}` : '/data-kecelakaan');
	}

	const sistem = $derived(data.sistem);
</script>

<svelte:head>
	<title>CrashRisk — Risiko Kecelakaan Solo Raya</title>
	<link rel="preconnect" href="https://fonts.googleapis.com" />
	<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin="anonymous" />
	<link
		rel="stylesheet"
		href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap"
	/>
</svelte:head>

{#if navigating.to}
	<div class="progres tanpa-cetak" role="progressbar" aria-label="Memuat halaman"><i></i></div>
{/if}

<div class="aplikasi">
	<aside class="sisi tanpa-cetak" class:terbuka={menuBuka} aria-label="Sidebar">
		<a class="merek" href="/">
			<span class="logo" aria-hidden="true">
				<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
					<path d="M3 17c4.5 0 3.5-10 9-10s4.5 10 9 10" />
					<circle cx="12" cy="7" r="1.3" fill="currentColor" />
				</svg>
			</span>
			<span class="nama">CrashRisk</span>
		</a>

		<p class="label-menu">Menu</p>
		<nav aria-label="Navigasi utama">
			{#each menu as m (m.href)}
				<a href={m.href} aria-current={aktif(m.href) ? 'page' : undefined}>
					<Ikon nama={m.ikon} ukuran={19} />
					<span>{m.label}</span>
				</a>
			{/each}
		</nav>

		<div class="status">
			<p class="label-menu">Status sistem</p>
			<div class="baris-status">
				<span class="titik" class:ok={sistem.terhubung} class:mati={!sistem.terhubung}></span>
				{sistem.terhubung ? 'Backend terhubung' : 'Backend tidak terhubung'}
			</div>
			<div class="baris-status">
				<span class="titik" class:ok={sistem.modelSiap} class:mati={!sistem.modelSiap}></span>
				{sistem.modelSiap ? 'Model siap dipakai' : 'Model belum siap'}
			</div>
			<p class="kaki-sisi">Tugas Kuliah Data Mining · KMeans 4 cluster · 7 Polres Solo Raya</p>
		</div>
	</aside>

	<button
		type="button"
		class="tirai tanpa-cetak"
		class:terbuka={menuBuka}
		aria-label="Tutup menu"
		tabindex="-1"
		onclick={() => (menuBuka = false)}
	></button>

	<div class="kolom">
		<header class="atas tanpa-cetak">
			<button
				type="button"
				class="tombol-ikon hanya-kecil"
				aria-label={menuBuka ? 'Tutup menu' : 'Buka menu'}
				aria-expanded={menuBuka}
				onclick={() => (menuBuka = !menuBuka)}
			>
				<Ikon nama={menuBuka ? 'tutup' : 'menu'} />
			</button>

			<form class="cari" role="search" onsubmit={cari}>
				<Ikon nama="cari" ukuran={18} />
				<input
					type="search"
					bind:value={kataCari}
					placeholder="Cari polres atau jenis kecelakaan…"
					aria-label="Cari polres atau jenis kecelakaan"
				/>
			</form>

			<span class="chip-status" class:ok={sistem.terhubung} class:mati={!sistem.terhubung}>
				<span class="titik" class:ok={sistem.terhubung} class:mati={!sistem.terhubung}></span>
				{sistem.terhubung ? 'Sistem aktif' : 'Sistem tidak terhubung'}
			</span>
		</header>

		<main class="utama">
			{@render children()}
		</main>
	</div>
</div>

<style>
	:global(:root) {
		--navy: #0b1b45;
		--navy-2: #14296a;
		--biru: #2563eb;
		--biru-tua: #1d4fc4;
		--biru-muda: #e6eeff;
		--latar: #f3f6fc;
		--kartu: #ffffff;
		--garis: #e2e8f4;
		--teks: #0f1b3d;
		--teks-sedang: #34425f;
		--teks-redup: #64718c;
		--bayangan: 0 1px 2px rgb(15 27 61 / 0.05), 0 4px 14px rgb(15 27 61 / 0.05);
		--sisi-lebar: 252px;
	}
	:global(*) {
		box-sizing: border-box;
	}
	:global(body) {
		margin: 0;
		background: var(--latar);
		color: var(--teks);
		font-family: 'Inter', system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif;
		font-size: 15px;
		line-height: 1.55;
		-webkit-font-smoothing: antialiased;
	}
	:global(:focus-visible) {
		outline: 2px solid var(--biru);
		outline-offset: 2px;
	}

	/* ====== Komponen bersama ====== */
	:global(.judul-halaman) {
		margin: 0 0 1.4rem;
	}
	:global(.judul-halaman h1) {
		margin: 0 0 0.2rem;
		font-size: 1.65rem;
		line-height: 1.25;
		letter-spacing: -0.01em;
	}
	:global(.subjudul) {
		margin: 0;
		color: var(--teks-redup);
		font-size: 0.93rem;
		max-width: 70ch;
	}
	:global(.kartu) {
		background: var(--kartu);
		border: 1px solid var(--garis);
		border-radius: 16px;
		box-shadow: var(--bayangan);
		padding: 1.15rem 1.3rem 1.3rem;
		min-width: 0;
	}
	:global(.kartu-kepala) {
		display: flex;
		flex-wrap: wrap;
		align-items: baseline;
		justify-content: space-between;
		gap: 0.2rem 1rem;
		margin-bottom: 0.9rem;
	}
	:global(.kartu-kepala h2) {
		margin: 0;
		font-size: 1.02rem;
		font-weight: 700;
	}
	:global(.kartu-kepala .satuan) {
		font-size: 0.78rem;
		color: var(--teks-redup);
	}
	:global(.keterangan) {
		margin: 0 0 0.9rem;
		color: var(--teks-redup);
		font-size: 0.84rem;
	}
	:global(.grafik) {
		overflow-x: auto;
	}
	:global(.tabel-bungkus) {
		overflow-x: auto;
	}
	:global(.tabel) {
		width: 100%;
		border-collapse: collapse;
		font-size: 0.9rem;
	}
	:global(.tabel th) {
		padding: 0.65rem 0.8rem;
		text-align: left;
		white-space: nowrap;
		font-size: 0.74rem;
		font-weight: 600;
		text-transform: uppercase;
		letter-spacing: 0.04em;
		color: var(--teks-redup);
		background: #f6f8fd;
		border-bottom: 1px solid var(--garis);
	}
	:global(.tabel th:first-child) {
		border-top-left-radius: 10px;
	}
	:global(.tabel th:last-child) {
		border-top-right-radius: 10px;
	}
	:global(.tabel td) {
		padding: 0.8rem 0.8rem;
		border-bottom: 1px solid var(--garis);
		color: var(--teks-sedang);
	}
	:global(.tabel tbody tr:last-child td) {
		border-bottom: 0;
	}
	:global(.tabel tbody tr:hover) {
		background: #f8faff;
	}
	:global(.tabel .angka) {
		text-align: right;
		font-variant-numeric: tabular-nums;
	}
	:global(.lencana) {
		display: inline-block;
		padding: 0.2rem 0.7rem;
		border-radius: 99px;
		color: #fff;
		font-size: 0.75rem;
		font-weight: 600;
	}
	:global(.tombol) {
		display: inline-flex;
		align-items: center;
		justify-content: center;
		gap: 0.5rem;
		padding: 0.65rem 1.15rem;
		border: 1px solid var(--biru);
		border-radius: 10px;
		background: var(--biru);
		color: #fff;
		font: inherit;
		font-size: 0.9rem;
		font-weight: 600;
		text-decoration: none;
		cursor: pointer;
	}
	:global(.tombol:hover:not(:disabled)) {
		background: var(--biru-tua);
		border-color: var(--biru-tua);
	}
	:global(.tombol:disabled) {
		opacity: 0.5;
		cursor: not-allowed;
	}
	:global(.tombol.sekunder) {
		background: #fff;
		color: var(--biru);
		border-color: #c6d6f8;
	}
	:global(.tombol.sekunder:hover:not(:disabled)) {
		background: var(--biru-muda);
		border-color: var(--biru);
	}
	:global(.tombol.kecil) {
		padding: 0.4rem 0.8rem;
		font-size: 0.8rem;
	}
	:global(.notis) {
		border: 1px solid;
		border-radius: 12px;
		padding: 0.85rem 1.1rem;
		font-size: 0.9rem;
		margin-bottom: 1.2rem;
	}
	:global(.notis-gagal) {
		background: #fff1f3;
		border-color: #f6c2cb;
		color: #7a1f33;
	}
	:global(.notis-peringatan) {
		background: #fff7e6;
		border-color: #f5d79a;
		color: #6b4300;
	}
	:global(.kode) {
		background: #eef2fb;
		border: 1px solid var(--garis);
		padding: 0.05rem 0.4rem;
		border-radius: 6px;
		font-family: ui-monospace, 'Cascadia Code', Consolas, monospace;
		font-size: 0.82em;
	}

	/* ====== Kerangka ====== */
	.aplikasi {
		display: flex;
		min-height: 100vh;
	}
	.sisi {
		position: fixed;
		inset: 0 auto 0 0;
		z-index: 30;
		width: var(--sisi-lebar);
		display: flex;
		flex-direction: column;
		padding: 1.3rem 1rem 1rem;
		background: linear-gradient(180deg, var(--navy), #0d2252);
		color: #cfd9f2;
		overflow-y: auto;
	}
	.merek {
		display: flex;
		align-items: center;
		gap: 0.7rem;
		padding: 0 0.5rem 1.4rem;
		color: #fff;
		text-decoration: none;
	}
	.logo {
		display: grid;
		place-items: center;
		width: 38px;
		height: 38px;
		border-radius: 11px;
		background: var(--biru);
		color: #fff;
	}
	.nama {
		font-size: 1.25rem;
		font-weight: 700;
		letter-spacing: -0.01em;
	}
	.label-menu {
		margin: 0 0.6rem 0.5rem;
		font-size: 0.68rem;
		font-weight: 600;
		text-transform: uppercase;
		letter-spacing: 0.1em;
		color: #7f90bd;
	}
	nav {
		display: flex;
		flex-direction: column;
		gap: 0.25rem;
	}
	nav a {
		display: flex;
		align-items: center;
		gap: 0.75rem;
		padding: 0.7rem 0.8rem;
		border-radius: 11px;
		color: #cfd9f2;
		text-decoration: none;
		font-size: 0.92rem;
		font-weight: 500;
	}
	nav a:hover {
		background: rgb(255 255 255 / 0.07);
		color: #fff;
	}
	nav a[aria-current='page'] {
		background: var(--biru);
		color: #fff;
		font-weight: 600;
		box-shadow: 0 4px 12px rgb(37 99 235 / 0.35);
	}
	.status {
		margin-top: auto;
		padding-top: 1.4rem;
	}
	.baris-status {
		display: flex;
		align-items: center;
		gap: 0.55rem;
		padding: 0.25rem 0.6rem;
		font-size: 0.82rem;
	}
	.titik {
		width: 9px;
		height: 9px;
		border-radius: 50%;
		flex-shrink: 0;
	}
	.titik.ok {
		background: #3ddc97;
		box-shadow: 0 0 0 3px rgb(61 220 151 / 0.2);
	}
	.titik.mati {
		background: #ff6b81;
		box-shadow: 0 0 0 3px rgb(255 107 129 / 0.2);
	}
	.kaki-sisi {
		margin: 1rem 0.6rem 0;
		font-size: 0.7rem;
		line-height: 1.5;
		color: #7f90bd;
	}
	.tirai {
		display: none;
	}
	.kolom {
		flex: 1;
		min-width: 0;
		margin-left: var(--sisi-lebar);
		display: flex;
		flex-direction: column;
	}
	.atas {
		position: sticky;
		top: 0;
		z-index: 10;
		display: flex;
		align-items: center;
		gap: 1rem;
		padding: 0.8rem 2rem;
		background: rgb(243 246 252 / 0.9);
		backdrop-filter: blur(8px);
		border-bottom: 1px solid var(--garis);
	}
	.cari {
		flex: 1;
		max-width: 460px;
		display: flex;
		align-items: center;
		gap: 0.6rem;
		padding: 0 0.9rem;
		height: 42px;
		background: #fff;
		border: 1px solid var(--garis);
		border-radius: 12px;
		color: var(--teks-redup);
	}
	.cari:focus-within {
		border-color: var(--biru);
		box-shadow: 0 0 0 3px rgb(37 99 235 / 0.15);
	}
	.cari input {
		flex: 1;
		min-width: 0;
		border: 0;
		outline: 0;
		background: transparent;
		font: inherit;
		font-size: 0.9rem;
		color: var(--teks);
	}
	.chip-status {
		margin-left: auto;
		display: inline-flex;
		align-items: center;
		gap: 0.5rem;
		padding: 0.4rem 0.85rem;
		border-radius: 99px;
		font-size: 0.8rem;
		font-weight: 600;
		white-space: nowrap;
	}
	.chip-status.ok {
		background: #def5ef;
		color: #0b6f60;
	}
	.chip-status.mati {
		background: #ffe7ee;
		color: #a3274c;
	}
	.chip-status .titik.ok {
		background: #0d8f7c;
		box-shadow: none;
	}
	.chip-status .titik.mati {
		background: #d63a6b;
		box-shadow: none;
	}
	.tombol-ikon {
		display: grid;
		place-items: center;
		width: 42px;
		height: 42px;
		border: 1px solid var(--garis);
		border-radius: 12px;
		background: #fff;
		color: var(--teks);
		cursor: pointer;
	}
	.hanya-kecil {
		display: none;
	}
	.utama {
		flex: 1;
		width: 100%;
		max-width: 1320px;
		padding: 1.8rem 2rem 3rem;
	}
	.progres {
		position: fixed;
		inset: 0 0 auto 0;
		z-index: 50;
		height: 3px;
		background: transparent;
		overflow: hidden;
	}
	.progres i {
		display: block;
		height: 100%;
		width: 40%;
		background: var(--biru);
		animation: geser 1s ease-in-out infinite;
	}
	@keyframes geser {
		from {
			transform: translateX(-100%);
		}
		to {
			transform: translateX(260%);
		}
	}
	@media (prefers-reduced-motion: reduce) {
		.progres i {
			animation: none;
			width: 100%;
		}
	}

	@media (max-width: 960px) {
		.sisi {
			transform: translateX(-100%);
			transition: transform 0.2s ease;
		}
		.sisi.terbuka {
			transform: none;
		}
		.tirai.terbuka {
			display: block;
			position: fixed;
			inset: 0;
			z-index: 20;
			border: 0;
			background: rgb(11 27 69 / 0.5);
		}
		.kolom {
			margin-left: 0;
		}
		.hanya-kecil {
			display: grid;
		}
		.atas {
			padding: 0.7rem 1rem;
		}
		.utama {
			padding: 1.3rem 1rem 2.5rem;
		}
	}
	@media (max-width: 560px) {
		.chip-status {
			display: none;
		}
	}

	@media print {
		:global(.tanpa-cetak) {
			display: none !important;
		}
		.kolom {
			margin-left: 0;
		}
		.utama {
			max-width: none;
			padding: 0;
		}
		:global(body) {
			background: #fff;
		}
		:global(.kartu) {
			box-shadow: none;
			break-inside: avoid;
		}
	}
</style>
