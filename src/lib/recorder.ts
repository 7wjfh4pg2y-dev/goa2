// Quiet game recorder — nothing about it is shown anywhere in the app.
//
// Every browser in the game keeps its own complete journal of the match in
// localStorage (the shared activity log is capped at LOG_CAP and rides on every
// sync, so it can't hold a whole game): the draft, the players and their heroes,
// one snapshot per turn (level, coins, the card each hero played, Life, waves,
// battle zone) and EVERY log line. A game only counts when it is played from the
// first turn to a win (`wonBy`) with at least two different people seated —
// anything less is a test run and is never uploaded (stale journals are pruned).
// When the game is won, a browser that saw it from the very start uploads the
// journal once to the Supabase table `goa2_games` (insert-only for the public key:
// rows can be added from the app but never read back — read them in the
// dashboard). The id is the same on every client, so duplicates are refused.
import { isLabHero } from './heroes'
import { turnOrder, actingIdx, type GameNote, type LogEntry, type MatchState, type Team } from './match'
import { supabase } from './supabase'
import { heroCards } from './cards/deck'
import { zoneTable } from './zones'

export const REC_TABLE = 'goa2_games'
const PREFIX = 'goa2-rec:'
const MAX_AGE = 3 * 24 * 3600 * 1000 // unfinished journals older than this are test runs

type Snap = {
	round: number
	turn: number
	at: number
	life: Record<Team, number>
	waves: number
	lane: number
	/** per player: level, coins, the card index played this turn (into heroCards(hero)); hc = the host's own coin changes (not earned) */
	cards: Record<string, { lv: number; coins: number; played: number | null; hc?: number }>
}

/** What happened, as the STATE showed it (never read back out of the log's wording):
 *  a hero defeat = one `lastDefeat` news id; a minion defeat = a minion leaving the board in
 *  the same change that paid a player its coins. `r` / `t` = the round and turn it happened in. */
export type GameEvent = SegIdx & (
	| { k: 'hero'; id: string; r: number; t: number; by: string; v: string; a: string[]; c: number; ac: number; l: number; team: Team | null; kl?: number }
	| { k: 'minion'; id: string; r: number; t: number; by: string; role: string; team: Team }
	/** a minion taken off by a card effect (`removeMinion`, no coins; match.ts `lastRemoval`) — not a defeat */
	| { k: 'mrem'; id: string; r: number; t: number; by: string; role: string; team: Team }
	/** how an attack / forced discard ended (match.ts ClashNews; journals with `evv` ≥ 2) */
	| { k: 'clash'; id: string; r: number; t: number; kind: 'attack' | 'force'; by: string; v: string; out: 'defended' | 'died' | 'none' | 'cancel'; disc: boolean }
	/** an ACE: every hero of the other team down at the same time (`team` = the team that did it) */
	| { k: 'ace'; id: string; r: number; t: number; team: Team }
	/** a lingering card effect switched on (evv ≥ 3): whose, which card (index into heroCards), how long */
	| { k: 'fx'; id: string; r: number; t: number; by: string; card: number; dur: string }
	/** a card discarded (evv ≥ 3): `why` = it answered an attack / a forced discard, else '' (a card effect, by hand) */
	| { k: 'disc'; id: string; r: number; t: number; by: string; card: number; why: 'attack' | 'force' | '' }
)

/** Every event above may also carry `i` (evv ≥ 3): the board segment it happened in (see BoardShot.i). */
export type SegIdx = { i?: number }

/** What a board piece is (kept once per piece id, evv ≥ 3): kind, team, a minion's role, a token's art,
 *  who placed it, a hero's id. A hero piece's id is its player's id. */
export type PieceTag = { k: 'hero' | 'minion' | 'token'; tm: string; ro?: string; tk?: string; o?: string; h?: string }

/** The board at the END of one segment of a turn (evv ≥ 3): `i` = -1 planning (before the reveal), 0.. = the card
 *  acting (its index in the turn order; the order's length = everyone has acted), 90 = the minion battle,
 *  91 = the level-up step. `pid` / `card` = whose card acted (index into heroCards). `at` = when the segment
 *  began (this browser's clock); `p` = every piece's hex. A play-by-play diffs one shot against the one before. */
export type BoardShot = { r: number; t: number; i: number; pid: string | null; card: number | null; at: number; p: Record<string, string>
	/** each player's hand and discard pile at the segment's end (since 2026-12-21; the replay's Cards tab) */
	h?: Record<string, number[]>; d?: Record<string, number[]>
	/** planning only (since 2026-12-23; the time breakdown): when each player's card went down */
	c?: Record<string, number> }
export const SEG_BATTLE = 90
export const SEG_LEVEL = 91

/** A player's BUILD at a moment: the upgrade cards they keep (indices into heroCards(hero), Tier II / III),
 *  the twins they turned into items (`up`), whether the ultimate is on, and their level. The journal keeps
 *  one step per change (a swap or an undo is a change too), so the order of a level-up path is there. */
export type BuildStep = { r: number; t: number; lv: number; keep: number[]; up: number[]; ult: boolean }

export interface Journal {
	v: 1
	id: string
	room: string
	startedAt: number
	lastAt: number
	fromStart: boolean // this browser saw the game's first turn
	lab?: boolean // played with Lab rules (a GM's test game): never sent
	seats: number
	mapId: string
	draftSystem: string
	lifeMax: number
	wavesMax: number
	players: Record<string, { name: string; seat: number; hero: string; team?: Team; color?: string }>
	draft: { picks: Record<string, string>; bans: string[]; order: { team: Team; type: string; actor: string }[] } | null
	turns: Snap[]
	cur: Snap | null
	log: LogEntry[]
	/** structured events (absent in journals begun before they were recorded) */
	ev?: GameEvent[]
	/** each player's build, one step per change (absent in journals begun before builds were recorded) */
	builds?: Record<string, BuildStep[]>
	/** what the event tracker saw last: the latest hero-defeat id, the minions on the board (id → "team|role"),
	 *  the latest clash id and which teams were all down */
	mark?: { d: string | null; m: Record<string, string>; c?: string | null; rm?: string | null; a?: Partial<Record<Team, boolean>>
		/** evv ≥ 3: discard pile sizes, the open attacks / forced discards, the effects seen */
		ds?: Record<string, number>; ao?: string[]; fo?: string[]; fx?: string[] } | null
	/** event version: 2 = clashes and aces are recorded too (a game without it says nothing about defences);
	 *  3 = the board after every card (`shots`), effects, discards, segments on events, host notes */
	evv?: number
	/** every hex's zone name on this game's map (evv ≥ 3) */
	zones?: Record<string, string>
	/** what each piece id is (evv ≥ 3) */
	pcs?: Record<string, PieceTag>
	/** the board after each segment (evv ≥ 3); `bcur` = the segment still going */
	shots?: BoardShot[]
	bcur?: BoardShot | null
	/** the host's notes (evv ≥ 3; merged by id, so a snapshot that lost one can't take it out of the journal) */
	notes?: GameNote[]
	done: boolean // won — ready to upload
	uploaded: boolean
	/** the state as the game ended (kept so a failed upload can be retried later) */
	final?: { round: number; turn: number; life: Record<Team, number>; waves: number; lane: number; wonBy: { team: Team; reason: string }; cards: MatchState['cards'] }
}

/** The same id on every client: room + the game's own id (set by the host when the draft starts).
 *  Older games without one fall back to the Begin flip time (cleared by then, hence the old "-0" ids). */
export const gameId = (room: string, s: MatchState) => `${room}-${s.gameId ?? s.startFlip?.at ?? 0}`

const snap = (s: MatchState): Snap => {
	const cards: Snap['cards'] = {}
	// the committed card sits in `pending` until the turn moves on, then lands in turns[]
	for (const [pid, c] of Object.entries(s.cards ?? {})) cards[pid] = { lv: c.level, coins: c.coins, played: c.turns?.[s.turn - 1] ?? c.pending ?? null, ...(c.hostCoins ? { hc: c.hostCoins } : {}) }
	return { round: s.round, turn: s.turn, at: Date.now(), life: { ...s.life }, waves: s.waves, lane: s.lane ?? 1, cards }
}

export function newJournal(room: string, s: MatchState): Journal {
	return {
		v: 1, id: gameId(room, s), room, startedAt: Date.now(), lastAt: Date.now(),
		fromStart: s.round === 1 && s.turn === 1 && !s.wonBy,
		...(s.labRules ? { lab: true } : {}),
		seats: s.seats, mapId: s.mapId, draftSystem: s.draftSystem, lifeMax: s.lifeMax, wavesMax: s.wavesMax,
		players: {}, draft: null, turns: [], cur: null, log: [], ev: [], evv: 3, builds: {}, mark: null, done: false, uploaded: false,
		zones: {}, pcs: {}, shots: [], bcur: null, notes: []
	}
}

const minionsOf = (s: MatchState) => {
	const m: Record<string, string> = {}
	for (const [id, p] of Object.entries(s.pieces ?? {})) if (p?.kind === 'minion') m[id] = `${p.team}|${p.role ?? 'melee'}`
	return m
}
const sameKeys = (a: Record<string, string>, b: Record<string, string>) => {
	const k = Object.keys(a)
	return k.length === Object.keys(b).length && k.every((id) => id in b)
}

/** Which segment of the turn the state is in (see BoardShot.i), whose card acts, and which card. */
export function segOf(s: MatchState): { r: number; t: number; i: number; pid: string | null; card: number | null } {
	const r = s.round, t = s.turn
	if (s.levelPhase) return { r, t, i: SEG_LEVEL, pid: null, card: null }
	if (s.battlePhase) return { r, t, i: SEG_BATTLE, pid: null, card: null }
	// before the reveal (cards still face down, or none committed): planning
	const order = s.revealAt != null && Date.now() >= s.revealAt ? turnOrder(s) : []
	if (!order.length) return { r, t, i: -1, pid: null, card: null }
	const i = actingIdx(s), pid = order[i] ?? null
	return { r, t, i, pid, card: pid ? s.cards?.[pid]?.pending ?? s.cards?.[pid]?.turns?.[t - 1] ?? null : null }
}

/** The structured events: compare this state with what the journal saw last (`j.mark`, and the
 *  coins in `j.cur`). The mark is saved with the journal, so a reload picks up where it left off.
 *  The host's Undo (this turn only) is followed: an undone defeat comes back off the list. */
function track(out: Journal, j: Journal, s: MatchState): boolean {
	if (!j.ev) return false // a journal from before events were recorded: it stays without
	const now = minionsOf(s)
	const ld = s.lastDefeat ?? null
	const mark = j.mark
	// the first look: a baseline only (a defeat left over in the room's state is not this game's)
	const lc = s.lastClash ?? null
	if (!mark) {
		out.mark = { d: ld?.id ?? null, m: now, c: lc?.id ?? null, rm: s.lastRemoval?.id ?? null, a: {} }
		if ((j.evv ?? 0) >= 3) out.mark = { ...out.mark, ds: Object.fromEntries(Object.entries(s.cards ?? {}).map(([pid, c]) => [pid, (c.discard ?? []).length])),
			ao: Object.keys(s.attacks ?? {}), fo: Object.keys(s.forced ?? {}), fx: (s.effects ?? []).map((f) => f.id) }
		return true
	}
	const here = (e: GameEvent) => e.r === s.round && e.t === s.turn
	// evv ≥ 3: every new event says which segment of the turn it happened in
	let segI: SegIdx = {}
	if ((j.evv ?? 0) >= 3) try { segI = { i: segOf(s).i } } catch { /* ignore */ }
	let ev = j.ev
	const paid: Record<string, number> = {} // hero-defeat coins that arrived with this very change
	if ((ld?.id ?? null) !== mark.d) {
		const at = ld ? ev.findIndex((e) => e.k === 'hero' && e.id === ld.id) : -1
		if (!ld || at >= 0) {
			// the state went BACK to an earlier defeat (or to none): this turn's later ones were undone
			ev = ev.filter((e, i) => !(e.k === 'hero' && i > at && here(e)))
		} else {
			const when = s.defeated?.[ld.victim]
			const kl = s.cards?.[ld.by]?.level
			ev = [...ev, { k: 'hero', id: ld.id, r: when?.round ?? s.round, t: when?.turn ?? s.turn, by: ld.by, v: ld.victim,
				a: [...(ld.assists ?? [])], c: ld.coins ?? 0, ac: ld.assist ?? 0, l: ld.lives ?? 0, team: ld.team ?? null, ...(kl != null ? { kl } : {}), ...segI }]
			paid[ld.by] = ld.coins ?? 0
			for (const a of ld.assists ?? []) paid[a] = (paid[a] ?? 0) + (ld.assist ?? 0)
		}
	}
	// an undone minion defeat: the very same piece stands on the board again
	const mk = (e: GameEvent) => (e.k === 'minion' || e.k === 'mrem') && here(e) && e.id in now
	if (ev.some(mk)) ev = ev.filter((e) => !mk(e))
	// minions that left the board with this change, and who was paid for them (2 coins, a heavy 4)
	const pool = Object.keys(mark.m).filter((id) => !(id in now)).map((id) => {
		const [team, role] = mark.m[id].split('|')
		return { id, team: team as Team, role }
	})
	// a minion a card effect removed (no coins): who did it comes with the news
	const lr = s.lastRemoval ?? null
	const markR = mark.rm === undefined ? (lr?.id ?? null) : mark.rm // an older mark: start from here
	if (lr && lr.id !== markR) {
		const i = pool.findIndex((m) => m.id === lr.piece)
		if (i >= 0) { const m = pool.splice(i, 1)[0]; ev = [...ev, { k: 'mrem', id: m.id, r: s.round, t: s.turn, by: lr.by, role: m.role, team: m.team, ...segI }] }
	}
	if (pool.length && j.cur) {
		for (const [pid, c] of Object.entries(s.cards ?? {})) {
			const was = j.cur.cards[pid]?.coins
			if (was == null) continue
			let gain = c.coins - was - ((c.hostCoins ?? 0) - (j.cur.cards[pid]?.hc ?? 0)) - (paid[pid] ?? 0)
			const mine = out.players[pid]?.team
			const take = (heavy: boolean) => {
				let i = pool.findIndex((m) => (m.role === 'heavy') === heavy && m.team !== mine) // an enemy minion first
				if (i < 0) i = pool.findIndex((m) => (m.role === 'heavy') === heavy)
				return i < 0 ? null : pool.splice(i, 1)[0]
			}
			while (gain >= 2) {
				const m = (gain >= 4 ? take(true) : null) ?? take(false)
				if (!m) break
				gain -= m.role === 'heavy' ? 4 : 2
				ev = [...ev, { k: 'minion', id: m.id, r: s.round, t: s.turn, by: pid, role: m.role, team: m.team, ...segI }]
			}
		}
	}
	// clashes (attacks / forced discards ending) — only on journals that track them from the start
	let markC = mark.c
	if (markC === undefined) markC = lc?.id ?? null // an older mark: start from here
	else if ((lc?.id ?? null) !== markC && j.evv) {
		const at = lc ? ev.findIndex((e) => e.k === 'clash' && e.id === lc.id) : -1
		if (!lc || at >= 0) ev = ev.filter((e, i) => !(e.k === 'clash' && i > at && here(e))) // undone
		else ev = [...ev, { k: 'clash', id: lc.id, r: s.round, t: s.turn, kind: lc.kind, by: lc.by, v: lc.v, out: lc.out, disc: !!lc.disc, ...segI }]
		markC = lc?.id ?? null
	}
	// aces: every hero of a team down (defeated, not just taken off) at the same moment
	const aces = { ...(mark.a ?? {}) }
	if (j.evv) for (const T of ['orange', 'blue'] as Team[]) {
		const ids = Object.keys(out.players).filter((id) => out.players[id].team === T)
		const down = ids.length > 0 && ids.every((id) => {
			const d = s.defeated?.[id]
			return !!d && ev.some((e) => e.k === 'hero' && e.v === id && e.r === d.round && e.t === d.turn)
		})
		if (down && !aces[T]) ev = [...ev, { k: 'ace', id: `a_${s.round}_${s.turn}_${T}`, r: s.round, t: s.turn, team: T === 'orange' ? 'blue' : 'orange' }]
		else if (!down && aces[T]) ev = ev.filter((e) => !(e.k === 'ace' && here(e) && e.team !== T)) // undone this turn (a respawn comes later)
		aces[T] = down
	}
	// evv ≥ 3: effects switched on, and cards discarded (why: an attack / forced discard open now or a moment ago)
	let extra: Pick<NonNullable<Journal['mark']>, 'ds' | 'ao' | 'fo' | 'fx'> = {}
	let extraMoved = false
	if ((j.evv ?? 0) >= 3) {
		const fxSeen = new Set(mark.fx ?? [])
		const fxNow = (s.effects ?? []).map((f) => f.id)
		if (mark.fx) for (const f of s.effects ?? []) if (!fxSeen.has(f.id)) ev = [...ev, { k: 'fx', id: f.id, r: f.round, t: f.turn, by: f.pid, card: f.idx, dur: f.dur, ...segI }]
		const ao = Object.keys(s.attacks ?? {}), fo = Object.keys(s.forced ?? {})
		const ds: Record<string, number> = {}
		for (const [pid, c] of Object.entries(s.cards ?? {})) {
			const pile = c.discard ?? []
			ds[pid] = pile.length
			const was = mark.ds?.[pid]
			if (was == null || pile.length <= was) continue
			const why = ao.includes(pid) || mark.ao?.includes(pid) ? 'attack' : fo.includes(pid) || mark.fo?.includes(pid) ? 'force' : ''
			for (const card of pile.slice(was)) ev = [...ev, { k: 'disc', id: `d_${pid}_${s.round}_${s.turn}_${pile.length}_${card}`, r: s.round, t: s.turn, by: pid, card, why, ...segI }]
		}
		extra = { ds, ao, fo, fx: fxNow }
		extraMoved = JSON.stringify(extra) !== JSON.stringify({ ds: mark.ds, ao: mark.ao, fo: mark.fo, fx: mark.fx })
	}
	const acesMoved = (['orange', 'blue'] as Team[]).some((T) => !!aces[T] !== !!mark.a?.[T])
	const moved = (ld?.id ?? null) !== mark.d || (lr?.id ?? null) !== mark.rm || !sameKeys(mark.m, now) || markC !== mark.c || acesMoved || extraMoved
	if (ev === j.ev && !moved) return false
	out.ev = ev
	if (moved) out.mark = { d: ld?.id ?? null, m: now, c: markC, rm: lr?.id ?? null, a: aces, ...extra }
	return true
}

/** A player's build now (see BuildStep): the Tier II / III cards still in their collection, not turned into items. */
export function buildOf(c: NonNullable<MatchState['cards']>[string], r: number, t: number): BuildStep {
	const deck = heroCards(c.hero)
	const gone = new Set([...(c.upgrade ?? []), ...(c.removed ?? [])])
	const held = new Set<number>([...(c.hand ?? []), ...(c.discard ?? []), ...((c.turns ?? []).filter((x): x is number => x != null)), ...(c.pending != null ? [c.pending] : [])])
	const keep = [...held].filter((i) => !gone.has(i) && (deck[i]?.level === 2 || deck[i]?.level === 3)).sort((a, b) => a - b)
	return { r, t, lv: c.level ?? 1, keep, up: [...(c.upgrade ?? [])].sort((a, b) => a - b), ult: !!c.ultimate }
}
const sameBuild = (a: BuildStep, b: BuildStep) => a.lv === b.lv && a.ult === b.ult && a.keep.join() === b.keep.join() && a.up.join() === b.up.join()
function trackBuilds(out: Journal, j: Journal, s: MatchState): boolean {
	if (!j.builds) return false // a journal from before builds were recorded
	let changed = false
	for (const [pid, c] of Object.entries(s.cards ?? {})) {
		if (!c?.hero) continue
		const now = buildOf(c, s.round, s.turn)
		const steps = out.builds![pid] ?? []
		const last = steps[steps.length - 1]
		if (last && sameBuild(last, now)) continue
		out.builds = { ...out.builds, [pid]: [...steps, now] }
		changed = true
	}
	return changed
}

/** The board (evv ≥ 3): one shot per segment of the turn, closed when the segment changes. An Undo that steps
 *  back to an earlier segment of the same turn drops the shots taken after it. */
function trackBoard(out: Journal, j: Journal, s: MatchState): boolean {
	if (!j.shots) return false
	let changed = false
	if (!j.zones || !Object.keys(j.zones).length) {
		const z = zoneTable(s.map)
		if (Object.keys(z).length) { out.zones = { ...z }; changed = true }
	}
	const p: Record<string, string> = {}
	let pcs = j.pcs ?? {}
	for (const [id, x] of Object.entries(s.pieces ?? {})) {
		if (!x?.hex) continue
		p[id] = x.hex
		if (!pcs[id]) {
			const k = x.kind === 'hero' || x.kind === 'minion' ? x.kind : 'token'
			const tag: PieceTag = { k, tm: x.team }
			if (x.role) tag.ro = x.role
			if (x.token) tag.tk = x.token === 'companion' ? `companion:${x.label ?? ''}` : x.token
			if (x.owner) tag.o = x.owner
			if (x.hero) tag.h = x.hero
			pcs = { ...pcs, [id]: tag }
		}
	}
	if (pcs !== j.pcs) { out.pcs = pcs; changed = true }
	const seg = segOf(s)
	const cur = j.bcur
	const samePos = (a: Record<string, string>) => { const k = Object.keys(a); return k.length === Object.keys(p).length && k.every((id) => a[id] === p[id]) }
	const h: Record<string, number[]> = {}, d: Record<string, number[]> = {}
	for (const [pid, c] of Object.entries(s.cards ?? {})) { h[pid] = [...(c.hand ?? [])]; d[pid] = [...(c.discard ?? [])] }
	const sameCards = (x: BoardShot) => JSON.stringify(x.h ?? null) === JSON.stringify(h) && JSON.stringify(x.d ?? null) === JSON.stringify(d)
	const now = Date.now()
	// planning: when each player's card went down (a card taken back clears it)
	const downs = (was?: Record<string, number>): Record<string, number> => {
		const c: Record<string, number> = {}
		for (const [pid, x] of Object.entries(s.cards ?? {})) if (x.pending != null) c[pid] = was?.[pid] ?? now
		return c
	}
	const plan = (was?: Record<string, number>) => (seg.i === -1 ? { c: downs(was) } : {})
	if (!cur) { out.bcur = { ...seg, at: now, p, h, d, ...plan() }; return true }
	if (cur.r !== seg.r || cur.t !== seg.t || cur.i !== seg.i) {
		const back = cur.r === seg.r && cur.t === seg.t && cur.i > seg.i // an undo stepped back inside the turn
		let shots = j.shots.filter((x) => !(x.r === seg.r && x.t === seg.t && x.i >= seg.i))
		if (!back) shots = [...shots, cur]
		out.shots = shots
		// the reveal is a clock, not a state change: the first card's time starts there, not at the first thing done after it
		const from = cur.i === -1 && seg.i >= 0 && seg.i < SEG_BATTLE && !back && s.revealAt != null ? Math.max(cur.at, Math.min(now, s.revealAt)) : now
		out.bcur = { ...seg, at: from, p, h, d, ...plan() }
		return true
	}
	const same = JSON.stringify(plan(cur.c)) === JSON.stringify(cur.c ? { c: cur.c } : {})
	if (!same || !samePos(cur.p) || !sameCards(cur) || (seg.pid && seg.pid !== cur.pid) || (seg.card != null && seg.card !== cur.card)) {
		out.bcur = { ...cur, p, h, d, ...plan(cur.c), pid: seg.pid ?? cur.pid, card: seg.card ?? cur.card }
		changed = true
	}
	return changed
}

/** The host's notes: merged by id (a newer copy of a note wins — e.g. deleted), never dropped. */
function trackNotes(out: Journal, j: Journal, s: MatchState): boolean {
	if (!j.notes || !s.notes?.length) return false
	const have = new Map(j.notes.map((n) => [n.id, n]))
	let changed = false
	for (const n of s.notes) {
		const was = have.get(n.id)
		if (!was || was.text !== n.text || !!was.del !== !!n.del) { have.set(n.id, n); changed = true }
	}
	if (changed) out.notes = [...have.values()].sort((a, b) => a.at - b.at)
	return changed
}

/** Fold the latest state into the journal (pure; returns the same object when nothing changed). */
export function journalUpdate(j: Journal, s: MatchState): Journal {
	if (j.done && s.wonBy) return j
	// (a win the host undid: the game goes on, and so does its journal)
	let changed = j.done
	const out: Journal = { ...j, done: false }
	if (j.done) delete out.final
	// players + heroes (seat map is the durable owner list; names can be filled in later)
	for (const [seat, o] of Object.entries(s.seatMap ?? {})) {
		const hero = s.cards?.[o.id]?.hero ?? ''
		const was = out.players[o.id]
		// team + colour ride on the hero piece (on the board, waiting to enter, or knocked out)
		const piece = s.pieces?.[o.id] ?? s.toSpawn?.[o.id] ?? s.defeated?.[o.id]?.piece
		const team: Team = piece?.team === 'orange' || piece?.team === 'blue' ? piece.team : +seat < Math.floor(s.seats / 2) ? 'orange' : 'blue'
		const color = piece?.color ?? was?.color
		if (!was || was.hero !== hero || was.name !== o.name || was.team !== team || was.color !== color) {
			out.players = { ...out.players, [o.id]: { name: o.name, seat: +seat, hero, team, ...(color ? { color } : {}) } }
			changed = true
		}
	}
	// builds: a new step whenever a player's kept upgrades, items, ultimate or level change
	try { if (trackBuilds(out, j, s)) changed = true } catch { /* ignore */ }
	// hero and minion defeats, from the state itself (never allowed to break the rest of the journal)
	try { if (track(out, j, s)) changed = true } catch { /* ignore */ }
	try { if (trackBoard(out, j, s)) changed = true } catch { /* ignore */ }
	try { if (trackNotes(out, j, s)) changed = true } catch { /* ignore */ }
	if (!out.draft && s.draft) {
		out.draft = { picks: { ...(s.draft.picks ?? {}) }, bans: [...(s.draft.bans ?? [])], order: (s.draft.order ?? []).map((t) => ({ team: t.team, type: t.type, actor: t.actor })) }
		changed = true
	}
	// the whole log, de-duplicated by id (the shared one only keeps the last LOG_CAP lines)
	const seen = new Set(out.log.map((e) => e.id))
	const fresh = (s.log ?? []).filter((e) => !seen.has(e.id))
	if (fresh.length) { out.log = [...out.log, ...fresh]; changed = true }
	// one snapshot per turn: the current turn keeps updating until the turn moves on
	const now = snap(s)
	if (!out.cur) { out.cur = now; changed = true }
	else if (out.cur.round !== s.round || out.cur.turn !== s.turn) {
		// the finished turn: its played cards are now in turns[] (same round) — fill any the snapshot missed
		const done = { ...out.cur, cards: { ...out.cur.cards } }
		if (s.round === done.round) for (const [pid, c] of Object.entries(s.cards ?? {})) {
			const played = c.turns?.[done.turn - 1]
			if (played != null && done.cards[pid]) done.cards[pid] = { ...done.cards[pid], played }
		}
		out.turns = [...out.turns, done]; out.cur = now; changed = true
	}
	else if (JSON.stringify(out.cur.cards) !== JSON.stringify(now.cards) || out.cur.waves !== now.waves || out.cur.lane !== now.lane
		|| out.cur.life.orange !== now.life.orange || out.cur.life.blue !== now.life.blue) { out.cur = { ...now, at: out.cur.at }; changed = true }
	if (s.wonBy) {
		out.done = true
		out.final = { round: s.round, turn: s.turn, life: { ...s.life }, waves: s.waves, lane: s.lane ?? 1, wonBy: { ...s.wonBy }, cards: s.cards ?? {} }
		changed = true
	}
	if (!changed) return j
	out.lastAt = Date.now()
	return out
}

/** A real game: seen from the first turn, won, with at least two different people seated. */
export function isFullGame(j: Journal): boolean {
	// a 4★ hero still in the lab = a GM's test game: never reaches the Hall
	if (Object.values(j.players).some((p) => isLabHero(p.hero))) return false
	// …and so is a game with Lab rules (the card automation being tested)
	if (j.lab) return false
	return j.fromStart && j.done && new Set(Object.keys(j.players)).size >= 2
}

/** The row stored in `goa2_games`. */
export function gameRow(j: Journal) {
	const turns = j.cur ? [...j.turns, j.cur] : j.turns
	const f = j.final
	return {
		id: j.id,
		room: j.room,
		started_at: new Date(j.startedAt).toISOString(),
		ended_at: new Date(j.lastAt).toISOString(),
		winner: f?.wonBy.team ?? null,
		reason: f?.wonBy.reason ?? null,
		rounds: f?.round ?? null,
		players: Object.keys(j.players).length,
		data: {
			v: j.v, seats: j.seats, mapId: j.mapId, draftSystem: j.draftSystem, lifeMax: j.lifeMax, wavesMax: j.wavesMax,
			players: j.players, draft: j.draft, turns, log: j.log, final: f ?? null, ev: j.ev ?? null, evv: j.evv ?? null, builds: j.builds ?? null,
			...(j.shots ? { zones: j.zones ?? {}, pcs: j.pcs ?? {}, shots: j.bcur ? [...j.shots, j.bcur] : j.shots, notes: j.notes ?? [] } : {})
		}
	}
}

// ── browser side ────────────────────────────────────────────────────────────
const store = (): Storage | null => { try { return typeof localStorage === 'undefined' ? null : localStorage } catch { return null } }
const load = (id: string): Journal | null => { try { const raw = store()?.getItem(PREFIX + id); return raw ? (JSON.parse(raw) as Journal) : null } catch { return null } }
const save = (j: Journal) => { try { store()?.setItem(PREFIX + j.id, JSON.stringify(j)) } catch { /* full / private mode: skip */ } }
const drop = (id: string) => { try { store()?.removeItem(PREFIX + id) } catch { /* ignore */ } }

async function upload(j: Journal): Promise<boolean> {
	try {
		const { error } = await supabase.from(REC_TABLE).insert(gameRow(j))
		// 23505 = already recorded by another player's browser: that's a success too
		return !error || error.code === '23505' || /duplicate/i.test(error.message ?? '')
	} catch { return false }
}

/** One recorder per game screen: call `tick` with every state change. */
export function createRecorder(room: string, clientId: string) {
	let j: Journal | null = null
	let sending = false
	let saveTimer: ReturnType<typeof setTimeout> | null = null
	if (typeof window !== 'undefined') window.addEventListener('pagehide', () => { if (j) save(j) })
	return {
		tick(s: MatchState) {
			// never let the recorder get in the game's way: browser only, and any error is swallowed
			if (typeof window === 'undefined' || !s?.started || !room) return
			try { step(s) } catch { /* ignore */ }
		},
		/** this browser's journal of the game on screen (null before the first tick) — for the battle report */
		journal: (): Journal | null => j
	}
	function step(s: MatchState) {
		const id = gameId(room, s)
		if (!j || j.id !== id) j = load(id) ?? newJournal(room, s)
		const next = journalUpdate(j, s)
		if (next === j) return
		j = next
		saveSoon(j.done)
		if (j.done && !j.uploaded && !sending && isFullGame(j)) {
			// the host sends straight away; everyone else a little later, as a backup
			const wait = s.host === clientId ? 0 : 15000
			const mine = j
			sending = true
			setTimeout(async () => {
				const ok = await upload(mine)
				sending = false
				if (ok) { drop(mine.id); if (j?.id === mine.id) j = { ...j, uploaded: true } }
			}, wait)
		}
	}
	// a long game's journal is a few hundred KB: write it at most every couple of seconds
	function saveSoon(now: boolean) {
		if (saveTimer) clearTimeout(saveTimer)
		saveTimer = null
		if (now) { if (j) save(j); return }
		saveTimer = setTimeout(() => { saveTimer = null; if (j) save(j) }, 2000)
	}
}

/** On app start: drop stale test runs, and (re)send finished games that didn't get through. */
export function sweepJournals() {
	const st = store()
	if (!st) return
	for (let i = st.length - 1; i >= 0; i--) {
		const k = st.key(i)
		if (!k?.startsWith(PREFIX)) continue
		const j = load(k.slice(PREFIX.length))
		if (!j || ((!j.done || j.uploaded) && Date.now() - j.lastAt > MAX_AGE) || (j.done && !isFullGame(j))) st.removeItem(k)
		else if (j.done && !j.uploaded) void upload(j).then((ok) => ok && drop(j.id))
	}
}
