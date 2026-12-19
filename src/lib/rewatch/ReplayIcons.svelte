<!-- The replay's icons, drawn once (an svg of defs only) and used anywhere on the page with <use href="#rw-…"> and a
     -50 -50 100 100 box: on the board (ActLayer), in the line, the cue and the timeline.
     rw-swords: the clash of two blades (an attack) · rw-sword: two crossed swords · rw-shield: an edged shield (an attack
     defended) · rw-skull: a skull on crossed bones (a hero fell). One artist's set (Lorc, game-icons.net, CC BY 3.0 —
     iconPaths.ts), SHADED to sit with the game's HUD medals (the user, 2026-12): a soft drop shadow, a dark edge with a
     thin brass rim, a metal / enamel / bone body lit from the top left, an inner bevel (light up-left, dark down-right)
     and a sheen over the upper half. All static — nothing here animates. -->
<script lang="ts">
	import { ICON_PATHS } from './iconPaths';

	const ICONS = [
		{ id: 'swords', d: ICON_PATHS.clash, body: 'rw-g-steel', rim: '#d8b36a', hi: '#ffffff', lo: '#2a3446' },
		{ id: 'sword', d: ICON_PATHS.swords, body: 'rw-g-steel', rim: '#d8b36a', hi: '#ffffff', lo: '#2a3446' },
		{ id: 'shield', d: ICON_PATHS.shield, body: 'rw-g-green', rim: '#d8b36a', hi: '#e6fff0', lo: '#0d3a22' },
		{ id: 'skull', d: ICON_PATHS.skull, body: 'rw-g-bone', rim: '#b8862e', hi: '#ffffff', lo: '#5a4426' }
	];
</script>

<svg class="rwdefs" width="0" height="0" aria-hidden="true" focusable="false">
	<defs>
		<linearGradient id="rw-g-steel" x1="0.1" y1="0" x2="0.6" y2="1">
			<stop offset="0" stop-color="#ffffff" /><stop offset="0.35" stop-color="#dfe7f0" /><stop offset="0.65" stop-color="#9eabbd" /><stop offset="1" stop-color="#5d6a7d" />
		</linearGradient>
		<linearGradient id="rw-g-green" x1="0.1" y1="0" x2="0.6" y2="1">
			<stop offset="0" stop-color="#b8ffd2" /><stop offset="0.4" stop-color="#4fcf84" /><stop offset="0.75" stop-color="#22884e" /><stop offset="1" stop-color="#11522c" />
		</linearGradient>
		<linearGradient id="rw-g-bone" x1="0.1" y1="0" x2="0.6" y2="1">
			<stop offset="0" stop-color="#fffdf6" /><stop offset="0.45" stop-color="#f0e4c6" /><stop offset="0.8" stop-color="#cdb58a" /><stop offset="1" stop-color="#9c8258" />
		</linearGradient>
		<linearGradient id="rw-g-sheen" x1="0" y1="0" x2="0" y2="1">
			<stop offset="0" stop-color="#ffffff" stop-opacity="0.55" /><stop offset="0.45" stop-color="#ffffff" stop-opacity="0.12" /><stop offset="0.46" stop-color="#ffffff" stop-opacity="0" />
		</linearGradient>
		{#each ICONS as ic (ic.id)}
			<clipPath id="rw-c-{ic.id}"><path d={ic.d} /></clipPath>
			<symbol id="rw-{ic.id}" viewBox="0 0 512 512" overflow="visible">
				<!-- drop shadow -->
				<path d={ic.d} transform="translate(10 16)" fill="#000" opacity="0.45" stroke="#000" stroke-width="30" stroke-linejoin="round" />
				<!-- dark edge, then a thin brass rim -->
				<path d={ic.d} fill="none" stroke="#0b111d" stroke-width="34" stroke-linejoin="round" />
				<path d={ic.d} fill="none" stroke={ic.rim} stroke-width="13" stroke-linejoin="round" />
				<!-- the body -->
				<path d={ic.d} fill="url(#{ic.body})" />
				<!-- bevel + sheen, kept inside the shape -->
				<g clip-path="url(#rw-c-{ic.id})">
					<path d={ic.d} transform="translate(-9 -11)" fill="none" stroke={ic.lo} stroke-width="16" opacity="0.6" stroke-linejoin="round" />
					<path d={ic.d} transform="translate(7 9)" fill="none" stroke={ic.hi} stroke-width="11" opacity="0.75" stroke-linejoin="round" />
					<rect x="0" y="0" width="512" height="512" fill="url(#rw-g-sheen)" />
				</g>
			</symbol>
		{/each}
	</defs>
</svg>

<style>
	.rwdefs { position: absolute; width: 0; height: 0; overflow: hidden; pointer-events: none; }
</style>
