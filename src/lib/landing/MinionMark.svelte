<script lang="ts" context="module">
	let uid = 0
</script>

<script lang="ts">
	// The minion symbol (the user's design, 2026-12-20): the LEFT half of the Atlantean melee minion's engraving beside the
	// RIGHT half of the Titan melee minion's, both upright (head at the top) and scaled to the same size. The engravings
	// come from the minion models (board/minionArt.ts, "up" = −y), so no turn is needed — the board turns them −30°.
	import { MINION_ART } from '$lib/board/minionArt'

	/** px; the mark is square */
	export let size = 14
	/** two-tone (copper | ice); `mono` paints both halves in currentColor */
	export let mono = false

	const id = `mm${++uid}`
	const R = 46 // both halves drawn at this radius round their own centre
	// the Titan's eyes sit lower in its engraving than the Atlantean visor: lift its half so the faces meet, then
	// drop the pair back to the middle
	const LIFT: Record<'orange' | 'blue', number> = { orange: 3, blue: -3 }
	const half = (team: 'orange' | 'blue') => {
		const a = MINION_ART[team].melee
		const k = R / a.r
		return { d: a.d, tf: `translate(0 ${LIFT[team]}) scale(${k}) translate(${-a.cx} ${-a.cy})` }
	}
	const L = half('orange'), Rt = half('blue')
</script>

<svg class="mm" viewBox="-50 -50 100 100" width={size} height={size} aria-hidden="true">
	<defs>
		<clipPath id="{id}l"><rect x="-50" y="-50" width="50" height="100" /></clipPath>
		<clipPath id="{id}r"><rect x="0" y="-50" width="50" height="100" /></clipPath>
	</defs>
	<g clip-path="url(#{id}l)"><path d={L.d} transform={L.tf} fill={mono ? 'currentColor' : '#ff9a45'} fill-rule="evenodd" /></g>
	<g clip-path="url(#{id}r)"><path d={Rt.d} transform={Rt.tf} fill={mono ? 'currentColor' : '#7fb8ff'} fill-rule="evenodd" /></g>
</svg>

<style>
	.mm { display: inline-block; flex: none; vertical-align: middle; }
</style>
