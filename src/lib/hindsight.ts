// HINDSIGHT — what a replay knows that a live game doesn't (2026-12, the user: "broadcast by default with chapters,
// spoiler-free with a reveal switch", plus the tides graphs and each hero's path + cards when focused). Pure: built
// from a Watch (replayWatch.ts) once, read by the replay player at any step. Tested in hindsight.test.ts.
//
// Spoiler-free is the player's default: everything here can be cut at the step being watched (`upTo`), and the
// lines that tell the future (a caption's "the first of 9", the turning point, a chapter's summary) only show with
// the reveal switch on.
import type { Team } from './match'
import type { Watch } from './replayWatch'
import { heroById } from './heroes'

export type Kill = { step: number; by: string; v: string; a: string[] }
export type Push = { step: number; winner: Team; from: number; to: number }
export type Chapter = { n: number; title: string; kick: string; from: number; to: number; star: string | null; line: string }
export type Journey = { path: { step: number; hex: string }[]; cards: { r: number; t: number; step: number; card: string; color: string }[]; kills: number[]; falls: number[]; gold: number[] }
export type Hindsight = {
	kills: Kill[]
	pushes: Push[]
	/** per step: Atlanteans' lead (Life × 4 + gold earned) — the tide of the game */
	tide: number[]
	life: Record<Team, number[]>
	gold: Record<Team, number[]>
	/** the step after which the winner led to the end (null: no winner, or they led from the start) */
	turning: number | null
	chapters: Chapter[]
	heroes: Record<string, Journey>
	final: Record<string, { k: number; d: number; a: number; gold: number }>
}

const ROMAN = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII']
export const teamWord = (t: Team) => (t === 'orange' ? 'Atlanteans' : 'Titans')
export const LANE_WORD = ['the Atlantean Beach', 'the Centre', 'the Titan Beach']
/** gold earned so far: coins held + what every level cost (level L → L+1 costs L) */
const earned = (coins: number, lv: number) => coins + ((lv - 1) * lv) / 2

export function hindsightOf(w: Watch): Hindsight {
	const steps = w.rp.steps
	const players = w.rp.st.players
	const pids = Object.keys(players)
	const teamOf = (pid: string): Team => (players[pid]?.team === 'blue' ? 'blue' : 'orange')
	// the record's events carry their segment: (round, turn, i) is the step
	const stepOf = new Map<string, number>()
	w.rp.st.acts.forEach((a, n) => stepOf.set(`${a.r}-${a.t}-${a.i}`, n))
	const kills: Kill[] = []
	for (const e of (w.data.ev ?? []) as { k: string; r: number; t: number; i?: number; by: string; v: string; a?: string[] }[]) {
		if (e.k !== 'hero') continue
		const n = stepOf.get(`${e.r}-${e.t}-${e.i}`)
		if (n != null) kills.push({ step: n, by: e.by, v: e.v, a: e.a ?? [] })
	}
	kills.sort((x, y) => x.step - y.step)
	const pushes: Push[] = []
	steps.forEach((s, n) => {
		if (!n) return
		const b = steps[n - 1]
		if (s.score.lane !== b.score.lane || s.score.waves < b.score.waves) pushes.push({ step: n, winner: s.score.lane < b.score.lane ? 'blue' : 'orange', from: b.score.lane, to: s.score.lane })
	})
	const teamGold = (n: number, t: Team) => pids.filter((p) => teamOf(p) === t).reduce((g, p) => g + earned(steps[n].score.coins[p] ?? 0, steps[n].score.lv[p] ?? 1), 0)
	const gold = { orange: steps.map((_, n) => teamGold(n, 'orange')), blue: steps.map((_, n) => teamGold(n, 'blue')) }
	const life = { orange: steps.map((s) => s.score.life.orange), blue: steps.map((s) => s.score.life.blue) }
	const tide = steps.map((_, n) => (life.orange[n] - life.blue[n]) * 4 + gold.orange[n] - gold.blue[n])
	// the turning point: the winner's lead from here to the end, never lost again
	let turning: number | null = null
	if (w.winner) {
		const sgn = w.winner === 'orange' ? 1 : -1
		let k = steps.length - 1
		while (k > 0 && tide[k - 1] * sgn > 0) k--
		turning = k > 0 && tide[k] * sgn > 0 ? k : null
	}
	// each hero: where they went, what they played, when they struck and fell, their gold
	const heroes: Record<string, Journey> = {}
	for (const pid of pids) {
		const path: Journey['path'] = []
		steps.forEach((s, n) => { const hx = s.p[pid]; if (hx && path[path.length - 1]?.hex !== hx) path.push({ step: n, hex: hx }) })
		const cards: Journey['cards'] = steps.flatMap((s, n) => (s.kind === 'act' && s.pid === pid && s.card ? [{ r: s.r, t: s.t, step: n, card: s.card.name, color: s.card.color }] : []))
		heroes[pid] = { path, cards, kills: kills.filter((k) => k.by === pid).map((k) => k.step), falls: kills.filter((k) => k.v === pid).map((k) => k.step), gold: steps.map((s) => earned(s.score.coins[pid] ?? 0, s.score.lv[pid] ?? 1)) }
	}
	const final = Object.fromEntries(pids.map((p) => [p, { k: heroes[p].kills.length, d: heroes[p].falls.length, a: kills.filter((k) => k.a.includes(p)).length, gold: heroes[p].gold[steps.length - 1] ?? 0 }]))
	return { kills, pushes, tide, life, gold, turning, chapters: chaptersOf(w, kills, pushes), heroes, final }
}

/** The story in chapters: the opening, first blood, each push, and the last round. */
function chaptersOf(w: Watch, kills: Kill[], pushes: Push[]): Chapter[] {
	const steps = w.rp.steps, N = steps.length
	const name = (pid: string | null) => (pid ? w.rp.st.players[pid]?.name ?? '' : '')
	const starts: { at: number; title: string }[] = [{ at: 0, title: 'The Opening' }]
	if (kills.length && kills[0].step > 0) starts.push({ at: kills[0].step, title: 'First Blood' })
	const lastRound = steps[N - 1].r
	const finale = steps.findIndex((s) => s.r === lastRound)
	// a push in the last round is part of the finale
	for (const p of pushes) if (!(w.winner && finale > 0 && p.step >= finale)) starts.push({ at: p.step, title: `The ${teamWord(p.winner)} Push` })
	if (w.winner && finale > 0) starts.push({ at: finale, title: 'The Final Round' })
	// in order, one per step, and none too short to be worth a chapter (a later one wins the spot)
	starts.sort((a, b) => a.at - b.at)
	const keep: typeof starts = []
	for (const s of starts) { while (keep.length > 1 && s.at - keep[keep.length - 1].at < 4) keep.pop(); keep.push(s) }
	return keep.map((s, i) => {
		const to = (keep[i + 1]?.at ?? N) - 1
		const inside = kills.filter((k) => k.step >= s.at && k.step <= to)
		const tally = new Map<string, number>()
		for (const k of inside) tally.set(k.by, (tally.get(k.by) ?? 0) + 1)
		const star = [...tally.entries()].sort((a, b) => b[1] - a[1])[0]?.[0] ?? null
		const r0 = steps[s.at].r, r1 = steps[to].r
		const line = inside.length ? `${inside.length} hero${inside.length > 1 ? 'es' : ''} fall${inside.length > 1 ? '' : 's'}${star ? ` — ${name(star)} leads the way` : ''}.` : 'Nobody falls — the heroes jostle for the lane.'
		return { n: i + 1, title: s.title, kick: r0 === r1 ? `Round ${r0}` : `Rounds ${r0}–${r1}`, from: s.at, to, star, line }
	})
}

export const chapterNumeral = (c: Chapter) => ROMAN[c.n - 1] ?? String(c.n)
export const chapterAt = (h: Hindsight, step: number) => h.chapters.find((c) => step >= c.from && step <= c.to) ?? h.chapters[0]

export type Caption = { tag: string; kind: 'kill' | 'push' | 'turn'; t1: string; t2: string }
/** The broadcast's line for a step (null = nothing to say). `reveal` adds what only the end of the game knows. */
export function captionAt(w: Watch, h: Hindsight, step: number, reveal: boolean): Caption | null {
	const who = (pid: string) => { const p = w.rp.st.players[pid]; return p ? `${p.name}` : '' }
	const hero = (pid: string) => w.rp.st.players[pid]?.hero ?? ''
	const k = h.kills.find((x) => x.step === step)
	if (k) {
		const first = h.kills[0].step === step
		const soFar = h.kills.filter((x) => x.by === k.by && x.step <= step).length
		const all = h.final[k.by].k
		const t2 = reveal
			? first ? `The first of ${h.kills.length} defeats this game — ${who(k.by)} finishes with ${all}.` : soFar === all ? `${who(k.by)}'s last defeat of the game (${all} in all).` : `Defeat ${soFar} of ${all} for ${who(k.by)}.`
			: `${who(k.by)}'s ${ordinal(soFar)} defeat${k.a.length ? ` · assist ${k.a.map(who).join(' & ')}` : ''}.`
		return { tag: first ? 'First blood' : 'Hero down', kind: 'kill', t1: `${who(k.by)} (${cap(hero(k.by))}) defeats ${who(k.v)} (${cap(hero(k.v))})`, t2 }
	}
	const p = h.pushes.find((x) => x.step === step)
	if (p) {
		const later = h.pushes.filter((x) => x.step > step).length
		return { tag: 'The wave breaks', kind: 'push', t1: `The ${teamWord(p.winner)} push to ${LANE_WORD[p.to] ?? 'the throne'}`, t2: reveal ? (later ? `${later} more push${later > 1 ? 'es' : ''} to come.` : 'The last push of the game.') : `Waves left: ${w.rp.steps[step].score.waves}.` }
	}
	if (reveal && h.turning === step && w.winner) return { tag: 'Turning point', kind: 'turn', t1: `The tide turns to the ${teamWord(w.winner)}`, t2: 'They lead from here to the end.' }
	return null
}
const ordinal = (n: number) => `${n}${n % 10 === 1 && n % 100 !== 11 ? 'st' : n % 10 === 2 && n % 100 !== 12 ? 'nd' : n % 10 === 3 && n % 100 !== 13 ? 'rd' : 'th'}`
const cap = (id: string) => heroById(id)?.name ?? id
