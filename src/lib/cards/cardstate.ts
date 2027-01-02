// Per-player card state for the digital tabletop card layer.
//
// Like the rest of GoA2, this mirrors the physical game rather than enforcing
// rules: it tracks each player's hand, the cards played across the round's four
// turns, the discard, permanently-removed cards, level-up stat items and the
// ultimate. All functions here are pure so they can be unit-tested and folded
// into the shared match snapshot (full-snapshot LWW like everything else).
import { heroCards } from './deck'

export type StatKey = 'atk' | 'def' | 'init' | 'move' | 'range' | 'radius'
export const STAT_KEYS: StatKey[] = ['atk', 'def', 'init', 'move', 'range', 'radius']

/** A round is four turns; you play one card per turn. */
export const TURNS_PER_ROUND = 4

export interface PlayerCardState {
	hero: string
	level: number
	coins: number
	/** the net coins the HOST put in / took out by hand (hostCoins): in the purse, but never counted as earned */
	hostCoins?: number
	/** Card indices (into heroCards(hero)) currently available to play this round. */
	hand: number[]
	/** Card played each turn this round; null = not played yet. Length 4. */
	turns: (number | null)[]
	/** Face-down card committed for the current turn, not yet revealed. */
	pending: number | null
	/** Cards spent this round (defended with, or removed by effects). */
	discard: number[]
	/** Cards taken out of play (open information — every player can see these). */
	removed: number[]
	/**
	 * Cards fed into the level-up area: the upgrade cards you did NOT keep. They
	 * grant permanent stat growth (each card's printed item = +1 to that stat).
	 * Hidden from opponents — only the resulting stat growth is public.
	 */
	upgrade: number[]
	/** Extra manual +N per stat (rarely needed; stat growth is mostly derived). */
	items: Partial<Record<StatKey, number>>
	/** The ultimate is a passive (level 8) — flagged here, never held in hand. */
	ultimate: boolean
	/** Cards picked in this round's level-up phase: they can still be swapped for
	 *  their twin until the round ends; cleared (= locked in) at the next round. */
	roundPicks?: number[]
	/** How many of this round's levels were paid for with coins (refunded if undone). */
	roundPaid?: number
	/** The gold / silver cards this player owns now, when not the usual starting two (Takahide swaps his gold
	 *  card for another from his deck; his ultimate trades the silver for all three golds). */
	basics?: number[]
	/** Cards lying FACE DOWN in a turn slot or the discard (Takahide's Bushido): only their owner sees which. */
	hidden?: number[]
	/** Emmitt's ultimate (Alternative Timelines): a SECOND face-down card for this turn. Both are revealed together;
	 *  before anyone acts he retrieves one of them (heropower `emKeep`). Never outlives the turn. */
	pending2?: number | null
	/** Turn slots a Retrieve emptied THIS turn: slot (0–3) → the card that lay there. Another hand card may be placed
	 *  there (`placeCard`) until the turn moves on; this turn's gap also keeps the player in the acting order. */
	open?: Record<number, number>
	/** The card this player acted with this turn, when it has since left the slot (retrieved / discarded): the acting
	 *  order and its ties keep counting it, so nobody after them is skipped. Never outlives the turn. */
	was?: number
	/** Min's Inner Strength / Perfect Self is on this round: every item bonus counts twice (autocards `syncDoubled`) */
	doubled?: boolean
}

/** A place a card can live in a player's collection. */
export type CardZone = 'hand' | 'removed' | 'upgrade' | 'deck'

/** Card "item" symbol → the stat it grows. */
const ITEM_STAT: Record<string, StatKey> = {
	ATTACK: 'atk',
	DEFENSE: 'def',
	INITIATIVE: 'init',
	MOVEMENT: 'move',
	RANGE: 'range',
	AREA: 'radius'
}

/** Permanent stat growth: manual items plus +1 per card sitting in the upgrade area. */
export function statDeltas(s: PlayerCardState): Partial<Record<StatKey, number>> {
	const out: Partial<Record<StatKey, number>> = { ...s.items }
	const cards = heroCards(s.hero)
	for (const idx of s.upgrade) {
		const item = cards[idx]?.item
		const k = item ? ITEM_STAT[item] : undefined
		if (k) out[k] = (out[k] ?? 0) + 1
	}
	if (s.doubled) for (const k of Object.keys(out) as StatKey[]) out[k] = (out[k] ?? 0) * 2
	return out
}

/**
 * The colour of the card behind each item, in the order they were taken (Tier II picks before Tier III,
 * then the order they joined the upgrade pile). Stat bumps made by hand (`items`) come last as 'BRASS'.
 */
export function statColors(s: PlayerCardState): Partial<Record<StatKey, string[]>> {
	const cards = heroCards(s.hero)
	const out: Partial<Record<StatKey, string[]>> = {}
	const order = s.upgrade.map((idx, n) => ({ idx, n, lv: cards[idx]?.level ?? 1 })).sort((a, b) => a.lv - b.lv || a.n - b.n)
	for (const { idx } of order) {
		const item = cards[idx]?.item
		const k = item ? ITEM_STAT[item] : undefined
		if (k) (out[k] ??= []).push(cards[idx]?.color ?? 'BRASS')
	}
	for (const [k, n] of Object.entries(s.items ?? {}) as Array<[StatKey, number]>) for (let i = 0; i < (n ?? 0); i++) (out[k] ??= []).push('BRASS')
	if (s.doubled) for (const k of Object.keys(out) as StatKey[]) out[k] = out[k]!.flatMap((c) => [c, c])
	return out
}

/** Level = base 1, +1 per upgrade card fed in, +1 once the ultimate is unlocked. */
export function levelOf(s: PlayerCardState): number {
	return 1 + s.upgrade.length + (s.ultimate ? 1 : 0)
}

/**
 * Move a card between zones (manual deck management). The card leaves every pile
 * it might be in and lands in the target; 'deck' means "not held anywhere" (back
 * in the draw pile). The basics/turns/discard/pending piles are left untouched.
 */
export function moveCard(s: PlayerCardState, idx: number, to: CardZone): PlayerCardState {
	const hand = s.hand.filter((i) => i !== idx)
	const removed = s.removed.filter((i) => i !== idx)
	const upgrade = s.upgrade.filter((i) => i !== idx)
	if (to === 'hand') hand.push(idx)
	else if (to === 'removed') removed.push(idx)
	else if (to === 'upgrade') upgrade.push(idx)
	hand.sort((a, b) => a - b)
	return { ...s, hand, removed, upgrade }
}

const isColor = (c: string, ...want: string[]) => want.includes(c)

/**
 * Level-up pick: take a Tier II/III card into hand. Its twin (the other card of
 * the same colour and tier) goes to the upgrade area as an item, and the lower
 * tier card of that colour you held is removed — wherever it currently sits
 * (hand, a played turn, the discard, or face-down). One atomic step, so a
 * level-up can never be half-applied.
 */
export function takeUpgrade(s: PlayerCardState, idx: number): PlayerCardState {
	const cards = heroCards(s.hero)
	const c = cards[idx]
	if (!c) return s
	const lvl = c.level ?? 1
	if (!isColor(c.color, 'RED', 'BLUE', 'GREEN') || lvl < 2) return moveCard(s, idx, 'hand')
	const older = (i: number | null): i is number => i != null && i !== idx && cards[i]?.color === c.color && (cards[i]?.level ?? 1) < lvl
	const held = [...s.hand, ...s.discard, ...s.turns, s.pending].filter(older)
	let next: PlayerCardState = {
		...s,
		discard: s.discard.filter((i) => !held.includes(i)),
		turns: s.turns.map((i) => (i != null && held.includes(i) ? null : i)),
		pending: s.pending != null && held.includes(s.pending) ? null : s.pending
	}
	next = moveCard(next, idx, 'hand')
	for (const o of held) next = moveCard(next, o, 'removed')
	const twin = cards.findIndex((x, i) => i !== idx && !x.handicapped && x.color === c.color && (x.level ?? 1) === lvl)
	if (twin >= 0 && !next.hand.includes(twin) && !next.removed.includes(twin)) next = moveCard(next, twin, 'upgrade')
	return next
}

/**
 * The starting five: the GOLD basic, the SILVER basic, and the three Tier-I
 * (level 1) coloured cards — blue, red, green.
 */
export function startingHand(hero: string): number[] {
	const cards = heroCards(hero)
	const gold = cards.findIndex((c) => isColor(c.color, 'GOLD') && !c.handicapped)
	const silver = cards.findIndex((c) => isColor(c.color, 'SILVER') && !c.handicapped)
	const tierI = cards
		.map((c, i) => ({ c, i }))
		.filter(({ c }) => (c.level ?? 0) === 1 && isColor(c.color, 'BLUE', 'RED', 'GREEN'))
		.map(({ i }) => i)
	return [gold, silver, ...tierI].filter((i) => i >= 0)
}

/** The hero's gold cards (Takahide has three) and the silver. */
export const goldsOf = (hero: string) => heroCards(hero).map((c, i) => ({ c, i })).filter(({ c }) => isColor(c.color, 'GOLD') && !c.handicapped).map(({ i }) => i)
export const silverIdx = (hero: string) => heroCards(hero).findIndex((c) => isColor(c.color, 'SILVER') && !c.handicapped)
/** The basics a player owns now: the starting gold + silver, unless swapped (`basics`). */
export function basicsOf(s: PlayerCardState): number[] {
	return s.basics ?? [goldsOf(s.hero)[0], silverIdx(s.hero)].filter((i) => i != null && i >= 0)
}
/** Is this card face down where it lies (a hidden turn slot / discard card)? Only meaningful to others. */
export const isHidden = (s: PlayerCardState, idx: number | null | undefined) => idx != null && idx >= 0 && !!s.hidden?.includes(idx)

/** Index of the hero's ultimate (the PURPLE / Tier-IV card), or -1. */
export function ultimateIndex(hero: string): number {
	return heroCards(hero).findIndex((c) => isColor(c.color, 'PURPLE'))
}

export function newPlayerCardState(hero: string): PlayerCardState {
	return {
		hero,
		level: 1,
		coins: 0,
		hand: startingHand(hero),
		turns: Array(TURNS_PER_ROUND).fill(null),
		pending: null,
		discard: [],
		removed: [],
		upgrade: [],
		items: {},
		ultimate: false
	}
}

/** Card state for every player who drafted a hero (picks maps playerId → heroId). */
export function initCards(picks: Record<string, string>): Record<string, PlayerCardState> {
	const out: Record<string, PlayerCardState> = {}
	for (const pid in picks) if (picks[pid]) out[pid] = newPlayerCardState(picks[pid])
	return out
}

/** pending sentinel meaning the player readied without a card (passed this turn). */
export const PASS = -1

/**
 * Commit a card for the current turn: it leaves the hand immediately and sits
 * face-down as `pending` (placed on the mat), so the hand shows only the cards
 * you have left — just like the physical game.
 */
export function commitCard(s: PlayerCardState, idx: number): PlayerCardState {
	if (!s.hand.includes(idx)) return s
	// a card already face down goes back to the hand first: a second commit (two taps racing over a slow
	// connection) used to overwrite it, and that card was lost from every pile
	const back = s.pending != null && s.pending !== PASS ? [s.pending] : []
	return { ...s, hand: [...s.hand.filter((i) => i !== idx), ...back].sort((a, b) => a - b), pending: idx }
}

/** Ready up with no card (nothing to play / choosing to pass this turn). */
export function passTurn(s: PlayerCardState): PlayerCardState {
	const back = [...(s.pending != null && s.pending !== PASS ? [s.pending] : []), ...(s.pending2 != null ? [s.pending2] : [])]
	return { ...s, hand: [...s.hand, ...back].sort((a, b) => a - b), pending: PASS, pending2: null }
}

/** Reveal on the shared count-of-three: a real card lands in its slot; a pass clears. */
export function revealPlayer(x: PlayerCardState, turn: number): PlayerCardState {
	const s = x.open || x.was != null ? { ...x, open: undefined, was: undefined } : x
	if (s.pending == null) return s
	if (s.pending === PASS) return { ...s, pending: null }
	return revealTurn(s, turn)
}

/** Take back the face-down card before reveal (returns it to hand). */
export function uncommit(s: PlayerCardState): PlayerCardState {
	if (s.pending == null) return s
	// the second card (Emmitt's ultimate) goes back with the first
	const two = s.pending2 != null ? [s.pending2] : []
	if (s.pending === PASS) return { ...s, hand: [...s.hand, ...two].sort((a, b) => a - b), pending: null, pending2: null }
	return { ...s, hand: [...s.hand, s.pending, ...two].sort((a, b) => a - b), pending: null, pending2: null }
}

/** Reveal: lock the pending card into its turn slot (it already left the hand at commit). */
export function revealTurn(s: PlayerCardState, turn: number): PlayerCardState {
	if (s.pending == null || turn < 0 || turn >= TURNS_PER_ROUND) return s
	const turns = s.turns.slice()
	const old = turns[turn]
	turns[turn] = s.pending
	// never write over a card already in the slot (it would vanish): it goes back to the hand — and a second card
	// still face down (Emmitt's ultimate, never chosen) returns to the hand too
	const back = [...(old != null && old !== s.pending ? [old] : []), ...(s.pending2 != null ? [s.pending2] : [])]
	const hand = back.length ? [...s.hand, ...back].sort((a, b) => a - b) : s.hand
	return { ...s, turns, hand, pending: null, pending2: null }
}

/** Defend / effect-discard: spend a card from hand this round. */
export function discardCard(s: PlayerCardState, idx: number): PlayerCardState {
	if (!s.hand.includes(idx)) return s
	return { ...s, hand: s.hand.filter((i) => i !== idx), discard: [...s.discard, idx] }
}

/** Some effects discard a card that was already played: it leaves its turn slot (the
 *  slot empties) — or, for this turn's revealed card, it stays "played" as a pass. */
export function discardPlayed(s: PlayerCardState, idx: number): PlayerCardState {
	const t = s.turns.indexOf(idx)
	if (t >= 0) { const turns = s.turns.slice(); turns[t] = null; return { ...s, turns, discard: [...s.discard, idx] } }
	if (s.pending === idx) return { ...s, pending: PASS, discard: [...s.discard, idx] }
	return s
}

/** An effect returns a card already played (a turn slot, or this turn's card) to the hand. With `turn` (the current
 *  slot, 0–3) the slot it leaves stays open: another card may be placed there this turn. */
export function retrievePlayed(s: PlayerCardState, idx: number, turn?: number): PlayerCardState {
	const t = s.turns.indexOf(idx)
	if (t >= 0) { const turns = s.turns.slice(); turns[t] = null; return { ...s, turns, hand: [...s.hand, idx].sort((a, b) => a - b), ...(turn != null ? { open: { ...s.open, [t]: idx } } : {}) } }
	if (s.pending === idx) return { ...s, pending: PASS, hand: [...s.hand, idx].sort((a, b) => a - b), ...(turn != null ? { open: { ...s.open, [turn]: idx } } : {}) }
	return s
}

/** The slot the next placed card goes to: this turn's when it is open, else the latest earlier one a Retrieve emptied. */
export function openSlot(s: PlayerCardState, turn: number): number | null {
	if (!s.open) return null
	if (s.open[turn] != null && s.pending === PASS) return turn
	const t = Object.keys(s.open).map(Number).filter((k) => k < turn && s.turns[k] == null)
	return t.length ? Math.max(...t) : null
}

/** After a Retrieve: put a hand card, face up, into the slot it emptied. */
export function placeCard(s: PlayerCardState, idx: number, turn: number): PlayerCardState {
	const t = openSlot(s, turn)
	if (t == null || !s.hand.includes(idx)) return s
	const open = { ...s.open }; delete open[t]
	const next = { ...s, hand: s.hand.filter((i) => i !== idx), open: Object.keys(open).length ? open : undefined }
	return t === turn ? { ...next, pending: idx } : { ...next, turns: s.turns.map((c, k) => (k === t ? idx : c)) }
}

/** Undo a discard (pull it back into hand). */
export function undiscard(s: PlayerCardState, idx: number): PlayerCardState {
	if (!s.discard.includes(idx)) return s
	const at = s.discard.indexOf(idx)
	const discard = s.discard.slice()
	discard.splice(at, 1)
	return { ...s, hand: [...s.hand, idx].sort((a, b) => a - b), discard }
}

/**
 * End of round: every card played or discarded returns to hand; the turn slots,
 * pending card and discard clear. Removed cards, items, level and coins persist.
 */
export function endRound(s: PlayerCardState): PlayerCardState {
	const back = [...s.turns.filter((x): x is number => x != null), ...s.discard]
	if (s.pending != null && s.pending !== PASS) back.push(s.pending)
	if (s.pending2 != null) back.push(s.pending2)
	return repairCards({
		...s,
		hand: [...s.hand, ...back].sort((a, b) => a - b),
		turns: Array(TURNS_PER_ROUND).fill(null),
		pending: null,
		pending2: null,
		discard: [],
		open: undefined,
		was: undefined,
		hidden: undefined,
		doubled: undefined
	})
}

/**
 * Self-repair: a card the player owns but that sits in NO pile (hand, played slot, face down, discard,
 * removed, items) is put back — to Removed when a higher tier of its colour is already chosen, else to
 * the hand. Owned = the starting five, plus every Tier II / III pick (its twin is an item). Nothing in
 * the rules empties a card out of every pile, so this only ever finds a card some race dropped.
 */
export function repairCards(s: PlayerCardState): PlayerCardState {
	const cards = heroCards(s.hero)
	const placed = new Set<number>([...s.hand, ...s.discard, ...s.removed, ...s.upgrade,
		...s.turns.filter((x): x is number => x != null), ...(s.pending != null && s.pending >= 0 ? [s.pending] : []), ...(s.pending2 != null ? [s.pending2] : [])])
	const basic = new Set([...goldsOf(s.hero), silverIdx(s.hero)])
	const owned = new Set<number>([...basicsOf(s), ...startingHand(s.hero).filter((i) => !basic.has(i))])
	cards.forEach((c, i) => { if ((c.level ?? 1) >= 2 && c.color !== 'PURPLE' && s.upgrade.includes(twinOf(s.hero, i))) owned.add(i) })
	const lost = [...owned].filter((i) => !placed.has(i) && cards[i])
	if (!lost.length) return s
	const live = (j: number) => placed.has(j) && !s.removed.includes(j)
	const hand = s.hand.slice(), removed = s.removed.slice()
	for (const i of lost) {
		const c = cards[i]
		const higher = cards.some((x, j) => x.color === c.color && (x.level ?? 1) > (c.level ?? 1) && live(j))
		;(higher ? removed : hand).push(i)
	}
	return { ...s, hand: hand.sort((a, b) => a - b), removed }
}

/** Adjust a player's coin bank (never below 0). */
export function addCoins(s: PlayerCardState, delta: number): PlayerCardState {
	return { ...s, coins: Math.max(0, s.coins + delta) }
}

/** The host's quiet fix: the purse changes, and the change is kept apart so no report counts it as earned. */
export function addHostCoins(s: PlayerCardState, delta: number): PlayerCardState {
	const next = addCoins(s, delta)
	return next.coins === s.coins ? s : { ...next, hostCoins: (s.hostCoins ?? 0) + next.coins - s.coins }
}

/**
 * Apply one level-up: the chosen lower-tier card `fromIdx` leaves the hand for
 * good (removed), `keepIdx` (a higher-tier card) enters the hand, and `itemStat`
 * gains +1 as a permanent item. Level increases by one.
 */
export function applyLevelUp(
	s: PlayerCardState,
	fromIdx: number,
	keepIdx: number,
	itemStat: StatKey
): PlayerCardState {
	if (!s.hand.includes(fromIdx)) return s
	const hand = s.hand.filter((i) => i !== fromIdx)
	if (!hand.includes(keepIdx)) hand.push(keepIdx)
	hand.sort((a, b) => a - b)
	return {
		...s,
		level: s.level + 1,
		hand,
		removed: [...s.removed, fromIdx],
		items: { ...s.items, [itemStat]: (s.items[itemStat] ?? 0) + 1 }
	}
}

/** Run endRound over every player's card state (called when a new round starts). */
export function endRoundAll(
	cards: Record<string, PlayerCardState>
): Record<string, PlayerCardState> {
	const out: Record<string, PlayerCardState> = {}
	for (const pid in cards) out[pid] = endRound(cards[pid])
	return out
}

/** Unlock the ultimate (level-8 step): a passive, so it only flips the flag + level. */
export function unlockUltimate(s: PlayerCardState): PlayerCardState {
	return { ...s, level: s.level + 1, ultimate: true, hand: s.hand.filter((i) => i !== ultimateIndex(s.hero)) }
}

// ── level-up rules ────────────────────────────────────────────────────────────
// Level-ups happen in the end-of-round phase after the minion battle and are
// forced: while you can afford the next level you must take it. One card of each
// colour is held at a time. Levels 2–4 each take a Tier II of a colour that is
// still on Tier I; levels 5–7 each take a Tier III of a colour on Tier II (so no
// Tier III before all three Tier IIs); level 8 unlocks the ultimate. A pick puts
// the card in hand, its twin under the board as an item, and removes the card it
// replaces. Picks made this round can be swapped for their twin until the round
// ends. A hero who couldn't level up at all gets a pity coin.

export const MAX_LEVEL = 8
export const COLOURS = ['RED', 'BLUE', 'GREEN'] as const

/** Coins it costs to go from `lvl` to lvl + 1. */
export const levelCost = (lvl: number) => lvl

/** The tier the next level-up takes: 2 (levels 2–4), 3 (levels 5–7), 4 = the ultimate, 0 = maxed. */
export function pickTier(s: PlayerCardState): number {
	const n = levelOf(s) + 1
	return n <= 4 ? 2 : n <= 7 ? 3 : n === MAX_LEVEL ? 4 : 0
}

const heldList = (s: PlayerCardState) =>
	[...s.hand, ...s.discard, ...s.turns, s.pending].filter((i): i is number => i != null && i >= 0)

/** Highest tier held (hand, played, discarded or face down) in a colour; 1 if none. */
export function tierIn(s: PlayerCardState, color: string): number {
	const cards = heroCards(s.hero)
	return Math.max(1, ...heldList(s).filter((i) => cards[i]?.color === color).map((i) => cards[i]?.level ?? 1))
}

/** The other card of the same colour and tier (the one that becomes the item), or -1. */
export function twinOf(hero: string, idx: number): number {
	const cards = heroCards(hero)
	const c = cards[idx]
	if (!c || !isColor(c.color, ...COLOURS) || (c.level ?? 1) < 2) return -1
	return cards.findIndex((x, i) => i !== idx && !x.handicapped && x.color === c.color && (x.level ?? 1) === (c.level ?? 1))
}

/** Is `idx` a legal pick for the next level (ignoring coins)? */
export function canPick(s: PlayerCardState, idx: number): boolean {
	const t = pickTier(s)
	const c = heroCards(s.hero)[idx]
	if (!t || !c || c.handicapped) return false
	if (t === 4) return c.color === 'PURPLE' && !s.ultimate && COLOURS.every((col) => tierIn(s, col) >= 3)
	return isColor(c.color, ...COLOURS) && (c.level ?? 1) === t && tierIn(s, c.color) === t - 1 &&
		!s.removed.includes(idx) && !s.upgrade.includes(idx) && !heldList(s).includes(idx)
}

/** Can this hero pay for the next level? */
export const canAfford = (s: PlayerCardState) => pickTier(s) > 0 && s.coins >= levelCost(levelOf(s))

/** Forced level-up: affordable and there is a legal pick. */
export function mustLevel(s: PlayerCardState): boolean {
	return canAfford(s) && heroCards(s.hero).some((_, i) => canPick(s, i))
}

/** Level up by picking `idx` (a Tier II/III card, or the ultimate at level 8); pays the cost. */
export function levelUp(s: PlayerCardState, idx: number): PlayerCardState {
	if (!canAfford(s) || !canPick(s, idx)) return s
	const cost = levelCost(levelOf(s))
	const next = heroCards(s.hero)[idx]?.color === 'PURPLE' ? { ...s, ultimate: true } : takeUpgrade(s, idx)
	return { ...next, coins: s.coins - cost, level: levelOf(next), roundPicks: [...(s.roundPicks ?? []), idx], roundPaid: (s.roundPaid ?? 0) + 1 }
}

/** The pick (made this round, still held) whose twin is `idx`, if `idx` can be swapped in. */
export function swapSource(s: PlayerCardState, idx: number): number | null {
	if (!s.upgrade.includes(idx)) return null
	const p = (s.roundPicks ?? []).find((q) => twinOf(s.hero, q) === idx)
	return p != null && heldList(s).includes(p) ? p : null
}

/** Swap a pick made this round for its twin: the twin comes to hand, the pick becomes the item. */
export function swapPick(s: PlayerCardState, idx: number): PlayerCardState {
	const p = swapSource(s, idx)
	if (p == null) return s
	let next: PlayerCardState = {
		...s,
		discard: s.discard.filter((i) => i !== p),
		turns: s.turns.map((i) => (i === p ? null : i)),
		pending: s.pending === p ? null : s.pending
	}
	next = moveCard(moveCard(next, idx, 'hand'), p, 'upgrade')
	return { ...next, roundPicks: (s.roundPicks ?? []).map((q) => (q === p ? idx : q)) }
}

/** Round end after the level-up phase: lock in this round's picks; no level-up = a pity coin. */
export function closeLevelPhase(s: PlayerCardState): PlayerCardState {
	const leveled = (s.roundPicks ?? []).length > 0
	return { ...s, coins: leveled ? s.coins : s.coins + 1, roundPicks: [], roundPaid: 0 }
}

/** Any round end: this round's choices lock in. */
export function lockPicks(s: PlayerCardState): PlayerCardState {
	return { ...s, roundPicks: [], roundPaid: 0 }
}

/** Was this card (or its twin) chosen this round? Such choices can still change. */
export function pickedThisRound(s: PlayerCardState, idx: number): boolean {
	return (s.roundPicks ?? []).some((p) => p === idx || twinOf(s.hero, p) === idx)
}

/** Higher-tier cards of a colour that are chosen (held or under the board as items). */
function chosenAbove(s: PlayerCardState, color: string, tier: number): number[] {
	const held = heldList(s)
	return heroCards(s.hero)
		.map((c, i) => ({ c, i }))
		.filter(({ c, i }) => c.color === color && (c.level ?? 1) > tier && (held.includes(i) || s.upgrade.includes(i)))
		.map(({ i }) => i)
}

/** Drop a card from every pile it may sit in (hand, played slot, discard, face down, zones). */
const lift = (s: PlayerCardState, i: number): PlayerCardState => ({
	...s,
	discard: s.discard.filter((j) => j !== i),
	turns: s.turns.map((j) => (j === i ? null : j)),
	pending: s.pending === i ? null : s.pending
})

/**
 * Manual moves a card may make (the deck view's Hand / Upgrade / Deck / Remove).
 * Every level gained costs coins (`levelCost`); undoing one this round refunds it.
 * - basics never move;
 * - Tier I: out of the hand only to Removed, and back to the hand;
 * - a removed card back to the hand = undo that colour's higher tiers (this round only);
 * - Tier II / III not chosen yet: a level-up (paid, in order: II after I, III once
 *   every colour is on II) — to the hand, or to upgrades (then its twin comes to hand);
 * - Tier II / III chosen this round: swap hand ↔ upgrade (free), or back to the Deck
 *   (undo — the lower card returns to hand, refunded); chosen earlier: locked;
 * - the ultimate: unlock (level 7 → 8, all three Tier III, paid) / undo this round.
 */
export function allowedMoves(s: PlayerCardState, idx: number): CardZone[] {
	const c = heroCards(s.hero)[idx]
	if (!c) return []
	if (c.color === 'PURPLE') {
		if (s.ultimate) return (s.roundPicks ?? []).includes(idx) ? ['deck'] : []
		return canPick(s, idx) && canAfford(s) ? ['hand'] : []
	}
	if (!isColor(c.color, ...COLOURS)) return []
	const t = c.level ?? 1
	const held = heldList(s)
	if (s.removed.includes(idx)) return chosenAbove(s, c.color, t).every((i) => pickedThisRound(s, i)) ? ['hand'] : []
	if (t === 1) return held.includes(idx) ? ['removed'] : ['hand']
	const tw = twinOf(s.hero, idx)
	const inPlay = (i: number) => i >= 0 && (held.includes(i) || s.upgrade.includes(i))
	if (!inPlay(idx) && !inPlay(tw)) {
		const inOrder = tierIn(s, c.color) === t - 1 && (t < 3 || COLOURS.every((col) => tierIn(s, col) >= 2))
		return inOrder && canAfford(s) ? ['hand', 'upgrade'] : []
	}
	if (!pickedThisRound(s, idx) || chosenAbove(s, c.color, t).some((i) => !pickedThisRound(s, i))) return []
	return held.includes(idx) ? ['upgrade', 'deck'] : s.upgrade.includes(idx) ? ['hand', 'deck'] : []
}

/** Undo a colour's tiers above `tier` (this round's choices): they go back to the deck,
 *  the ultimate relocks if it no longer qualifies, and paid levels are refunded. */
function undoAbove(s: PlayerCardState, color: string, tier: number): PlayerCardState {
	const above = chosenAbove(s, color, tier)
	let next: PlayerCardState = s
	for (const i of above) next = moveCard(lift(next, i), i, 'deck')
	let picks = (s.roundPicks ?? []).filter((p) => !above.includes(p))
	const ult = ultimateIndex(s.hero)
	if (next.ultimate && picks.includes(ult) && !COLOURS.every((col) => tierIn(next, col) >= 3)) {
		next = { ...next, ultimate: false }
		picks = picks.filter((p) => p !== ult)
	}
	return refund(s, { ...next, roundPicks: picks })
}

/** Give back the coins for the levels lost between `before` and `after` (only paid ones). */
function refund(before: PlayerCardState, after: PlayerCardState): PlayerCardState {
	let paid = before.roundPaid ?? 0, coins = after.coins
	for (let L = levelOf(before) - 1; L >= levelOf(after) && paid > 0; L--, paid--) coins += levelCost(L)
	return { ...after, coins, roundPaid: paid, level: levelOf(after) }
}

/** Pay for one level (the current level's cost) and remember the pick for this round. */
function pay(before: PlayerCardState, after: PlayerCardState, pick: number): PlayerCardState {
	return {
		...after,
		coins: before.coins - levelCost(levelOf(before)),
		level: levelOf(after),
		roundPicks: [...(before.roundPicks ?? []), pick],
		roundPaid: (before.roundPaid ?? 0) + 1
	}
}

/**
 * The HOST's free deck edit (fixing a player's levels mid-game): no coins, any phase, nothing locked. It still
 * keeps the shape of a deck — one card per colour held, a pick's twin as its item — so a level goes up or down
 * cleanly:
 * - the ultimate: on (hand) / off (deck);
 * - Tier I: hand ↔ Removed (a removed one back to the hand drops its colour's higher tiers);
 * - Tier II / III not chosen: a free level-up, in order per colour (to the hand, or to the items = its twin to hand);
 * - Tier II / III chosen: swap hand ↔ item, or back to the Deck = a level down (that colour's tiers from this one
 *   up go back, the card below returns to the hand).
 */
export function hostMoves(s: PlayerCardState, idx: number): CardZone[] {
	const c = heroCards(s.hero)[idx]
	if (!c) return []
	if (c.color === 'PURPLE') return [s.ultimate ? 'deck' : 'hand']
	if (!isColor(c.color, ...COLOURS)) return []
	const t = c.level ?? 1
	const held = heldList(s)
	if (s.removed.includes(idx)) return ['hand']
	if (t === 1) return held.includes(idx) ? ['removed'] : ['hand']
	if (held.includes(idx)) return ['upgrade', 'deck']
	if (s.upgrade.includes(idx)) return ['hand', 'deck']
	const tw = twinOf(s.hero, idx)
	if (tw >= 0 && (held.includes(tw) || s.upgrade.includes(tw))) return []
	return tierIn(s, c.color) === t - 1 ? ['hand', 'upgrade'] : []
}

/** Apply a host move (see hostMoves). Level follows the cards; coins never change. */
export function hostMove(s: PlayerCardState, idx: number, to: CardZone): PlayerCardState {
	if (!hostMoves(s, idx).includes(to)) return s
	const cards = heroCards(s.hero)
	const c = cards[idx]
	const done = (n: PlayerCardState): PlayerCardState => {
		// a pick that left play is no longer this round's to swap; never refund more levels than are still picked
		const live = new Set([...heldList(n), ...n.upgrade])
		const picks = (n.roundPicks ?? []).filter((p) => (p === ultimateIndex(n.hero) ? n.ultimate : live.has(p)))
		return { ...n, roundPicks: picks, roundPaid: Math.min(n.roundPaid ?? 0, picks.length), level: levelOf(n) }
	}
	if (c.color === 'PURPLE') return done({ ...s, ultimate: to === 'hand', hand: s.hand.filter((i) => i !== idx) })
	const t = c.level ?? 1
	// every card of this colour from `tier` up (chosen, or removed by a higher pick) goes back to the deck
	const dropFrom = (n: PlayerCardState, tier: number) => {
		const gone = n.removed.filter((i) => cards[i]?.color === c.color && (cards[i]?.level ?? 1) >= tier)
		for (const i of [...chosenAbove(n, c.color, tier - 1), ...gone]) n = moveCard(lift(n, i), i, 'deck')
		return n
	}
	if (s.removed.includes(idx)) return done(moveCard(dropFrom(s, t + 1), idx, 'hand'))
	if (t === 1) return done(moveCard(lift(s, idx), idx, to))
	if (to === 'deck') {
		const lower = s.removed.find((i) => cards[i]?.color === c.color && (cards[i]?.level ?? 1) === t - 1)
		const next = dropFrom(s, t)
		return done(lower != null ? moveCard(next, lower, 'hand') : next)
	}
	const tw = twinOf(s.hero, idx)
	const held = heldList(s)
	// a chosen pair: swap which one is held and which is the item
	if (held.includes(idx) || s.upgrade.includes(idx)) {
		const up = to === 'upgrade' ? idx : tw, down = to === 'upgrade' ? tw : idx
		const next = moveCard(moveCard(lift(s, up), up, 'upgrade'), down, 'hand')
		return done({ ...next, roundPicks: (s.roundPicks ?? []).map((p) => (p === up ? down : p)) })
	}
	// a free level-up
	const pick = to === 'hand' ? idx : tw
	let next = to === 'upgrade' ? moveCard(s, idx, 'upgrade') : s
	next = pick >= 0 ? takeUpgrade(next, pick) : next
	return done(next)
}

/** Apply a manual move if it's allowed (see allowedMoves), one card per colour in hand. */
export function manualMove(s: PlayerCardState, idx: number, to: CardZone): PlayerCardState {
	if (!allowedMoves(s, idx).includes(to)) return s
	const c = heroCards(s.hero)[idx]
	// the ultimate: unlock (paid) or undo this round's unlock (refunded)
	if (c.color === 'PURPLE') {
		if (to === 'hand') return pay(s, { ...s, ultimate: true }, idx)
		return refund(s, { ...s, ultimate: false, roundPicks: (s.roundPicks ?? []).filter((p) => p !== idx) })
	}
	const t = c.level ?? 1
	const tw = twinOf(s.hero, idx)
	const picks = s.roundPicks ?? []
	// a removed card back to the hand: undo the higher tiers of its colour
	if (s.removed.includes(idx)) return moveCard(undoAbove(s, c.color, t), idx, 'hand')
	if (t === 1) return moveCard(to === 'removed' ? lift(s, idx) : s, idx, to)
	// this round's pick back to the deck: the card it replaced returns to the hand
	if (to === 'deck') {
		const lower = s.removed.find((i) => heroCards(s.hero)[i]?.color === c.color && (heroCards(s.hero)[i]?.level ?? 1) === t - 1)
		const next = undoAbove(s, c.color, t - 1)
		return lower != null ? moveCard(next, lower, 'hand') : next
	}
	const held = heldList(s)
	// a pick made this round: swap to the other path (free)
	if (held.includes(tw) || (to === 'upgrade' && held.includes(idx))) {
		const up = to === 'upgrade' ? idx : tw, down = to === 'upgrade' ? tw : idx
		const next = moveCard(moveCard(lift(s, up), up, 'upgrade'), down, 'hand')
		return { ...next, roundPicks: picks.map((p) => (p === up ? down : p)) }
	}
	// a fresh pick from the deck: a paid level-up
	const pick = to === 'hand' ? idx : tw
	let next = to === 'upgrade' ? moveCard(s, idx, 'upgrade') : s
	next = pick >= 0 ? takeUpgrade(next, pick) : next
	return pay(s, next, pick)
}
