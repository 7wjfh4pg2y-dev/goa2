// The landing's Matches window: this season's recorded games (goa2_games) as versus cards.
// Pure — the window fetches the rows and hands them here. A season starts on SEASON_START; every game
// before it (and every table game) is legacy and stays in the Hall of Records only.

import { gameOfRow, type GameRowIn, type WinType } from '../league'
import { colorHex, type Team } from '../match'

/** The current season began on 15 Aug 2026 (the user's call, 2026-12-20). */
export const SEASON_START = new Date(2026, 7, 15).getTime()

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
	/** recorded with the board (evv ≥ 3), so ▶ Replay can play it */
	replayable: boolean
	orange: CardPlayer[]
	blue: CardPlayer[]
	/** the MVP's key (kills × 3 + minions × 0.5 + gold × 0.1 − deaths; ties go to the winners) */
	mvp: string | null
	/** the hero whose painting backs the scoreboard: the MVP's, else the winners' first */
	mvpHero: string
}

const hex = (c: string, team: Team) => (c?.startsWith('#') ? c : c ? colorHex(c) : TEAM_HEX[team])

/** MVP score — the same sum the replay's end screen uses. */
export const mvpScore = (p: Pick<CardPlayer, 'kills' | 'deaths' | 'minions' | 'coins'>) =>
	(p.kills ?? 0) * 3 + (p.minions ?? 0) * 0.5 + (p.coins ?? 0) * 0.1 - (p.deaths ?? 0)

/** This season's games, newest first. Rows that can't say who won or who played are left out. */
export function matchCards(rows: GameRowIn[], since = SEASON_START): MatchCard[] {
	const out: MatchCard[] = []
	for (const row of rows) {
		let g
		try { g = gameOfRow(row) } catch { continue }
		if (!g || g.legacy || g.at < since) continue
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
			id: g.id, at: g.at, rounds: g.rounds, minutes: g.minutes, side: g.side, winner: g.winner, type: g.type,
			replayable: Number((row.data as { evv?: number } | undefined)?.evv ?? 0) >= 3,
			orange, blue, mvp, mvpHero
		})
	}
	return out.sort((a, b) => b.at - a.at)
}

/** The day a game was played, as the cards show it: Today / Yesterday / 'Sat 19 Dec' (+ the year when it isn't this one). */
export function cardDay(at: number, now = Date.now()): string {
	const d = new Date(at), n = new Date(now)
	const days = Math.round((new Date(n.toDateString()).getTime() - new Date(d.toDateString()).getTime()) / 86400000)
	if (days === 0) return 'Today'
	if (days === 1) return 'Yesterday'
	return d.toLocaleDateString(undefined, { weekday: 'short', day: 'numeric', month: 'short', ...(d.getFullYear() !== n.getFullYear() ? { year: 'numeric' } : {}) })
}
