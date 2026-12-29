<script lang="ts" context="module">
	// The score and victory symbols: round painted coins, one rim. Kills = the Life counter's glowing heart run through by
	// the attack icon's sword; defeats = the counter's broken back; gold = the Guards of Atlantis II crest (images/coins).
	// The four ways to win = images/victory. The minion coin is MinionMark.
	import kill from '$lib/images/coins/kill.webp'
	import death from '$lib/images/coins/death.webp'
	import gold from '$lib/images/coins/gold.webp'
	import throne from '$lib/images/victory/throne.webp'
	import final from '$lib/images/victory/final.webp'
	import killwin from '$lib/images/victory/killwin.webp'
	import forfeit from '$lib/images/victory/forfeit.webp'

	/** the pictures themselves, for places that can't hold an html <img> (inside an svg) */
	export const STAT_ART = { kill, death, gold, throne, final, killwin, forfeit }
</script>

<script lang="ts">
	export let kind: keyof typeof STAT_ART = 'kill'
	/** px; the mark is square */
	export let size = 14
</script>

<img class="stk" src={STAT_ART[kind]} width={size} height={size} alt="" draggable="false" />

<style>
	.stk { display: inline-block; flex: none; vertical-align: middle; max-width: none; }
</style>
