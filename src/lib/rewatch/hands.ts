// HANDS IN A REPLAY (2026-12-21, a tester: "round 2 turn 4, someone dies and I'm thinking wait why couldn't they block,
// did they not keep a card in hand … it'd be nice to have the full hand / played cards visible"). Each player's cards
// as they stood after a replay step: the hand, this round's turns I–IV, the discard pile.
//
// Exact when the recorder kept the hands (`shots[n].h` / `.d`, games recorded since 2026-12-21). Older games are REBUILT:
// a round starts with every card owned (the starting hand, each colour's card swapped for the highest Tier II / III the
// build keeps), less the cards played this round and the discards so far (`disc` events). A card an effect brought back
// to the hand (Retrieve) isn't in the record, so a rebuilt hand can be a card short. Pure; tested in hands.test.ts.
import { heroCards } from '../cards/deck'
import { startingHand } from '../cards/cardstate'
import type { BuildStep, GameEvent } from '../recorder'
import { buildAt, type Moment } from './build'

export type Why = 'attack' | 'force' | ''
export type Cards = {
	hand: number[]
	/** this round's turns I–IV (null = not played yet / a pass) */
	turns: (number | null)[]
	/** this turn's card (face down while planning, acting after) */
	now: number | null
	/** the discard pile, oldest first; `why` = it answered an attack / a forced discard */
	disc: { card: number; why: Why }[]
	/** the minion battle / level-up step: every card is back in hand */
	back: boolean
	exact: boolean
}

export type HandsIn = {
	hero: string
	builds?: BuildStep[]
	/** this player's events (the `disc` ones are read) */
	ev?: GameEvent[]
	/** this round's cards by turn (turn → card) */
	played: Record<number, number | null | undefined>
	/** the step: round, turn, kind, the segment index (-1 planning, 0.. the card acting, 90 battle, 91 level) */
	r: number
	t: number
	kind: 'plan' | 'act' | 'battle' | 'level'
	seg: number
	/** this turn's card for this player (from the turn order) */
	now: number | null
	/** the recorder's own copy, when it kept one */
	shotHand?: number[] | null
	shotDisc?: number[] | null
}

/** Every card a hero owns at a moment (basics + each colour's highest card kept). */
export function ownedAt(hero: string, builds: BuildStep[] | undefined, m: Moment): number[] {
	const cards = heroCards(hero)
	const keep = buildAt(builds, m)?.keep ?? []
	return startingHand(hero).map((i) => {
		const col = cards[i]?.color
		if (col !== 'RED' && col !== 'BLUE' && col !== 'GREEN') return i
		let best = i
		for (const k of keep) if (cards[k]?.color === col && (cards[k]?.level ?? 0) > (cards[best]?.level ?? 0)) best = k
		return best
	})
}

export function cardsAt(x: HandsIn): Cards {
	const back = x.kind === 'battle' || x.kind === 'level'
	const turns: (number | null)[] = [null, null, null, null]
	const upTo = back ? 5 : x.t
	for (let t = 1; t < upTo; t++) turns[t - 1] = x.played[t] ?? null
	const now = back ? null : x.now
	// discards this round up to the end of this step (events carry the segment they happened in)
	const evs = (x.ev ?? []).filter((e): e is Extract<GameEvent, { k: 'disc' }> => e.k === 'disc')
	const upToNow = (e: { r: number; t: number; i?: number }) => e.r === x.r && (e.t < x.t || (e.t === x.t && (back || (e.i ?? -1) <= x.seg)))
	const discEv = back ? [] : evs.filter(upToNow)
	if (x.shotHand) {
		const whyOf = new Map(discEv.map((e) => [e.card, e.why]))
		return { hand: x.shotHand, turns, now, disc: back ? [] : (x.shotDisc ?? []).map((c) => ({ card: c, why: whyOf.get(c) ?? '' })), back, exact: true }
	}
	const owned = ownedAt(x.hero, x.builds, { r: x.r, t: x.t, kind: x.kind })
	if (back) return { hand: owned, turns, now: null, disc: [], back, exact: false }
	const gone = new Set<number>([...turns.filter((c): c is number => c != null), ...(now != null ? [now] : []), ...discEv.map((e) => e.card)])
	return { hand: owned.filter((c) => !gone.has(c)), turns, now, disc: discEv.map((e) => ({ card: e.card, why: e.why })), back, exact: false }
}
