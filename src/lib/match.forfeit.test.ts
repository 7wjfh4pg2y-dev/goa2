import { describe, it, expect } from 'vitest'
import { applyForfeit, teamMembers, type MatchState } from './match'

// 2 v 2: seats 0-1 = Atlanteans (orange), 2-3 = Titans (blue)
const base = (): MatchState => ({
	seats: 4,
	seatMap: { 0: { id: 'zara', name: 'Zara' }, 1: { id: 'priya', name: 'Priya' }, 2: { id: 'mo', name: 'Mo' }, 3: { id: 'sam', name: 'Sam' } },
	pieces: {}
} as unknown as MatchState)
const apply = (s: MatchState, pid: string, yes: boolean) => ({ ...s, ...applyForfeit(s, pid, yes) }) as MatchState

describe('forfeit', () => {
	it('lists a team by seat', () => {
		expect(teamMembers(base(), 'orange').sort()).toEqual(['priya', 'zara'])
	})
	it('needs every member: the first yes asks, the last yes gives the other team the win', () => {
		let s = apply(base(), 'zara', true)
		expect(s.forfeit).toMatchObject({ team: 'orange', votes: ['zara'], by: 'zara' })
		expect(s.wonBy).toBeFalsy()
		s = apply(s, 'zara', true) // a repeat changes nothing
		expect(s.forfeit?.votes).toEqual(['zara'])
		s = apply(s, 'priya', true)
		expect(s.forfeit).toBeNull()
		expect(s.wonBy).toEqual({ team: 'blue', reason: 'Atlanteans forfeited' })
	})
	it('one no calls it off', () => {
		let s = apply(base(), 'mo', true)
		s = apply(s, 'sam', false)
		expect(s.forfeit).toBeNull()
		expect(s.wonBy).toBeFalsy()
	})
	it('the other team can neither vote in it nor start their own meanwhile', () => {
		let s = apply(base(), 'mo', true)
		expect(applyForfeit(s, 'zara', true)).toEqual({})
		expect(applyForfeit(s, 'zara', false)).toEqual({})
		s = apply(s, 'sam', true)
		expect(s.wonBy?.team).toBe('orange')
	})
	it('the host votes for an away member; nobody else may', () => {
		const h = { ...base(), host: 'mo' } as MatchState
		expect(applyForfeit(h, 'zara', true, 'priya')).toEqual({}) // not the host
		let s = apply(h, 'zara', true)
		s = { ...s, ...applyForfeit(s, 'mo', true, 'priya') } as MatchState // the host (on the other team) for away Priya
		expect(s.wonBy).toEqual({ team: 'blue', reason: 'Atlanteans forfeited' })
		const t = { ...h, ...applyForfeit(h, 'mo', true, 'zara') } as MatchState // the host can start it for an away player too
		expect(t.forfeit).toMatchObject({ team: 'orange', votes: ['zara'] })
	})
	it('does nothing once the game is won or for a watcher', () => {
		expect(applyForfeit({ ...base(), wonBy: { team: 'blue', reason: 'x' } }, 'zara', true)).toEqual({})
		expect(applyForfeit(base(), 'watcher', true)).toEqual({})
	})
})
