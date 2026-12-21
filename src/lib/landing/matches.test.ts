import { describe, expect, it } from 'vitest'
import { mapLabel, matchCards, mvpScore, cardDay, SEASON_START, storyOf, cardMoments } from './matches'
import type { GameRowIn } from '../league'

const row = (id: string, ended: string, extra: Partial<GameRowIn> = {}, evv = 3): GameRowIn => ({
	id, room: 'R', started_at: ended, ended_at: ended, winner: 'orange', reason: 'pushed into the Titan Throne', rounds: 6,
	data: {
		seats: 4, evv,
		players: {
			a: { name: 'Zara', seat: 0, hero: 'arien', team: 'orange', color: 'crimson' },
			b: { name: 'Priya', seat: 1, hero: 'brogan', team: 'orange', color: '#e2c23a' },
			c: { name: 'Mo', seat: 2, hero: 'wasp', team: 'blue' },
			d: { name: 'Sam', seat: 3, hero: 'xargatha', team: 'blue' }
		}
	},
	...extra
})

describe('match cards', () => {
	it('keeps this season only, newest first', () => {
		const cards = matchCards([row('old', '2026-08-01T20:00:00Z'), row('a', '2026-09-01T20:00:00Z'), row('b', '2026-12-01T20:00:00Z')])
		expect(cards.map((c) => c.id)).toEqual(['b', 'a'])
		expect(SEASON_START).toBe(new Date(2026, 7, 15).getTime())
	})

	it('splits the teams, colours every player and marks replays', () => {
		const [c] = matchCards([row('g', '2026-10-01T20:00:00Z', {}, 2)])
		expect(c.orange.map((p) => p.name)).toEqual(['Zara', 'Priya'])
		expect(c.blue.map((p) => p.hero)).toEqual(['wasp', 'xargatha'])
		expect(c.orange[1].color).toBe('#e2c23a')
		expect(c.blue[0].color).toBe('#2f7fe6') // no colour recorded → the team's
		expect(c.orange[0].color).toMatch(/^#/)
		expect(c.winner).toBe('orange')
		expect(c.type).toBe('throne')
		expect(c.replayable).toBe(false)
	})

	it('skips rows without a winner', () => {
		expect(matchCards([row('x', '2026-10-01T20:00:00Z', { winner: null, reason: null })])).toEqual([])
	})

	it('scores the MVP like the replay does', () => {
		expect(mvpScore({ kills: 2, deaths: 1, minions: 4, coins: 10 })).toBe(2 * 3 + 2 + 1 - 1)
		expect(mvpScore({ kills: null, deaths: null, minions: null, coins: null })).toBe(0)
	})

	it('names the day', () => {
		const now = new Date(2026, 11, 20, 22).getTime()
		expect(cardDay(new Date(2026, 11, 20, 9).getTime(), now)).toBe('Today')
		expect(cardDay(new Date(2026, 11, 19, 9).getTime(), now)).toBe('Yesterday')
		expect(cardDay(new Date(2025, 11, 1).getTime(), now)).toMatch(/2025/)
	})
})

describe('mapLabel', () => {
	it('names bundled, published and old games\' maps', () => {
		expect(mapLabel('')).toBe('Forgotten Island')
		expect(mapLabel('forgotten_island')).toBe('Forgotten Island')
		expect(mapLabel('pub:ice & fire')).toBe('Ice & Fire')
		expect(mapLabel('pub:ice & fire', (id) => (id === 'pub:ice & fire' ? 'Ice and Fire' : undefined))).toBe('Ice and Fire')
	})
})

describe('the story on the back of a card', () => {
	const players = [
		{ key: 'zara', name: 'Zara', hero: 'arien', team: 'orange' as const },
		{ key: 'mo', name: 'Mo', hero: 'wasp', team: 'blue' as const }
	]
	it('reads Life per round, the waves won and who fell', () => {
		const s = storyOf({ rounds: 3, players: players as never, defeats: [{ by: 'mo', v: 'zara', a: [], r: 2, t: 3 }, { by: 'zara', v: 'mo', a: [], r: 3, t: 1 }] }, {
			lifeMax: 6,
			turns: [
				{ round: 1, turn: 4, life: { orange: 6, blue: 6 }, lane: 2 }, // the Atlanteans pushed onto the Titans' beach
				{ round: 2, turn: 3, life: { orange: 4, blue: 6 }, lane: 2 },
				{ round: 2, turn: 4, life: { orange: 4, blue: 6 }, lane: 1 } // the Titans pushed back
			],
			final: { round: 3, turn: 2, life: { orange: 4, blue: 3 }, lane: 1 }
		})!
		expect(s.map((r) => r.push)).toEqual(['orange', 'blue', null])
		expect(s.map((r) => r.life)).toEqual([{ orange: 6, blue: 6 }, { orange: 4, blue: 6 }, { orange: 4, blue: 3 }])
		expect(s[1].fallen).toMatchObject([{ hero: 'arien', name: 'Zara', by: 'blue', killer: 'Mo', first: true }])
		expect(s[1].fallen[0].killerHero).toBeTruthy()
		expect(s[2].fallen[0].first).toBe(false)
	})
	it('carries Life over a round without a snapshot, and has nothing to tell without data', () => {
		const s = storyOf({ rounds: 2, players: players as never, defeats: [] }, { turns: [{ round: 1, turn: 4, life: { orange: 5, blue: 6 } }] })!
		expect(s[1].life).toEqual({ orange: 5, blue: 6 })
		expect(storyOf({ rounds: 4, players: players as never, defeats: [] }, {})).toBeNull()
	})
	it('lists team moments once with every name', () => {
		const x = (o: object) => ({ paybacks: 0, spree: 0, wipe: 0, punisher: 0, coup: 0, aces: 0, sweep: 0, opening: 0, fastStart: 0, blood: 0, shutdowns: 0, apex: 0, ...o })
		const ms = cardMoments({ players: [
			{ name: 'Zara', team: 'orange', x: x({ fastStart: 1, paybacks: 2 }) },
			{ name: 'Priya', team: 'orange', x: x({ fastStart: 1 }) },
			{ name: 'Mo', team: 'blue', x: null }
		] as never })
		expect(ms.map((m) => [m.id, m.names.join('+'), m.n])).toEqual([['fast-start', 'Zara+Priya', 1], ['eye', 'Zara', 2]])
	})
})
