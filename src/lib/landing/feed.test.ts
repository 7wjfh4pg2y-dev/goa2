import { describe, it, expect } from 'vitest'
import { buildFeed, panelCount, replayItem, roomItem, statsOfGame } from './feed'
import type { RoomInfo } from '../lobby'

const room = (o: Partial<RoomInfo>): RoomInfo => ({ room: 'ABCD', host: 'Zara', seats: 4, count: 0, started: false, ...o })

describe('landing feed', () => {
	it('a room still filling up counts the seats it was SET UP for, not the seats taken', () => {
		const it2 = roomItem(room({ seats: 4, count: 1, phase: 'lobby', seatInfo: [{ n: 'Zara', h: null, c: '#dc2626' }, null, null, null] }))
		expect(it2.kind).toBe('open')
		expect(it2.seats).toHaveLength(4)
		expect(it2.seats.map((s) => s.name)).toEqual(['Zara', null, null, null])
		expect(it2.seats.map((s) => s.team)).toEqual(['orange', 'orange', 'blue', 'blue'])
		expect(panelCount([it2])).toBe(4)
		expect(panelCount([roomItem(room({ seats: 6, count: 2 }))])).toBe(6)
	})

	it('the doors follow the FIRST item: a 3 v 3 replay first = 6', () => {
		const players = Object.fromEntries(['arien', 'brogan', 'gydion', 'wasp', 'xargatha', 'tigerclaw'].map((h, i) => [`p${i}`, { name: `P${i}`, seat: i, hero: h, team: i < 3 ? 'orange' : 'blue', color: '#22c55e' }]))
		const feed = buildFeed([], '', [{ id: 'g1', room: 'REEF', winner: 'blue', players }])
		expect(feed[0].kind).toBe('replay')
		expect(panelCount(feed)).toBe(6)
		expect(panelCount([])).toBe(6)
	})

	it('orders your game, live games, open games, then replays', () => {
		const rooms = [
			room({ room: 'OPEN', phase: 'lobby', count: 1, names: ['Mo'] }),
			room({ room: 'LIVE', phase: 'game', started: true, count: 4, round: 2 }),
			room({ room: 'MINE', phase: 'draft', count: 4, seatInfo: [{ n: 'Priya', h: 'wasp', c: '#14b8a6' }, { n: 'Sam', h: null, c: '#a855f7' }, null, null] })
		]
		const rep = { id: 'g', room: 'OLD', players: { a: { name: 'A', seat: 0, hero: 'arien' }, b: { name: 'B', seat: 1, hero: 'wasp' } } }
		const feed = buildFeed(rooms, ' priya ', [rep, rep, rep, rep], 3, 3)
		expect(feed.map((f) => f.kind)).toEqual(['mine', 'live', 'open', 'replay', 'replay', 'replay'])
		expect(feed[0].code).toBe('MINE')
		expect(feed[0].seats[0].hero).toBe('wasp')
	})

	it('shows two rooms at most and the last three games; a room you can join beats one to watch', () => {
		const rooms = [
			room({ room: 'LIVE', phase: 'game', started: true, count: 4 }),
			room({ room: 'OPEN', phase: 'lobby', count: 1, names: ['Mo'] }),
			room({ room: 'MINE', phase: 'game', started: true, count: 4, seatInfo: [{ n: 'Priya', h: 'wasp', c: '#14b8a6' }, null, null, null] })
		]
		const rep = (id: string) => ({ id, room: 'OLD', players: { a: { name: 'A', seat: 0, hero: 'arien' }, b: { name: 'B', seat: 1, hero: 'wasp' } } })
		const reps = ['1', '2', '3', '4'].map(rep)
		expect(buildFeed(rooms, 'Priya', reps).map((f) => f.key)).toEqual(['room:MINE', 'room:OPEN', 'game:1', 'game:2', 'game:3'])
		expect(buildFeed(rooms.slice(0, 2), 'Priya', reps).map((f) => f.kind)).toEqual(['live', 'open', 'replay', 'replay', 'replay'])
	})

	it('older hosts that only announce names still fill their seats in order', () => {
		const it = roomItem(room({ seats: 4, count: 2, names: ['Mo', 'Sam'] }))
		expect(it.seats.map((s) => s.name)).toEqual(['Mo', 'Sam', null, null])
	})

	it('a replay puts the Atlanteans first and skips rows without players', () => {
		expect(replayItem({ id: 'x', players: {} })).toBeNull()
		const r = replayItem({ id: 'y', room: 'R', winner: 'orange', players: { a: { name: 'A', seat: 2, hero: 'wasp', team: 'blue' }, b: { name: 'B', seat: 0, hero: 'arien', team: 'orange' } } })!
		expect(r.seats.map((s) => s.team)).toEqual(['orange', 'blue'])
		expect(r.winner).toBe('orange')
	})

	it('a seat taken over shows one strip, named after whoever ended the game in it', () => {
		const players = {
			z1: { name: 'Zara', seat: 0, hero: 'arien', team: 'orange' }, p1: { name: 'Priya', seat: 1, hero: 'brogan', team: 'orange' },
			m1: { name: 'Mo', seat: 2, hero: 'wasp', team: 'blue' }, s1: { name: 'Sam', seat: 3, hero: 'xargatha', team: 'blue' },
			q2: { name: 'Quinn', seat: 1, hero: 'brogan', team: 'orange' }, // stood in for Priya
			m2: { name: 'mo ', seat: 2, hero: 'wasp', team: 'blue' } // Mo on a second device
		}
		const final = { cards: { z1: {}, q2: {}, m2: {}, s1: {} } }
		const r = replayItem({ id: 'g', players, final })!
		expect(r.seats.length).toBe(4)
		expect(r.seats.map((s) => s.name)).toEqual(['Zara', 'Quinn', 'mo', 'Sam'])
		expect(r.seats[1].also).toEqual(['Priya'])
		expect(r.seats[2].also).toBeUndefined() // same person, another device
		expect(panelCount([r])).toBe(4)
	})
})

describe('statsOfGame', () => {
	const p = (team: string, kills: number | null, minions: number | null, coins: number | null) => ({ team, kills, minions, coins }) as never
	it('adds up each team’s kills, minions and coins, Atlanteans first', () => {
		const s = statsOfGame({ minutes: 42, players: [p('orange', 3, 9, 20), p('blue', 1, 4, 15), p('orange', 2, 1, 10)] })
		expect(s.minutes).toBe(42)
		expect(s.totals).toEqual([{ label: 'Kills', v: [5, 1] }, { label: 'Minions', v: [10, 4] }, { label: 'Coins', v: [30, 15] }])
	})
	it('leaves out what the record did not keep', () => {
		const s = statsOfGame({ minutes: 0, players: [p('orange', null, null, 12)] })
		expect(s.minutes).toBeUndefined()
		expect(s.totals).toEqual([{ label: 'Coins', v: [12, 0] }])
	})

	it('a replay can be watched only when its board was recorded (evv 3+)', () => {
		const ps = { a: { name: 'Zara', hero: 'arien', seat: 0, team: 'orange' }, b: { name: 'Sam', hero: 'wasp', seat: 1, team: 'blue' } }
		expect(replayItem({ id: 'g1', players: ps, evv: 3 } as never)?.replayable).toBe(true)
		expect(replayItem({ id: 'g2', players: ps, evv: 2 } as never)?.replayable).toBe(false)
		expect(replayItem({ id: 'g3', players: ps } as never)?.replayable).toBe(false)
	})
})
