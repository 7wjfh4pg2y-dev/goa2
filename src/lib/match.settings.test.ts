import { describe, expect, it } from 'vitest'
import { initialMatchState, settingsPatch, lifeFor, mapMaxSeats } from './match'
import { availableMaps } from './maps'

const fi = availableMaps().find((m) => m.label.toLowerCase() === 'forgotten island')!.data
const base = (seats: number) => ({ ...initialMatchState({ length: 'quick', players: seats, map: fi, mapId: 'fi' }), host: 'h' })
const set = (over: Partial<Parameters<typeof settingsPatch>[1]> = {}) => ({ ruleset: 'quick' as const, seats: 4, mapId: 'fi', map: fi, draftSystem: 'all-pick' as const, draftStars: [1, 2, 3], ...over })

describe('lobby settings', () => {
	it('gives the numbers a new room with those settings would have', () => {
		const { patch } = settingsPatch(base(4), set({ ruleset: 'long', seats: 6 }), [])
		expect(patch.seats).toBe(6)
		expect(patch.lifeMax).toBe(lifeFor('long', 6))
		expect(patch.life).toEqual({ orange: lifeFor('long', 6), blue: lifeFor('long', 6) })
		expect(patch.wavesMax).toBe(fi.waves?.long ?? 5)
		expect(patch.waveTok).toHaveLength(patch.wavesMax!)
		const c = settingsPatch(base(4), set({ ruleset: 'custom', waves: 2, life: 9 }), []).patch
		expect([c.wavesMax, c.lifeMax, c.lifeTok?.blue.length]).toEqual([2, 9, 9])
	})
	it('a seat keeps its team and place when the table grows', () => {
		const ps = [{ id: 'a', seat: 0 }, { id: 'b', seat: 1 }, { id: 'c', seat: 2 }, { id: 'd', seat: 3 }, { id: 'w', seat: -1 }]
		const { moved, out } = settingsPatch(base(4), set({ seats: 6 }), ps)
		expect(moved).toEqual({ c: 3, d: 4 }) // the Titans move over to seats 3–5
		expect(out).toEqual([])
	})
	it('shrinking stands up the players whose place is gone, and keeps teams', () => {
		const ps = [0, 1, 2, 3, 4, 5].map((seat) => ({ id: 'p' + seat, seat }))
		const { patch, moved, out } = settingsPatch(base(6), set({ seats: 4 }), ps)
		expect(out.sort()).toEqual(['p2', 'p5'])
		expect(moved).toEqual({ p2: -1, p3: 2, p4: 3, p5: -1 })
		expect(patch.reseat).toEqual({ n: 1, seats: moved })
	})
	it('never more seats than the map has hero spawn points for, and counts each change', () => {
		const { patch } = settingsPatch(base(4), set({ seats: 10 }), [])
		expect(patch.seats).toBe(mapMaxSeats(fi))
		const s2 = { ...base(4), reseat: { n: 3, seats: {} } }
		expect(settingsPatch(s2, set(), []).patch.reseat?.n).toBe(4)
	})
})
