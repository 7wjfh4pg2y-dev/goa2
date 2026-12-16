// A pretend MatchSession for watching a replay: the game screen (GameView) reads `state` / `players` from it like a live
// room, and every action it could send goes nowhere (the viewer is a watcher, so the screen offers almost none anyway).
// Nothing here touches the network or storage.
import { readable, writable, type Readable } from 'svelte/store'
import type { MatchSession, MatchState, Player } from './match'
import { VIEWER } from './replayWatch'

export function replaySession(first: MatchState, players: Player[]): MatchSession & { set: (s: MatchState) => void } {
	const state = writable(first)
	const none = () => {}
	const off = <T,>(v: T): Readable<T> => readable(v)
	return {
		state, players: off(players), set: (s) => state.set(s),
		update: none, act: none, setSelf: none, cardAction: none, kick: none, flipJoin: none,
		joinFlip: off(null), undo: none, canUndo: off(false), requestSeat: none, resolveSeat: none,
		giveSeat: () => false, passHost: () => false,
		seatGranted: off(null), seatDenied: off(0), kicked: off(false), notFound: off(false),
		status: off('connected' as never), leave: none, clientId: VIEWER, hostNow: () => Date.now(),
		ping: none, pings: off([]), nudge: () => false, nudgeWait: () => 0, nudged: off(null)
	}
}
