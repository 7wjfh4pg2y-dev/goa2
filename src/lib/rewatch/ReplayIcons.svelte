<!-- The replay's icons, drawn once (an svg of defs only) and used anywhere on the page with <use href="#rw-…">: on the
     board (ActLayer) and in the line, the cue and the timeline. Each fills a 100 × 100 box centred on 0,0.
     rw-swords: two crossed swords (an attack) · rw-sword: one · rw-shield: a heater shield (an attack defended) ·
     rw-skull: a skull on crossed bones (a hero fell). Ink outlines so they read on any ground. -->
<svg class="rwdefs" width="0" height="0" aria-hidden="true" focusable="false">
	<defs>
		<linearGradient id="rw-steel" x1="0" y1="0" x2="1" y2="0">
			<stop offset="0" stop-color="#ffffff" /><stop offset="0.45" stop-color="#d7e0ea" /><stop offset="0.55" stop-color="#9aa8ba" /><stop offset="1" stop-color="#5f6d80" />
		</linearGradient>
		<linearGradient id="rw-gold" x1="0" y1="0" x2="0" y2="1">
			<stop offset="0" stop-color="#fff0b8" /><stop offset="0.5" stop-color="#e0a93e" /><stop offset="1" stop-color="#8a5418" />
		</linearGradient>
		<radialGradient id="rw-ruby" cx="0.35" cy="0.3" r="0.8">
			<stop offset="0" stop-color="#ffb0a0" /><stop offset="0.45" stop-color="#e0303a" /><stop offset="1" stop-color="#6a0a14" />
		</radialGradient>
		<linearGradient id="rw-bone" x1="0" y1="0" x2="0" y2="1">
			<stop offset="0" stop-color="#fffaf0" /><stop offset="0.6" stop-color="#eadfc6" /><stop offset="1" stop-color="#c4b28c" />
		</linearGradient>
		<linearGradient id="rw-field" x1="0" y1="0" x2="1" y2="1">
			<stop offset="0" stop-color="#5fd08a" /><stop offset="0.55" stop-color="#2a8a52" /><stop offset="1" stop-color="#14502e" />
		</linearGradient>

		<!-- one sword, point up -->
		<g id="rw-blade">
			<path d="M0,-47 L8,-35 L8,12 L-8,12 L-8,-35 Z" fill="url(#rw-steel)" stroke="#141a26" stroke-width="3" stroke-linejoin="round" />
			<path d="M0,-38 L0,8" stroke="#7d8a9c" stroke-width="2.4" stroke-linecap="round" />
			<path d="M-5,-34 L-5,9" stroke="#ffffff" stroke-width="1.4" opacity="0.7" />
			<path d="M-25,12 Q-13,8 0,10 Q13,8 25,12 L25,19 Q13,16 0,18 Q-13,16 -25,19 Z" fill="url(#rw-gold)" stroke="#141a26" stroke-width="2.6" stroke-linejoin="round" />
			<circle cx="-26" cy="15.5" r="4.6" fill="url(#rw-gold)" stroke="#141a26" stroke-width="2.2" />
			<circle cx="26" cy="15.5" r="4.6" fill="url(#rw-gold)" stroke="#141a26" stroke-width="2.2" />
			<rect x="-5" y="19" width="10" height="20" rx="2" fill="#6b3d1c" stroke="#141a26" stroke-width="2.4" />
			<path d="M-5,24 L5,22 M-5,29 L5,27 M-5,34 L5,32" stroke="#3a1f0c" stroke-width="1.6" />
			<circle cx="0" cy="44" r="6.5" fill="url(#rw-ruby)" stroke="#141a26" stroke-width="2.4" />
		</g>
		<symbol id="rw-sword" viewBox="-50 -50 100 100" overflow="visible"><use href="#rw-blade" transform="rotate(35) scale(0.95)" /></symbol>
		<symbol id="rw-swords" viewBox="-50 -50 100 100" overflow="visible">
			<use href="#rw-blade" transform="rotate(-40) scale(0.9)" />
			<use href="#rw-blade" transform="rotate(40) scale(0.9)" />
		</symbol>

		<symbol id="rw-shield" viewBox="-50 -50 100 100" overflow="visible">
			<path d="M0,-44 C12,-36 26,-34 38,-35 C40,-6 36,22 0,46 C-36,22 -40,-6 -38,-35 C-26,-34 -12,-36 0,-44 Z" fill="url(#rw-steel)" stroke="#141a26" stroke-width="3.2" stroke-linejoin="round" />
			<path d="M0,-35 C9,-29 20,-27 30,-28 C31,-5 27,16 0,36 C-27,16 -31,-5 -30,-28 C-20,-27 -9,-29 0,-35 Z" fill="url(#rw-field)" stroke="#0c2a18" stroke-width="2" />
			<path d="M0,-35 L0,36 M-30,-4 L30,-4" stroke="url(#rw-gold)" stroke-width="5" />
			<circle cx="0" cy="-4" r="8.5" fill="url(#rw-gold)" stroke="#141a26" stroke-width="2.4" />
			<path d="M-24,-26 C-14,-24 -6,-28 0,-32" stroke="#ffffff" stroke-width="2.4" fill="none" opacity="0.55" stroke-linecap="round" />
		</symbol>

		<g id="rw-bone1">
			<rect x="-34" y="-4.5" width="68" height="9" rx="4" fill="url(#rw-bone)" stroke="#2a2218" stroke-width="2.4" />
			<circle cx="-35" cy="-5" r="6" fill="url(#rw-bone)" stroke="#2a2218" stroke-width="2.4" /><circle cx="-35" cy="5" r="6" fill="url(#rw-bone)" stroke="#2a2218" stroke-width="2.4" />
			<circle cx="35" cy="-5" r="6" fill="url(#rw-bone)" stroke="#2a2218" stroke-width="2.4" /><circle cx="35" cy="5" r="6" fill="url(#rw-bone)" stroke="#2a2218" stroke-width="2.4" />
		</g>
		<symbol id="rw-skull" viewBox="-50 -50 100 100" overflow="visible">
			<use href="#rw-bone1" transform="translate(0 16) rotate(32)" />
			<use href="#rw-bone1" transform="translate(0 16) rotate(-32)" />
			<path d="M0,-42 C23,-42 35,-27 35,-8 C35,5 29,12 24,16 L23,27 C23,30 20,32 17,32 L-17,32 C-20,32 -23,30 -23,27 L-24,16 C-29,12 -35,5 -35,-8 C-35,-27 -23,-42 0,-42 Z" fill="url(#rw-bone)" stroke="#2a2218" stroke-width="3" stroke-linejoin="round" />
			<path d="M-7,-41 L-3,-32 L-9,-24 L-5,-17" stroke="#6b5a3a" stroke-width="1.8" fill="none" stroke-linecap="round" />
			<path d="M-23,-6 C-23,-16 -6,-16 -5,-6 C-5,3 -11,8 -15,8 C-20,8 -23,2 -23,-6 Z" fill="#1a1410" />
			<path d="M23,-6 C23,-16 6,-16 5,-6 C5,3 11,8 15,8 C20,8 23,2 23,-6 Z" fill="#1a1410" />
			<circle cx="-14" cy="-3" r="3" fill="#ff5a3c" /><circle cx="14" cy="-3" r="3" fill="#ff5a3c" />
			<path d="M0,10 L-5,18 L5,18 Z" fill="#1a1410" />
			<path d="M-14,24 L14,24 M-9,21 L-9,31 M-3,21 L-3,31 M3,21 L3,31 M9,21 L9,31" stroke="#2a2218" stroke-width="2" stroke-linecap="round" />
		</symbol>
	</defs>
</svg>

<style>
	.rwdefs { position: absolute; width: 0; height: 0; overflow: hidden; pointer-events: none; }
</style>
