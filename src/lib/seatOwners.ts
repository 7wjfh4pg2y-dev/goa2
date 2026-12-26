// One player per seat in a recorded game (goa2_games `data`).
//
// The recorder keeps a `players` entry for every id that ever owned a seat, so a seat taken over mid-game
// (the same person on another device, or a stand-in for a player who left) shows up twice. Everything
// that reads a finished game goes through `bySeat`: the seat belongs to whoever FINISHED the game in it
// (the id still holding cards at the end; else the last one seen), and every event, build step and board
// snapshot of the earlier ids is credited to that player.

type Rec = Record<string, unknown>
type P = { name?: string; seat?: number; hero?: string; team?: string; color?: string; also?: string[] }

const nameKey = (n: string) => n.trim().replace(/\s+/g, ' ').toLowerCase()

/** Every player id → the id that finished its seat (ids without a seat map to themselves). */
export function seatOwners(players: Record<string, P> | null | undefined, endCards: Rec | null | undefined): Map<string, string> {
	const ends = endCards ?? {}
	const groups = new Map<string, string[]>()
	for (const [id, p] of Object.entries(players ?? {})) {
		if (!p) continue
		const g = typeof p.seat === 'number' ? `s${p.seat}` : `h${p.team}:${p.hero}:${id}`
		groups.set(g, [...(groups.get(g) ?? []), id])
	}
	const own = new Map<string, string>()
	for (const ids of groups.values()) {
		const withHero = ids.filter((id) => players![id]?.hero)
		const pool = withHero.length ? withHero : ids
		const owner = pool.find((id) => id in ends) ?? pool[pool.length - 1]
		for (const id of ids) own.set(id, owner)
	}
	return own
}

/** The game's data with one player per seat (see the top of this file). Returns the same object when no seat changed hands. */
// eslint-disable-next-line @typescript-eslint/no-explicit-any
export function bySeat<T extends Record<string, any> | null | undefined>(data: T): T {
	if (!data || typeof data !== 'object') return data
	const players = (data.players ?? {}) as Record<string, P>
	const own = seatOwners(players, data.final?.cards)
	const merged = [...own].filter(([id, o]) => id !== o)
	if (!merged.length) return data
	const to = (id: unknown) => (typeof id === 'string' ? own.get(id) ?? id : id)

	const outPlayers: Record<string, P> = {}
	for (const [id, p] of Object.entries(players)) if (own.get(id) === id) outPlayers[id] = { ...p }
	for (const [id, o] of merged) {
		const was = players[id]?.name?.trim(), me = outPlayers[o]
		if (!me || !was || nameKey(was) === nameKey(me.name ?? '') || (me.also ?? []).some((a) => nameKey(a) === nameKey(was))) continue
		me.also = [...(me.also ?? []), was]
	}

	const out: Rec = { ...data, players: outPlayers }
	if (Array.isArray(data.ev))
		out.ev = data.ev.map((e: Rec) => ({ ...e, ...('by' in e ? { by: to(e.by) } : {}), ...('v' in e ? { v: to(e.v) } : {}), ...(Array.isArray(e.a) ? { a: [...new Set((e.a as string[]).map((x) => to(x) as string))] } : {}) }))
	if (data.builds && typeof data.builds === 'object') {
		const b: Record<string, { r?: number; t?: number }[]> = {}
		// a seat's steps in the order they were taken, whoever held it then
		for (const [id, steps] of Object.entries(data.builds as Record<string, { r?: number; t?: number }[]>)) {
			if (!Array.isArray(steps)) continue
			const o = to(id) as string
			b[o] = [...(b[o] ?? []), ...steps]
		}
		for (const k of Object.keys(b)) b[k] = b[k].map((s, i) => [s, i] as const).sort(([x, i], [y, j]) => (x.r ?? 0) - (y.r ?? 0) || (x.t ?? 0) - (y.t ?? 0) || i - j).map(([s]) => s)
		out.builds = b
	}
	if (Array.isArray(data.turns))
		out.turns = data.turns.map((sn: Rec) => {
			if (!sn?.cards || typeof sn.cards !== 'object') return sn
			const cards: Rec = {}
			// both ids can hold cards in one snapshot (a returning id's old deck beside the one in play): the one further on is the real one
			const far = (c: unknown) => { const x = c as { lv?: number; coins?: number }; return (x?.lv ?? 1) * 1000 + (x?.coins ?? 0) }
			for (const [k, v] of Object.entries(sn.cards as Rec)) { const o = to(k) as string; if (!(o in cards) || far(v) > far(cards[o]) || (o === k && far(v) === far(cards[o]))) cards[o] = v }
			return { ...sn, cards }
		})
	// per-player maps (a shot's hands / discards): the seat owner's entry wins, else the last one seen
	const byOwner = (m: Rec) => { const o: Rec = {}; for (const [k, v] of Object.entries(m)) { const key = to(k) as string; if (!(key in o) || key === k) o[key] = v } return o }
	if (Array.isArray(data.shots))
		out.shots = data.shots.map((sh: Rec) => {
			const p: Rec = {}
			for (const [k, v] of Object.entries((sh.p ?? {}) as Rec)) p[to(k) as string] = v
			return { ...sh, p, ...(sh.pid != null ? { pid: to(sh.pid) } : {}), ...(sh.h ? { h: byOwner(sh.h as Rec) } : {}), ...(sh.d ? { d: byOwner(sh.d as Rec) } : {}), ...(sh.c ? { c: byOwner(sh.c as Rec) } : {}) }
		})
	if (data.bcur && typeof data.bcur === 'object') {
		const p: Rec = {}
		for (const [k, v] of Object.entries((data.bcur.p ?? {}) as Rec)) p[to(k) as string] = v
		out.bcur = { ...data.bcur, p, ...(data.bcur.pid != null ? { pid: to(data.bcur.pid) } : {}), ...(data.bcur.h ? { h: byOwner(data.bcur.h) } : {}), ...(data.bcur.d ? { d: byOwner(data.bcur.d) } : {}), ...(data.bcur.c ? { c: byOwner(data.bcur.c) } : {}) }
	}
	if (data.pcs && typeof data.pcs === 'object') {
		const pcs: Rec = {}
		for (const [k, v] of Object.entries(data.pcs as Record<string, Rec>)) {
			const t = { ...v, ...(v?.o != null ? { o: to(v.o) } : {}) }
			const key = to(k) as string
			if (!(key in pcs) || key === k) pcs[key] = t
		}
		out.pcs = pcs
	}
	return out as T
}
