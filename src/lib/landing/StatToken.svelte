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
	// the crest's ice: thin shards fanning out to the right from behind the pillars, longest in the middle
	const SHARDS = [-60, -30, 0, 30, 60].map((deg, i) => {
		const r = [56, 66, 70, 64, 52][i]
		const at = (a: number, d: number) => `${(8 + d * Math.cos((a * Math.PI) / 180)).toFixed(1)} ${(d * Math.sin((a * Math.PI) / 180)).toFixed(1)}`
		return { d: `M${at(deg - 16, 12)} L${at(deg - 6, r - 14)} L${at(deg, r)} L${at(deg + 7, r - 18)} L${at(deg + 16, 12)} Z`, hi: `M${at(deg - 2, 18)} L${at(deg, r - 8)}` }
	})
	/** a pillar of the II: capital, shaft and base */
	const pillar = (x: number) =>
		`M${x - 11} -54 h22 v8 h-3 v92 h3 v8 h-22 v-8 h3 v-92 h-3 Z`
</script>

<svg class="stk" viewBox="-102 -102 204 204" width={size} height={size} aria-hidden="true">
	<defs>
		<clipPath id="{id}h"><rect x="-70" y="-70" width="68" height="140" /></clipPath>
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
		<!-- the Guards of Atlantis II crest etched into the coin: the Atlantean half-gear on the left, the Titan ice on the
		     right, the two pillars of the II over them (the logo without its banner) -->
		<g stroke={L.halo} stroke-opacity=".75" stroke-width="3.6" stroke-linejoin="round" paint-order="stroke" fill={L.ink}>
			<g clip-path="url(#{id}h)">
				{#each [90, 122, 154, 180, 206, 238, 270] as a}<rect transform="rotate({a})" x="-9" y="-64" width="18" height="22" rx="2.5" />{/each}
				<circle r="48" />
			</g>
			{#each SHARDS as sh}<path d={sh.d} />{/each}
			{#each [-15, 15] as x}<path d={pillar(x)} />{/each}
		</g>
		<g fill={L.face[1]}>
			<g clip-path="url(#{id}h)"><circle r="30" opacity=".55" /></g>
			{#each [-15, 15] as x}<rect x={x - 6} y="-40" width="12" height="80" rx="2" />{/each}
		</g>
		<g stroke={L.face[1]} stroke-width="2.4" stroke-linecap="round" opacity=".6">
			{#each SHARDS as sh}<path d={sh.hi} />{/each}
		</g>
	{:else}
	<!-- the 512-unit icon, 116 units across on the face -->
	<path d={L.d} transform="scale(0.2266) translate(-256 -256)" fill={L.ink} stroke={L.halo} stroke-opacity=".75" stroke-width="16" stroke-linejoin="round" paint-order="stroke" />
	{/if}
</svg>

<style>
	.stk { display: inline-block; flex: none; vertical-align: middle; }
</style>
