<script>
	/** @type {{ nama: string, ukuran?: number }} */
	let { nama, ukuran = 20 } = $props();

	/** Satu gaya ikon: garis 1.8px, ujung membulat, tanpa isian. */
	/** @type {Record<string, string[]>} */
	const jalur = {
		beranda: ['M3 11l9-7.5L21 11', 'M5 9.8V20h14V9.8', 'M10 20v-5.5h4V20'],
		tabel: ['M4 5h16v14H4z', 'M4 10h16', 'M4 15h16', 'M10 5v14'],
		prediksi: ['M3 12h4l3-8 4 16 3-8h4'],
		laporan: ['M6 3h8l5 5v13H6z', 'M14 3v5h5', 'M9 13h7', 'M9 17h7'],
		cari: ['M10.5 4a6.5 6.5 0 1 0 0 13 6.5 6.5 0 0 0 0-13z', 'M20 20l-4.5-4.5'],
		menu: ['M4 7h16', 'M4 12h16', 'M4 17h16'],
		tutup: ['M6 6l12 12', 'M18 6L6 18'],
		unduh: ['M12 4v11', 'M7.5 11L12 15.5 16.5 11', 'M5 20h14'],
		cetak: ['M7 9V3h10v6', 'M7 17H4v-7h16v7h-3', 'M7 14h10v7H7z'],
		kejadian: ['M12 3L2.5 20h19L12 3z', 'M12 10v4.5', 'M12 17.5v.01'],
		kombinasi: ['M12 3L3 8l9 5 9-5-9-5z', 'M3 13l9 5 9-5'],
		rata: ['M5 20v-9', 'M12 20V5', 'M19 20v-7'],
		polres: ['M12 3L4.5 6v6c0 4.5 3 7.5 7.5 9 4.5-1.5 7.5-4.5 7.5-9V6L12 3z'],
		jenis: ['M3 12V4h8l10 10-8 8L3 12z', 'M7.5 8h.01'],
		panah: ['M5 12h14', 'M13 6l6 6-6 6'],
		urut: ['M8 4v16', 'M4.5 7.5L8 4l3.5 3.5', 'M16 20V4', 'M12.5 16.5L16 20l3.5-3.5']
	};
</script>

<svg
	viewBox="0 0 24 24"
	width={ukuran}
	height={ukuran}
	fill="none"
	stroke="currentColor"
	stroke-width="1.8"
	stroke-linecap="round"
	stroke-linejoin="round"
	aria-hidden="true"
>
	{#each jalur[nama] ?? [] as d (d)}
		<path {d} />
	{/each}
</svg>
