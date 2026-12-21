// WATCH A REPLAY (2026-12, the user: "more like the app") — a recorded game (`goa2_games` row, recorder evv ≥ 3) turned
// back into the game's own state, one replay step at a time, so the REAL game screen (GameView, as a watcher) can play
// it: the top bar, the turn order, the player boards, the log and the board are all the game's own. Built on replay.ts
// (`replayOf`: steps, the board after each, the scoreboard) — pure, no store or engine import beyond types and the
// starting state; tested in replayWatch.test.ts.
//
// What the record can't give back: a hand (private), a path (the board is kept after each card, not each move), the
// level-up picks' card art (builds keep the level). Those stay plain: hands are the starting hand less what was played,
// items are empty. The game's own splashes come from its "news" fields (lastDefeat, pushNews, battleNews, wonBy), which
// `stateAt` sets only when the replay moves FORWARD one step (`news`), so jumping around stays quiet.
import { initialMatchState, type MatchState, type Piece, type Player, type Team, type LogEntry } from './match'
import type { GameMap } from './maps'
import { LANE } from './battle'
import { startingHand, type PlayerCardState } from './cards/cardstate'
import { replayOf, type Replay, type Step } from './replay'
import { bySeat } from './seatOwners'

// eslint-disable-next-line @typescript-eslint/no-explicit-any
type Data = Record<string, any>
type Tag = { k: 'hero' | 'minion' | 'token'; tm: string; ro?: string; tk?: string; o?: string; h?: string }

export const VIEWER = 'replay-viewer'
export type Watch = {
	rp: Replay
	data: Data
	map: GameMap | null
	winner: Team | null
	reason: string
	/** a step's place in the turns the record kept: the cards each player played, turn by turn (round → turn → pid → card) */
	played: Record<number, Record<number, Record<string, number | null>>>
}

/** A row (`goa2_games`: id, room, winner, reason, data) ready to watch; null when the game was recorded before the board was. */
export function watchOf(row: { winner?: string | null; reason?: string | null; data: Data }, map: GameMap | null): Watch | null {
	row = { ...row, data: bySeat(row.data) } // a seat taken over mid-game = one player, the one who finished it
	const rp = replayOf(row.data)
	if (!rp || !rp.steps.length) return null
	const played: Watch['played'] = {}
	for (const sn of (row.data.turns ?? []) as { round: number; turn: number; cards?: Record<string, { played: number | null }> }[]) {
		const r = (played[sn.round] ??= {})
		r[sn.turn] = Object.fromEntries(Object.entries(sn.cards ?? {}).map(([pid, c]) => [pid, c?.played ?? null]))
	}
	const w = row.winner === 'orange' || row.winner === 'blue' ? row.winner : null
	return { rp, data: row.data, map, winner: w, reason: row.reason ?? '', played }
}

const tokens = (n: number, max: number) => Array.from({ length: max }, (_, i) => i < n)

/** The players, as the game's presence list (everyone seated; the viewer is not among them = a watcher). */
export function playersOf(w: Watch): Player[] {
	return Object.entries(w.rp.st.players).map(([id, p]) => ({ id, name: p.name, color: (w.data.players?.[id]?.color as string) ?? 'slate', ready: true, seat: Number(w.data.players?.[id]?.seat ?? 0) }))
}

function pieceOf(w: Watch, id: string, hex: string): Piece | null {
	const t = (w.data.pcs?.[id] ?? null) as Tag | null
	if (!t) return null
	const team = (t.tm === 'orange' || t.tm === 'blue' ? t.tm : 'neutral') as Piece['team']
	if (t.k === 'hero') return { id, hex, team, kind: 'hero', hero: t.h, color: w.data.players?.[id]?.color }
	if (t.k === 'minion') return { id, hex, team, kind: 'minion', role: (t.ro as Piece['role']) ?? 'melee' }
	// a companion is recorded as 'companion:<label>' (Widget's Pyro, Trinkets' Turret) — the board draws it from token + label
	if (t.tk?.startsWith('companion')) {
		const hero = t.o ? (w.data.players?.[t.o]?.hero as string | undefined) : undefined
		const label = t.tk.slice('companion:'.length) || (hero === 'trinkets' ? 'Turret' : hero === 'widget' ? 'Pyro' : '')
		return { id, hex, team, kind: 'token', token: 'companion', label, owner: t.o, color: t.o ? w.data.players?.[t.o]?.color : undefined }
	}
	return { id, hex, team, kind: 'token', token: t.tk, owner: t.o, color: t.o ? w.data.players?.[t.o]?.color : undefined }
}

const loud = (s: string) => s.replace(/\b([A-Z]{3,})\b/g, (m) => m.toLowerCase())

/** The log as it stood after step `n`: one line per thing that happened (the play-by-play's items), newest last. */
function logTo(w: Watch, n: number): LogEntry[] {
	const out: LogEntry[] = []
	const shots = (w.data.shots ?? []) as { at: number }[]
	for (const s of w.rp.steps.slice(0, n + 1)) {
		const at = shots[s.n]?.at ?? 0
		s.items.forEach((it, k) => out.push({ id: `rp-${s.n}-${k}`, by: '', text: loud(it.text), at }))
	}
	return out.slice(-60)
}

/** Each player's cards at step `s`: the turns this round so far (this turn's card once revealed), the hand less those. */
function cardsAt(w: Watch, s: Step): Record<string, PlayerCardState> {
	const out: Record<string, PlayerCardState> = {}
	const round = w.played[s.r] ?? {}
	for (const [pid, p] of Object.entries(w.rp.st.players)) {
		const turns: (number | null)[] = [null, null, null, null]
		const upTo = s.kind === 'battle' || s.kind === 'level' ? s.t + 1 : s.t
		for (let t = 1; t < upTo; t++) turns[t - 1] = round[t]?.[pid] ?? null
		// as in the game: this turn's card stays face down in `pending` (revealed by revealAt) until the turn moves on
		const now = s.order.find((o) => o.pid === pid)?.card ?? round[s.t]?.[pid] ?? null
		const hand = startingHand(p.hero).filter((c) => !turns.includes(c) && c !== now)
		const lv = s.score.lv[pid] ?? 1
		out[pid] = { hero: p.hero, level: lv, coins: s.score.coins[pid] ?? 0, hand, turns, pending: s.kind === 'battle' || s.kind === 'level' ? null : now, discard: [], removed: [], upgrade: [], items: {}, ultimate: lv >= 8 }
	}
	return out
}

/**
 * The game's state after step `n`. `prev` = the step shown before it: when it is n − 1 (playing forward) the step's
 * moments go into the news fields so the game screen plays its splashes; otherwise they stay quiet. `now` stamps them.
 * `revealAt` = when this turn's cards were revealed (the player keeps it for the whole turn: the curtain opens once).
 * `attack` = the moment BEFORE a fight in this step ends: the board as the step began with the attacker where it ended
 * up, the attack open (the game's attack splash) and no result yet — the player shows it first, then the step.
 */
export function stateAt(w: Watch, n: number, prev: number | null, now: number, revealAt: number = now - 60_000, attack?: { by: string; v: string } | null): MatchState {
	const steps = w.rp.steps
	const s = steps[Math.max(0, Math.min(steps.length - 1, n))]
	const seats = Number(w.data.seats) || Object.keys(w.rp.st.players).length
	const base = initialMatchState({ players: seats, map: w.map, mapId: String(w.data.mapId ?? ''), wavesMax: Number(w.data.wavesMax) || 5, life: w.rp.lifeMax })
	const pieces: Record<string, Piece> = {}
	const board = attack ? { ...s.prev, [attack.by]: s.p[attack.by] ?? s.prev[attack.by] } : s.p
	for (const [id, hex] of Object.entries(board)) { if (!hex) continue; const pc = pieceOf(w, id, hex); if (pc) pieces[id] = pc }
	const ids = Object.keys(w.rp.st.players)
	const seatMap = Object.fromEntries(ids.map((id) => [String(w.data.players?.[id]?.seat ?? 0), { id, name: w.rp.st.players[id].name }]))
	const key = `${s.r}-${s.t}`
	const st: MatchState = {
		...base,
		started: true, host: ids[0] ?? VIEWER, creator: ids[0], gameId: 'replay',
		round: s.r, turn: s.t, phase: 'action',
		life: { ...s.score.life }, lifeTok: { orange: tokens(s.score.life.orange, w.rp.lifeMax), blue: tokens(s.score.life.blue, w.rp.lifeMax) },
		waves: s.score.waves, waveTok: tokens(s.score.waves, base.wavesMax), lane: s.score.lane,
		pieces, cards: cardsAt(w, s), seatMap,
		revealAt: s.kind === 'plan' ? null : revealAt,
		// the recorded order, pinned: the game's own tie-breaking must not reorder what happened
		acting: s.kind === 'act' ? { key, idx: Math.max(0, s.pos), done: s.order.slice(0, Math.max(0, s.pos)).map((o) => o.pid), pin: s.order.map((o) => o.pid) } : null,
		battlePhase: s.kind === 'battle' || s.kind === 'level', levelPhase: s.kind === 'level',
		log: logTo(w, attack ? s.n - 1 : s.n),
		wonBy: s.n === steps.length - 1 && w.winner ? { team: w.winner, reason: w.reason } : null,
		updatedAt: now, rev: s.n + 1
	}
	if (attack) { st.attacks = { [attack.v]: { by: attack.by, defending: true, at: now, discarded: true } }; return st }
	if (prev === n - 1 && n > 0) {
		const before = steps[n - 1]
		// the hero defeats in this very segment (events carry the segment's index, like the board shots)
		const seg = w.rp.st.acts[s.n]?.i
		const hero = (w.data.ev ?? []).filter((e: Data) => e.k === 'hero' && e.r === s.r && e.t === s.t && e.i === seg)
		const last = hero[hero.length - 1]
		if (last) st.lastDefeat = { id: `rp-d-${n}`, victim: last.v, by: last.by, coins: last.c ?? 0, assist: last.ac ?? 0, assists: last.a ?? [], lives: last.l ?? 1, team: (last.team ?? null) as Team | null, at: now }
		if (s.score.lane !== before.score.lane || s.score.waves < before.score.waves) {
			const winner: Team = s.score.lane < before.score.lane ? 'blue' : 'orange'
			st.pushNews = { id: `rp-p-${n}`, winner, from: LANE[before.score.lane] ?? '', to: LANE[s.score.lane] ?? null, wavesBefore: before.score.waves, wavesAfter: s.score.waves, won: null, at: now }
		}
		if (s.kind === 'battle') {
			const zone = LANE[before.score.lane]
			const count = (t: Team) => Object.entries(before.p).filter(([id, h]) => w.data.pcs?.[id]?.k === 'minion' && w.data.pcs?.[id]?.tm === t && w.data.zones?.[h] === zone).length
			const o = count('orange'), b = count('blue')
			st.battleNews = { id: `rp-b-${n}`, orange: o, blue: b, loser: o < b ? 'orange' : b < o ? 'blue' : null, remove: Math.abs(o - b), at: now }
		}
	}
	return st
}

export { replayOf }
