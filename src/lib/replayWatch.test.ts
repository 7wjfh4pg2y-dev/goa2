import { describe, it, expect } from 'vitest'
import { watchOf, stateAt, playersOf, VIEWER } from './replayWatch'

// a made-up 1 v 1: Zara (Atlanteans, arien) and Priya (Titans, brogan) on a tiny strip of map (as replay.test.ts)
const zones = { '1_1': 'Orange Base', '2_1': 'Center', '3_1': 'Center', '4_1': 'Blue Jungle', '5_1': 'Blue Base' }
const pcs = { a: { k: 'hero', tm: 'orange', h: 'arien' }, b: { k: 'hero', tm: 'blue', h: 'brogan' }, m1: { k: 'minion', tm: 'blue', ro: 'melee' }, m2: { k: 'minion', tm: 'orange', ro: 'heavy' }, n1: { k: 'minion', tm: 'orange', ro: 'melee' }, n2: { k: 'minion', tm: 'blue', ro: 'melee' }, n3: { k: 'minion', tm: 'orange', ro: 'melee' } }
const shot = (r: number, t: number, i: number, pid: string | null, card: number | null, at: number, p: Record<string, string>) => ({ r, t, i, pid, card, at, p })
const row = () => ({
	winner: 'orange', reason: 'Titans ran out of Life Tokens',
	data: {
		seats: 2, wavesMax: 3, lifeMax: 5, evv: 3, zones, pcs,
		players: { a: { name: 'Zara', hero: 'arien', seat: 0, team: 'orange', color: 'crimson' }, b: { name: 'Priya', hero: 'brogan', seat: 1, team: 'blue', color: 'teal' } },
		turns: [
			{ round: 1, turn: 1, lane: 1, waves: 3, life: { orange: 5, blue: 4 }, cards: { a: { lv: 1, coins: 6, played: 0 }, b: { lv: 1, coins: 0, played: 1 } } },
			{ round: 1, turn: 2, lane: 0, waves: 2, life: { orange: 5, blue: 4 }, cards: { a: { lv: 1, coins: 6, played: 2 }, b: { lv: 1, coins: 0, played: 2 } } }
		],
		shots: [
			shot(1, 1, -1, null, null, 100, { a: '1_1', b: '5_1', m1: '3_1', m2: '2_1' }),
			shot(1, 1, 0, 'a', 0, 200, { a: '4_1', b: '5_1', m2: '2_1' }),
			shot(1, 1, 1, 'b', 1, 300, { a: '4_1', m2: '2_1' }),
			shot(1, 2, -1, null, null, 400, { a: '4_1', b: '5_1', m2: '2_1' }),
			shot(1, 2, 0, 'b', 2, 500, { a: '4_1', b: '4_1', m2: '2_1', n1: '2_1', n2: '3_1', n3: '1_1' }),
			shot(1, 2, 90, null, null, 600, { a: '4_1', b: '4_1', n1: '2_1', n2: '3_1', n3: '1_1' })
		],
		ev: [
			{ k: 'minion', id: 'm1', r: 1, t: 1, i: 0, by: 'a', role: 'melee', team: 'blue' },
			{ k: 'clash', id: 'c1', r: 1, t: 1, i: 1, kind: 'attack', by: 'a', v: 'b', out: 'died', disc: false },
			{ k: 'hero', id: 'h1', r: 1, t: 1, i: 1, by: 'a', v: 'b', a: [], c: 1, ac: 0, l: 1, team: 'blue' }
		],
		log: [], notes: []
	}
})

describe('replayWatch', () => {
	const w = watchOf(row(), null)!
	it('rebuilds the board, the scoreboard and the seats for the game screen (the viewer only watches)', () => {
		const s = stateAt(w, 1, null, 1000)
		expect(s.started).toBe(true)
		expect(Object.keys(s.pieces).sort()).toEqual(['a', 'b', 'm2'])
		expect(s.pieces.a).toMatchObject({ kind: 'hero', hero: 'arien', team: 'orange', hex: '4_1', color: 'crimson' })
		expect(s.pieces.m2).toMatchObject({ kind: 'minion', role: 'heavy', team: 'orange' })
		expect(playersOf(w).map((p) => p.id)).not.toContain(VIEWER)
		expect(Object.values(s.seatMap ?? {}).map((x) => x.name).sort()).toEqual(['Priya', 'Zara'])
	})
	it('planning: the cards are face down; after the reveal they stay in `pending` (as in the game) and the order is pinned', () => {
		const plan = stateAt(w, 0, null, 1000)
		expect(plan.revealAt).toBeNull()
		expect(plan.cards!.a.pending).toBe(0)
		const act = stateAt(w, 2, null, 1000, 900)
		expect(act.revealAt).toBe(900)
		expect(act.cards!.b.pending).toBe(1)
		expect(act.acting).toMatchObject({ key: '1-1', idx: 1, done: ['a'], pin: ['a', 'b'] })
		const next = stateAt(w, 4, null, 1000)
		expect(next.cards!.a.turns[0]).toBe(0) // turn 1's card, in its slot
	})
	it('plays the moments only when moving forward one step', () => {
		expect(stateAt(w, 2, 1, 1000).lastDefeat).toMatchObject({ victim: 'b', by: 'a', lives: 1 })
		expect(stateAt(w, 2, null, 1000).lastDefeat ?? null).toBeNull()
		expect(stateAt(w, 4, 3, 1000).pushNews).toMatchObject({ winner: 'blue', from: 'Center', to: 'Orange Beach' })
		expect(stateAt(w, 5, 4, 1000).battleNews).toBeTruthy()
	})
	it('an attack frame: the fight is open, no result yet', () => {
		const f = stateAt(w, 2, null, 1000, 900, { by: 'a', v: 'b' })
		expect(f.attacks).toMatchObject({ b: { by: 'a' } })
		expect(f.pieces.b).toBeTruthy() // still standing
		expect(f.lastDefeat ?? null).toBeNull()
	})
	it('the win shows on the last step', () => {
		expect(stateAt(w, 5, null, 1000).wonBy).toEqual({ team: 'orange', reason: 'Titans ran out of Life Tokens' })
		expect(stateAt(w, 4, null, 1000).wonBy).toBeNull()
	})
	it('no board shots: nothing to watch', () => {
		const r = row(); delete (r.data as Record<string, unknown>).shots
		expect(watchOf(r, null)).toBeNull()
	})
})

describe('replayWatch companions', () => {
	it("draws Widget's Pyro and Trinkets' Turret as companions (their crest art), not as an unknown token", () => {
		const r = row()
		r.data.pcs = { ...pcs, p1: { k: 'token', tm: 'orange', tk: 'companion:Pyro', o: 'a' }, t1: { k: 'token', tm: 'blue', tk: 'companion:', o: 'b' } } as never
		r.data.players.b.hero = 'trinkets'
		r.data.shots[0].p = { ...r.data.shots[0].p, p1: '2_1', t1: '3_1' }
		const s = stateAt(watchOf(r, null)!, 0, null, 1000)
		expect(s.pieces.p1).toMatchObject({ kind: 'token', token: 'companion', label: 'Pyro', owner: 'a' })
		expect(s.pieces.t1).toMatchObject({ token: 'companion', label: 'Turret' })
	})
})
