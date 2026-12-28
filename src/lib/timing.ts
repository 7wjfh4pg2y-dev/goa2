// Where a recorded game's time went (the Hall's Time breakdown). Pure; tested in timing.test.ts.
//
// The recorder closes one board shot per segment of a turn and stamps when each began (`BoardShot.at`), so a
// segment lasted until the next one began; the last ran until the game ended. Every minute of the game lands in
// exactly one phase, so the phases add up to the whole.
import { SEG_BATTLE, SEG_LEVEL, type BoardShot } from './recorder'
import { bySeat } from './seatOwners'
import { heroById } from './heroes'
import { heroCards } from './cards/deck'

export type Phase = 'plan' | 'act' | 'next' | 'battle' | 'level'
export const PHASES: { id: Phase; label: string; note: string }[] = [
	{ id: 'plan', label: 'Picking cards', note: 'From the start of a turn until the cards flip' },
	{ id: 'act', label: 'Playing cards', note: 'Each player’s own go' },
	{ id: 'next', label: 'Waiting for next turn', note: 'Everyone has acted, the host hasn’t moved on' },
	{ id: 'battle', label: 'Minion battle', note: 'Until the level-up step opens' },
	{ id: 'level', label: 'Levelling up', note: 'Until the next round starts' }
]
export type PlayerTime = { pid: string; name: string; hero: string; team: string; /** a PLAYER_COLORS id ('' in old games) */ color: string; ms: number; n: number; avg: number; longest: number
	/** picking: average time to put a card down, and how often theirs was the last one (null = not recorded) */
	pick: number | null; last: number | null }
export type RoundTime = { r: number; ms: number; by: Record<Phase, number> }
export type Stretch = { r: number; t: number; phase: Phase; pid: string | null; /** the card being played (an index into the hero's deck) */ card: number | null; ms: number }
export type Timing = { total: number; turns: number; perTurn: number; phases: { id: Phase; ms: number; n: number; avg: number }[]
	rounds: RoundTime[]; players: PlayerTime[]; longest: Stretch[]
	/** every stretch in the order it happened */
	segs: Stretch[]
	/** false = an older game: the clock on the first card started at the first thing done after the reveal, not at the reveal */
	exact: boolean }

type Row = { ended_at?: string | null; data?: Record<string, unknown> | null }
type P = { name?: string; hero?: string; team?: string; color?: string; seat?: number }

const phaseOf = (s: BoardShot): Phase => (s.i === SEG_LEVEL ? 'level' : s.i === SEG_BATTLE ? 'battle' : s.i < 0 ? 'plan' : s.pid ? 'act' : 'next')
const none = (): Record<Phase, number> => ({ plan: 0, act: 0, next: 0, battle: 0, level: 0 })

/** null = the game was recorded without board shots (before 12 October 2026), so there are no times. */
export function timingOf(row: Row): Timing | null {
	const d = bySeat((row.data ?? {}) as Record<string, unknown>)
	const shots = ((Array.isArray(d.shots) ? d.shots : []) as BoardShot[]).filter((s) => Number.isFinite(s?.at))
	if (!shots.length) return null
	const end = Date.parse(row.ended_at ?? '')
	const players = (d.players ?? {}) as Record<string, P>
	const segs: Stretch[] = shots.map((s, k) => {
		const to = shots[k + 1]?.at ?? (Number.isFinite(end) ? end : s.at)
		const phase = phaseOf(s)
		return { r: s.r, t: s.t, phase, pid: phase === 'act' ? s.pid : null, card: phase === 'act' ? s.card ?? null : null, ms: Math.max(0, to - s.at) }
	})
	const total = segs.reduce((n, s) => n + s.ms, 0)
	// a game won as the next round opens leaves an empty turn behind: it doesn't count
	const turns = new Set(segs.filter((s) => s.ms >= 1000).map((s) => `${s.r}-${s.t}`)).size
	const rounds = new Map<number, RoundTime>()
	for (const s of segs) {
		const x = rounds.get(s.r) ?? { r: s.r, ms: 0, by: none() }
		x.ms += s.ms; x.by[s.phase] += s.ms; rounds.set(s.r, x)
	}
	// picking: who put their card down when (a turn counts only once two or more did)
	const plans = shots.filter((s) => s.i < 0 && s.c && Object.keys(s.c).length > 1)
	return {
		total, turns, perTurn: turns ? total / turns : 0,
		phases: PHASES.map(({ id }) => {
			const xs = segs.filter((s) => s.phase === id), ms = xs.reduce((n, s) => n + s.ms, 0)
			return { id, ms, n: xs.length, avg: xs.length ? ms / xs.length : 0 }
		}),
		rounds: [...rounds.values()].sort((a, b) => a.r - b.r),
		players: Object.entries(players).filter(([, p]) => p?.hero).map(([pid, p]) => {
			const xs = segs.filter((s) => s.pid === pid), ms = xs.reduce((n, s) => n + s.ms, 0)
			const picks = plans.filter((s) => s.c![pid] != null)
			return {
				pid, name: p.name?.trim() || 'Player', hero: p.hero ?? '', team: p.team ?? '', color: p.color ?? '', ms, n: xs.length,
				avg: xs.length ? ms / xs.length : 0, longest: Math.max(0, ...xs.map((s) => s.ms)),
				pick: picks.length ? picks.reduce((n, s) => n + Math.max(0, s.c![pid] - s.at), 0) / picks.length : null,
				last: plans.length ? picks.filter((s) => s.c![pid] === Math.max(...Object.values(s.c!))).length : null
			}
		}).sort((a, b) => b.ms - a.ms),
		segs,
		longest: [...segs].sort((a, b) => b.ms - a.ms).slice(0, 5),
		exact: shots.some((s) => !!s.c)
	}
}

/** 1h 12m · 7m 05s · 42s */
export function span(ms: number): string {
	const s = Math.round(ms / 1000)
	if (s >= 3600) { const m = Math.round(s / 60); return `${Math.floor(m / 60)}h ${m % 60}m` }
	return s >= 60 ? `${Math.floor(s / 60)}m ${String(s % 60).padStart(2, '0')}s` : `${s}s`
}

export const phaseLabel = (id: Phase) => PHASES.find((p) => p.id === id)!.label
/** whose go it was and with which card (null when the whole table was busy) */
export function goOf(t: Timing, s: Stretch): { name: string; card: string } | null {
	const p = s.pid ? t.players.find((x) => x.pid === s.pid) : null
	return p ? { name: p.name, card: (s.card != null && heroCards(p.hero)[s.card]?.name) || 'card' } : null
}
/** 'Mo’s Shock' · 'Everyone picking cards' */
export function stretchLabel(t: Timing, s: Stretch): string {
	const go = goOf(t, s)
	if (go) return `${go.name}’s ${go.card}`
	return s.phase === 'plan' ? 'Everyone picking cards' : s.phase === 'level' ? 'Everyone levelling up' : phaseLabel(s.phase)
}

/** The whole breakdown as text, to paste in a chat. */
export function timingText(t: Timing, title: string): string {
	const pc = (ms: number) => `${Math.round((ms / (t.total || 1)) * 100)}%`
	return [
		`Time breakdown · ${title}`,
		`${span(t.total)} from the first turn to the win · ${t.turns} turns · ${span(t.perTurn)} a turn`,
		'', ...t.phases.filter((p) => p.n).map((p) => `${phaseLabel(p.id)}: ${span(p.ms)} (${pc(p.ms)}), ${span(p.avg)} each time`),
		'', ...t.players.map((p) => `${p.name} (${heroById(p.hero)?.name ?? p.hero}): ${span(p.ms)} over ${p.n} cards, ${span(p.avg)} each, longest ${span(p.longest)}${p.pick != null ? `, card down after ${span(p.pick)}, last to pick ${p.last} times` : ''}`),
		'', ...t.rounds.map((r) => `Round ${r.r}: ${span(r.ms)} (${PHASES.filter((p) => r.by[p.id]).map((p) => `${p.label.toLowerCase()} ${span(r.by[p.id])}`).join(', ')})`),
		'', 'Longest stretches:', ...t.longest.map((s) => `${span(s.ms)} · Round ${s.r} turn ${s.t} · ${stretchLabel(t, s)}`),
		...(t.exact ? [] : ['', 'Older recording: the first player’s time each turn may partly show under Picking cards.'])
	].join('\n')
}
