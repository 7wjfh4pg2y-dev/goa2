import { describe, expect, it } from 'vitest'
import { buildAt, picksOf, seen, treeOf } from './build'
import { colourTree } from '../cardbuild'
import { heroCards } from '../cards/deck'

const hero = 'arien'
const R = colourTree(hero, 'RED'), B = colourTree(hero, 'BLUE')
const steps = [
	{ r: 1, t: 1, lv: 1, keep: [], up: [], ult: false },
	{ r: 1, t: 4, lv: 2, keep: [R.t2[0]], up: [R.t2[1]], ult: false },
	{ r: 2, t: 4, lv: 3, keep: [R.t2[0], B.t2[1]], up: [B.t2[0], R.t2[1]].sort((a, b) => a - b), ult: false }
]

describe('replay upgrade path', () => {
	it('a level-up shows from its round\'s level-up step', () => {
		expect(seen(steps[1], { r: 1, t: 4, kind: 'act' })).toBe(false)
		expect(seen(steps[1], { r: 1, t: 4, kind: 'battle' })).toBe(false)
		expect(seen(steps[1], { r: 1, t: 4, kind: 'level' })).toBe(true)
		expect(seen(steps[1], { r: 2, t: 1, kind: 'plan' })).toBe(true)
		expect(buildAt(steps, { r: 2, t: 3, kind: 'act' })?.lv).toBe(2)
	})
	it('the tree climbs by the items taken', () => {
		expect(treeOf(hero, buildAt(steps, { r: 3, t: 1, kind: 'act' }))).toMatchObject({ RED: 2, BLUE: 2, GREEN: 1, lv: 3 })
		expect(treeOf(hero, null)).toMatchObject({ RED: 1, BLUE: 1, GREEN: 1, lv: 1 })
	})
	it('lists each pick in order: the card kept and the stat its twin gave', () => {
		const p = picksOf(hero, steps)
		expect(p.map((x) => [x.colour, x.tier, x.card, x.item])).toEqual([['RED', 2, R.t2[0], R.t2[1]], ['BLUE', 2, B.t2[1], B.t2[0]]])
		expect(p[0].name).toBe(heroCards(hero)[R.t2[0]].name)
		expect(p[0].stat).not.toBe('')
		expect(picksOf(hero, steps, { r: 2, t: 2, kind: 'act' })).toHaveLength(1)
	})
})
