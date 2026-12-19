<!-- The replay's icons, drawn once (an svg of defs only) and used anywhere on the page with <use href="#rw-…"> and a
     -50 -50 100 100 box: on the board (ActLayer), in the line, the cue and the timeline.
     rw-swords: the clash of two blades (an attack) · rw-sword: two crossed swords · rw-shield: an edged shield (an attack
     defended) · rw-skull: a skull on crossed bones (a hero fell). One artist's set (Lorc, game-icons.net, CC BY 3.0 —
     iconPaths.ts), coloured here: steel blades, a green shield, bone; a dark outline so they read on any ground. -->
<script lang="ts">
	import { ICON_PATHS } from './iconPaths';
</script>

<svg class="rwdefs" width="0" height="0" aria-hidden="true" focusable="false">
	<defs>
		<linearGradient id="rw-steel" x1="0" y1="0" x2="0" y2="1">
			<stop offset="0" stop-color="#ffffff" /><stop offset="0.5" stop-color="#d4dde8" /><stop offset="1" stop-color="#8d9bb0" />
		</linearGradient>
		<linearGradient id="rw-green" x1="0" y1="0" x2="0" y2="1">
			<stop offset="0" stop-color="#c8ffdc" /><stop offset="0.5" stop-color="#6fdc98" /><stop offset="1" stop-color="#2e9a5c" />
		</linearGradient>
		<linearGradient id="rw-bone" x1="0" y1="0" x2="0" y2="1">
			<stop offset="0" stop-color="#fffaf0" /><stop offset="0.6" stop-color="#efe3c8" /><stop offset="1" stop-color="#cbb894" />
		</linearGradient>
		<symbol id="rw-swords" viewBox="0 0 512 512" overflow="visible"><path d={ICON_PATHS.clash} fill="url(#rw-steel)" stroke="#0b111d" stroke-width="22" stroke-linejoin="round" paint-order="stroke" /></symbol>
		<symbol id="rw-sword" viewBox="0 0 512 512" overflow="visible"><path d={ICON_PATHS.swords} fill="url(#rw-steel)" stroke="#0b111d" stroke-width="22" stroke-linejoin="round" paint-order="stroke" /></symbol>
		<symbol id="rw-shield" viewBox="0 0 512 512" overflow="visible"><path d={ICON_PATHS.shield} fill="url(#rw-green)" stroke="#0b111d" stroke-width="22" stroke-linejoin="round" paint-order="stroke" /></symbol>
		<symbol id="rw-skull" viewBox="0 0 512 512" overflow="visible"><path d={ICON_PATHS.skull} fill="url(#rw-bone)" stroke="#1a0c08" stroke-width="22" stroke-linejoin="round" paint-order="stroke" /></symbol>
	</defs>
</svg>

<style>
	.rwdefs { position: absolute; width: 0; height: 0; overflow: hidden; pointer-events: none; }
</style>
