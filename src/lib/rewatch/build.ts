// A hero's UPGRADE PATH in a replay (2026-12, the user: "show the skill tree upgrade path … simplified … so we can see
// what passive stats they picked and what cards they ended up levelling up to"). Read from the recorder's `builds`
// (BuildStep: level, kept Tier II / III cards, the upgrade pile = items, ultimate). Pure; tested in build.test.ts.
//
// Spoiler-free by step: a level-up is recorded during the round's level-up step (turn 4), so it shows from that step
// on; anything recorded earlier in a round (an ultimate unlocked mid-round) shows from its own turn.
import { heroCards, pathRank } from '../cards/deck'
import type { BuildStep } from '../recorder'

export type Colour = 'RED' | 'BLUE' | 'GREEN'
/** per colour: the tier reached (1–3) and, for Tier II and III, which path the card KEPT is on — the main path
 *  (the printed 1-of-2: it upgrades the colour's starting ability) or the alt path (2-of-2: a different ability) */
export type Path = 'main' | 'alt'
export type Tree = Record<Colour, 1 | 2 | 3> & { ult: boolean; lv: number; path: Record<Colour, [Path | null, Path | null]> }
export type Pick = { r: number; lv: number; colour: Colour; tier: 2 | 3; card: number; name: string; item: number; stat: string; path: Path }
export type Moment = { r: number; t: number; kind: string }

const STAT_WORD: Record<string, string> = { ATTACK: 'Attack', DEFENSE: 'Defence', INITIATIVE: 'Initiative', MOVEMENT: 'Movement', RANGE: 'Range', AREA: 'Radius' }

/** Has this build step happened by the moment being watched? */
export function seen(b: { r: number; t: number }, m: Moment): boolean {
	if (b.r < m.r) return true
	if (b.r > m.r) return false
	if (b.t >= 4) return m.kind === 'level'
	return m.kind === 'battle' || m.kind === 'level' || m.t >= b.t
}

/** The build as it stood at a moment (null before anything was recorded). */
export function buildAt(steps: BuildStep[] | undefined, m: Moment): BuildStep | null {
	let out: BuildStep | null = null
	for (const b of steps ?? []) if (seen(b, m)) out = b
	return out
}

/** How far each colour has climbed (1–3), from the items taken (each pick's twin becomes an item). */
export function treeOf(hero: string, b: BuildStep | null): Tree {
	const cards = heroCards(hero)
	const t: Tree = { RED: 1, BLUE: 1, GREEN: 1, ult: !!b?.ult, lv: b?.lv ?? 1, path: { RED: [null, null], BLUE: [null, null], GREEN: [null, null] } }
	for (const i of b?.up ?? []) {
		const c = cards[i]
		const col = c?.color as Colour
		if (!(col in t.path) || (c.level !== 2 && c.level !== 3)) continue
		t[col] = Math.max(t[col], c.level) as 1 | 2 | 3
		const kept = twinOf(cards, i)
		t.path[col][c.level - 2] = kept >= 0 && pathRank(cards[kept]) === 2 ? 'alt' : 'main'
	}
	return t
}

/** Every Tier II / III pick in the order it was taken (by the moment, if given): the card kept and the item it gave. */
export function picksOf(hero: string, steps: BuildStep[] | undefined, m?: Moment): Pick[] {
	const cards = heroCards(hero)
	const out: Pick[] = []
	let had = new Set<number>()
	for (const b of steps ?? []) {
		if (m && !seen(b, m)) break
		for (const item of b.up) {
			if (had.has(item)) continue
			const c = cards[item]
			if (!c || (c.level !== 2 && c.level !== 3)) continue
			const card = twinOf(cards, item)
			out.push({ r: b.r, lv: b.lv, colour: c.color as Colour, tier: c.level as 2 | 3, card, name: cards[card]?.name ?? '', item, stat: STAT_WORD[c.item ?? ''] ?? '', path: pathRank(cards[card]) === 2 ? 'alt' : 'main' })
		}
		had = new Set(b.up)
	}
	return out
}

/** The other card of a Tier II / III pair (same colour and tier): the card kept when `item` became an item. */
function twinOf(cards: ReturnType<typeof heroCards>, item: number): number {
	const c = cards[item]
	return cards.findIndex((x, i) => i !== item && x.color === c?.color && x.level === c?.level && !x.handicapped)
}
