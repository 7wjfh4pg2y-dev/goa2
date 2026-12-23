import { describe, it, expect, vi } from 'vitest';
import { get } from 'svelte/store';

// ---- in-memory mock of the Supabase realtime channel ----
type Handler = { type: string; event: string; cb: (arg: any) => void };
const buses: Record<string, { channels: any[]; presence: Record<string, any> }> = {};
// clients whose messages vanish (a phone whose socket died in the background)
const muted = new Set<string>();

function makeChannel(topic: string, config: any) {
	const bus = (buses[topic] ??= { channels: [], presence: {} });
	const key = config?.config?.presence?.key ?? Math.random().toString(36);
	const handlers: Handler[] = [];
	const ch: any = {
		_key: key,
		on(type: string, filter: any, cb: (a: any) => void) {
			handlers.push({ type, event: filter?.event ?? 'sync', cb });
			return ch;
		},
		subscribe(cb: (status: string) => void) {
			bus.channels.push(ch);
			cb('SUBSCRIBED');
			return ch;
		},
		send(msg: any) {
			if (muted.has(key)) return Promise.resolve('ok');
			if (msg.type === 'broadcast') {
				for (const other of bus.channels) {
					if (other === ch) continue; // broadcast self:false
					for (const h of other._handlers) if (h.type === 'broadcast' && h.event === msg.event) h.cb({ payload: msg.payload });
				}
			}
			return Promise.resolve('ok');
		},
		track(meta: any) {
			bus.presence[key] = meta;
			for (const c of bus.channels) for (const h of c._handlers) if (h.type === 'presence') h.cb({});
			return Promise.resolve('ok');
		},
		untrack() { delete bus.presence[key]; return Promise.resolve('ok'); },
		presenceState() {
			const out: Record<string, any[]> = {};
			for (const k in bus.presence) out[k] = [bus.presence[k]];
			return out;
		},
		_handlers: handlers
	};
	return ch;
}

vi.mock('./supabase', () => ({
	supabase: { channel: (topic: string, config: any) => makeChannel(topic, config) }
}));

const { joinMatch, initialMatchState, nextHost, LOG_CAP, closeRoom, seatedPicks, playsIn } = await import('./match');
const { newPlayerCardState } = await import('./cards/cardstate');

describe('lobby: second player picks a colour', () => {
	it('does not kick or close the joiner', () => {
		const host = joinMatch('ROOM', { name: 'Host', color: 'spectator' }, { seed: initialMatchState({ length: 'quick', players: 4 }) });
		const joiner = joinMatch('ROOM', { name: 'P2', color: 'spectator' }, {});

		// joiner should have inherited the host's real state (seats 4), not a placeholder
		expect(get(joiner.state).seats).toBe(4);
		expect(get(joiner.state).rev).toBeGreaterThanOrEqual(0);

		// second player picks purple
		joiner.setSelf({ color: 'purple' });

		expect(get(joiner.kicked)).toBe(false);
		expect(get(joiner.state).closed).toBe(false);
		expect(get(host.state).closed).toBe(false);

		// presence should show the purple seat
		const seated = get(joiner.players).filter((p) => p.color !== 'spectator');
		expect(seated.map((p) => p.color)).toContain('purple');
	});

	it('joining an empty room code reports notFound and does not create a room', async () => {
		vi.useFakeTimers();
		const joiner = joinMatch('GHOST', { name: 'Solo', color: 'spectator' }, {});
		expect(get(joiner.notFound)).toBe(false);
		await vi.advanceTimersByTimeAsync(3000);
		expect(get(joiner.notFound)).toBe(true);
		// stayed a placeholder — no bogus room was created/promoted
		expect(get(joiner.state).rev).toBe(-1);
		vi.useRealTimers();
	});

	it('a whole table rejoining at once (nobody holds the state) learns the room is gone instead of waiting forever', async () => {
		vi.useFakeTimers();
		// two tabs refresh within a second of each other: each sees the other in presence,
		// each asks for the state, neither has any to give
		const a = joinMatch('ALLGONE', { name: 'A', color: 'spectator' }, {});
		await vi.advanceTimersByTimeAsync(500);
		const b = joinMatch('ALLGONE', { name: 'B', color: 'spectator' }, {});
		expect(get(a.players)).toHaveLength(2);
		await vi.advanceTimersByTimeAsync(4000);
		expect(get(a.notFound)).toBe(true);
		expect(get(b.notFound)).toBe(true);
		expect(get(a.state).rev).toBe(-1);
		a.leave(); b.leave();
		vi.useRealTimers();
	});

	it('a prober keeps waiting while someone who may hold the state is present — but not forever', async () => {
		vi.useFakeTimers();
		// a ghost: still in presence (the server has not noticed its socket died), never answers
		buses['match:GHOSTLY'] = { channels: [], presence: { ghost: { name: 'Ghost', color: 'teal', seat: 0 } } };
		const joiner = joinMatch('GHOSTLY', { name: 'Solo', color: 'spectator' }, {});
		await vi.advanceTimersByTimeAsync(15000);
		expect(get(joiner.notFound)).toBe(false); // still asking
		await vi.advanceTimersByTimeAsync(8000);
		expect(get(joiner.notFound)).toBe(true); // 20 s without an answer: the join ends
		joiner.leave();
		vi.useRealTimers();
	});

	it('a joiner who arrives while the host is answering still gets the state', async () => {
		vi.useFakeTimers();
		const host = joinMatch('LIVE', { name: 'Host', color: 'spectator' }, { seed: initialMatchState({ players: 4 }) });
		expect(buses['match:LIVE'].presence[host.clientId].probing).toBeUndefined(); // a holder never says probing
		const joiner = joinMatch('LIVE', { name: 'P2', color: 'spectator' }, {});
		await vi.advanceTimersByTimeAsync(1000);
		expect(get(joiner.state).rev).toBeGreaterThanOrEqual(0);
		expect(buses['match:LIVE'].presence[joiner.clientId].probing).toBeUndefined(); // and stops saying it once served
		expect(get(joiner.notFound)).toBe(false);
		host.leave(); joiner.leave();
		vi.useRealTimers();
	});

	it('kick actually targets only the named client', () => {
		const host = joinMatch('ROOM2', { name: 'Host', color: 'spectator' }, { seed: initialMatchState({ players: 4 }) });
		const joiner = joinMatch('ROOM2', { name: 'P2', color: 'spectator' }, {});
		host.kick(joiner.clientId);
		expect(get(joiner.kicked)).toBe(true);
		expect(get(host.kicked)).toBe(false);
	});
});

describe('a dropped player gets their seat back', () => {
	it('rejoining under the same name (new id, any case) hands back the seat, hero and cards', async () => {
		vi.useFakeTimers();
		const host = joinMatch('BACK', { name: 'Host', color: 'spectator' }, { seed: initialMatchState({ players: 4 }) });
		const a = joinMatch('BACK', { name: 'Avery', color: 'spectator' }, {});
		host.setSelf({ seat: 0 });
		a.setSelf({ seat: 1, color: 'teal' });
		await vi.advanceTimersByTimeAsync(500);
		const hero: any = { id: a.clientId, hex: '3_4', team: 'orange', kind: 'hero', color: 'teal' };
		host.update({
			started: true,
			seatMap: { '0': { id: host.clientId, name: 'Host' }, '1': { id: a.clientId, name: 'Avery' } },
			pieces: { [a.clientId]: hero },
			cards: { [a.clientId]: { coins: 7 } as any }
		});
		await vi.advanceTimersByTimeAsync(500);

		a.leave(); // the phone dies
		const b = joinMatch('BACK', { name: ' avery ', color: 'spectator' }, {}); // a new tab, a new id
		const grants: any[] = [];
		b.seatGranted.subscribe((g) => g && grants.push(g));
		await vi.advanceTimersByTimeAsync(1000);

		const s = get(host.state);
		expect(s.seatMap?.['1'].id).toBe(b.clientId);
		expect(s.pieces[b.clientId]).toMatchObject({ id: b.clientId, hex: '3_4' });
		expect(s.pieces[a.clientId]).toBeUndefined();
		expect((s.cards as any)[b.clientId].coins).toBe(7);
		expect(s.log.at(-1)?.text).toContain('is back in their seat');
		expect(grants).toMatchObject([{ seat: 1, color: 'teal', back: true }]);
		expect(get(b.state).seatMap?.['1'].id).toBe(b.clientId);
		host.leave(); b.leave();
		vi.useRealTimers();
	});

	it('never takes a seat whose player is still connected, or one under another name', async () => {
		vi.useFakeTimers();
		const host = joinMatch('KEEP', { name: 'Host', color: 'spectator' }, { seed: initialMatchState({ players: 4 }) });
		const a = joinMatch('KEEP', { name: 'Avery', color: 'spectator' }, {});
		a.setSelf({ seat: 1, color: 'teal' });
		await vi.advanceTimersByTimeAsync(500);
		host.update({ started: true, seatMap: { '1': { id: a.clientId, name: 'Avery' } } });
		const twin = joinMatch('KEEP', { name: 'Avery', color: 'spectator' }, {}); // same name, but Avery is still here
		const other = joinMatch('KEEP', { name: 'Harper', color: 'spectator' }, {});
		await vi.advanceTimersByTimeAsync(1000);
		expect(get(host.state).seatMap?.['1'].id).toBe(a.clientId);
		a.leave();
		other.setSelf({ ready: true }); // a presence change: Avery gone → the twin (same name) gets it, Harper never
		await vi.advanceTimersByTimeAsync(1000);
		expect(get(host.state).seatMap?.['1'].id).toBe(twin.clientId);
		host.leave(); twin.leave(); other.leave();
		vi.useRealTimers();
	});
});

describe('the host gives a seat by hand', () => {
	it('moves an away seat (hero, cards) to a watcher under any name, but never a seat someone is in', async () => {
		vi.useFakeTimers();
		const host = joinMatch('GIVE', { name: 'Host', color: 'spectator' }, { seed: initialMatchState({ players: 4 }) });
		const a = joinMatch('GIVE', { name: 'Avery', color: 'spectator' }, {});
		a.setSelf({ seat: 1, color: 'teal' });
		await vi.advanceTimersByTimeAsync(500);
		host.update({ started: true, seatMap: { '1': { id: a.clientId, name: 'Avery' } }, pieces: { [a.clientId]: { id: a.clientId, hex: '3_4', team: 'orange', kind: 'hero', color: 'teal' } as any } });
		const w = joinMatch('GIVE', { name: 'Avery (phone)', color: 'spectator' }, {});
		const grants: any[] = [];
		w.seatGranted.subscribe((g) => g && grants.push(g));
		await vi.advanceTimersByTimeAsync(500);
		expect(host.giveSeat(w.clientId, 1)).toBe(false); // Avery is still here
		expect(w.giveSeat(w.clientId, 1)).toBe(false); // only the host
		a.leave();
		w.setSelf({ ready: false });
		await vi.advanceTimersByTimeAsync(500);
		expect(host.giveSeat(w.clientId, 1)).toBe(true);
		await vi.advanceTimersByTimeAsync(500);
		const s = get(host.state);
		expect(s.seatMap?.['1']).toEqual({ id: w.clientId, name: 'Avery (phone)' });
		expect(s.pieces[w.clientId]).toMatchObject({ hex: '3_4' });
		expect(s.log.at(-1)?.text).toBe("gave Avery (phone) Avery's seat");
		expect(grants).toMatchObject([{ seat: 1, color: 'teal', back: false }]);
		host.leave(); w.leave();
		vi.useRealTimers();
	});
});

describe('the host passes the role on', () => {
	it('to someone here, who keeps it when the old host comes back', async () => {
		vi.useFakeTimers();
		const host = joinMatch('PASS', { name: 'Host', color: 'spectator' }, { seed: initialMatchState({ players: 4 }) });
		const q = joinMatch('PASS', { name: 'Quinn', color: 'spectator' }, {});
		await vi.advanceTimersByTimeAsync(500);
		expect(q.passHost(host.clientId)).toBe(false); // only the host
		expect(host.passHost('nobody')).toBe(false);
		expect(host.passHost(q.clientId)).toBe(true);
		await vi.advanceTimersByTimeAsync(500);
		expect(get(host.state).host).toBe(q.clientId);
		expect(get(q.state).host).toBe(q.clientId);
		expect(get(q.state).log.at(-1)?.text).toBe('made Quinn the host');
		await vi.advanceTimersByTimeAsync(10000); // the old creator never reclaims it
		expect(get(q.state).host).toBe(q.clientId);
		expect(host.passHost(q.clientId)).toBe(false);
		host.leave(); q.leave();
		vi.useRealTimers();
	});
});

describe('nudges', () => {
	it('land on the target, then the target is safe for 10 s and the sender waits 15 s', async () => {
		vi.useFakeTimers();
		const a = joinMatch('NUDG', { name: 'Zara', color: 'spectator' }, { seed: initialMatchState({ players: 4 }) });
		const b = joinMatch('NUDG', { name: 'Mo', color: 'spectator' }, {});
		const c = joinMatch('NUDG', { name: 'Sam', color: 'spectator' }, {});
		await vi.advanceTimersByTimeAsync(500);
		const got: unknown[] = [];
		b.nudged.subscribe((n) => n && got.push(n));
		expect(a.nudge(b.clientId)).toBe(true);
		await vi.advanceTimersByTimeAsync(200);
		expect(got).toMatchObject([{ from: a.clientId, to: b.clientId }]);
		expect(a.nudge(c.clientId)).toBe(false); // A waits 15 s
		expect(c.nudge(b.clientId)).toBe(false); // B is safe for 10 s
		await vi.advanceTimersByTimeAsync(10_000);
		expect(c.nudge(b.clientId)).toBe(true);
		await vi.advanceTimersByTimeAsync(200);
		expect(got).toHaveLength(2);
		a.leave(); b.leave(); c.leave();
		vi.useRealTimers();
	});
});

describe('GM tools: close a room', () => {
	it('closes a live room for everyone in it', async () => {
		vi.useFakeTimers();
		const host = joinMatch('SHUT', { name: 'Host', color: 'spectator' }, { seed: initialMatchState({ players: 4 }) });
		const done = closeRoom('SHUT');
		await vi.advanceTimersByTimeAsync(2000);
		expect(await done).toBe('closed');
		expect(get(host.state).closed).toBe(true);
		host.leave();
		vi.useRealTimers();
	});
	it('says empty when nobody holds the room', async () => {
		vi.useFakeTimers();
		const done = closeRoom('NOBODY');
		await vi.advanceTimersByTimeAsync(5000);
		expect(await done).toBe('empty');
		vi.useRealTimers();
	});
});

describe('host hand-over', () => {
	const p = (id: string, seat: number) => ({ id, name: id, color: 'red', ready: false, seat });

	it('picks the next seated player after the old host, wrapping round the table', () => {
		const s = { ...initialMatchState({ players: 4 }), host: 'h', seatMap: { '1': { id: 'h', name: 'H' } } };
		expect(nextHost(s, [p('a', 0), p('b', 2), p('c', 3)], 'h')).toBe('b');
		expect(nextHost(s, [p('a', 0)], 'h')).toBe('a'); // wraps
		expect(nextHost(s, [p('z', -1), p('y', -1)], 'h')).toBe('y'); // nobody seated → first spectator by id
		expect(nextHost(s, [], 'h')).toBe(null);
	});

	it('hands host over only after the grace period, to exactly one player', async () => {
		vi.useFakeTimers();
		const host = joinMatch('ROOMH', { name: 'Host', color: 'spectator' }, { seed: initialMatchState({ players: 4 }) });
		const a = joinMatch('ROOMH', { name: 'A', color: 'spectator' }, {});
		const b = joinMatch('ROOMH', { name: 'B', color: 'spectator' }, {});
		a.setSelf({ seat: 2 });
		b.setSelf({ seat: 1 });
		await vi.advanceTimersByTimeAsync(1000);
		expect(get(a.state).host).toBe(host.clientId);

		host.leave();
		a.setSelf({ ready: true }); // a presence update so everyone sees the host gone
		await vi.advanceTimersByTimeAsync(5000);
		expect(get(a.state).host).toBe(host.clientId); // still inside the grace period (a refresh would come back)

		await vi.advanceTimersByTimeAsync(12000);
		expect(get(b.state).host).toBe(b.clientId); // seat 1 is next round the table
		expect(get(a.state).host).toBe(b.clientId);
		expect(get(b.state).log.at(-1)?.text).toContain('is now the host');
		vi.useRealTimers();
	});

	it('a ping reaches everyone, one per player, and fades', async () => {
		vi.useFakeTimers();
		const host = joinMatch('ROOMP', { name: 'Host', color: 'teal' }, { seed: initialMatchState({ players: 2 }) });
		const a = joinMatch('ROOMP', { name: 'A', color: 'pink' }, {});
		await vi.advanceTimersByTimeAsync(1000);
		host.ping('3_4');
		expect(get(a.pings)).toMatchObject([{ by: host.clientId, hex: '3_4', color: 'teal' }]);
		expect(get(host.pings)).toHaveLength(1);
		host.ping('5_5'); // too soon: ignored (rate limit)
		await vi.advanceTimersByTimeAsync(700);
		host.ping('6_6'); // replaces the host's earlier ping
		expect(get(a.pings).map((p) => p.hex)).toEqual(['6_6']);
		await vi.advanceTimersByTimeAsync(4000);
		expect(get(a.pings)).toEqual([]);
		vi.useRealTimers();
	});

	it('a stale snapshot can never undo a hand-over, and the creator takes the role back', async () => {
		vi.useFakeTimers();
		const host = joinMatch('ROOMR', { name: 'Host', color: 'spectator' }, { seed: initialMatchState({ players: 4 }) });
		const a = joinMatch('ROOMR', { name: 'A', color: 'spectator' }, {});
		const b = joinMatch('ROOMR', { name: 'B', color: 'spectator' }, {});
		a.setSelf({ seat: 2 });
		b.setSelf({ seat: 1 });
		await vi.advanceTimersByTimeAsync(1000);
		const bus = buses['match:ROOMR'];
		// the creator's presence drops (a throttled background tab) — but they're still connected
		delete bus.presence[host.clientId];
		a.setSelf({ ready: true });
		await vi.advanceTimersByTimeAsync(16000);
		expect(get(a.state).host).toBe(b.clientId);
		expect(get(a.state).hostEpoch).toBe(1);

		// someone who hadn't seen the hand-over yet sends a newer snapshot with the OLD host in it
		const stale = { ...get(a.state), host: host.clientId, hostEpoch: 0, rev: get(a.state).rev + 5, updatedAt: Date.now() + 1, updatedBy: 'zz' };
		bus.channels[0].send({ type: 'broadcast', event: 'state', payload: stale });
		expect(get(a.state).rev).toBe(stale.rev); // the rest of the snapshot is taken…
		expect(get(a.state).host).toBe(b.clientId); // …but not the stale host

		// the creator's tab wakes up again: they take the role back
		host.setSelf({ ready: false });
		await vi.advanceTimersByTimeAsync(6000);
		expect(get(a.state).host).toBe(host.clientId);
		expect(get(b.state).host).toBe(host.clientId);
		expect(get(host.state).log.at(-1)?.text).toContain('is the host again');
		vi.useRealTimers();
	});

	it('Undo keeps working once the log is full (it is capped at LOG_CAP lines)', () => {
		const host = joinMatch('ROOMU', { name: 'Host', color: 'spectator' }, { seed: initialMatchState({ players: 4 }) });
		host.update({ started: true, round: 3, turn: 2 });
		for (let i = 0; i < LOG_CAP + 5; i++) host.act(`line ${i}`, { waves: 5 });
		expect(get(host.state).log).toHaveLength(LOG_CAP);
		host.act('pushed the lane', { waves: 4 });
		expect(get(host.canUndo)).toBe(true);
		host.undo();
		expect(get(host.state).waves).toBe(5);
		expect(get(host.state).log.at(-1)?.text).toBe(`line ${LOG_CAP + 4}`);
		// a new turn starts a fresh history
		host.act('next turn', { turn: 3 });
		expect(get(host.canUndo)).toBe(false);
	});
});

describe('card requests survive a dead connection', () => {
	it('a request that never reached the host is sent again, applied once, and nothing more is sent once it is', async () => {
		vi.useFakeTimers();
		const host = joinMatch('LOSSY', { name: 'Zara', color: 'spectator' }, { seed: initialMatchState({ players: 4 }) });
		const phone = joinMatch('LOSSY', { name: 'Mo', color: 'spectator' }, {});
		host.update({ cards: { [phone.clientId]: newPlayerCardState('arien') } });
		const coins = () => get(host.state).cards![phone.clientId].coins;
		let sent = 0;
		const ch = buses['match:LOSSY'].channels.find((c: any) => c._key === phone.clientId);
		const send = ch.send;
		ch.send = (msg: any) => { if (msg.event === 'cardreq') sent++; return send(msg); };

		muted.add(phone.clientId);
		phone.cardAction({ kind: 'coins', pid: phone.clientId, delta: 2 });
		await vi.advanceTimersByTimeAsync(200);
		expect(coins()).toBe(0); // lost
		muted.delete(phone.clientId);
		await vi.advanceTimersByTimeAsync(1600);
		expect(coins()).toBe(2); // the retry landed
		await vi.advanceTimersByTimeAsync(400);
		const after = sent;
		await vi.advanceTimersByTimeAsync(6000);
		expect(coins()).toBe(2); // never twice
		expect(sent).toBe(after); // the host's snapshot said it was handled: no more retries
		host.leave(); phone.leave();
		vi.useRealTimers();
	});

	it('keeps the order: an older lost request goes out again before a newer one, and repeats are dropped', async () => {
		vi.useFakeTimers();
		const host = joinMatch('ORDER', { name: 'Priya', color: 'spectator' }, { seed: initialMatchState({ players: 4 }) });
		const phone = joinMatch('ORDER', { name: 'Sam', color: 'spectator' }, {});
		host.update({ cards: { [phone.clientId]: newPlayerCardState('brogan') } });
		const coins = () => get(host.state).cards![phone.clientId].coins;
		muted.add(phone.clientId);
		phone.cardAction({ kind: 'coins', pid: phone.clientId, delta: 1 });
		muted.delete(phone.clientId);
		phone.cardAction({ kind: 'coins', pid: phone.clientId, delta: 5 }); // the +1 rides along first
		expect(coins()).toBe(6);
		// the same request arriving twice (a retry crossing the host's answer) counts once
		const ch = buses['match:ORDER'].channels.find((c: any) => c._key === phone.clientId);
		const seq = Date.now() + 10_000_000;
		ch.send({ type: 'broadcast', event: 'cardreq', payload: { kind: 'coins', pid: phone.clientId, delta: 3, from: phone.clientId, seq } });
		ch.send({ type: 'broadcast', event: 'cardreq', payload: { kind: 'coins', pid: phone.clientId, delta: 3, from: phone.clientId, seq } });
		expect(coins()).toBe(9);
		// …and an Undo on the host can't let it in again
		host.undo();
		ch.send({ type: 'broadcast', event: 'cardreq', payload: { kind: 'coins', pid: phone.clientId, delta: 3, from: phone.clientId, seq } });
		expect(coins()).toBe(6);
		host.leave(); phone.leave();
		vi.useRealTimers();
	});
});

describe('watchers only watch', () => {
	it('a watcher\'s draft pick never becomes a deck, and only players (or the host) play', () => {
		const players = [
			{ id: 'a', name: 'Zara', color: 'teal', ready: true, seat: 0 },
			{ id: 'b', name: 'Mo', color: 'rose', ready: true, seat: 1 },
			{ id: 'w', name: 'Quinn', color: 'spectator', ready: false, seat: -1 }
		];
		const s = { ...initialMatchState({ players: 2 }), draft: { picks: { a: 'arien', b: 'brogan', w: 'wasp' } } as any };
		expect(seatedPicks(s, players)).toEqual({ a: 'arien', b: 'brogan' });
		expect(playsIn(s, players, 'a')).toBe(true);
		expect(playsIn(s, players, 'w')).toBe(false);
		// a watcher handed a seat mid-game plays from then on (their seat / deck is theirs)
		expect(playsIn({ ...s, seatMap: { '0': { id: 'w', name: 'Quinn' } } }, players, 'w')).toBe(true);
	});

	it('the host refuses card requests from a watcher', async () => {
		vi.useFakeTimers();
		const host = joinMatch('WATCH', { name: 'Avery', color: 'spectator' }, { seed: initialMatchState({ players: 4 }) });
		const player = joinMatch('WATCH', { name: 'Harper', color: 'spectator' }, {});
		player.setSelf({ seat: 0, color: 'teal' });
		const watcher = joinMatch('WATCH', { name: 'Sam', color: 'spectator' }, {});
		await vi.advanceTimersByTimeAsync(500);
		host.update({ cards: { [player.clientId]: newPlayerCardState('arien') } });
		const coins = () => get(host.state).cards![player.clientId].coins;
		watcher.cardAction({ kind: 'coins', pid: player.clientId, delta: 3 });
		await vi.advanceTimersByTimeAsync(500);
		expect(coins()).toBe(0);
		player.cardAction({ kind: 'coins', pid: player.clientId, delta: 1 });
		await vi.advanceTimersByTimeAsync(500);
		expect(coins()).toBe(1);
		host.leave(); player.leave(); watcher.leave();
		vi.useRealTimers();
	});
});

describe('coming back in the middle of a turn', () => {
	// three at the table; Quinn (seat 2) drops before playing a card
	async function table(room: string) {
		vi.useFakeTimers();
		const host = joinMatch(room, { name: 'Host', color: 'spectator' }, { seed: initialMatchState({ players: 4 }) });
		const a = joinMatch(room, { name: 'Avery', color: 'spectator' }, {});
		const q = joinMatch(room, { name: 'Quinn', color: 'spectator' }, {});
		host.setSelf({ seat: 0 }); a.setSelf({ seat: 1 }); q.setSelf({ seat: 2 });
		await vi.advanceTimersByTimeAsync(500);
		host.update({
			started: true,
			seatMap: { '0': { id: host.clientId, name: 'Host' }, '1': { id: a.clientId, name: 'Avery' }, '2': { id: q.clientId, name: 'Quinn' } },
			cards: { [host.clientId]: newPlayerCardState('arien'), [a.clientId]: newPlayerCardState('brogan'), [q.clientId]: newPlayerCardState('wasp') }
		});
		await vi.advanceTimersByTimeAsync(500);
		const leave = async () => { q.leave(); a.setSelf({ ready: true }); await vi.advanceTimersByTimeAsync(1000); };
		const back = async () => {
			const n = joinMatch(room, { name: 'Quinn', color: 'spectator' }, {});
			n.seatGranted.subscribe((g: any) => g && n.setSelf({ seat: g.seat }));
			await vi.advanceTimersByTimeAsync(1000);
			return n;
		};
		const play = (s: any) => s.cardAction({ kind: 'commit', pid: s.clientId, idx: get(host.state).cards![s.clientId].hand[0] });
		return { host, a, q, leave, back, play };
	}

	it("the host's quiet coin fix reaches everyone, is never logged, survives Undo, and is the host's alone", async () => {
		const { host, a, q } = await table('PURSE');
		const coins = (s: any) => get(s.state as typeof host.state).cards![a.clientId].coins;
		const lines = (s: any) => get(s.state as typeof host.state).log.map((e) => e.text);
		host.cardAction({ kind: 'coins', pid: q.clientId, delta: 2 }); // an ordinary, logged move
		await vi.advanceTimersByTimeAsync(500);
		const start = coins(host), before = lines(host);
		host.cardAction({ kind: 'hostCoins', pid: host.clientId, target: a.clientId, delta: 3 });
		host.cardAction({ kind: 'hostCoins', pid: host.clientId, target: a.clientId, delta: -1 });
		await vi.advanceTimersByTimeAsync(500);
		for (const s of [host, a, q]) { expect(coins(s)).toBe(start + 2); expect(lines(s)).toEqual(before); }
		host.undo(); // takes back the logged move, not the fix
		await vi.advanceTimersByTimeAsync(500);
		expect(get(host.state).cards![q.clientId].coins).toBe(0);
		expect(coins(a)).toBe(start + 2);
		a.cardAction({ kind: 'hostCoins', pid: a.clientId, target: a.clientId, delta: 5 });
		host.cardAction({ kind: 'hostCoins', pid: host.clientId, target: a.clientId, delta: -99 }); // never below 0
		await vi.advanceTimersByTimeAsync(500);
		expect(coins(host)).toBe(0);
		expect(lines(host).length).toBeLessThan(before.length + 1);
		for (const s of [host, a, q]) s.leave();
	});

	it('a live effect, a Time Warp on them and their forfeit vote follow the player who comes back', async () => {
		const { host, a, q, leave, back } = await table('FOLLOW');
		host.update({
			effects: [{ id: 'fx1', pid: q.clientId, hero: 'wasp', idx: 0, name: 'X', dur: 'round', round: 1, turn: 1, endRound: 1, endTurn: 4 }],
			power: { [a.clientId]: { warp: { key: '1-1', at: 0, target: q.clientId } } } as any,
			forfeit: { team: 'blue', votes: [q.clientId], by: q.clientId, at: Date.now() }
		});
		await vi.advanceTimersByTimeAsync(500);
		await leave();
		const n = await back();
		expect(n.clientId).not.toBe(q.clientId);
		for (const x of [host, a, n]) {
			const s = get(x.state);
			expect(s.effects!.map((e) => e.pid)).toEqual([n.clientId]);
			expect(s.power![a.clientId].warp!.target).toBe(n.clientId);
			expect(s.forfeit).toMatchObject({ votes: [n.clientId], by: n.clientId });
		}
		n.cardAction({ kind: 'coins', pid: n.clientId, delta: 1 }); // …and their next move counts
		await vi.advanceTimersByTimeAsync(500);
		expect(get(host.state).cards![n.clientId].coins).toBe(1);
	});

	it('after the reveal the cards stay up; the player who came back sits the turn out and plays the next', async () => {
		const { host, a, leave, back, play } = await table('UP');
		await leave();
		play(host); play(a);
		await vi.advanceTimersByTimeAsync(8000);
		const up = get(host.state).revealAt;
		expect(up).toBeLessThan(Date.now());
		const n = await back();
		play(n); // too late for this turn
		host.cardAction({ kind: 'coins', pid: host.clientId, delta: 1 });
		a.cardAction({ kind: 'uncommit', pid: a.clientId }); // …and nobody takes a revealed card back
		await vi.advanceTimersByTimeAsync(1000);
		const s = get(host.state);
		expect(s.revealAt).toBe(up);
		expect(s.cards![host.clientId].coins).toBe(1);
		expect(s.cards![a.clientId].pending).not.toBeNull();
		expect(s.cards![n.clientId].pending).toBeNull();
		host.cardAction({ kind: 'advance', pid: host.clientId });
		await vi.advanceTimersByTimeAsync(500);
		expect(get(host.state)).toMatchObject({ turn: 2, revealAt: null });
		play(host); play(a); play(n);
		await vi.advanceTimersByTimeAsync(500);
		expect(get(host.state).cards![n.clientId].pending).not.toBeNull();
		expect(get(host.state).revealAt).toBeGreaterThan(Date.now());
		host.leave(); a.leave(); n.leave(); vi.useRealTimers();
	});

	it('during the 3-2-1 the count stops, and starts again once their card is down', async () => {
		const { host, a, leave, back, play } = await table('COUNT');
		await leave();
		play(host); play(a);
		await vi.advanceTimersByTimeAsync(300);
		expect(get(host.state).revealAt).toBeGreaterThan(Date.now());
		const n = await back();
		expect(get(host.state).revealAt).toBeNull();
		play(n);
		await vi.advanceTimersByTimeAsync(300);
		expect(get(host.state).revealAt).toBeGreaterThan(Date.now());
		host.leave(); a.leave(); n.leave(); vi.useRealTimers();
	});

	it('Undo steps back over game moves but never takes the seat away again', async () => {
		const { host, a, q, leave, back } = await table('UNDO');
		host.act('moved something', { tieBreaker: 'orange' });
		host.act('moved it again', { tieBreaker: 'blue' });
		await leave();
		const n = await back();
		expect(get(host.state).seatMap?.['2'].id).toBe(n.clientId);
		host.undo();
		await vi.advanceTimersByTimeAsync(1000);
		const s = get(host.state);
		expect(s.tieBreaker).toBe('orange'); // the last MOVE went
		expect(s.seatMap?.['2'].id).toBe(n.clientId);
		expect(s.cards?.[n.clientId]?.hero).toBe('wasp');
		expect(s.cards?.[q.clientId]).toBeUndefined();
		host.leave(); a.leave(); n.leave(); vi.useRealTimers();
	});
});
