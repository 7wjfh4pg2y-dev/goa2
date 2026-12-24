<script lang="ts">
	// A wave won, as the Matches card backs draw it: a hex in the winners' colour with their emblem (the tie-breaker
	// coin's face: Atlantean gear / Titan star) — also the push marks on the replay's timeline.
	import { HEX } from './teamMarks'
	import { emblemUrl } from '../teamEmblem'
	export let team: 'orange' | 'blue'
	export let size = 18
</script>

<svg class="wh" width={size} height={size} viewBox="-17 -17 34 34" aria-hidden="true">
	<path d={HEX} class="hf {team}" />
	<image href={emblemUrl(team)} x="-11.5" y="-11.5" width="23" height="23" />
</svg>

<style>
	.wh { display: block; overflow: visible; filter: drop-shadow(0 1px 2px rgba(0, 0, 0, 0.7)); }
	.hf { stroke-width: 2.4; stroke: #d8b36a; }
	.hf.orange { fill: #ef7d22; } .hf.blue { fill: #2f7fe6; }
</style>
