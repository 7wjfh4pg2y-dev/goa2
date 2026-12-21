<script lang="ts">
	// A wave won, as the Matches card backs draw it: a hex in the winners' colour with their symbol (Atlantean gear /
	// Titan star) — also the push marks on the replay's timeline.
	import { GEAR, STAR, HEX } from './teamMarks'
	export let team: 'orange' | 'blue'
	export let size = 18
</script>

<svg class="wh" width={size} height={size} viewBox="-17 -17 34 34" aria-hidden="true">
	<path d={HEX} class="hf {team}" />
	{#if team === 'orange'}<path d={GEAR} class="sym" fill-rule="evenodd" />
	{:else}<circle r="8.4" class="sym st" /><path d={STAR} class="sym st" />{/if}
</svg>

<style>
	.wh { display: block; overflow: visible; filter: drop-shadow(0 1px 2px rgba(0, 0, 0, 0.7)); }
	.hf { stroke-width: 2.4; stroke: #d8b36a; }
	.hf.orange { fill: #ef7d22; } .hf.blue { fill: #2f7fe6; }
	.sym { fill: #fff; } .sym.st { fill: none; stroke: #fff; stroke-width: 2; stroke-linejoin: round; }
</style>
