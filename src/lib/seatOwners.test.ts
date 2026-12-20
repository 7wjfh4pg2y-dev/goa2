import { describe, expect, it } from 'vitest'
import { bySeat, seatOwners } from './seatOwners'
import { gameOfRow } from './league'

// a 2 v 2 where Priya (q1) left in round 2 and Quinn (q2) finished her seat; Mo played on two devices (m1 → m2)
const data = () => ({
	seats: 4,
	players: {
		z1: { name: 'Zara', seat: 0, hero: 'arien', team: 'orange' },
		q1: { name: 'Priya', seat: 1, hero: 'brogan', team: 'orange' },
		m1: { name: 'Mo', seat: 2, hero: 'wasp', team: 'blue' },
		s1: { name: 'Sam', seat: 3, hero: 'xargatha', team: 'blue' },
		q2: { name: 'Quinn', seat: 1, hero: 'brogan', team: 'orange' },
		m2: { name: 'mo', seat: 2, hero: 'wasp', team: 'blue' }
	},
	ev: [
		{ k: 'hero', id: 'a', r: 1, t: 2, by: 'q1', v: 'm1', a: ['z1'], c: 1, ac: 1, l: 1, team: 'blue' },
		{ k: 'minion', id: 'b', r: 3, t: 1, by: 'q2', role: 'melee', team: 'blue' },
		{ k: 'hero', id: 'c', r: 3, t: 2, by: 'm2', v: 'q2', a: [], c: 1, ac: 0, l: 1, team: 'orange' }
	],
	builds: { q1: [{ r: 1, t: 4, lv: 2, keep: [] }], q2: [{ r: 3, t: 4, lv: 3, keep: [] }] },
	shots: [{ i: 0, pid: 'q1', p: { q1: '3_3', m1: '9_9' } }, { i: 1, pid: 'q2', p: { q2: '3_4', m2: '9_8' } }],
	final: { cards: { z1: {}, q2: {}, m2: {}, s1: {} } }
})

describe('seat owners', () => {
	it('gives each seat to whoever finished it', () => {
		const own = seatOwners(data().players, data().final.cards)
		expect(own.get('q1')).toBe('q2')
		expect(own.get('m1')).toBe('m2')
		expect(own.get('z1')).toBe('z1')
	})

	it('credits the earlier holders’ events, builds and board to the finisher', () => {
		const d = bySeat(data()) as any // eslint-disable-line @typescript-eslint/no-explicit-any
		expect(Object.keys(d.players).sort()).toEqual(['m2', 'q2', 's1', 'z1'])
		expect(d.players.q2.also).toEqual(['Priya'])
		expect(d.players.m2.also).toBeUndefined() // the same person on another device
		expect(d.ev[0]).toMatchObject({ by: 'q2', v: 'm2', a: ['z1'] })
		expect(d.builds).toEqual({ q2: [{ r: 1, t: 4, lv: 2, keep: [] }, { r: 3, t: 4, lv: 3, keep: [] }] })
		expect(d.shots[0]).toMatchObject({ pid: 'q2', p: { q2: '3_3', m2: '9_9' } })
	})

	it('leaves a game without take-overs as it was', () => {
		const d = { players: { a: { name: 'A', seat: 0, hero: 'arien' }, b: { name: 'B', seat: 1, hero: 'wasp' } } }
		expect(bySeat(d)).toBe(d)
	})

	it('the Hall counts four players, the stats under the finishers', () => {
		const g = gameOfRow({ id: 'g', room: 'R', started_at: '2026-12-01T10:00:00Z', ended_at: '2026-12-01T11:00:00Z', winner: 'orange', reason: 'x', rounds: 3, data: data() } as never)!
		expect(g.players.map((p) => p.name).sort()).toEqual(['Quinn', 'Sam', 'Zara', 'mo'])
		expect(g.players.find((p) => p.name === 'Quinn')?.path).toBeTruthy()
	})
})
