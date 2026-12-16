import { describe, it, expect } from 'vitest'
import { watchOf } from './replayWatch'
import { hindsightOf, captionAt, chapterAt } from './hindsight'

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

describe('hindsight', () => {
	const w = watchOf(row(), null)!
	const h = hindsightOf(w)
	it('finds the defeats and pushes at their steps', () => {
		expect(h.kills).toEqual([{ step: 2, by: 'a', v: 'b', a: [] }])
		expect(h.pushes).toEqual([{ step: 4, winner: 'blue', from: 1, to: 0 }])
	})
	it('each hero: the path, the cards, the defeats and falls', () => {
		expect(h.heroes.a.path.map((p) => p.hex)).toEqual(['1_1', '4_1'])
		expect(h.heroes.a.cards.map((c) => c.step)).toEqual([1])
		expect(h.heroes.a.kills).toEqual([2]); expect(h.heroes.b.falls).toEqual([2])
		expect(h.final.a).toMatchObject({ k: 1, d: 0 })
	})
	it('the tide: the Atlanteans lead after the defeat', () => {
		expect(h.tide[2]).toBeGreaterThan(0)
		expect(h.life.blue[2]).toBe(4)
	})
	it('captions: spoiler-free by default, the rest of the story with the reveal', () => {
		const plain = captionAt(w, h, 2, false)!
		expect(plain.tag).toBe('First blood')
		expect(plain.t2).not.toMatch(/this game/)
		expect(captionAt(w, h, 2, true)!.t2).toMatch(/first of 1 defeats/)
		expect(captionAt(w, h, 4, false)!.kind).toBe('push')
		expect(captionAt(w, h, 1, false)).toBeNull()
	})
	it('chapters cover every step, in order', () => {
		const c = h.chapters
		expect(c[0].from).toBe(0); expect(c[c.length - 1].to).toBe(w.rp.steps.length - 1)
		for (let i = 1; i < c.length; i++) expect(c[i].from).toBe(c[i - 1].to + 1)
		expect(chapterAt(h, 0).title).toBe('The Opening')
	})
})
