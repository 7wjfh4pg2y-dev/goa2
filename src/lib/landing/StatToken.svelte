<script lang="ts" context="module">
	let uid = 0
</script>

<script lang="ts">
	// Kill and defeat symbols in the minion symbol's design language (MinionMark): a round game token — dark rim with six
	// pips, a lit face, an engraved emblem with a pale halo. Kills = a steel face with crossed swords; defeats = a blood-red
	// face with a skull; gold = a bright gold face with a stack of coins. The emblems are Lorc's (game-icons.net, CC BY 3.0 — see rewatch/iconPaths.ts), as in the replay.
	import { ICON_PATHS } from '$lib/rewatch/iconPaths'

	export let kind: 'kill' | 'death' | 'gold' | 'throne' | 'final' | 'killwin' | 'forfeit' = 'kill'
	/** px; the mark is square */
	export let size = 14

	const id = `st${++uid}`
	const LOOK = {
		kill: { rim: '#161b24', ink: '#1b2230', mid: '#5d6b80', halo: '#f4f7fb', light: '#e6edf6', pip: '#dfe7f2', face: ['#f7f9fc', '#aebccd', '#5d6b80'], d: ICON_PATHS.swords },
		death: { rim: '#2a0b0b', ink: '#2a0707', mid: '#7d1610', halo: '#ffd9d2', light: '#ffb7a8', pip: '#ff9d8c', face: ['#ffb4a2', '#d0483a', '#7d1610'], d: ICON_PATHS.skull },
		// the four ways to win (landing Matches, hero pages, the Hall): throne = violet + a crowned throne, final push =
		// sea-green + four chevrons, kill victory = copper + a skull on crossed swords, forfeit = slate + a white flag
		throne: { rim: '#1c0b33', ink: '#24083f', mid: '#4e2385', halo: '#f3e8ff', light: '#e3ccff', pip: '#c9a3ff', face: ['#f1e4ff', '#a46be8', '#4e2385'], d: '' },
		final: { rim: '#05261c', ink: '#052a1f', mid: '#0d5c44', halo: '#dcfff4', light: '#bff5e2', pip: '#7fe8c3', face: ['#e2fff6', '#2fbf8f', '#0d5c44'], d: '' },
		killwin: { rim: '#2c1004', ink: '#331002', mid: '#7a2a0c', halo: '#ffe6d2', light: '#ffc9a3', pip: '#ffad7a', face: ['#ffe4cc', '#e0703a', '#7a2a0c'], d: '' },
		forfeit: { rim: '#15191f', ink: '#1a2029', mid: '#46515e', halo: '#f4f7fa', light: '#dfe6ee', pip: '#c3ccd7', face: ['#f4f7fa', '#9aa6b4', '#46515e'], d: '' },
		gold: { rim: '#3a2a00', ink: '#4a3300', mid: '#9c6a00', halo: '#fff8d0', light: '#fff1a0', pip: '#ffe45c', face: ['#fffbe0', '#ffd23a', '#c98a00'], d: '' }
	}
	const PIPS = [30, 90, 150, 210, 270, 330]
	$: L = LOOK[kind]
	// The Guards of Atlantis II crest (the logo without its banner), redrawn as vectors over goa-logo.webp: the gear is
	// fitted to the painting's 13 teeth, the columns, the rod between them and the ice shards' tips are measured off it.
	const CREST = {
		gear: 'M-63.0 18.2 L-63.9 13.7 L-72.0 11.9 L-72.0 1.7 L-63.9 -0.1 L-63.0 -4.7 L-61.7 -9.1 L-68.1 -14.4 L-63.3 -23.4 L-55.3 -21.3 L-52.4 -24.9 L-49.2 -28.2 L-52.3 -35.9 L-44.0 -41.6 L-37.9 -36.0 L-33.6 -37.8 L-29.3 -39.3 L-28.5 -47.5 L-18.3 -48.7 L-15.6 -40.9 L-11.0 -40.6 L-6.4 -39.8 L-1.9 -46.8 L7.6 -43.1 L6.5 -34.9 L10.4 -32.5 L14.0 -29.7 L21.3 -33.7 L28.0 -26.1 L23.2 -19.4 L25.5 -15.4 L27.5 -11.2 L35.7 -11.4 L38.2 -1.5 L30.7 2.2 L31.0 6.8 L30.7 11.4 L38.2 15.1 L35.7 24.9 L27.5 24.8 L25.5 28.9 L23.2 32.9 L28.0 39.6 L21.3 47.2 L14.0 43.2 L10.4 46.0 L6.5 48.5 L7.6 56.7 L-1.9 60.3 L-6.4 53.3 L-11.0 54.1 L-15.6 54.5 L-18.3 62.3 L-28.5 61.0 L-29.3 52.8 L-33.6 51.4 L-37.9 49.5 L-44.0 55.2 L-52.3 49.4 L-49.2 41.7 L-52.4 38.4 L-55.3 34.8 L-63.3 37.0 L-68.1 28.0 L-61.7 22.6 Z',
		ice: 'M-16.0 -36.3 L-20.3 -57.8 L-17.8 -60.9 L-10.7 -52.0 L7.8 -65.5 L11.9 -42.9 L43.6 -54.1 L38.4 -33.3 L46.3 -26.3 L42.2 -19.4 L72.3 -2.1 L45.0 10.1 L65.0 37.7 L42.7 41.3 L42.0 53.0 L30.8 56.6 L15.1 56.2 L8.9 34.9 Z',
		ridges: ['M-17.7 -57.7 L-17.4 -32.5', 'M6.8 -62.5 L-2.5 -35.2', 'M41.4 -51.8 L18.3 -28.5', 'M43.4 -24.9 L19.8 -12.4', 'M69.1 -1.8 L34.9 1.6', 'M62.0 36.6 L30.7 24.7', 'M39.5 51.1 L17.3 33.6'],
		cols: ['M-44.5 -44.1 L-43.4 -45.2 L-23.9 -45.2 L-22.8 -44.1 L-22.8 -39.2 L-24.5 -38.1 L-25.8 -34.9 L-26.6 4.5 L-25.8 43.8 L-24.5 47.0 L-22.8 48.1 L-22.8 53.0 L-23.9 54.1 L-43.4 54.1 L-44.5 53.0 L-44.5 48.1 L-42.8 47.0 L-41.5 43.8 L-40.7 4.5 L-41.5 -34.9 L-42.8 -38.1 L-44.5 -39.2 Z', 'M-15.5 -44.1 L-14.4 -45.2 L6.8 -45.2 L7.8 -44.1 L7.8 -39.2 L6.0 -38.1 L4.6 -34.9 L3.7 4.5 L4.6 43.8 L6.0 47.0 L7.8 48.1 L7.8 53.0 L6.8 54.1 L-14.4 54.1 L-15.5 53.0 L-15.5 48.1 L-13.6 47.0 L-12.2 43.8 L-11.4 4.5 L-12.2 -34.9 L-13.6 -38.1 L-15.5 -39.2 Z'],
		shafts: ['M-39.9 -33.8 L-27.4 -33.8 L-28.2 4.5 L-27.4 42.7 L-39.9 42.7 L-39.1 4.5 Z', 'M-10.6 -33.8 L3.0 -33.8 L2.2 4.5 L3.0 42.7 L-10.6 42.7 L-9.8 4.5 Z'],
		rod: 'M-22.1 -47.0 L-16.2 -47.0 L-16.2 52.7 L-14.6 55.5 L-14.6 65.5 L-23.7 65.5 L-23.7 55.5 L-22.1 52.7 Z',
		gc: [-16.7, 6.8],
		ri: 28.5,
		rr: 45.2
	}
</script>

<svg class="stk" viewBox="-102 -102 204 204" width={size} height={size} aria-hidden="true">
	<defs>
		<radialGradient id="{id}f" cx="0.42" cy="0.36" r="0.8"><stop offset="0" stop-color={L.face[0]} /><stop offset=".5" stop-color={L.face[1]} /><stop offset="1" stop-color={L.face[2]} /></radialGradient>
	</defs>
	<circle r="100" fill={L.rim} />
	<circle r="99" fill="none" stroke={L.light} stroke-opacity=".28" stroke-width="1.6" />
	{#each PIPS as a}
		<rect transform="rotate({a})" x="-10.5" y="-97.5" width="21" height="13.5" rx="6" fill={L.pip} stroke={L.rim} stroke-width="1.4" />
	{/each}
	<circle r="81" fill="url(#{id}f)" />
	<circle r="79.5" fill="none" stroke={L.light} stroke-opacity=".55" stroke-width="3" />
	{#if kind === 'gold'}
		<!-- the Guards of Atlantis II crest etched into the coin: the ice in a deeper gold, the gear in ink, the II's
		     columns standing out in the face's own gold -->
		<!-- centred on the II (the columns' middle), scaled so the longest ice shard stays on the face -->
		<g transform="scale(.82) translate(18.3 -4.4)">
		<path d={CREST.ice} fill={L.mid} stroke={L.ink} stroke-width="4" stroke-linejoin="round" />
		<g stroke={L.face[0]} stroke-width="2.4" stroke-linecap="round" opacity=".7">
			{#each CREST.ridges as d}<path {d} />{/each}
		</g>
		<path d={CREST.gear} fill={L.ink} stroke={L.halo} stroke-opacity=".75" stroke-width="3.4" stroke-linejoin="round" paint-order="stroke" />
		<g fill="none" stroke={L.face[1]} stroke-width="2" opacity=".55">
			<circle cx={CREST.gc[0]} cy={CREST.gc[1]} r={CREST.rr} />
			<circle cx={CREST.gc[0]} cy={CREST.gc[1]} r={CREST.ri} />
		</g>
		<g fill={L.ink} stroke={L.halo} stroke-opacity=".75" stroke-width="3" stroke-linejoin="round" paint-order="stroke">
			<path d={CREST.rod} />
			{#each CREST.cols as d}<path {d} />{/each}
		</g>
		<g fill={L.face[1]}>{#each CREST.shafts as d}<path {d} />{/each}</g>
		</g>
	{:else if kind === 'throne'}
		<!-- a throne with a crowned back -->
		<g fill={L.ink} stroke={L.halo} stroke-opacity=".75" stroke-width="3.6" stroke-linejoin="round" paint-order="stroke">
			<path d="M-30 10 V-46 L-30 -64 L-15 -50 L0 -68 L15 -50 L30 -64 V10 Z" />
			<path d="M-48 -12 H-30 V10 H30 V-12 H48 V24 H-48 Z" />
			<path d="M-40 24 H-28 V58 H-40 Z M28 24 H40 V58 H28 Z" />
		</g>
		<g fill={L.face[1]}>
			<path d="M-18 -40 L-9 -34 L0 -46 L9 -34 L18 -40 V-2 H-18 Z" />
			<rect x="-40" y="13" width="80" height="6" rx="2" opacity=".55" />
		</g>
		<circle cx="0" cy="-22" r="6" fill={L.ink} />
	{:else if kind === 'final'}
		<!-- four chevrons: the wave pushing on -->
		<g fill={L.ink} stroke={L.halo} stroke-opacity=".75" stroke-width="3.6" stroke-linejoin="round" paint-order="stroke">
			{#each [-34, -12, 10, 32] as x}<path d="M{x - 14} -40 L{x + 12} 0 L{x - 14} 40 L{x - 26} 40 L{x} 0 L{x - 26} -40 Z" />{/each}
		</g>
		<g fill={L.face[1]} opacity=".6">
			{#each [-34, -12, 10, 32] as x}<path d="M{x - 18} -33 L{x - 3} -10 L{x - 7} -10 L{x - 22} -33 Z" />{/each}
		</g>
	{:else if kind === 'killwin'}
		<!-- crossed swords under a crown: won by defeating heroes until the enemy ran out of Life -->
		<path d={ICON_PATHS.swords} transform="translate(0 12) scale(0.19) translate(-256 -256)" fill={L.ink} stroke={L.halo} stroke-opacity=".75" stroke-width="18" stroke-linejoin="round" paint-order="stroke" />
		<path d="M-26 -40 L-30 -66 L-14 -54 L0 -72 L14 -54 L30 -66 L26 -40 Z" fill={L.ink} stroke={L.halo} stroke-opacity=".75" stroke-width="3.6" stroke-linejoin="round" paint-order="stroke" />
		<rect x="-20" y="-50" width="40" height="5" rx="2" fill={L.face[1]} opacity=".7" />
	{:else if kind === 'forfeit'}
		<!-- a white flag on its pole -->
		<g fill={L.ink} stroke={L.halo} stroke-opacity=".75" stroke-width="3.6" stroke-linejoin="round" paint-order="stroke">
			<rect x="-40" y="-58" width="9" height="116" rx="3" />
			<path d="M-31 -52 C-12 -64 6 -40 44 -52 L44 -4 C6 8 -12 -16 -31 -4 Z" />
		</g>
		<path d="M-24 -45 C-8 -54 6 -33 37 -43 L37 -11 C6 -1 -8 -22 -24 -12 Z" fill={L.face[0]} />
		<circle cx="-35.5" cy="-62" r="7" fill={L.ink} stroke={L.halo} stroke-opacity=".75" stroke-width="3" paint-order="stroke" />
	{:else}
	<!-- the 512-unit icon, 116 units across on the face -->
	<path d={L.d} transform="scale(0.2266) translate(-256 -256)" fill={L.ink} stroke={L.halo} stroke-opacity=".75" stroke-width="16" stroke-linejoin="round" paint-order="stroke" />
	{/if}
</svg>

<style>
	.stk { display: inline-block; flex: none; vertical-align: middle; }
</style>
