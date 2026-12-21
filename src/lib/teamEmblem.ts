// The teams' emblems = the hero spawn points on the island map (IslandLayer `emblem-orange` / `emblem-blue`): the
// Atlanteans' copper gear on slate in a brass ring, the Titans' five-point star with five studs on red stone in a
// steel ring. The ONE team icon everywhere (the user, 2026-12-21) — as an svg string, so <img>, svg <image> and CSS
// can all use it. The board itself still draws its own copies.
import type { Team } from './match'

const PENTA = 'M0 -29L17 23.5L-27.6 -9L27.6 -9L-17 23.5Z'
const rot = (as: number[], el: (a: number) => string) => as.map(el).join('')

const DEFS = `<defs>
<radialGradient id="b" cx="0.4" cy="0.35" r="0.8"><stop offset="0" stop-color="#ffd08a"/><stop offset=".55" stop-color="#dd8a33"/><stop offset="1" stop-color="#96531a"/></radialGradient>
<radialGradient id="t" cx="0.4" cy="0.35" r="0.8"><stop offset="0" stop-color="#a9dcfa"/><stop offset=".55" stop-color="#3f86c4"/><stop offset="1" stop-color="#1c4573"/></radialGradient>
<radialGradient id="s" cx="0.45" cy="0.4" r="0.75"><stop offset="0" stop-color="#727a86"/><stop offset="1" stop-color="#3b414b"/></radialGradient>
<radialGradient id="r" cx="0.45" cy="0.4" r="0.75"><stop offset="0" stop-color="#96604a"/><stop offset="1" stop-color="#5a3325"/></radialGradient>
</defs>`

const ORANGE = `<circle r="40" fill="url(#b)" stroke="#4a2608" stroke-width="3"/>
<circle r="32.5" fill="url(#s)" stroke="#4a2608" stroke-width="1.6"/>
${rot([0, 30, 60, 90, 120, 150, 180, 210, 240, 270, 300, 330], (a) => `<rect transform="rotate(${a})" x="-4.2" y="-30.5" width="8.4" height="9" rx="1.4" fill="#e08c35" stroke="#5a2f0b" stroke-width="1.2"/>`)}
<circle r="23.5" fill="#e08c35" stroke="#5a2f0b" stroke-width="1.4"/>
<circle r="15.5" fill="url(#s)" stroke="#5a2f0b" stroke-width="1.2"/>
${rot([0, 60, 120], (a) => `<rect transform="rotate(${a})" x="-2.1" y="-16" width="4.2" height="32" fill="#e08c35" stroke="#5a2f0b" stroke-width=".9"/>`)}
<circle r="4.6" fill="#f0a54a" stroke="#5a2f0b" stroke-width="1"/>
<circle r="36.3" fill="none" stroke="#ffe3ad" stroke-opacity=".45" stroke-width="1.3"/>`

const BLUE = `<circle r="40" fill="url(#t)" stroke="#0c2038" stroke-width="3"/>
<circle r="32.5" fill="url(#r)" stroke="#0c2038" stroke-width="1.6"/>
${rot([-54, 18, 90, 162, 234], (a) => `<circle transform="rotate(${a})" cx="20.5" cy="0" r="3.1" fill="#16416f" stroke="#6cc4f5" stroke-width="1.7"/>`)}
<path d="${PENTA}" fill="none" stroke="#12305a" stroke-width="7.4" stroke-linejoin="round"/>
<path d="${PENTA}" fill="none" stroke="#4ea3e2" stroke-width="4.4" stroke-linejoin="round"/>
<path d="${PENTA}" fill="none" stroke="#b6e4ff" stroke-opacity=".7" stroke-width="1.1" stroke-linejoin="round"/>
<circle r="36.3" fill="none" stroke="#d2f1ff" stroke-opacity=".5" stroke-width="1.3"/>`

/** the emblem as a standalone svg document (viewBox −42..42) */
export const emblemSvg = (team: Team) =>
	`<svg xmlns="http://www.w3.org/2000/svg" viewBox="-42 -42 84 84">${DEFS}${team === 'blue' ? BLUE : ORANGE}</svg>`.replace(/\n/g, '')

const URLS: Record<string, string> = {}
/** a data: URL of the emblem, for <img src>, svg <image href> or CSS backgrounds */
export const emblemUrl = (team: Team | string) =>
	(URLS[team] ??= `data:image/svg+xml;charset=utf-8,${encodeURIComponent(emblemSvg(team === 'blue' ? 'blue' : 'orange'))}`)
