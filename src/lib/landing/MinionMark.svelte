<script lang="ts">
	// The minion coin: the game's own two melee tokens split down the middle (Atlantean copper | Titan ice) in the painted
	// rim the other score symbols share (StatToken).
	import minion from '$lib/images/coins/minion.webp'

	/** px; the mark is square */
	export let size = 14
</script>

<img class="mm" src={minion} width={size} height={size} alt="" draggable="false" />

<style>
	.mm { display: inline-block; flex: none; vertical-align: middle; max-width: none; }
</style>
