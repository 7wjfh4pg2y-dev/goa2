<script lang="ts" context="module">
	import { combRows } from './draftComb';
	import type { DraftSystem, Team } from '$lib/match';
	// The hero-draft splash: ONE ceremony per draft system, made from the game's own art (2026-10-22, second
	// round — the first three looks were generic emblems + chips):
	//   All Pick     = THE MUSTER  — every hero's symbol drops onto a honeycomb of board hexes, rippling out from the middle
	//   All Random   = THE DEAL    — a deck with the GoA crest on its backs is riffled; each card dealt to a dseat lands
	//                                as that hero's real card back, then they turn up
	//   Single Draft = THREE FATES — three cards rise into your hand and turn over: your three heroes, yours alone
	//   Pick & Ban   = THE BAN     — a frieze of hero paintings; one per team steps forward, a ban sign stamps it grey,
	//                                '<Team> ban' under it (the team without the coin first)
	// Mounting plays it once (after the art has loaded, ≤ 1.2 s), then it fades and removes itself.
	export const DRAFT_SPLASH_MS: Record<DraftSystem, number> = { 'all-pick': 4800, 'all-random': 6000, 'single-draft': 5400, 'pick-ban': 5400 };
	export const DRAFT_TITLES: Record<DraftSystem, string> = { 'all-pick': 'All Pick', 'all-random': 'All Random', 'single-draft': 'Single Draft', 'pick-ban': 'Pick & Ban' };
</script>

<script lang="ts">
	import { onDestroy, onMount } from 'svelte';
	import { HEROES, heroById, heroLogo, heroSplash, splashFace } from '$lib/heroes';
	import { teamName } from '$lib/teams';
	import CardBack from '$lib/cards/CardBack.svelte';
	import crest from '$lib/images/goa-crest.webp';

	export let system: DraftSystem = 'all-pick';
	export let seats = 4; // 4 or 6
	export let coin: Team = 'orange'; // the team holding the tie-breaker
	export let myTeam: Team | null = null; // viewer-relative: the enemy on the left (top on phones)
	export let mobile = false;
	/** the room's hero pool (All Pick's honeycomb, Pick & Ban's frieze); empty = every hero */
	export let pool: string[] = [];
	/** Single Draft: the viewer's three dealt heroes (fewer = a watcher: the cards stay face down) */
	export let offer: string[] = [];
	/** All Random: the heroes dealt to each team, in dseat order; empty = made up (demo) */
	export let dealt: Partial<Record<Team, string[]>> = {};
	export let onDone: (() => void) | null = null;

	// everything below is fixed once per run (a reactive pick would re-deal on every prop change)
	const shuffle = <T,>(a: T[]) => { const b = [...a]; for (let i = b.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [b[i], b[j]] = [b[j], b[i]]; } return b; };
	const mixed = shuffle((pool.length ? pool : HEROES.map((h) => h.id)).filter((id) => heroById(id)));
	const left: Team = myTeam === 'orange' ? 'blue' : 'orange';
	const right: Team = left === 'orange' ? 'blue' : 'orange';
	const other: Team = coin === 'orange' ? 'blue' : 'orange'; // turn-based drafts: this team picks (and bans) first
	const ph = mobile;
	const half = seats / 2;

	const face = (id: string) => { const [x, y] = splashFace(id); return `${(x * 100).toFixed(1)}% ${(y * 100).toFixed(1)}%`; };
	const nm = (id: string) => heroById(id)?.name ?? '';

	// ── All Pick: the honeycomb — a symmetric shape per pool size (draftComb.ts: the flower for 7, the crystal for 15,
	// the diamond for 25, the round shield for 32, …), every row centred on the honeycomb; the hexes shrink to fit a
	// big shape. They land in rings from the middle out, so mirrored hexes land together. ──
	const HG = 6;
	// every system draws its picture in a box of ONE fixed height with the heading right under it, so the title sits in
	// the same place whatever the system or pool size (2026-12-22, the user)
	const ART = ph ? 1040 : 500;
	const shape = system === 'all-pick' ? combRows(mixed.length, ph) : [];
	const HW = (() => {
		if (!shape.length) return 88;
		const wide = Math.max(...shape), rows = shape.length;
		const maxW = ph ? 660 : 960, maxH = ART - 10; // design px the shape may take
		// width: wide × (hw + gap) ≤ maxW · height: (rows − 1) × (0.866 hw + gap) + 1.155 hw ≤ maxH
		const byW = maxW / wide - HG, byH = (maxH - (rows - 1) * HG) / ((rows - 1) * 0.866 + 1.155);
		return Math.min(ph ? 104 : 92, byW, byH);
	})();
	const HH = HW * 1.1547;
	const tiles = (() => {
		if (system !== 'all-pick') return [];
		const pitchY = HH * 0.75 + HG, out: { id: string; x: number; y: number; d: number }[] = [];
		let i = 0;
		shape.forEach((n, r) => {
			for (let c = 0; c < n; c++, i++) {
				const x = (c - (n - 1) / 2) * (HW + HG), y = (r - (shape.length - 1) / 2) * pitchY;
				out.push({ id: mixed[i], x, y, d: Math.round(Math.hypot(x, y) / (HW + HG) * 2) / 2 });
			}
		});
		return out;
	})();
	const combH = tiles.length ? Math.max(...tiles.map((t) => t.y)) * 2 + HH : 0;

	// ── All Random: seats (desktop: enemy left / yours right, from the middle out; phone: enemy row on top),
	// the deck in the gap between the teams; dealt alternately enemy, yours, enemy … ──
	const CW = ph ? 180 : 128, CH = CW / 0.716, CG = 14, MID = 72;
	let teamN: Record<Team, number> = { orange: half, blue: half };
	const deals = (() => {
		if (system !== 'all-random') return [];
		const byTeam: Record<Team, string[]> = dealt.orange?.length || dealt.blue?.length
			? { orange: dealt.orange ?? [], blue: dealt.blue ?? [] }
			: { orange: mixed.slice(0, half), blue: mixed.slice(half, seats) };
		const out: { id: string; team: Team; x: number; y: number; k: number }[] = [];
		for (const [t, side] of [[left, -1], [right, 1]] as [Team, number][])
			byTeam[t].forEach((id, j) => out.push({
				id, team: t, k: j * 2 + (side < 0 ? 0 : 1),
				x: ph ? (j - (byTeam[t].length - 1) / 2) * (CW + CG) : side * (MID + CW / 2 + j * (CW + CG)),
				y: ph ? side * (CH / 2 + 92) : 0
			}));
		teamN = { orange: byTeam.orange.length, blue: byTeam.blue.length };
		return out;
	})();
	const deck = { x: 0, y: 0 };
	const deckW = ph ? 110 : 112;
	const teamW = (t: Team) => teamN[t] * (CW + CG) - CG;

	// ── Single Draft: the fan ──
	const FW = ph ? 212 : 210, FH = FW / 0.716;
	const watcher = system === 'single-draft' && offer.length < 3;
	const fan = system === 'single-draft' ? [0, 1, 2].map((k) => ({ k, id: offer[k] ?? '', x: (k - 1) * (FW + (ph ? 8 : 22)), y: k === 1 ? 0 : 16, r: (k - 1) * 7 })) : [];

	// ── Pick & Ban: the frieze; the left team bans the second slice, the right team the second-last ──
	const SN = ph ? 5 : 7, SW = ph ? 112 : 116, SH = ph ? 380 : 330;
	const slices = system === 'pick-ban' ? mixed.slice(0, SN).map((id, i) => ({ id, i })) : [];
	const cut = (i: number): Team | null => (i === 1 ? left : i === SN - 2 ? right : null);
	const cutAt = (t: Team) => (t === other ? 1.4 : 2.3); // seconds: the team without the coin bans first

	// wait for the art (≤ 1.2 s) so nothing slams in blank, then play; fade out at the end
	let go = false, out = false, alive = true;
	const timers: ReturnType<typeof setTimeout>[] = [];
	function urls(): string[] {
		if (system === 'all-pick') return tiles.map((t) => heroLogo(t.id));
		if (system === 'all-random') return deals.flatMap((d) => [heroSplash(d.id), heroLogo(d.id)]);
		if (system === 'single-draft') return offer.map(heroSplash);
		return slices.map((s) => heroSplash(s.id));
	}
	onMount(() => {
		const load = (u: string) => new Promise<void>((res) => {
			const im = new Image();
			im.onload = () => (im.decode ? im.decode().catch(() => {}).then(() => res()) : res());
			im.onerror = () => res();
			im.src = u;
		});
		Promise.race([Promise.all(urls().filter(Boolean).map(load)), new Promise((r) => setTimeout(r, 1200))]).then(() => {
			if (!alive) return;
			go = true;
			const ms = DRAFT_SPLASH_MS[system];
			timers.push(setTimeout(() => (out = true), ms - 500));
			timers.push(setTimeout(() => { alive = false; onDone?.(); }, ms));
		});
	});
	onDestroy(() => { alive = false; timers.forEach(clearTimeout); });
</script>

{#snippet heading(line: 'first' | 'swap' | 'pool' | 'mine')}
	<div class="head">
		<span class="kick">Hero draft</span>
		<span class="ttl">{DRAFT_TITLES[system]}</span>
		<span class="drule"></span>
		<span class="line">
			{#if line === 'pool'}<span class="nb">Every hero in the pool</span> <i>·</i> <span class="nb">everyone picks at once</span>
			{:else if line === 'swap'}<span class="nb">One hero dealt to each</span> <i>·</i> <span class="nb">teammates may trade</span>
			{:else if line === 'mine'}<span class="nb">{watcher ? 'Three heroes for each player' : 'Dealt to you alone'}</span> <i>·</i> <span class="nb"><b class="t-{other}">the {teamName(other)}</b> pick first</span>
			{:else}<span class="nb">Each team bans one hero</span> <i>·</i> <span class="nb"><b class="t-{other}">the {teamName(other)}</b> ban first</span> <i>·</i> <span class="nb">then the picks</span>{/if}
		</span>
	</div>
{/snippet}

{#if alive}
	<div class="ds {system}" class:ph class:go class:out role="status" aria-live="polite" aria-label="Hero draft: {DRAFT_TITLES[system]}"
		style="--l:var(--{left}); --r:var(--{right})">
		<span class="veil"></span>
		<span class="edge el"></span><span class="edge er"></span>

		{#if system === 'all-pick'}
			<div class="stage">
				<div class="art" style="height:calc(var(--u) * {ART})">
				<div class="comb" style="--hw:{HW}; --hh:{HH}; height:calc(var(--u) * {combH})">
					<span class="ripple"></span>
					{#each tiles as t (t.id)}
						<span class="tile" style="--x:{t.x}; --y:{t.y}; --d:{t.d.toFixed(2)}">
							<span class="bob">
								<svg viewBox="0 0 100 115.47" aria-hidden="true"><path d="M50 2.5L97.5 29.9V85.6L50 113 2.5 85.6V29.9z" class="hexf" /><path d="M50 9L91.5 33V82.5L50 106.5 8.5 82.5V33z" class="hexi" /></svg>
								<img src={heroLogo(t.id)} alt="" />
							</span>
						</span>
					{/each}
				</div>
				</div>
				{@render heading('pool')}
			</div>

		{:else if system === 'all-random'}
			<div class="stage">
				<div class="art" style="height:calc(var(--u) * {ART})">
				<div class="table" style="height:calc(var(--u) * {ph ? CH * 2 + 300 : CH + 90})">
					<div class="deck" style="--x:{deck.x}; --y:{deck.y}; width:calc(var(--u) * {deckW})">
						<span class="dk">
							{#each Array(8) as _, k (k)}
								<span class="rf" style="--k:{k}; --s:{k % 2 ? 1 : -1}"><CardBack blank /><img class="crest" src={crest} alt="" /></span>
							{/each}
						</span>
					</div>
					{#each deals as s (s.k)}
						<div class="dseat t-{s.team}" style="--x:{s.x}; --y:{s.y}; --k:{s.k}; --dx:{deck.x - s.x}; --dy:{deck.y - s.y}; --sp:{s.team === left ? -1 : 1}; width:calc(var(--u) * {CW})">
							<span class="flip">
								<span class="back"><CardBack hero={s.id} /></span>
								<span class="front">
									<img src={heroSplash(s.id)} alt="" style="object-position:{face(s.id)}" />
									<span class="plate" class:long={nm(s.id).length > 9}>{nm(s.id)}</span>
									<span class="glint"></span>
								</span>
							</span>
						</div>
					{/each}
					{#each [left, right] as t (t)}
						<span class="tname t-{t}" style="--tx:{ph ? 0 : (t === left ? -1 : 1) * (MID + teamW(t) / 2)}; --ty:{ph ? (t === left ? -1 : 1) * (CH + 134) : CH / 2 + 34}">{teamName(t)}</span>
					{/each}
				</div>
				</div>
				{@render heading('swap')}
			</div>

		{:else if system === 'single-draft'}
			<div class="stage">
				<div class="art" style="height:calc(var(--u) * {ART})">
				<div class="hand" style="height:calc(var(--u) * {FH + 40})">
					{#each fan as c (c.k)}
						<div class="fc" style="--x:{c.x}; --y:{c.y}; --r:{c.r}; --k:{c.k}; width:calc(var(--u) * {FW})">
							<span class="flip" class:still={watcher}>
								<span class="back"><CardBack hero={watcher ? '' : c.id} /></span>
								{#if !watcher}
									<span class="front">
										<img src={heroSplash(c.id)} alt="" style="object-position:{face(c.id)}" />
										<span class="plate"><b>{nm(c.id)}</b><small>{heroById(c.id)?.title ?? ''}</small></span>
										<span class="glint"></span>
									</span>
								{/if}
							</span>
						</div>
					{/each}
				</div>
				</div>
				{@render heading('mine')}
			</div>

		{:else}
			<div class="stage">
				<div class="art" style="height:calc(var(--u) * {ART})">
				<div class="frieze" style="height:calc(var(--u) * {SH + 90})">
					{#each slices as s (s.id)}
						{@const t = cut(s.i)}
						<div class="sl" class:cut={t} style="--i:{s.i}; --n:{SN}; --at:{t ? cutAt(t) : 0}s; --c:var(--{t ?? 'orange'}-hi); width:calc(var(--u) * {SW}); height:calc(var(--u) * {SH})">
							<span class="sin">
								<span class="whole">
									{#if t}<img class="grey" src={heroSplash(s.id)} alt="" style="object-position:{face(s.id)}" />{/if}
									<img class="col" src={heroSplash(s.id)} alt="" style="object-position:{face(s.id)}" />
								</span>
								{#if t}
									<span class="stamp"><svg viewBox="0 0 100 100" aria-hidden="true"><circle cx="50" cy="50" r="38" /><path d="M23 23L77 77" /></svg></span>
									<span class="cap t-{t}">{teamName(t)} ban</span>
								{/if}
							</span>
						</div>
					{/each}
				</div>
				</div>
				{@render heading('first')}
			</div>
		{/if}
	</div>
{/if}

<style>
	/* sizes in --u (one design px); only transform / opacity animate, and only once .go is set */
	.ds { --orange: #ef7d22; --blue: #2f7fe6; --orange-hi: #ffb878; --blue-hi: #8fc0ff; --brass: #d8b36a; --brass-hi: #f4dfa8; --ink: #f4efe3;
		--u: clamp(.42px, min(calc(100vw / 1150), calc(100dvh / 800)), 1.4px);
		position: fixed; inset: 0; z-index: 90; display: grid; place-items: center; pointer-events: none; overflow: hidden; color: var(--ink);
		opacity: 1; transition: opacity .5s ease; }
	.ds.ph { --u: clamp(.3px, min(calc(100vw / 760), calc(100dvh / 1120)), 1px); }
	.ds.out { opacity: 0; }
	.ds:not(.go) .stage, .ds:not(.go) .edge { visibility: hidden; }
	.veil { position: absolute; inset: 0; background: radial-gradient(120% 90% at 50% 46%, #061424, #02070e); } /* opaque: the draft screen behind used to show through */
	.go .veil { animation: fadein .35s ease both; }
	.edge { position: absolute; top: 0; bottom: 0; width: 34%; opacity: 0; }
	.el { left: 0; background: linear-gradient(90deg, color-mix(in srgb, var(--l) 30%, transparent), transparent); }
	.er { right: 0; background: linear-gradient(270deg, color-mix(in srgb, var(--r) 30%, transparent), transparent); }
	.ph .edge { left: 0; right: 0; width: auto; height: 28%; }
	.ph .el { top: 0; bottom: auto; background: linear-gradient(180deg, color-mix(in srgb, var(--l) 26%, transparent), transparent); }
	.ph .er { top: auto; bottom: 0; background: linear-gradient(0deg, color-mix(in srgb, var(--r) 26%, transparent), transparent); }
	.go .edge { animation: fadein .9s ease .2s both; }
	@keyframes fadein { from { opacity: 0; } to { opacity: 1; } }

	.stage { position: relative; display: flex; flex-direction: column; align-items: center; gap: calc(var(--u) * 34); }
	.art { position: relative; display: flex; align-items: center; justify-content: center; flex: none; }
	.t-orange { --tc: var(--orange); --th: var(--orange-hi); }
	.t-blue { --tc: var(--blue); --th: var(--blue-hi); }

	/* ── the heading: a small kicker, the name in brass, a rule drawing out, one line of plain facts ── */
	.head { display: flex; flex-direction: column; align-items: center; gap: calc(var(--u) * 8); text-align: center; }
	.kick { font-size: calc(var(--u) * 15); letter-spacing: .42em; padding-left: .42em; text-transform: uppercase; color: var(--brass); opacity: 0; }
	.ttl { font-size: calc(var(--u) * 86); line-height: .95; letter-spacing: .04em; padding-left: .04em; /* balances the spacing after the last letter */ text-transform: uppercase; white-space: nowrap; opacity: 0;
		background: linear-gradient(180deg, #fff8e4 0%, #f4dfa8 45%, #b88a3e 100%); -webkit-background-clip: text; background-clip: text; color: transparent;
		filter: drop-shadow(0 calc(var(--u) * 4) calc(var(--u) * 10) rgba(0, 0, 0, .75)); }
	.ph .ttl { font-size: calc(var(--u) * 82); }
	.drule { width: calc(var(--u) * 420); height: calc(var(--u) * 2); background: linear-gradient(90deg, transparent, var(--brass) 20%, var(--brass-hi) 50%, var(--brass) 80%, transparent); transform: scaleX(0); }
	.line { font-size: calc(var(--u) * 22); letter-spacing: .04em; padding-left: .04em; text-align: center; color: #cfd8e3; opacity: 0; white-space: nowrap; }
	/* phones: each phrase on its own centred line, no dots (a wrapped line used to leave a '·' hanging at its end);
	   room for three lines always, so the title above never moves */
	.ph .line { font-size: calc(var(--u) * 28); line-height: 1.35; display: flex; flex-direction: column; align-items: center; justify-content: flex-start;
		min-height: calc(var(--u) * 28 * 1.35 * 3); max-width: min(92vw, calc(var(--u) * 700)); }
	.ph .line i { display: none; }
	.line .nb { white-space: nowrap; }
	.line i { font-style: normal; color: var(--brass); padding: 0 .3em; }
	.line b { font-weight: normal; color: var(--th); }
	.go .kick { animation: rise .6s cubic-bezier(.2, .9, .2, 1) var(--hd, .25s) both; }
	.go .ttl { animation: titlein .75s cubic-bezier(.16, 1, .3, 1) calc(var(--hd, .25s) + .08s) both; }
	.go .drule { animation: draw .8s cubic-bezier(.6, 0, .2, 1) calc(var(--hd, .25s) + .35s) both; }
	.go .line { animation: rise .6s cubic-bezier(.2, .9, .2, 1) var(--ld, 1.2s) both; }
	@keyframes rise { from { opacity: 0; transform: translateY(calc(var(--u) * 12)); } to { opacity: 1; transform: none; } }
	@keyframes titlein { from { opacity: 0; transform: scale(1.18); } to { opacity: 1; transform: none; } }
	@keyframes draw { from { transform: scaleX(0); } to { transform: scaleX(1); } }

	/* ── ALL PICK · the muster ── */
	.all-pick { --hd: 1.05s; --ld: 1.6s; }
	.comb { position: relative; width: 1px; }
	.tile { position: absolute; left: 0; top: 50%; width: calc(var(--u) * var(--hw)); height: calc(var(--u) * var(--hh));
		margin: calc(var(--u) * var(--hh) / -2) 0 0 calc(var(--u) * var(--hw) / -2);
		transform: translate(calc(var(--u) * var(--x)), calc(var(--u) * var(--y))); opacity: 0; }
	.go .tile { animation: land .55s cubic-bezier(.3, 1.4, .5, 1) calc(.15s + var(--d) * .1s) both; }
	@keyframes land {
		from { opacity: 0; transform: translate(calc(var(--u) * var(--x)), calc(var(--u) * (var(--y) - 46))) scale(1.35); }
		40% { opacity: 1; }
		to { opacity: 1; transform: translate(calc(var(--u) * var(--x)), calc(var(--u) * var(--y))) scale(1); } }
	.bob { position: absolute; inset: 0; display: grid; place-items: center; }
	.go .bob { animation: lift .7s ease-in-out calc(1.75s + var(--d) * .09s) both; }
	@keyframes lift { 0%, 100% { transform: none; } 45% { transform: translateY(calc(var(--u) * -9)) scale(1.07); } }
	.bob svg { position: absolute; inset: 0; width: 100%; height: 100%; filter: drop-shadow(0 calc(var(--u) * 5) calc(var(--u) * 6) rgba(0, 0, 0, .55)); }
	.hexf { fill: #0c1f33; stroke: var(--brass); stroke-width: 3; }
	.hexi { fill: rgba(255, 255, 255, .03); stroke: rgba(216, 179, 106, .32); stroke-width: 1.2; }
	.bob img { position: relative; width: 70%; height: 62%; object-fit: contain; filter: drop-shadow(0 calc(var(--u) * 2) calc(var(--u) * 3) rgba(0, 0, 0, .6)); }
	/* the swell that runs out from the middle, lifting each symbol as it passes */
	.ripple { position: absolute; left: 0; top: 50%; width: calc(var(--u) * 200); height: calc(var(--u) * 200); margin: calc(var(--u) * -100) 0 0 calc(var(--u) * -100);
		border-radius: 50%; border: calc(var(--u) * 3) solid rgba(244, 223, 168, .55); opacity: 0; }
	.go .ripple { animation: swell 1.6s cubic-bezier(.2, .6, .3, 1) 1.65s both; }
	@keyframes swell { from { opacity: .9; transform: scale(.2); } to { opacity: 0; transform: scale(5.4); } }

	/* ── shared: a card that turns over (flat scaleX squash; the faces swap edge-on) ── */
	.flip { position: relative; display: block; width: 100%; aspect-ratio: 0.716; }
	.back, .front { position: absolute; inset: 0; border-radius: calc(var(--u) * 9); overflow: hidden; box-shadow: 0 calc(var(--u) * 10) calc(var(--u) * 22) rgba(0, 0, 0, .6); }
	.front { transform: scaleX(0); background: #0b1626; outline: calc(var(--u) * 3) solid var(--tc, var(--brass)); outline-offset: calc(var(--u) * -1); }
	.front::after { content: ''; position: absolute; inset: calc(var(--u) * 6); border: 1px solid rgba(244, 223, 168, .55); border-radius: calc(var(--u) * 5); }
	.front img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }
	.plate { position: absolute; left: 0; right: 0; bottom: 0; padding: calc(var(--u) * 34) calc(var(--u) * 8) calc(var(--u) * 12); text-align: center;
		background: linear-gradient(180deg, transparent, rgba(3, 9, 18, .92) 60%); font-size: calc(var(--u) * 22); letter-spacing: .06em; text-transform: uppercase; color: #fff; }
	.glint { position: absolute; inset: -20% -60%; background: linear-gradient(105deg, transparent 40%, rgba(255, 255, 255, .55) 50%, transparent 60%); transform: translateX(-70%); opacity: 0; }
	@keyframes flipout { from { transform: scaleX(1); } to { transform: scaleX(0); } }
	@keyframes flipin { 0% { transform: scaleX(0); } 70% { transform: scaleX(1.06) scaleY(1.03); } 100% { transform: none; } }
	@keyframes glint { 0% { opacity: 0; transform: translateX(-70%); } 15% { opacity: 1; } 100% { opacity: 0; transform: translateX(70%); } }

	/* ── ALL RANDOM · the deal ── */
	.all-random { --hd: .2s; --ld: 3.9s; }
	.table { position: relative; width: 1px; }
	.deck { position: absolute; left: 0; top: 50%; aspect-ratio: 0.716; transform: translate(-50%, -50%) translate(calc(var(--u) * var(--x)), calc(var(--u) * var(--y))); opacity: 0; }
	.go .deck { animation: deckin .45s cubic-bezier(.2, .9, .2, 1) .1s both; }
	@keyframes deckin { from { opacity: 0; transform: translate(-50%, -50%) translate(calc(var(--u) * var(--x)), calc(var(--u) * (var(--y) + 60))); } to { opacity: 1; transform: translate(-50%, -50%) translate(calc(var(--u) * var(--x)), calc(var(--u) * var(--y))); } }
	.dk { position: absolute; inset: 0; }
	.go .dk { animation: deckout .4s ease 3.25s forwards; }
	@keyframes deckout { to { opacity: 0; transform: scale(.85); } }
	.rf { position: absolute; inset: 0; border-radius: calc(var(--u) * 7); overflow: hidden; box-shadow: 0 calc(var(--u) * 3) calc(var(--u) * 6) rgba(0, 0, 0, .5);
		transform: translateY(calc(var(--u) * var(--k) * -1.6)); }
	.go .rf { animation: riffle 1.05s cubic-bezier(.5, 0, .3, 1) calc(.55s + var(--k) * .035s) both; }
	@keyframes riffle {
		0% { transform: translateY(calc(var(--u) * var(--k) * -1.6)); }
		30%, 48% { transform: translate(calc(var(--u) * var(--s) * 74), calc(var(--u) * (var(--k) * -1.6 - 10))) rotate(calc(var(--s) * 11deg)); }
		100% { transform: translateY(calc(var(--u) * var(--k) * -1.6)); } }
	/* the deck's backs: the WHOLE gear-and-ice crest, centred inside the card's cream (its ice used to run off the edge) */
	.rf .crest { position: absolute; width: 80%; max-width: none; height: auto; left: 50%; top: 50%; transform: translate(-50%, -50%); filter: drop-shadow(0 calc(var(--u) * 2) calc(var(--u) * 4) rgba(0, 0, 0, .55)); }
	.dseat { position: absolute; left: 0; top: 50%; transform: translate(-50%, -50%) translate(calc(var(--u) * var(--x)), calc(var(--u) * var(--y))); }
	.dseat .flip { opacity: 0; }
	.go .dseat .flip { animation: deal .6s cubic-bezier(.2, .8, .25, 1) calc(1.7s + var(--k) * .17s) both; }
	@keyframes deal {
		0% { opacity: 0; transform: translate(calc(var(--u) * var(--dx)), calc(var(--u) * var(--dy))) rotate(calc(var(--sp) * -200deg)) scale(.7); }
		12% { opacity: 1; }
		100% { opacity: 1; transform: none; } }
	.go .dseat .back { animation: flipout .14s ease-in calc(3.25s + var(--k) * .12s) forwards; }
	.go .dseat .front { animation: flipin .3s ease-out calc(3.39s + var(--k) * .12s) forwards; }
	.go .dseat .glint { animation: glint .7s ease-out calc(3.6s + var(--k) * .12s) both; }
	.dseat .plate { font-size: calc(var(--u) * 16); letter-spacing: .02em; padding-left: calc(var(--u) * 4); padding-right: calc(var(--u) * 4); white-space: nowrap; }
	.ph .dseat .plate { font-size: calc(var(--u) * 21); }
	.dseat .plate.long { font-size: calc(var(--u) * 13); }
	.ph .dseat .plate.long { font-size: calc(var(--u) * 17); }
	.tname { position: absolute; left: 0; top: 50%; white-space: nowrap; font-size: calc(var(--u) * 20); letter-spacing: .3em; text-transform: uppercase; color: var(--th); opacity: 0;
		transform: translate(-50%, -50%) translate(calc(var(--u) * var(--tx)), calc(var(--u) * var(--ty))); }
	.ph .tname { font-size: calc(var(--u) * 26); }
	.go .tname { animation: fadein .6s ease 2.9s both; }

	/* ── SINGLE DRAFT · three fates ── */
	.single-draft { --hd: .2s; --ld: 2.5s; }
	.hand { position: relative; width: 1px; }
	.fc { position: absolute; left: 0; top: 50%; transform: translate(-50%, -50%) translate(calc(var(--u) * var(--x)), calc(var(--u) * var(--y))) rotate(calc(var(--r) * 1deg)); transform-origin: 50% 120%; }
	.fc .flip { opacity: 0; }
	.go .fc .flip { animation: rise3 .8s cubic-bezier(.16, 1, .3, 1) calc(.35s + var(--k) * .12s) both; }
	@keyframes rise3 { from { opacity: 0; transform: translate(calc(var(--u) * var(--x) * -1), calc(var(--u) * 340)) rotate(calc(var(--r) * -1deg)) scale(.8); } 30% { opacity: 1; } to { opacity: 1; transform: none; } }
	.go .fc .back { animation: flipout .16s ease-in calc(1.45s + var(--k) * .38s) forwards; }
	.go .fc .front { animation: flipin .34s ease-out calc(1.61s + var(--k) * .38s) forwards; }
	.go .fc .glint { animation: glint .8s ease-out calc(1.85s + var(--k) * .38s) both; }
	.go .fc .still .back { animation: none; }
	.fc .plate { display: flex; flex-direction: column; gap: calc(var(--u) * 3); }
	.fc .plate b { font-weight: normal; font-size: calc(var(--u) * 30); }
	.fc .plate small { font-size: calc(var(--u) * 15); letter-spacing: .1em; color: var(--brass-hi); text-transform: none; }

	/* ── PICK & BAN · the strike ── */
	.pick-ban { --hd: .9s; --ld: 2.9s; }
	.frieze { display: flex; align-items: flex-start; padding-top: calc(var(--u) * 24); box-sizing: border-box; gap: calc(var(--u) * 12); }
	.sl { position: relative; flex: none; opacity: 0; transform: skewX(-8deg); }
	.go .sl { animation: slicein .6s cubic-bezier(.16, 1, .3, 1) calc(.1s + var(--i) * .07s) both; }
	@keyframes slicein { from { opacity: 0; transform: translateY(calc(var(--u) * (var(--i) - var(--n) / 2) * 30)) skewX(-8deg) scaleY(.6); } to { opacity: 1; transform: skewX(-8deg); } }
	.sin { position: absolute; inset: 0; }
	/* a banned hero steps out of the row, the ban sign slams onto it and its colour drains; '<Team> ban' under it */
	.go .cut .sin { animation: stepout .45s cubic-bezier(.2, .9, .3, 1) calc(var(--at) - .3s) forwards; }
	@keyframes stepout { to { transform: translateY(calc(var(--u) * -16)) scale(1.07); } }
	.cut { z-index: 1; }
	.whole { position: absolute; inset: 0; overflow: hidden; border: calc(var(--u) * 2) solid rgba(216, 179, 106, .7); box-shadow: 0 calc(var(--u) * 10) calc(var(--u) * 20) rgba(0, 0, 0, .55); }
	.cut .whole { border-color: var(--c); }
	.sl img { max-width: none; position: absolute; top: 0; left: -25%; width: 150%; height: 100%; object-fit: cover; transform: skewX(8deg); }
	.whole .grey { filter: grayscale(1) brightness(.42) contrast(1.1); }
	.go .cut .col { animation: drain .45s ease calc(var(--at) + .08s) forwards; }
	@keyframes drain { to { opacity: 0; } }
	.stamp { position: absolute; left: 50%; top: 42%; width: 150%; aspect-ratio: 1; margin: -75% 0 0 -75%; opacity: 0; }
	.stamp svg { width: 100%; height: 100%; transform: skewX(8deg); overflow: visible; filter: drop-shadow(0 0 calc(var(--u) * 8) rgba(255, 40, 40, .6)); }
	.stamp circle, .stamp path { fill: none; stroke: #ff3b3b; stroke-width: 9; stroke-linecap: round; }
	.go .stamp { animation: stamp .42s cubic-bezier(.3, 1.5, .5, 1) var(--at) both; }
	@keyframes stamp { from { opacity: 0; transform: scale(2.2) rotate(-25deg); } 50% { opacity: 1; } to { opacity: 1; transform: none; } }
	.cap { position: absolute; left: 50%; top: 100%; margin-top: calc(var(--u) * 14); white-space: nowrap; font-size: calc(var(--u) * 19); letter-spacing: .14em; text-transform: uppercase;
		color: var(--th); transform: translateX(-50%) skewX(8deg); opacity: 0; }
	.ph .cap { font-size: calc(var(--u) * 24); }
	.go .cap { animation: fadein .4s ease calc(var(--at) + .15s) both; }

	@media (prefers-reduced-motion: reduce) {
		.go * { animation-duration: .01s !important; animation-delay: 0s !important; }
	}
</style>
