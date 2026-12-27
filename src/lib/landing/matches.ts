// The landing's Matches window: this season's games as versus cards: the recorded ones (goa2_games) and the
// table games typed in as reports (goa2_reports; no rounds, length, board or moments). Pure — the window fetches the
// rows and hands them here. A season starts on SEASON_START; every game before it stays in the Hall of Records only.

import { gameOfReport, gameOfRow, momentsOf, playerKey, SEASON_START, type GameRowIn, type LeagueGame, type LegacyIn, type WinType } from '../league'
import { colorHex, type Team } from '../match'
import { sharePct } from '../share'

export { SEASON_START }

const TEAM_HEX: Record<Team, string> = { orange: '#ef7d22', blue: '#2f7fe6' }

export interface CardPlayer {
	key: string
	name: string
	hero: string
	color: string // hex
	level: number
	kills: number | null
	deaths: number | null
	minions: number | null
	coins: number | null
}

export interface MatchCard {
	id: string
	at: number // when it ended (ms)
	rounds: number
	minutes: number
	side: number // heroes a side
	winner: Team
	type: WinType
	/** played at the table and typed in as a report: who, which heroes and how it was won, nothing more */
	table: boolean
	/** the board it was played on, by name (Forgotten Island, a published map…); '' = not known (a table game) */
	map: string
	/** recorded with the board (evv ≥ 3), so ▶ Replay can play it */
	replayable: boolean
	orange: CardPlayer[]
	blue: CardPlayer[]
	/** the MVP's key (kills × 3 + minions × 0.5 + gold × 0.1 − deaths; ties go to the winners) */
	mvp: string | null
	/** the hero whose painting backs the scoreboard: the MVP's, else the winners' first */
	mvpHero: string
	/** round by round under the scoreboard (null: nothing recorded to tell) */
	story: StoryRound[] | null
	/** every moment earned in the game */
	moments: CardMoment[]
}

/** One round on the card's back: each team's Life after it, the team that won a wave in it, the heroes who fell. */
export interface StoryRound {
	r: number
	life: Record<Team, number> | null
	push: Team | null
	fallen: { hero: string; name: string; by: Team; killer: string; killerHero: string; t: number; first: boolean }[]
}
export interface CardMoment { id: string; title: string; blurb: string; n: number; names: string[]; team: Team }

type Snap = { round?: number; turn?: number; life?: Record<Team, number>; lane?: number }

/** The rounds of a game: Life from the last turn snapshot of each round (carried over a round without one), a push
 *  wherever the battle zone moved (towards the Titans = the Atlanteans pushed), and the hero defeats by round. */
export function storyOf(g: Pick<LeagueGame, 'rounds' | 'defeats' | 'players'>, data: { turns?: unknown; final?: unknown; lifeMax?: number }): StoryRound[] | null {
	const snaps = [...(Array.isArray(data.turns) ? data.turns : []), ...(data.final ? [data.final] : [])]
		.filter((s): s is Snap => !!s && typeof (s as Snap).round === 'number')
		.sort((a, b) => a.round! - b.round! || (a.turn ?? 0) - (b.turn ?? 0))
	const rounds = Math.max(g.rounds || 0, ...snaps.map((s) => s.round!), ...g.defeats.map((d) => d.r || 0))
	if (!rounds || (!snaps.length && !g.defeats.length)) return null
	const pl = new Map(g.players.map((p) => [p.key, p]))
	const out: StoryRound[] = Array.from({ length: rounds }, (_, i) => ({ r: i + 1, life: null, push: null, fallen: [] }))
	let lane = 1, life: Record<Team, number> | null = typeof data.lifeMax === 'number' ? { orange: data.lifeMax, blue: data.lifeMax } : null
	const at = (r: number) => out[Math.min(rounds, Math.max(1, r)) - 1]
	for (const s of snaps) {
		const l = typeof s.lane === 'number' ? s.lane : lane
		if (l !== lane) { at(s.round!).push = l > lane ? 'orange' : 'blue'; lane = l }
		if (s.life && typeof s.life.orange === 'number' && typeof s.life.blue === 'number') { life = { orange: s.life.orange, blue: s.life.blue }; at(s.round!).life = { ...life } }
	}
	if (snaps.length) { let last: Record<Team, number> | null = null; for (const o of out) { if (o.life) last = o.life; else if (last) o.life = { ...last } } }
	const ds = [...g.defeats].sort((a, b) => a.r - b.r || a.t - b.t)
	ds.forEach((d, i) => {
		const v = pl.get(d.v), k = pl.get(d.by)
		if (!v || !k || !d.r) return
		at(d.r).fallen.push({ hero: v.hero, name: v.name, by: k.team, killer: k.name, killerHero: k.hero, t: d.t, first: i === 0 })
	})
	return out
}

/** Team moments (the whole team earns them) are listed once with every name; the rest one per player. */
const TEAM_MOMENTS = new Set(['ace', 'fast-start', 'last-wave', 'coup-detat', 'brink'])
export function cardMoments(g: Pick<LeagueGame, 'players'>): CardMoment[] {
	const out: CardMoment[] = []
	for (const p of g.players) for (const m of momentsOf(p.x)) {
		const same = TEAM_MOMENTS.has(m.id) && out.find((o) => o.id === m.id && o.team === p.team && o.n === m.n)
		if (same) same.names.push(p.name)
		else out.push({ id: m.id, title: m.title, blurb: m.blurb, n: m.n, names: [p.name], team: p.team })
	}
	const order = (id: string) => momentOrder.indexOf(id)
	return out.sort((a, b) => order(a.id) - order(b.id))
}
const momentOrder = ['first-blood', 'opening-strike', 'fast-start', 'spree', 'rampage', 'ace', 'eye', 'punisher', 'savior', 'tag-team', 'honeypot', 'karma', 'collateral', 'relentless', 'apex', 'blood', 'bounty-claimed', 'chain', 'clean-sweep', 'treasure', 'minionaire', 'trifecta', 'glow-up', 'juggling', 'denied', 'breakwater', 'last-stand', 'unbreakable', 'pacifist', 'coup', 'brink', 'coup-detat', 'last-wave']

/** The token each way to win wears (landing/StatToken). */
/** how a game was won, in one sentence (the victory symbols' tips) */
export function winHow(winner: Team, type: WinType): string {
	const T = { orange: 'Atlanteans', blue: 'Titans' }, A = { orange: 'Atlantean', blue: 'Titan' }
	const loser: Team = winner === 'orange' ? 'blue' : 'orange'
	return ({ throne: `The ${T[winner]} pushed into the ${A[loser]} Throne.`, final: `The ${T[winner]} won the Final Push — the last wave.`, life: `The ${T[loser]} ran out of Life.`, other: `The ${T[loser]} forfeited.` } as Record<WinType, string>)[type]
}
export const WIN_TOKEN: Record<WinType, 'throne' | 'final' | 'killwin' | 'forfeit'> = { throne: 'throne', final: 'final', life: 'killwin', other: 'forfeit' }

/** A game's map id as a name: the bundled 'forgotten_island', a published 'pub:ice & fire', an editor 'saved:X'. Games from
 *  before the id was recorded were all on Forgotten Island. */
export function mapLabel(id: string, known?: (id: string) => string | undefined): string {
	const k = (id ?? '').trim()
	const hit = k ? known?.(k) : undefined
	if (hit) return hit
	if (!k || k === 'forgotten_island') return 'Forgotten Island'
	if (k === 'editor') return 'Custom map'
	const raw = k.replace(/^(pub|saved):/, '').replace(/[_-]+/g, ' ').trim()
	return raw.replace(/\b\w/g, (c) => c.toUpperCase()) || 'Custom map'
}

const hex = (c: string, team: Team) => (c?.startsWith('#') ? c : c ? colorHex(c) : TEAM_HEX[team])

/** MVP score — the same sum the replay's end screen uses. */
export const mvpScore = (p: Pick<CardPlayer, 'kills' | 'deaths' | 'minions' | 'coins'>) =>
	(p.kills ?? 0) * 3 + (p.minions ?? 0) * 0.5 + (p.coins ?? 0) * 0.1 - (p.deaths ?? 0)

/** This season's games, newest first. Rows that can't say who won or who played are left out. */
export function matchCards(rows: GameRowIn[], since = SEASON_START, known?: (id: string) => string | undefined, reports: LegacyIn[] = []): MatchCard[] {
	const out: MatchCard[] = []
	const games: [LeagueGame | null, GameRowIn['data'] | null][] = []
	for (const row of rows) { try { games.push([gameOfRow(row), row.data]) } catch { /* an unreadable row */ } }
	for (const r of reports) { try { games.push([gameOfReport(r), null]) } catch { /* an unreadable report */ } }
	for (const [g, data] of games) {
		if (!g || g.at < since) continue
		const side = (t: Team): CardPlayer[] => g.players.filter((p) => p.team === t).map((p) => ({
			key: p.key, name: p.name, hero: p.hero, color: hex(p.color, t), level: p.level,
			kills: p.kills, deaths: p.deaths, minions: p.minions, coins: p.coins
		}))
		const orange = side('orange'), blue = side('blue')
		const stats = [...orange, ...blue].some((p) => p.kills != null)
		let mvp: string | null = null, mvpHero = (g.winner === 'orange' ? orange : blue)[0]?.hero ?? ''
		if (stats) {
			const win = g.winner === 'orange' ? orange : blue
			const best = [...win, ...(g.winner === 'orange' ? blue : orange)].reduce((a, b) => (mvpScore(b) > mvpScore(a) ? b : a))
			mvp = best.key
			mvpHero = best.hero
		}
		out.push({
			id: g.id, at: g.at, rounds: g.rounds, minutes: g.minutes, side: g.side, winner: g.winner, type: g.type, table: !!g.legacy,
			map: g.legacy ? '' : mapLabel(String((data as { mapId?: string } | undefined)?.mapId ?? ''), known),
			replayable: Number((data as { evv?: number } | undefined)?.evv ?? 0) >= 3,
			orange, blue, mvp, mvpHero,
			story: storyOf(g, (data ?? {}) as { turns?: unknown; final?: unknown; lifeMax?: number }),
			moments: cardMoments(g)
		})
	}
	return out.sort((a, b) => b.at - a.at)
}

export const WIN_TYPES: WinType[] = ['throne', 'final', 'life', 'other']
export interface SeasonStats {
	games: number
	players: number
	/** the average game, first card to the win (minutes), over the `timed` games that recorded it (null: none did) */
	minutes: number | null
	timed: number
	/** hero defeats a game, over the `killGames` games that recorded them (null: none did) */
	kills: number | null
	killGames: number
	wins: Record<Team, number>
	winPct: Record<Team, number>
	types: { type: WinType; n: number; pct: number }[]
}
/** The season's numbers over every card (the filters don't change them). `names` = the GM tools' name aliases, so one
 *  person's spellings count once. */
export function seasonStats(cards: MatchCard[], names: Record<string, string> = {}): SeasonStats | null {
	if (!cards.length) return null
	const who = new Set<string>()
	let mins = 0, timed = 0, kills = 0, killGames = 0
	for (const c of cards) {
		const all = [...c.orange, ...c.blue]
		for (const p of all) who.add(playerKey(names[playerKey(p.name)] ?? p.name))
		if (!c.table) { timed++; mins += c.minutes }
		if (all.some((p) => p.kills != null)) { killGames++; kills += all.reduce((a, p) => a + (p.kills ?? 0), 0) }
	}
	const orange = cards.filter((c) => c.winner === 'orange').length, blue = cards.length - orange
	const [po, pb] = sharePct([orange, blue])
	const n = WIN_TYPES.map((t) => cards.filter((c) => c.type === t).length), pct = sharePct(n)
	return { games: cards.length, players: who.size, minutes: timed ? Math.round(mins / timed) : null, timed, kills: killGames ? kills / killGames : null, killGames,
		wins: { orange, blue }, winPct: { orange: po, blue: pb }, types: WIN_TYPES.map((type, i) => ({ type, n: n[i], pct: pct[i] })) }
}
/** 116 → '1h 56m' */
export const hoursMin = (m: number) => (m >= 60 ? `${Math.floor(m / 60)}h ${m % 60}m` : `${m}m`)

/** The day a game was played, as the cards show it: Today / Yesterday / 'Sat 19 Dec' (+ the year when it isn't this one). */
export function cardDay(at: number, now = Date.now()): string {
	const d = new Date(at), n = new Date(now)
	const days = Math.round((new Date(n.toDateString()).getTime() - new Date(d.toDateString()).getTime()) / 86400000)
	if (days === 0) return 'Today'
	if (days === 1) return 'Yesterday'
	return d.toLocaleDateString(undefined, { weekday: 'short', day: 'numeric', month: 'short', ...(d.getFullYear() !== n.getFullYear() ? { year: 'numeric' } : {}) })
}
