import { describe, it, expect, vi, afterEach } from 'vitest'
vi.mock('./supabase', () => ({ supabase: {} }))
import { timingOf, span, stretchLabel, timingText } from './timing'
import { heroCards } from './cards/deck'
import { journalUpdate, newJournal } from './recorder'
import type { MatchState } from './match'

const M = 60000, T0 = Date.parse('2026-12-20T18:00:00Z')
const row = (c?: object) => ({
	ended_at: new Date(T0 + 30 * M).toISOString(),
	data: {
		players: { a: { name: 'Zara', hero: 'arien', team: 'orange', seat: 0 }, b: { name: 'Mo', hero: 'wasp', team: 'blue', seat: 1 } },
		final: { cards: { a: {}, b: {} } },
		shots: [
			{ r: 1, t: 4, i: -1, pid: null, card: null, at: T0, p: {}, ...(c ? { c } : {}) },
			{ r: 1, t: 4, i: 0, pid: 'a', card: 0, at: T0 + 5 * M, p: {} },
			{ r: 1, t: 4, i: 1, pid: 'b', card: 0, at: T0 + 7 * M, p: {} },
			{ r: 1, t: 4, i: 2, pid: null, card: null, at: T0 + 15 * M, p: {} },
			{ r: 1, t: 4, i: 90, pid: null, card: null, at: T0 + 16 * M, p: {} },
			{ r: 1, t: 4, i: 91, pid: null, card: null, at: T0 + 18 * M, p: {} },
			{ r: 2, t: 1, i: -1, pid: null, card: null, at: T0 + 24 * M, p: {} }
		]
	}
})

describe('time breakdown', () => {
	it('puts every minute in one phase, one round, and an acting minute on its player', () => {
		const t = timingOf(row())!
		expect(t.total).toBe(30 * M)
		expect(Object.fromEntries(t.phases.map((p) => [p.id, p.ms / M]))).toEqual({ plan: 11, act: 10, next: 1, battle: 2, level: 6 })
		expect(t.rounds.map((r) => [r.r, r.ms / M])).toEqual([[1, 24], [2, 6]])
		expect(t.players.map((p) => [p.name, p.ms / M, p.n, p.pick])).toEqual([['Mo', 8, 1, null], ['Zara', 2, 1, null]])
		expect(t.longest[0]).toMatchObject({ pid: 'b', ms: 8 * M })
		expect([t.turns, t.exact]).toEqual([2, false])
		expect(timingText(t, 'x')).toContain('Mo (Wasp): 8m 00s')
	})
	it('says who was slowest to put a card down, when that was recorded', () => {
		const t = timingOf(row({ a: T0 + M, b: T0 + 4 * M }))!
		expect(t.exact).toBe(true)
		expect(t.players.map((p) => [p.name, p.pick! / M, p.last])).toEqual([['Mo', 4, 1], ['Zara', 1, 0]])
	})
	it('has nothing to say about a game without board shots', () => {
		expect(timingOf({ data: { players: {} } })).toBeNull()
	})
	it('writes times plainly', () => {
		expect([42e3, 425e3, 72 * M, 3599.6e3].map(span)).toEqual(['42s', '7m 05s', '1h 12m', '1h 0m'])
	})
})

describe('the recorder’s clocks', () => {
	afterEach(() => vi.useRealTimers())
	it('stamps each card as it goes down, and starts the first go at the reveal itself', () => {
		vi.useFakeTimers()
		const cs = (hero: string, over = {}) => ({ hero, level: 1, coins: 0, hand: [0, 1], upgrade: [], discard: [], removed: [], pending: null, turns: [null, null, null, null], ...over })
		const st = (over: object) => ({ round: 1, turn: 1, seats: 2, mapId: 'fi', draftSystem: 'all-pick', lifeMax: 5, wavesMax: 5, waves: 5, lane: 1, life: { orange: 5, blue: 5 }, started: true, gameId: 'g', host: 'a', pieces: {}, tieBreaker: 'orange', seatMap: { '0': { id: 'a', name: 'Zara' }, '1': { id: 'b', name: 'Mo' } }, cards: { a: cs('arien'), b: cs('wasp') }, log: [], wonBy: null, ...over }) as unknown as MatchState
		const go = (at: number, over: object) => { vi.setSystemTime(T0 + at); j = journalUpdate(j, st(over)) }
		vi.setSystemTime(T0)
		let j = newJournal('ROOM', st({}))
		go(0, {})
		const down = { pending: 0, hand: [1] }
		go(10e3, { cards: { a: cs('arien', down), b: cs('wasp') } })
		expect(j.bcur?.c).toEqual({ a: T0 + 10e3 })
		go(20e3, {}) // taken back
		expect(j.bcur?.c).toEqual({})
		go(30e3, { cards: { a: cs('arien', down), b: cs('wasp') } })
		const both = { a: cs('arien', down), b: cs('wasp', down) }
		go(50e3, { cards: both, revealAt: T0 + 54e3 })
		go(90e3, { cards: both, revealAt: T0 + 54e3 }) // the first thing done after the reveal, 36 s later
		expect(j.shots!.at(-1)!.c).toEqual({ a: T0 + 30e3, b: T0 + 50e3 })
		expect(j.bcur).toMatchObject({ i: 0, at: T0 + 54e3 })
		expect(j.bcur?.c).toBeUndefined()
	})
})

it('a game won as the next round opens: the empty turn it leaves behind is not counted', () => {
	const at = (r: number, i: number, pid: string | null, s: number) => ({ r, t: 1, i, pid, card: null, at: s * 1000, p: {} })
	const row = { ended_at: new Date(160_000).toISOString(), data: {
		players: { a: { name: 'Zara', hero: 'wasp', team: 'orange', seat: 0 }, b: { name: 'Mo', hero: 'bain', team: 'blue', seat: 1 } },
		shots: [at(1, -1, null, 0), at(1, 0, 'a', 40), at(1, 1, 'b', 60), at(2, -1, null, 100), at(2, 0, 'b', 130), at(3, -1, null, 160)] } }
	const t = timingOf(row)!
	expect([t.total, t.turns, t.perTurn]).toEqual([160_000, 2, 80_000])
})

it('a stretch names whose card it was, or what the whole table was doing', () => {
	const at = (i: number, pid: string | null, card: number | null, s: number) => ({ r: 1, t: 1, i, pid, card, at: s * 1000, p: {} })
	const t = timingOf({ ended_at: new Date(90_000).toISOString(), data: { players: { a: { name: 'Zara', hero: 'wasp', team: 'orange', seat: 0, color: 'teal' } }, shots: [at(-1, null, null, 0), at(0, 'a', 0, 60), at(1, 'a', null, 80)] } })!
	expect(t.segs.map((s) => stretchLabel(t, s))).toEqual(['Everyone picking cards', `Zara’s ${heroCards('wasp')[0].name}`, 'Zara’s card'])
	expect(t.players[0].color).toBe('teal')
})
