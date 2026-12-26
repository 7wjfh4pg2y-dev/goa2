// The landing screen's feed: which games the Cinema screen shows, in what order, and how many doors the
// start screen splits into. Pure — +page feeds it the public room directory, the player's last room and
// the latest finished games (goa2_games).
//
// The doors are cut where Cinema cuts its hero strips, so their number = the strips of the FIRST item:
// a room counts the seats it was SET UP for (a 2 v 2 still filling up = 4), a replay its players.

import type { RoomInfo, RoomRules, SeatInfo } from '../lobby'
import type { LeagueGame } from '../league'
import type { Team } from '../match'

export interface FeedSeat {
	name: string | null // null = an open seat
	hero: string | null // null = no hero yet (lobby / hero select) or an open seat
	color: string // the player's colour (hex), or the team's for an open seat
	team: Team
	/** replays: others who played this seat earlier in the game (a player who left and was replaced) */
	also?: string[]
}

export interface FeedItem {
	kind: 'mine' | 'live' | 'open' | 'replay'
	key: string
	code: string // room code (rooms) or the room it was played in (replays)
	seats: FeedSeat[] // seat order: the Atlanteans first, then the Titans
	phase?: 'lobby' | 'draft' | 'game'
	round?: number
	turn?: number
	lane?: number
	life?: [number, number] // [Atlanteans, Titans]
	lifeMax?: number
	rules?: RoomRules
	// replays
	gameId?: string
	/** the game was recorded with the board after every card (recorder evv ≥ 3): it can be replayed */
	replayable?: boolean
	winner?: Team | null
	reason?: string | null
	rounds?: number | null
	endedAt?: string | null
	since?: number // rooms: when the hero draft began (ms)
	stats?: ReplayStats
}
/** One finished game's own numbers (never anyone's career): its length, and team totals [Atlanteans, Titans] */
export interface ReplayStats { minutes?: number; totals?: { label: string; v: [number, number] }[] }

type GP = LeagueGame['players'][number]
/** The landing's numbers for one recorded game (from league.ts `gameOfRow`): its length, and each team's kills, minions and coins. */
export function statsOfGame(g: Pick<LeagueGame, 'minutes' | 'players'>): ReplayStats {
	const team = (t: Team, f: (p: GP) => number | null) => g.players.filter((p) => p.team === t).reduce((n, p) => n + (f(p) ?? 0), 0)
	const totals: { label: string; v: [number, number] }[] = []
	for (const [label, f] of [['Kills', (p: GP) => p.kills], ['Minions', (p: GP) => p.minions], ['Coins', (p: GP) => p.coins]] as const)
		if (g.players.some((p) => f(p) != null)) totals.push({ label, v: [team('orange', f), team('blue', f)] })
	return { minutes: g.minutes > 0 ? g.minutes : undefined, totals }
}

export const TEAM_HEX: Record<Team, string> = { orange: '#ef7d22', blue: '#2f7fe6' }
const teamOfSeat = (seat: number, seats: number): Team => (seat < Math.floor(seats / 2) ? 'orange' : 'blue')
const key = (s: string) => s.trim().toLowerCase().replace(/\s+/g, ' ')

/** One room of the directory → its item: one seat per seat the room was set up for. */
export function roomItem(r: RoomInfo, me = ''): FeedItem {
	const n = Math.max(2, r.seats || 0)
	const info: (SeatInfo | null | undefined)[] = r.seatInfo ?? []
	const names = (r.names ?? []).slice()
	const seats: FeedSeat[] = []
	for (let i = 0; i < n; i++) {
		const team = teamOfSeat(i, n)
		const s = info[i]
		// older hosts only announce names: fill the seats in order with them
		const name = s ? s.n : r.seatInfo ? null : i < r.count ? names[i] ?? null : null
		seats.push({ name, hero: s?.h ?? null, color: s?.c ?? TEAM_HEX[team], team })
	}
	const mine = !!me && seats.some((s) => s.name && key(s.name) === key(me))
	const phase = r.phase ?? (r.started ? 'game' : 'lobby')
	return {
		kind: mine ? 'mine' : phase === 'lobby' ? 'open' : 'live',
		key: 'room:' + r.room, code: r.room, seats, phase,
		round: r.round, turn: r.turn, lane: r.lane, life: r.life, lifeMax: r.lifeMax, rules: r.rules, ...(r.since ? { since: r.since } : {})
	}
}

// eslint-disable-next-line @typescript-eslint/no-explicit-any
type Row = { id: string; room?: string | null; ended_at?: string | null; winner?: string | null; reason?: string | null; rounds?: number | null; seats?: number | null; players?: Record<string, any> | null; evv?: number | null; final?: { cards?: Record<string, unknown> } | null }

const nameKey = (n: string) => n.trim().replace(/\s+/g, ' ').toLowerCase()

/** A finished game (goa2_games) → a replay item (null when it has no players to show).
 *  The journal keeps every id that ever owned a seat, so a seat taken over (another device, or a
 *  stand-in for a player who left) has two entries: one strip per SEAT, named after whoever ended
 *  the game in it (the id still holding cards at the end), the earlier names as `also`. */
export function replayItem(row: Row): FeedItem | null {
	const ents = Object.entries(row.players ?? {}).filter(([, p]) => p && typeof p.hero === 'string' && p.hero)
	const endIds = new Set(Object.keys(row.final?.cards ?? {}))
	const groups = new Map<string, [string, any][]>()
	for (const e of ents) {
		const p = e[1]
		const g = typeof p.seat === 'number' ? 'seat:' + p.seat : 'hero:' + p.team + ':' + p.hero
		groups.set(g, [...(groups.get(g) ?? []), e])
	}
	const ps = [...groups.values()].map((g) => {
		const last = g.find(([id]) => endIds.has(id)) ?? g[g.length - 1]
		const p = last[1]
		const mine = nameKey(String(p.name ?? ''))
		const also: string[] = []
		for (const [id, o] of g) {
			const n = String(o.name ?? '').trim()
			if (id === last[0] || !n || nameKey(n) === mine || also.some((a) => nameKey(a) === nameKey(n))) continue
			also.push(n)
		}
		return { ...p, also }
	})
	if (ps.length < 2) return null
	ps.sort((a, b) => (a.seat ?? 0) - (b.seat ?? 0))
	const n = ps.length
	const seats: FeedSeat[] = ps.map((p, i) => {
		const team: Team = p.team === 'orange' || p.team === 'blue' ? p.team : teamOfSeat(i, n)
		const seat: FeedSeat = { name: String(p.name ?? '').trim(), hero: p.hero, color: typeof p.color === 'string' && p.color.startsWith('#') ? p.color : TEAM_HEX[team], team }
		if (p.also.length) seat.also = p.also
		return seat
	})
	seats.sort((a, b) => Number(a.team === 'blue') - Number(b.team === 'blue'))
	const w = row.winner === 'orange' || row.winner === 'blue' ? row.winner : null
	return { kind: 'replay', key: 'game:' + row.id, code: row.room ?? '', seats, gameId: row.id, replayable: Number(row.evv ?? 0) >= 3, winner: w, reason: row.reason ?? null, rounds: row.rounds ?? null, endedAt: row.ended_at ?? null, stats: (row as { stats?: ReplayStats }).stats }
}

const RANK = { mine: 0, live: 1, open: 2, replay: 3 } as const

// which rooms get a place when there are more than fit: your own, then the ones you can still join, then the ones to watch
const KEEP = { mine: 0, open: 1, live: 2, replay: 3 } as const

/** Everything the Cinema screen rotates through: up to `maxRooms` games that are on (yours, live, filling up), then the
 *  last `maxReplays` finished ones (2026-12-24, the user: 2 open games + the last 3). Play → Join lists every room. */
export function buildFeed(rooms: RoomInfo[], me: string, replays: Row[], maxReplays = 3, maxRooms = 2): FeedItem[] {
	const seen = new Set<string>()
	let items: FeedItem[] = []
	for (const r of rooms) {
		if (!r?.room || seen.has(r.room)) continue
		seen.add(r.room)
		items.push(roomItem(r, me))
	}
	items = items.sort((a, b) => KEEP[a.kind] - KEEP[b.kind] || a.code.localeCompare(b.code)).slice(0, maxRooms)
	items.sort((a, b) => RANK[a.kind] - RANK[b.kind] || a.code.localeCompare(b.code))
	let k = 0
	for (const row of replays) {
		if (k >= maxReplays) break
		const it = replayItem(row)
		if (it) { items.push(it); k++ }
	}
	return items
}

/** How many doors the start screen splits into = the strips of the first item (2–10; 6 when there is nothing to show). */
export function panelCount(items: FeedItem[]): number {
	const n = items[0]?.seats.length ?? 6
	return Math.min(10, Math.max(2, n))
}

/** Each strip's box in % of the width (with `gap` px between): the doors are cut at the same places. */
export function stripBox(i: number, n: number, gap = 4): { left: string; width: string } {
	const g = gap * (n - 1)
	return { left: `calc(${i} * ((100% - ${g}px) / ${n} + ${gap}px))`, width: `calc((100% - ${g}px) / ${n})` }
}
