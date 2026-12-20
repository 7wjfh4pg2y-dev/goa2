<script lang="ts" context="module">
	let uid = 0
</script>

<script lang="ts">
	// Kill and defeat symbols in the minion symbol's design language (MinionMark): a round game token — dark rim with six
	// pips, a lit face, an engraved emblem with a pale halo. Kills = a steel face with crossed swords; defeats = a blood-red
	// face with a skull; gold = a bright gold face with a stack of coins. The emblems are Lorc's (game-icons.net, CC BY 3.0 — see rewatch/iconPaths.ts), as in the replay.
	import { ICON_PATHS } from '$lib/rewatch/iconPaths'

	export let kind: 'kill' | 'death' | 'gold' = 'kill'
	/** px; the mark is square */
	export let size = 14

	const id = `st${++uid}`
	const LOOK = {
		kill: { rim: '#161b24', ink: '#1b2230', halo: '#f4f7fb', light: '#e6edf6', pip: '#dfe7f2', face: ['#f7f9fc', '#aebccd', '#5d6b80'], d: ICON_PATHS.swords },
		death: { rim: '#2a0b0b', ink: '#2a0707', halo: '#ffd9d2', light: '#ffb7a8', pip: '#ff9d8c', face: ['#ffb4a2', '#d0483a', '#7d1610'], d: ICON_PATHS.skull },
		gold: { rim: '#3a2a00', ink: '#4a3300', halo: '#fff8d0', light: '#fff1a0', pip: '#ffe45c', face: ['#fffbe0', '#ffd23a', '#c98a00'], d: '' }
	}
	const PIPS = [30, 90, 150, 210, 270, 330]
	$: L = LOOK[kind]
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
		<!-- a stack of three coins, the top one face-on with a star -->
		<g fill={L.ink} stroke={L.halo} stroke-opacity=".75" stroke-width="3.6" stroke-linejoin="round" paint-order="stroke">
			{#each [34, 18, 2] as y}<path d="M-40 {y} a40 14 0 0 0 80 0 v-10 a40 14 0 0 0 -80 0 Z" />{/each}
			<ellipse cx="0" cy="-30" rx="40" ry="14" />
		</g>
		<g fill={L.face[1]}>
			{#each [34, 18, 2] as y}<path d="M-34 {y - 1} a34 10 0 0 0 68 0 v-3 a34 10 0 0 1 -68 0 Z" opacity=".55" />{/each}
			<ellipse cx="0" cy="-30" rx="33" ry="9.5" />
		</g>
		<path d="M0 -37 l2.6 5 5.6 .6 -4.2 3.6 1.3 5.4 -5.3 -2.9 -5.3 2.9 1.3 -5.4 -4.2 -3.6 5.6 -.6 Z" fill={L.ink} />
	{:else}
	<!-- the 512-unit icon, 116 units across on the face -->
	<path d={L.d} transform="scale(0.2266) translate(-256 -256)" fill={L.ink} stroke={L.halo} stroke-opacity=".75" stroke-width="16" stroke-linejoin="round" paint-order="stroke" />
	{/if}
</svg>

<style>
	.stk { display: inline-block; flex: none; vertical-align: middle; }
</style>
