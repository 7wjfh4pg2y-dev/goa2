import { describe, it, expect } from 'vitest'
import { cardsAt, ownedAt } from './hands'
import { heroCards } from '../cards/deck'
import { startingHand } from '../cards/cardstate'

const hero = 'arien'
const cards = heroCards(hero)
const hand0 = startingHand(hero)
const base = { hero, played: {}, r: 2, t: 1, kind: 'act' as const, seg: 0, now: null }

describe('replay hands', () => {
	it('starts a round with the whole starting hand', () => {
		expect(cardsAt({ ...base, kind: 'plan', seg: -1 }).hand).toEqual(hand0)
	})
	it('takes out the cards played, this turn\'s card and the discards', () => {
		const [a, b, c, d] = hand0
		const ev = [{ k: 'disc' as const, id: 'x', r: 2, t: 3, i: 0, by: 'p1', card: d, why: 'attack' as const }]
		const x = cardsAt({ ...base, t: 3, seg: 1, played: { 1: a, 2: b }, now: c, ev })
		expect(x.hand).toEqual(hand0.filter((k) => ![a, b, c, d].includes(k)))
		expect(x.turns).toEqual([a, b, null, null])
		expect(x.disc).toEqual([{ card: d, why: 'attack' }])
	})
	it('leaves a discard out until its segment, and last round\'s discards out', () => {
		const d = hand0[4]
		const ev = [{ k: 'disc' as const, id: 'x', r: 2, t: 1, i: 2, by: 'p1', card: d, why: '' as const }, { k: 'disc' as const, id: 'y', r: 1, t: 3, i: 0, by: 'p1', card: hand0[0], why: '' as const }]
		expect(cardsAt({ ...base, seg: 1, ev }).disc).toEqual([])
		expect(cardsAt({ ...base, seg: 2, ev }).disc.map((e) => e.card)).toEqual([d])
	})
	it('puts every card back in hand for the minion battle', () => {
		const x = cardsAt({ ...base, t: 4, kind: 'battle', seg: 90, played: { 1: hand0[0], 2: hand0[1] } })
		expect(x.back).toBe(true)
		expect(x.hand).toEqual(hand0)
	})
	it('swaps a colour\'s card for the Tier II the build keeps', () => {
		const red2 = cards.findIndex((c) => c.color === 'RED' && c.level === 2)
		const own = ownedAt(hero, [{ r: 1, t: 4, lv: 2, keep: [red2], up: [], ult: false }], { r: 2, t: 1, kind: 'act' })
		expect(own).toContain(red2)
		expect(own.filter((i) => cards[i].color === 'RED')).toEqual([red2])
	})
	it('uses the recorder\'s own hands when it kept them', () => {
		const x = cardsAt({ ...base, shotHand: [hand0[1]], shotDisc: [hand0[2]] })
		expect(x.exact).toBe(true)
		expect(x.hand).toEqual([hand0[1]])
		expect(x.disc).toEqual([{ card: hand0[2], why: '' }])
	})
})
