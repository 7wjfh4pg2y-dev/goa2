<script lang="ts">
	// One hero's page (the user's pick, built from mock-up A): three areas —
	//  ┌──────────── stage ────────────┬── side ──┐   Overview: the painting with the hero's name, roles and stats ·
	//  │                               │          │   the card picked from the starting hand, large · the guide
	//  ├──────────────── strip ────────┴──────────┤   (overview, strengths, weaknesses, the starting hand side by
	//  └───────────────────────────────────────────┘   side, matchups).
	// Openings: the opening on the live island, turn by turn (either side of the board, or turned) · its four turns ·
	// one opening at a time beside the big board. No tier, win rate or pick rate (the user's call: nothing to sway a pick).
	import { onMount, tick } from 'svelte';
	import { base } from '$app/paths';
	import { goBack } from '$lib/nav';
	import Card from '$lib/cards/Card.svelte';
	import Icon from '$lib/ui/Icon.svelte';
	import OpeningBoard from '$lib/openings/OpeningBoard.svelte';
	import { heroSplash, splashFace, heroLogo, statIcon, traitIcon, starIcon, STAT_LABELS, STAT_PIPS, TRAIT_LABELS, portraitCss, heroById, HEROES_ALPHA, type Trait } from '$lib/heroes';
	import { heroCards } from '$lib/cards/deck';
	import { startingHand } from '$lib/cards/cardstate';
	import RuneMark from '$lib/hud2/RuneMark.svelte';
	import { splashReady, warmSplashes } from '$lib/warmArt';
	import { preloadCardArt, prewarm } from '$lib/cards/render';
	import { onSide, turnCards, CARD_HEX, LANES, SIZES, MINION_PREFS, GUIDE_TAGS, type Opening, type HeroGuide, type Side } from '$lib/openings';
	import { guideFor } from './guide';
	import { HERO_GUIDE2 } from './guides2';
	import { CLASSES, classesOf } from './classes';
	import { fly } from 'svelte/transition';
	const CLASS_ART: Record<string, string> = Object.fromEntries(Object.entries(import.meta.glob('$lib/images/classes/*.webp', { eager: true, import: 'default' }) as Record<string, string>).map(([f, u]) => [f.split('/').pop()!.replace('.webp', ''), u]));
	import StatToken from '$lib/landing/StatToken.svelte';
	import type { HeroMatchups, Matchup } from '$lib/hallstats';
	import type { HeroAgg } from '$lib/league';
	import { globalOf, globalWin, sharePct, GLOBAL_AS_OF, GLOBAL_TAG, type GlobalVs } from '$lib/globalstats';

	export let heroId: string;
	export let openings: Opening[] = [];
	export let guide: HeroGuide | null = null;
	export let status: 'loading' | 'ready' | 'missing' | 'error' = 'loading';
	export let gm = false;
	export let tab: 'overview' | 'openings' = 'overview';
	/** the live /heroes (2026-11-19, the user): Openings and the builder hidden until they're good enough */
	export let noOpenings = false;
	$: if (noOpenings && tab !== 'overview') tab = 'overview';
	export let onHero: (id: string) => void = () => {};
	/** the ← button; unset = one page back (goBack) */
	export let onBack: (() => void) | null = null;
	/** a plain link for the ← (a full page load: works even if the page's scripts have failed) */
	export let backHref = '';
	/** matchups from the game records (null = none yet → the guide's hand-written lists) */
	export let record: HeroMatchups | null = null;
	type MuRow = { label: string; faces: { id: string; tip: string; wl?: string }[] };
	const tipOf = (m: Matchup, with_: boolean) => `${heroById(m.hero)?.name ?? m.hero} — ${m.wins}–${m.games - m.wins} ${with_ ? 'together' : 'against'}`;
	$: muFromData = !!record && (record.strong.length + record.weak.length + record.partners.length) > 0;
	/** our own record of this hero (the Hall's Total), for the Local side of the stats panel */
	export let local: HeroAgg | null = null;
	/** the BETA page (/heroes-beta, GMs): the logo top right, no minion tags, strengths / weaknesses on the right of
	 *  the painting, our own records only (no Local | Global switch), wins / losses as counts, matchups with their W–L */
	export let beta = false;
	/** GM-only work in progress (/heroes-beta): the hero classes and the new guides with their Current | New switch */
	export let lab = false;
	// which hero-class medal shows its name (tap toggles; opening one closes the other); reset when the hero changes
	let clsOpen = new Set<string>();
	let clsFor = '';
	$: if (h && h.id !== clsFor) { clsFor = h.id; clsOpen = new Set(); }
	function toggleCls(c: string) { clsOpen = clsOpen.has(c) ? new Set() : new Set([c]); } // one name open at a time (two wrapped on phones)
	// ONE switch for the stats panel and Matchups: Local (our games, else the guide's lists) | Global (globalstats.ts)
	let srcPick: 'local' | 'global' | '' = '';
	$: gl = globalOf(h.id);
	$: hasLocal = !!local && local.games > 0;
	$: src = beta || !gl ? 'local' : srcPick || (hasLocal || muFromData ? 'local' : 'global');
	$: muSrc = src;
	type StatView = { wr: number | null; impact: number | null; ci: [number, number, number] | null; won: number[] };
	$: view = (src === 'global' && gl
		? { wr: globalWin(gl), impact: gl.impact, ci: gl.ate, won: gl.won }
		: { wr: hasLocal && local ? (100 * local.wins) / local.games : null, impact: local?.impact ?? null, ci: null, won: local ? [local.byType.throne.wins, local.byType.final.wins, local.byType.life.wins, local.byType.other.wins] : [0, 0, 0, 0] }) as StatView;
	const glTip = (v: GlobalVs) => `${heroById(v[0])?.name ?? v[0]} — ${v[1]}% win rate (global)`;
	$: muRows = (muSrc === 'global' && gl
		? [['Strong against', gl.beats], ['Struggles against', gl.countered], ['Best with', gl.mates]].map(([label, vs]) => ({ label, faces: (vs as GlobalVs[]).map((v) => ({ id: v[0], tip: glTip(v) })) }))
		: muFromData && record
		? [['Strong against', record.strong, false], ['Struggles against', record.weak, false], ['Best with', record.partners, true]].map(([label, ms, w]) => ({ label, faces: (ms as Matchup[]).map((m) => ({ id: m.hero, tip: tipOf(m, w as boolean), wl: `${m.wins}–${m.games - m.wins}` })) }))
		: [['Strong against', g.strong], ['Struggles against', g.weak], ['Best with', g.partners]].map(([label, ids]) => ({ label, faces: (ids as string[]).map((id) => ({ id, tip: heroById(id)?.name ?? id })) }))
	) as MuRow[];

	$: h = heroById(heroId) ?? HEROES_ALPHA[0];
	// beta: the overview sits on the art's left, so these paintings are mirrored to keep the hero clear of it (2026-11-19, the user)
	const FLIP_ART = new Set(['bain', 'emmitt', 'mortimer', 'mrak', 'rowenna', 'silverarrow', 'tali', 'tigerclaw', 'trinkets', 'ursafar', 'wasp', 'whisper', 'widget']);
	$: face = splashFace(h.id);
	// the painting on show changes only once the next one is decoded, its flip and framing WITH it (2026-11-21, the
	// user: switching heroes flipped the old painting for a moment before the new one arrived)
	type Shown = { id: string; src: string; flip: boolean; pos: string }
	const shownOf = (id: string): Shown => { const f = splashFace(id); return { id, src: heroSplash(id), flip: beta && FLIP_ART.has(id), pos: `${Math.round(f[0] * 100)}% ${Math.round(f[1] * 100)}%` } }
	let shown: Shown | null = null
	$: showArt(h.id)
	function showArt(id: string) {
		if (!shown) shown = shownOf(id) // first paint: no wait
		if (shown.id === id) return
		splashReady(id).then(() => { if (h.id === id) shown = shownOf(id) })
	}
	$: cards = heroCards(h.id);
	$: hand = startingHand(h.id);
	$: g = guideFor(h.id, guide);
	let preview: number | null = null;
	let lastHero = '';
	$: if (h.id !== lastHero) { lastHero = h.id; preview = null; selId = ''; }
	$: shownCard = preview ?? hand[0] ?? null;

	// ── openings ──
	let side: Side = 'blue';
	let turned = false;
	let selId = '';
	let step = 0; // 0 = the whole round (the default), then turns 1–4
	try { const s = localStorage.getItem('goa2-op-side'); if (s === 'orange' || s === 'blue') side = s; } catch { /* ignore */ }
	// beta: compare the current overview with the new draft guide (guides2.ts) — Current | New, kept per browser
	let gver: 'cur' | 'new' = 'new';
	try { if (localStorage.getItem('goa2-guide-ver') === 'cur') gver = 'cur'; } catch { /* ignore */ }
	function setGver(v: 'cur' | 'new') { gver = v; try { localStorage.setItem('goa2-guide-ver', v); } catch { /* ignore */ } }
	$: g2 = lab && gver === 'new' ? HERO_GUIDE2[h.id] ?? null : null;
	function setSide(s: Side) { side = s; try { localStorage.setItem('goa2-op-side', s); } catch { /* ignore */ } }
	$: list = openings.map((o) => onSide(o, side));
	$: if (list.length && !list.some((o) => o.id === selId)) selId = list[0].id;
	$: op = list.find((o) => o.id === selId) ?? null;
	function pick(id: string) { selId = id; step = 0; }
	// the side panel's ‹ › (and ↑ ↓): the previous / next opening, wrapping round
	$: opIdx = list.findIndex((o) => o.id === selId);
	function shuffle(d: number) { if (list.length > 1) pick(list[(opIdx + d + list.length) % list.length].id); }
	let board: OpeningBoard | null = null;
	/** The openings panel's type as large as it fits: --fk steps 1.4 → 1.15 until nothing scrolls; still too long → the panel WIDENS
	 *  (the golden rule: make room) up to half the window, and only then the type goes down to 0.9. Phones scroll the page: one size. */
	// beta: the stars + role chips stay on ONE line — the chips shrink (--rk, 1 → 0.62) until the row fits (2026-11-19)
	function oneLine(el: HTMLElement, p: { on: boolean; key: string }) {
		let on = p.on;
		const fit = () => {
			if (!on) { el.style.removeProperty('--rk'); return; }
			let k = 1;
			el.style.setProperty('--rk', '1');
			while (k > 0.62 && el.scrollWidth > el.clientWidth + 1) { k -= 0.04; el.style.setProperty('--rk', k.toFixed(2)); }
		};
		const ro = new ResizeObserver(fit); ro.observe(el);
		fit();
		return { update(q: { on: boolean; key: string }) { on = q.on; fit(); }, destroy() { ro.disconnect(); } };
	}
	// beta: the overview box ends where the longest line above it ends (the role chips or the stat pips) — 2026-11-24
	function alignGuide(el: HTMLElement, p: { on: boolean; key: string }) {
		let on = p.on, raf = 0;
		const fit = () => { cancelAnimationFrame(raf); raf = requestAnimationFrame(() => {
			const gd = el.querySelector('.guide.onart') as HTMLElement | null;
			if (!gd) return;
			if (!on || innerWidth <= 1100) { gd.style.removeProperty('width'); return; } // ≤ 1100 the box also holds the strengths: full width
			const x0 = el.getBoundingClientRect().left;
			let r = 0;
			for (const q of el.querySelectorAll('.meta > *, .stats .pips')) r = Math.max(r, q.getBoundingClientRect().right - x0);
			gd.style.width = r > 0 ? `${Math.ceil(r)}px` : '';
		}); };
		const ro = new ResizeObserver(fit); ro.observe(el);
		fit();
		return { update(q: { on: boolean; key: string }) { on = q.on; fit(); }, destroy() { ro.disconnect(); cancelAnimationFrame(raf); } };
	}
	function fitType(el: HTMLElement, _dep: unknown) {
		let raf = 0;
		const page = el.closest('.hpage') as HTMLElement | null;
		const over = () => el.scrollHeight - el.clientHeight > 1;
		const set = (k: number) => el.style.setProperty('--fk', String(Math.round(k * 100) / 100));
		const run = () => {
			cancelAnimationFrame(raf);
			raf = requestAnimationFrame(() => {
				page?.style.removeProperty('--pw');
				if (matchMedia('(max-width: 760px)').matches) { set(1.08); return; }
				let k = 1.4;
				set(k);
				while (k > 1.15 && over()) set((k -= 0.05));
				if (over() && page) {
					const base = el.closest('.side')?.clientWidth ?? 0;
					for (let w = base + 40; w <= innerWidth * 0.5 && over(); w += 40) page.style.setProperty('--pw', w + 'px');
					// the wider panel may have room to spare: take the type back up while it still fits
					while (!over() && k < 1.4) set((k += 0.05));
					if (over() && k > 0.9) set((k -= 0.05));
				}
				while (k > 0.9 && over()) set((k -= 0.05));
			});
		};
		const ro = new ResizeObserver(run);
		ro.observe(el);
		run();
		return { update: run, destroy() { ro.disconnect(); cancelAnimationFrame(raf); } };
	}
	/** the beta's ‹ › on the art box (and ← → on the Overview): the previous / next hero A–Z, wrapping round */
	function stepHero(d: number) {
		const i = HEROES_ALPHA.findIndex((x) => x.id === h.id);
		onHero(HEROES_ALPHA[(i + d + HEROES_ALPHA.length) % HEROES_ALPHA.length].id);
	}
	$: prevHero = HEROES_ALPHA[(HEROES_ALPHA.findIndex((x) => x.id === h.id) + HEROES_ALPHA.length - 1) % HEROES_ALPHA.length];
	$: nextHero = HEROES_ALPHA[(HEROES_ALPHA.findIndex((x) => x.id === h.id) + 1) % HEROES_ALPHA.length];
	$: warmSplashes([nextHero.id, prevHero.id]) // the ‹ › neighbours are ready before they're asked for
	// a class description box takes the narrowest width that keeps its line count, so the lines come out even
	// (no word left alone on the last line) and the box hugs the text
	function snug(el: HTMLElement) {
		const fit = () => {
			el.style.width = '';
			const max = el.getBoundingClientRect().width, h = el.offsetHeight;
			let lo = Math.min(160, max), hi = max;
			while (hi - lo > 2) { const m = (lo + hi) / 2; el.style.width = m + 'px'; if (el.offsetHeight > h) lo = m; else hi = m; }
			el.style.width = Math.ceil(hi) + 'px';
		};
		fit();
		const on = () => fit();
		window.addEventListener('resize', on);
		document.fonts?.ready.then(() => el.isConnected && fit());
		return { destroy: () => window.removeEventListener('resize', on) };
	}
	// an open class description closes on a tap anywhere else, or Esc
	function clsAway(e: PointerEvent) {
		if (clsOpen.size && !(e.target as HTMLElement)?.closest?.('.hcl, .cdesc')) clsOpen = new Set();
	}
	function key(e: KeyboardEvent) {
		if (e.key === 'Escape' && clsOpen.size) { clsOpen = new Set(); return; }
		if (beta && tab === 'overview' && !(e.target as HTMLElement)?.closest?.('input, textarea, select')) {
			if (e.key === 'ArrowRight') stepHero(1);
			else if (e.key === 'ArrowLeft') stepHero(-1);
			return;
		}
		if (tab !== 'openings' || !op || (e.target as HTMLElement)?.closest?.('input, textarea, select')) return;
		if (e.key === 'ArrowRight') step = Math.min(4, step + 1);
		else if (e.key === 'ArrowLeft') step = Math.max(0, step - 1);
		else if (e.key === 'ArrowDown') { e.preventDefault(); shuffle(1); }
		else if (e.key === 'ArrowUp') { e.preventDefault(); shuffle(-1); }
	}
	// a turn's dot: its card colour, or split into every colour when the turn could be played with either
	const dotBg = (cards: string[] = []) => {
		const c = cards.length ? cards : ['silver'];
		if (c.length === 1) return CARD_HEX[c[0] as keyof typeof CARD_HEX];
		const w = 100 / c.length;
		return `linear-gradient(90deg, ${c.map((x, i) => `${CARD_HEX[x as keyof typeof CARD_HEX]} ${(i * w).toFixed(1)}% ${((i + 1) * w).toFixed(1)}%`).join(', ')})`;
	};
	// phones (≤ 760 wide): the card viewer lives in the Starting hand box (2026-12-22, the user)
	let phone = false;
	onMount(() => {
		const mq = matchMedia('(max-width: 760px)');
		const on = () => (phone = mq.matches);
		on(); mq.addEventListener('change', on);
		return () => mq.removeEventListener('change', on);
	});
	onMount(() => {
		void tick();
		// 2026-11-21 (the user): load every hero's painting and starting hand up front, nearest heroes first, so
		// switching heroes never waits; the hands of the ‹ › neighbours are painted ahead too (see below)
		const at = HEROES_ALPHA.findIndex((x) => x.id === h.id), n = HEROES_ALPHA.length
		const near = HEROES_ALPHA.map((_, k) => HEROES_ALPHA[(at + (k % 2 ? (k + 1) / 2 : n - k / 2)) % n].id) // current, next, prev, next+1…
		warmSplashes(near)
		preloadCardArt(near.map((id) => ({ hero: id, cards: startingHand(id).map((i) => heroCards(id)[i]).filter(Boolean) })))
	});
	const handOf = (id: string) => startingHand(id).map((i) => heroCards(id)[i]).filter(Boolean)
	$: if (typeof document !== 'undefined') { void prewarm(nextHero.id, handOf(nextHero.id), undefined, true); void prewarm(prevHero.id, handOf(prevHero.id), undefined, true) }
	/* a box whose text runs on: `more` while there is text below (the bottom edge fades; the scrollbar stays hidden) */
	function more(node: HTMLElement) {
		const set = () => node.classList.toggle('more', node.scrollTop + node.clientHeight < node.scrollHeight - 2);
		const ro = new ResizeObserver(set); ro.observe(node);
		const mo = new MutationObserver(set); mo.observe(node, { childList: true, subtree: true, characterData: true });
		node.addEventListener('scroll', set, { passive: true }); set();
		return { destroy() { ro.disconnect(); mo.disconnect(); node.removeEventListener('scroll', set); } };
	}
</script>

<svelte:window on:keydown={key} on:pointerdown={clsAway} />

<!-- the new guide's play notes (beta, New): How to play · Ultimate · Watch out -->
{#snippet playbook(x: { tips: string[]; ult: string; watch: string })}
	<h4 class="gsub">How to play</h4>
	<ul class="gtips">{#each x.tips as t, k (k)}<li>{t}</li>{/each}</ul>
	<p class="gline"><b>Ultimate</b> {x.ult}</p>
	<p class="gline warn"><b>Watch out</b> {x.watch}</p>
{/snippet}

<!-- the guide: overview, then strengths / weaknesses side by side (on the painting; on phones in the strip) -->
{#snippet guideBlock(cls: string)}
	<div class="guide {cls}" class:gnew={!!g2}>
		{#if lab}
			<div class="ghead"><h3>Overview</h3>
				<span class="gver" role="group" aria-label="Guide version">
					<button type="button" class:on={gver === 'cur'} on:click={() => setGver('cur')}>Current</button>
					<button type="button" class:on={gver === 'new'} on:click={() => setGver('new')}>New</button>
				</span>
			</div>
		{:else}<h3>Overview</h3>{/if}
		{#key g2 ? 'n' + h.id : 'c' + h.id}
		<div class="gbody" use:more>
		{#if g2}
			<div class="over"><p>{g2.overview}</p></div>
			<div class="g2more">{@render playbook(g2)}</div>
		{:else}
			<div class="over">{#each g.overview.split(/\n+/).filter(Boolean) as para, k (k)}<p class:auto={g.auto.overview}>{para}</p>{/each}</div>
			{#if g.funFact?.trim()}<p class="fun"><b>Fun fact</b> {g.funFact}</p>{/if}
		{/if}
		</div>
		{/key}
		<div class="sw" class:hide={!!g2}>
			<div><h3>Strengths</h3><ul>{#each g.strengths as x, k (k)}<li class="good">{x}</li>{/each}</ul></div>
			<div><h3>Weaknesses</h3><ul>{#each g.weaknesses as x, k (k)}<li class="bad">{x}</li>{/each}</ul></div>
		</div>
	</div>
{/snippet}

<!-- the hero's numbers: Local (our games) | Global (globalstats.ts) — the same switch as Matchups -->
{#snippet globalBox(cls: string)}
	{#if gl || hasLocal || beta}
		{@const wr = view.wr}
		{@const wonN = view.won.reduce((a, b) => a + b, 0)}
		{@const wp = sharePct(view.won)}
		<div class="gbox {cls}">
			{#if !beta}<div class="ghd">
				<button class="gsw" class:on={src === 'local'} on:click={() => (srcPick = 'local')} title="Our games">Local</button>
				{#if gl}<button class="gsw" class:on={src === 'global'} on:click={() => (srcPick = 'global')} title="Global stats ({GLOBAL_AS_OF}) — every recorded game, not just ours">Global</button>{/if}
				{#if src === 'global' && gl?.tag}<span class="gt {gl.tag}">{GLOBAL_TAG[gl.tag]}</span>{/if}
			</div>{/if}
			<div class="gcells">
				<div class="gcell">
					<div class="gl2"><span>Win rate</span><b class:up={wr != null && wr >= 50} class:down={wr != null && wr < 50}>{wr == null ? '—' : `${wr.toFixed(1)}%`}</b></div>
					<span class="gsplit" class:none={wr == null}><i style="--v:{(wr ?? 0) / 100}"></i></span>
					{#if beta && local && hasLocal}<div class="gsm"><span>{local.wins} {local.wins === 1 ? 'win' : 'wins'}</span><span>{local.games - local.wins} {local.games - local.wins === 1 ? 'loss' : 'losses'}</span></div>{:else}<div class="gsm"><span>{wr == null ? 'No games yet' : `${Math.round(wr)}% wins`}</span><span>{wr == null ? '' : `${100 - Math.round(wr)}% losses`}</span></div>{/if}
				</div>
				<div class="gcell">
					<div class="gl2"><span>Hero impact</span><b class:up={(view.impact ?? 0) > 0} class:down={(view.impact ?? 0) < 0}>{view.impact == null ? '—' : `${view.impact > 0 ? '+' : ''}${view.impact}%`}</b></div>
					<span class="gimp" title={view.ci ? `ATE ${view.ci[0]}% (95% CI ${view.ci[1]}% to ${view.ci[2]}%)` : 'How much better its players do on it than they do overall'}>{#if view.ci}<em style="--a:{(view.ci[1] + 50) / 100}; --b:{(view.ci[2] + 50) / 100}"></em>{/if}{#if view.impact != null}<i style="--v:{(view.impact + 50) / 100}"></i>{/if}</span>
					<div class="gsm"><span>−50</span><span>0</span><span>+50</span></div>
				</div>
				<div class="gcell wide">
					<div class="gl2"><span>Victory types</span><small>% of wins</small></div>
					<div class="gstk" class:none={!wonN} title="Wins by win type">{#each view.won as n, k (k)}{#if n}<i class="w{k}" style="flex:{n}" title={k === 3 ? 'Forfeit: the enemy team gave up (Wave Push / Forfeit)' : ''}>{wp[k]}%</i>{/if}{/each}</div>
					<div class="gleg"><span title="Throne Capture"><StatToken kind="throne" size={16} />Throne<i class="lx"> Capture</i></span><span title="Final push"><StatToken kind="final" size={16} />Final push</span><span title="Kill victory"><StatToken kind="killwin" size={16} />Kill<i class="lx"> victory</i></span><span title="The enemy team gave up (Wave Push / Forfeit)"><StatToken kind="forfeit" size={16} />Forfeit</span></div>
				</div>
			</div>
		</div>
	{/if}
{/snippet}

<div class="hpage tide" class:opt={tab === 'openings'} class:beta>
	<header class="bar">
		{#if backHref}<a class="ib" href={backHref} data-sveltekit-reload aria-label="Back"><Icon name="back" /></a>{:else}<a class="ib" href={base + '/'} on:click|preventDefault={() => (onBack ? onBack() : goBack())} aria-label="Back"><Icon name="back" /></a>{/if}
		<span class="ttl">Heroes</span>
		<label class="pick"><span class="sr">Hero</span>
			<select value={h.id} on:change={(e) => onHero(e.currentTarget.value)}>{#each HEROES_ALPHA as x (x.id)}<option value={x.id}>{x.name}</option>{/each}</select>
		</label>
		{#if !noOpenings}<nav class="tabs">
			<button class:on={tab === 'overview'} on:click={() => (tab = 'overview')}>Overview</button>
			<button class:on={tab === 'openings'} on:click={() => (tab = 'openings')}>Openings{#if openings.length}<i>{openings.length}</i>{/if}</button>
		</nav>{/if}
		{#if gm && !noOpenings}<a class="build" href="{base}/opening-builder?hero={h.id}{op && tab === 'openings' ? `&id=${op.id}` : ''}"><Icon name="flag" /> Opening builder</a>{/if}
	</header>

	<!-- ───── stage (the big area) ───── -->
	<section class="stage">
		{#if tab === 'overview'}
			{#if shown}<img class="art" class:flip={shown.flip} src={shown.src} alt="" style="object-position: {shown.pos}" />{/if}
			<div class="shade"></div>
			{#if beta}
				<button class="hnav l" on:click={() => stepHero(-1)} aria-label="Previous hero: {prevHero.name}" title="{prevHero.name} (←)"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5l-7 7 7 7" /></svg></button>
				<button class="hnav r" on:click={() => stepHero(1)} aria-label="Next hero: {nextHero.name}" title="{nextHero.name} (→)"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5l7 7-7 7" /></svg></button>
			{/if}
			{#if beta}
				<!-- top right: the hero's two classes (classes.ts; GMs only while on the beta page) as medals — a tap slides the name out, another tucks it back — then the complexity stars -->
				<div class="corner" class:named={clsOpen.size > 0}>
					<!-- row-reverse: the stars are first so they stay on the top row; medals wrap below on a narrow phone -->
					<span class="stars" title="Complexity {h.stars}">{#each Array(h.stars) as _, k (k)}<img src={starIcon()} alt="★" />{/each}<i class="sn">{h.stars}</i></span>
					{#each lab ? [...classesOf(h.id)].reverse() : [] as c (c)}{@const k = CLASSES[c]}
						<button type="button" class="hcl" class:open={clsOpen.has(c)} style="--cc:{k.color}" aria-expanded={clsOpen.has(c)}
							aria-label={k.name} on:click={() => toggleCls(c)}>
							<img class="hmed" src={CLASS_ART[c]} alt="" /><span class="hnm"><span><b>{k.name}</b></span></span>
						</button>
					{/each}
				</div>
				<!-- the open class's description, dropped under the corner row; goes with the name -->
				{#each [...clsOpen] as c (c)}{@const k = CLASSES[c as keyof typeof CLASSES]}
					<p class="cdesc" style="--cc:{k.color}" use:snug in:fly={{ y: -6, duration: 180 }} out:fly={{ y: -6, duration: 140 }}>{k.blurb}</p>
				{/each}
			{/if}
			<div class="id" use:alignGuide={{ on: beta, key: h.id }}>
				<div class="nmrow"><img class="logo" src={heroLogo(h.id)} alt="" />
				<h1 class="name">{h.name} <span>{h.title}</span></h1></div>
				<div class="meta" use:oneLine={{ on: beta, key: h.id }}>
					{#if !beta}<span class="stars" title="Complexity {h.stars}">{#each Array(h.stars) as _, k (k)}<img src={starIcon()} alt="★" />{/each}</span>
					<span class="sep"></span>{/if}
					{#each h.traits as t (t)}<span class="role">{#if traitIcon(t as Trait)}<img src={traitIcon(t as Trait)} alt="" />{/if}{TRAIT_LABELS[t]}</span>{/each}
				</div>
				<div class="stats">
					{#each h.stats as [lo, hi], k (k)}
						<div class="st"><img src={statIcon(k)} alt="" /><span class="sl">{STAT_LABELS[k]}</span><span class="pips">{#each Array(STAT_PIPS) as _, p (p)}<i class:on={p < lo} class:up={p >= lo && p < hi}></i>{/each}</span></div>
					{/each}
				</div>
				{#if !beta && (g.minions.length || Object.keys(g.tags).length)}
					<div class="tags">
						{#if g.minions.length}<span class="pref">Preferred minions: <b>{g.minions.map((m) => MINION_PREFS[m]).join(', ')}</b></span>{/if}
						{#each GUIDE_TAGS.filter((t) => g.tags[t]) as t (t)}<span class="tag" class:later={g.tags[t] === 2} title={g.tags[t] === 2 ? 'From round 2 or later' : 'From round 1'}>{t}</span>{/each}
					</div>
				{/if}
				{@render guideBlock('onart')}
			</div>
			{#if beta && (g.strengths.length || g.weaknesses.length)}
				<div class="swart" class:play={!!g2}>
					{#if g2}{#key h.id}<div class="pb">{@render playbook(g2)}</div>{/key}
					{:else}
					<div><h3>Strengths</h3><ul>{#each g.strengths as x, k (k)}<li class="good">{x}</li>{/each}</ul></div>
					<div><h3>Weaknesses</h3><ul>{#each g.weaknesses as x, k (k)}<li class="bad">{x}</li>{/each}</ul></div>
					{/if}
				</div>
			{/if}
		{:else if op}
			{#key op.id}
				<OpeningBoard bind:this={board} {op} {step} {turned} uid="hp" inset={{ t: 56, b: 16, l: 12, r: 12 }} interactive />
			{/key}
			<div class="bctl">
				<span class="seg2"><button class:on={side === 'orange'} class="o" on:click={() => setSide('orange')}>Atlanteans</button><button class:on={side === 'blue'} class="b" on:click={() => setSide('blue')}>Titans</button></span>
				<button class="cb turnb" class:on={turned} on:click={() => (turned = !turned)} title="View from the other end of the table" aria-label="Turn board"><Icon name="turn" /><span>Turn board</span></button>
				<button class="cb" on:click={() => board?.zoomBtn(1.25)} title="Zoom in" aria-label="Zoom in"><Icon name="plus" /></button>
				<button class="cb" on:click={() => board?.zoomBtn(0.8)} title="Zoom out" aria-label="Zoom out"><Icon name="minus" /></button>
				<button class="cb" on:click={() => board?.reset()} title="Recentre" aria-label="Recentre"><Icon name="target" /></button>
			</div>
			<div class="stepbadge">
				<button on:click={() => (step = Math.max(0, step - 1))} disabled={step <= 0} aria-label="Previous turn">‹</button>
				{#if step > 0}<span class="sdot" style:background={dotBg(op.turns[step - 1]?.cards)}></span><b>Turn {step}</b><em>{turnCards(op.turns[step - 1])}</em>{:else}<b>Whole round</b>{/if}
				<button on:click={() => (step = Math.min(4, step + 1))} disabled={step >= 4} aria-label="Next turn">›</button>
			</div>
		{:else}
			<div class="empty">
				<img class="logo" src={heroLogo(h.id)} alt="" />
				{#if status === 'loading'}<p>Loading openings…</p>
				{:else if status === 'missing'}<p>The openings table isn't set up yet.</p>
				{:else}<p>No openings for {h.name} yet.</p>{#if gm}<a class="build big" href="{base}/opening-builder?hero={h.id}&new=1"><Icon name="plus" /> Build the first one</a>{/if}{/if}
			</div>
		{/if}
	</section>

	<!-- ───── side (the card / the turns) ───── -->
	<aside class="side">
		{#if tab === 'overview'}
			{#if !phone}<div class="prev">
				{#if shownCard != null && cards[shownCard]}<div class="pcard"><Card heroId={h.id} card={cards[shownCard]} noNumbers /></div>{/if}
			</div>{/if}
		{:else if op}
			<!-- one opening at a time: ‹ › on the panel's sides; title · details · the cards turn by turn (the big board on the left shows the plan) -->
			<div class="opcard">
				<button class="onav" on:click={() => shuffle(-1)} disabled={list.length < 2} aria-label="Previous opening" title="Previous opening (↑)">‹</button>
				<div class="opinfo" use:fitType={op.id + step}>
					<div class="ohead">
						<h2>{op.name}</h2>
						<span class="ocount">{opIdx + 1} / {list.length}</span>
					</div>
					{#if list.length > 1}<div class="odots">{#each list as o (o.id)}<button class:on={o.id === selId} on:click={() => pick(o.id)} title={o.name} aria-label={o.name}></button>{/each}</div>{/if}
					<div class="ochips">{#if op.lane}<span>{LANES[op.lane]}</span>{/if}{#if op.size !== 'any'}<span>{SIZES[op.size]}</span>{/if}</div>
					{#if op.goal}<div class="goal">{#each op.goal.split(/\n+/).filter(Boolean) as para, k (k)}<p>{para}</p>{/each}</div>{/if}
					{#if op.runes?.some(Boolean)}
						<div class="oprunes"><span>Runes</span>{#each [0, 1, 2, 3] as k (k)}<span class="orc" class:key={!!op.runeKey?.[k]} title="Turn {k + 1}{op.runeKey?.[k] ? ' · important' : ''}"><small>{['I', 'II', 'III', 'IV'][k]}</small>{#if op.runes[k]}<RuneMark rune={op.runes[k] ?? null} size={26} on={!!op.runeKey?.[k]} />{:else}<i>any</i>{/if}</span>{/each}</div>
					{/if}
					<ol class="steps">
						<li><button class="all" class:on={step === 0} on:click={() => (step = 0)}><span class="tn">All</span><b>Whole round</b></button></li>
						{#each [1, 2, 3, 4] as t (t)}
							{@const tt = op.turns[t - 1]}
							<li><button class:on={step === t} on:click={() => (step = t)}>
								<span class="tn">Turn {t}</span>
								<span class="dots">{#each tt?.cards ?? [] as c (c)}<i style:background={CARD_HEX[c]}></i>{/each}</span>
								<b>{turnCards(tt)}</b>
								{#if tt?.note}<small>{tt.note}</small>{/if}
							</button></li>
						{/each}
					</ol>
				</div>
				<button class="onav" on:click={() => shuffle(1)} disabled={list.length < 2} aria-label="Next opening" title="Next opening (↓)">›</button>
			</div>
		{:else}
			<div class="opinfo"><p class="goal muted">Openings are a hero's round-1 plans, turn by turn.</p></div>
		{/if}
	</aside>

	<!-- ───── strip (the guide; the openings tab has none — the side panel steps through them) ───── -->
	{#if tab === 'overview'}
	<section class="strip">
			<div class="ov">
				<div class="col gph">{@render guideBlock('instrip')}</div>
				<div class="col hand">
					<h3>Starting hand</h3>
					{#if phone && shownCard != null && cards[shownCard]}<div class="phcard"><div class="pcard"><Card heroId={h.id} card={cards[shownCard]} noNumbers /></div></div>{/if}
					<div class="spread">
						{#each hand as i (i)}<button class="hc" class:on={shownCard === i} on:click={() => (preview = i)} aria-label={cards[i]?.name}><Card heroId={h.id} card={cards[i]} noNumbers /></button>{/each}
					</div>
				</div>
				<div class="col mu">
					<h3>Matchups
						{#if gl && !beta}<span class="msw"><button class:on={src === 'local'} on:click={() => (srcPick = 'local')}>Local</button><button class:on={src === 'global'} on:click={() => (srcPick = 'global')}>Global</button></span>{/if}</h3>
					<div class="mgrid">
						{#each muRows as r (r.label)}
							<small>{r.label}</small>
							{#each [0, 1, 2] as k (k)}{@const f = r.faces[k]}{#if beta}<span class="mcell">{#if f}<span class="mface" style={portraitCss(f.id)} title={f.tip}></span><em>{f.wl ?? ''}</em>{:else}<span class="mface vac"></span><em></em>{/if}</span>{:else if f}<span class="mface" style={portraitCss(f.id)} title={f.tip}></span>{:else}<span class="mface vac"></span>{/if}{/each}
						{/each}
					</div>
				</div>
				{#if gm && (gl || hasLocal || beta)}<div class="col gcol">{#if beta}<h3>Record</h3>{/if}{@render globalBox('instrip')}</div>{/if}
			</div>
	</section>
	{/if}
</div>

<style>
	.hpage { position: fixed; inset: 0; display: grid; grid-template-columns: minmax(0, 1fr) clamp(290px, 28vw, 440px); grid-template-rows: 52px minmax(0, 1fr) clamp(220px, 30vh, 300px);
		gap: 10px; padding: 0 10px 10px; box-sizing: border-box; color: var(--ink); background: var(--abyss); }
	button { font: inherit; color: inherit; }
	.bar { grid-column: 1 / -1; display: flex; align-items: center; gap: 14px; margin: 0 -10px; padding: 0 14px; background: rgba(3, 10, 20, 0.92); border-bottom: 1px solid var(--brass-line); }
	.ib { display: grid; place-items: center; width: 34px; height: 34px; border-radius: 9px; border: 1px solid var(--hair); color: var(--ink-2); }
	.ttl { font-size: 13px; letter-spacing: 0.16em; text-transform: uppercase; color: var(--brass-hi); }
	.sr { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); }
	select { padding: 5px 28px 5px 10px; border-radius: 8px; border: 1px solid var(--hair); background-color: rgba(4, 14, 26, 0.8); color: var(--ink); font: inherit; font-size: 14px; }
	select option { color: #f5f1e8; background: #0c1c30; }
	.tabs { display: flex; gap: 2px; height: 100%; }
	.tabs button { position: relative; display: flex; align-items: center; gap: 6px; padding: 0 16px; border: 0; background: none; color: var(--ink-3); font-size: 15px; cursor: pointer; border-bottom: 2px solid transparent; }
	.tabs button.on { color: var(--brass-hi); border-bottom-color: var(--brass); }
	.tabs i { font-style: normal; font-size: 11px; min-width: 18px; height: 18px; display: grid; place-items: center; border-radius: 9px; background: var(--brass-faint); color: var(--brass-hi); }
	.build { margin-left: auto; display: inline-flex; align-items: center; gap: 6px; padding: 6px 12px; border-radius: 9px; font-size: 13px; color: var(--ink-dark); background: linear-gradient(180deg, var(--brass-hi), var(--brass)); }
	.build.big { margin: 6px 0 0; font-size: 15px; padding: 9px 16px; }

	.stage, .side, .strip { position: relative; min-width: 0; min-height: 0; overflow: hidden; border-radius: 16px; border: 1px solid var(--hair); background: var(--glass); }
	.stage { grid-column: 1; grid-row: 2; }
	.side { grid-column: 2; grid-row: 2; }
	.strip { grid-column: 1 / -1; grid-row: 3; }
	/* openings: the board fills the left, one tall panel on the right */
	.hpage.opt { grid-template-columns: minmax(0, 1fr) max(clamp(360px, 32vw, 540px), var(--pw, 0px)); }
	.opt .stage, .opt .side { grid-row: 2 / 4; }

	/* overview: the painting */
	.art { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }
	.art.flip { transform: scaleX(-1); }
	.shade { position: absolute; inset: 0; background: linear-gradient(90deg, rgba(3, 10, 20, 0.92) 0%, rgba(3, 10, 20, 0.6) 36%, rgba(3, 10, 20, 0) 64%), linear-gradient(0deg, rgba(3, 10, 20, 0.7), transparent 40%); }
	.id { position: absolute; left: 32px; top: 26px; bottom: 20px; width: min(880px, 64%); display: flex; flex-direction: column; gap: 10px; overflow: hidden; }
	.logo { width: 68px; height: 68px; object-fit: contain; filter: drop-shadow(0 4px 12px rgba(0, 0, 0, 0.6)); }
	.name { margin: 0; font-size: clamp(40px, 5.4vw, 76px); line-height: 0.95; font-weight: inherit; color: #fff; text-shadow: 0 6px 30px rgba(0, 0, 0, 0.6); }
	.name span { display: block; margin-top: 0.06em; font-size: 0.42em; line-height: 1; color: var(--brass-hi); letter-spacing: 0.04em; white-space: nowrap; }
	.meta { display: flex; flex-wrap: wrap; align-items: center; gap: 7px; }
	.stars { display: flex; gap: 2px; }
	.stars img { width: 18px; height: 18px; }
	.sep { width: 1px; height: 18px; background: var(--brass-line); margin: 0 3px; }
	.role { display: inline-flex; align-items: center; gap: 5px; padding: 3px 10px 3px 5px; border-radius: 999px; font-size: 13px; color: var(--ink-2); background: rgba(4, 14, 26, 0.6); border: 1px solid var(--hair); }
	.role img { width: 18px; height: 18px; }
	.beta .id .meta { flex-wrap: nowrap; gap: calc(7px * var(--rk, 1)); min-width: 0; }
	.beta .id .meta .role { flex: none; white-space: nowrap; font-size: calc(13px * var(--rk, 1)); padding: calc(3px * var(--rk, 1)) calc(10px * var(--rk, 1)) calc(3px * var(--rk, 1)) calc(5px * var(--rk, 1)); gap: calc(5px * var(--rk, 1)); }
	.beta .id .meta .role img { width: calc(18px * var(--rk, 1)); height: calc(18px * var(--rk, 1)); }
	.beta .id .meta .stars { flex: none; }
	.beta .id .meta { width: max-content; max-width: 100%; }
	/* the complexity stars in the painting's top right corner */
	.corner { position: absolute; top: 12px; right: 22px; z-index: 2; display: flex; flex-direction: row-reverse; flex-wrap: wrap; justify-content: flex-start; align-items: center; gap: 8px; max-width: calc(100% - 140px); }
	.cdesc { position: absolute; top: 72px; right: 22px; z-index: 2; width: min(320px, calc(100% - 44px)); margin: 0; padding: 10px 14px; border-radius: 10px;
		font-size: 15px; line-height: 1.4; text-wrap: pretty; color: var(--ink, #eef2f8); background: rgba(4, 12, 24, .9); border: 1px solid color-mix(in srgb, var(--cc) 45%, transparent);
		box-shadow: inset 3px 0 0 var(--cc), 0 6px 18px rgba(0, 0, 0, .45); }
	.corner .stars { gap: 4px; padding: 6px 10px; border-radius: 999px; background: rgba(3, 10, 20, 0.6); border: 1px solid var(--hair); }
	.corner .stars img { width: 22px; height: 22px; }
	.corner .sn { display: none; font-style: normal; font-size: 15px; color: var(--brass-hi, #f3d48a); line-height: 1; }
	/* a class = its painted medal; open = the name slides out of it on a plate in the class colour */
	.hcl { display: inline-flex; align-items: center; height: 46px; padding: 0; border: 0; background: none; font: inherit; cursor: pointer; }
	.hmed { position: relative; z-index: 1; height: 46px; width: auto; max-width: none; filter: drop-shadow(0 2px 3px rgba(0, 0, 0, .6)); }
	.hnm { display: grid; grid-template-columns: 0fr; margin-left: 0; height: 30px; border-radius: 0 8px 8px 0; opacity: 0;
		background: linear-gradient(180deg, rgba(8, 18, 32, .92), rgba(4, 12, 24, .86)); border: 1px solid color-mix(in srgb, var(--cc) 55%, transparent); border-left: 0;
		transition: grid-template-columns .25s ease, margin-left .25s ease, opacity .2s ease; }
	.hnm > span { overflow: hidden; min-width: 0; display: flex; align-items: center; }
	.hnm b { font-weight: normal; white-space: nowrap; padding: 0 12px 0 22px; font-size: 15px; letter-spacing: .04em; text-transform: uppercase; color: var(--cc); }
	.hcl.open .hnm { grid-template-columns: 1fr; margin-left: -16px; opacity: 1; }
	.hcl:not(.open) .hnm { border-width: 0; }
	@media (hover: hover) { .hcl:hover .hmed { transform: scale(1.06); } }
	@media (prefers-reduced-motion: reduce) { .hnm { transition: none; } }
	@media (max-width: 760px) { .cdesc { top: 56px; right: 10px; width: min(300px, calc(100% - 20px)); font-size: 13.5px; padding: 8px 12px; }
		.corner { top: 10px; right: 54px; gap: 4px; max-width: calc(100% - 110px); } .corner .stars { padding: 4px 8px; } .corner .stars img { width: 18px; height: 18px; }
		.hcl, .hmed { height: 38px; } .hnm { height: 26px; } .hcl.open .hnm { margin-left: -13px; } .hnm b { font-size: 13px; padding: 0 9px 0 18px; }
		/* a name open on a phone: the stars shrink to one star + the count, so the row never wraps */
		.corner.named .stars img:not(:first-child) { display: none; } .corner.named .sn { display: inline; margin-left: 2px; } }
	.stats { display: grid; grid-template-columns: 1fr 1fr; gap: 8px 22px; margin-top: 6px; max-width: 520px; }
	.st { display: grid; grid-template-columns: 22px 86px 1fr; align-items: center; gap: 8px; font-size: 14px; color: var(--ink-2); }
	.st img { width: 20px; height: 20px; }
	.pips { display: flex; gap: 3px; }
	/* pips read on every painting: a dark rim round each, dark empty slots, bright white filled ones */
	.pips i { flex: 1; height: 8px; border-radius: 2px; background: rgba(6, 10, 18, 0.72); box-shadow: 0 0 0 1px rgba(0, 0, 0, 0.85), inset 0 0 0 1px rgba(255, 255, 255, 0.14); }
	.pips i.on { background: linear-gradient(180deg, #ffffff, #dfe7f2); box-shadow: 0 0 0 1px rgba(0, 0, 0, 0.9), 0 0 6px rgba(255, 255, 255, 0.35); }
	.pips i.up { background: rgba(6, 10, 18, 0.72); box-shadow: 0 0 0 1px rgba(0, 0, 0, 0.9), inset 0 0 0 1.5px #ffd75e; }
	.tags { display: flex; flex-wrap: wrap; align-items: center; gap: 7px; margin-top: 4px; }
	.pref { font-size: 14px; color: var(--ink-2); margin-right: 6px; }
	.pref b { font-weight: 400; color: var(--ink); }
	.tag { padding: 3px 14px; font-size: 13px; color: #fff; background: #111318; clip-path: polygon(10px 0, calc(100% - 10px) 0, 100% 50%, calc(100% - 10px) 100%, 10px 100%, 0 50%); }
	.tag.later { background: #6b7280; }

	/* overview: the GLOBAL panel (on the painting; on phones a block in the strip) */
	.gbox { display: flex; flex-direction: column; gap: 6px; padding: 12px 14px; border-radius: 12px; border: 1px solid rgba(64, 196, 186, 0.45); background: rgba(3, 10, 20, 0.86); font-size: 13px; color: var(--ink-2); }
	.ghd { display: flex; flex-wrap: nowrap; align-items: center; gap: 6px; margin-bottom: 2px; min-width: 0; }
	.gsw { flex: none; padding: 1px 7px; border-radius: 4px; border: 1px solid rgba(64, 196, 186, 0.55); background: none; color: #8fdcd5; font: inherit; font-size: 10px; letter-spacing: 0.08em; text-transform: uppercase; cursor: pointer; }
	.gsw.on { color: #071c1b; background: #40c4ba; border-color: #40c4ba; }
	.gt { margin-left: auto; flex: none; padding: 1px 8px; border-radius: 999px; font-size: 10.5px; white-space: nowrap; }
	.gt.beginner { color: #6be39a; background: rgba(53, 208, 122, 0.14); }
	.gt.skill { color: #c9a2ff; background: rgba(123, 69, 201, 0.25); }
	.gl2 { display: flex; align-items: baseline; justify-content: space-between; gap: 8px; margin-top: 2px; }
	.gl2 span, .gl2 b { white-space: nowrap; } /* 'Hero impact' never breaks onto a second line (2026-11-19) */
	.gl2 b { font-weight: 400; font-size: 18px; color: #fff; }
	.gl2 b.up { color: #6be39a; }
	.gl2 b.down { color: #ff7d73; }
	.gl2 small { font-size: 11px; color: var(--ink-3); }
	.gsplit { position: relative; height: 5px; border-radius: 3px; background: #d9434e; overflow: hidden; }
	.gsplit i { position: absolute; inset: 0; background: #35d07a; transform-origin: left; transform: scaleX(var(--v)); }
	.gimp { position: relative; height: 10px; border-radius: 5px; background: rgba(255, 255, 255, 0.08); }
	.gimp::after { content: ''; position: absolute; left: 50%; top: -2px; bottom: -2px; width: 1px; background: var(--ink-3); }
	.gimp em { position: absolute; top: 0; bottom: 0; left: calc(var(--a) * 100%); right: calc((1 - var(--b)) * 100%); border-radius: 5px; background: rgba(255, 255, 255, 0.16); }
	.gimp i { position: absolute; top: 2px; width: 6px; height: 6px; margin-left: -3px; left: calc(var(--v) * 100%); border-radius: 50%; background: #fff; }
	.gsm { display: flex; justify-content: space-between; gap: 6px; font-size: 11px; color: var(--ink-3); }
	.gstk { display: flex; height: 16px; border-radius: 4px; overflow: hidden; }
	.gstk i { display: grid; place-items: center; min-width: 0; overflow: hidden; white-space: nowrap; font-style: normal; font-size: 10.5px; color: #fff; }
	.gstk .w0 { background: #8a4fd0; }
	.gstk .w1 { background: #1f9e74; }
	.gstk .w2 { background: #c75d2a; }
	.gstk .w3 { background: #6f7a8c; }
	.gstk.none, .gsplit.none { background: rgba(255, 255, 255, 0.08); }
	/* desktop: the four victory types always on ONE line (2026-12-23, the user) — the type shrinks with the panel's width */
	.gleg { display: flex; flex-wrap: nowrap; justify-content: space-between; gap: 2px 6px; font-size: 11px; color: var(--ink-3); container-type: inline-size; }
	.gleg span { display: inline-flex; align-items: center; gap: 3px; white-space: nowrap; min-width: 0; font-size: clamp(8px, calc((100cqw - 96px) / 25), 11px); }
	.gleg .lx { font-style: normal; }
	/* a narrow panel: short names (the full one is the tooltip), sized to what's left */
	@container (max-width: 330px) {
		.gleg .lx { display: none; }
		.gleg span { font-size: clamp(7px, calc((100cqw - 84px) / 17.5), 11px); }
	}
	@container (max-width: 190px) { .gleg span :global(.stk) { width: 12px !important; height: 12px !important; } .gleg span { gap: 2px; font-size: clamp(7px, calc((100cqw - 66px) / 17.5), 11px); } }
	/* a portrait tablet's panel is too narrow for one line: two rows of two */
	@container (max-width: 160px) { .gleg span { font-size: 9px; } }
	@media (min-width: 761px) and (max-width: 900px) { .gleg { display: grid; grid-template-columns: 1fr 1fr; gap: 3px 8px; } }
	.gleg :global(.stk) { flex: none; }

	/* openings: the board and its controls */
	.bctl { position: absolute; left: 12px; top: 12px; display: flex; gap: 8px; z-index: 2; }
	.seg2 { display: inline-flex; padding: 3px; gap: 3px; border-radius: 10px; background: rgba(3, 10, 20, 0.85); border: 1px solid var(--hair); }
	.seg2 button { padding: 5px 12px; border: 0; border-radius: 7px; background: none; color: var(--ink-2); font-size: 13px; cursor: pointer; }
	.seg2 button.on.o { color: #fff; background: var(--orange); }
	.seg2 button.on.b { color: #fff; background: var(--blue); }
	.cb { display: inline-flex; align-items: center; gap: 6px; padding: 0 12px; height: 36px; border-radius: 10px; border: 1px solid var(--hair); background: rgba(3, 10, 20, 0.85); color: var(--ink-2); font-size: 13px; cursor: pointer; }
	.cb.on { color: var(--ink-dark); background: linear-gradient(180deg, var(--brass-hi), var(--brass)); }
	.cb :global(svg) { width: 16px; height: 16px; }
	.stepbadge { position: absolute; left: 50%; bottom: 14px; transform: translateX(-50%); z-index: 2; display: flex; align-items: center; gap: 10px; padding: 6px 8px; border-radius: 999px; background: rgba(3, 10, 20, 0.88); border: 1px solid var(--brass-line); }
	.stepbadge b { font-weight: 400; font-size: 17px; color: #fff; }
	.stepbadge em { font-style: normal; font-size: 13px; color: var(--ink-2); }
	.stepbadge button { width: 30px; height: 30px; border-radius: 50%; border: 1px solid var(--hair); background: none; font-size: 18px; line-height: 1; cursor: pointer; }
	.stepbadge button:disabled { opacity: 0.3; cursor: default; }
	.sdot { width: 14px; height: 14px; border-radius: 50%; box-shadow: 0 0 0 2px #fff; }
	.empty { position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 8px; color: var(--ink-2); }

	/* the side: a card / the turns */
	.prev { position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 10px; padding: 16px; }
	.pcard { position: relative; height: 100%; max-width: 100%; aspect-ratio: 1192 / 1664; }
	.pcard :global(.card) { position: absolute; inset: 0; }
	.opinfo { position: absolute; inset: 0; display: flex; flex-direction: column; gap: 10px; padding: 18px; overflow-y: auto; }
	.opcard { position: absolute; inset: 0; display: grid; grid-template-columns: 30px minmax(0, 1fr) 30px; }
	.opcard .opinfo { --fk: 1; position: relative; inset: auto; min-height: 0; gap: calc(10px * var(--fk)); padding: calc(16px * var(--fk)) calc(10px * var(--fk)); scrollbar-width: thin; }
	.onav { display: grid; place-items: center; padding: 0; border: 0; background: rgba(255, 255, 255, 0.025); color: var(--brass-hi); font-size: 30px; line-height: 1; cursor: pointer; }
	.onav:first-child { border-right: 1px solid var(--hair); }
	.onav:last-child { border-left: 1px solid var(--hair); }
	.onav:hover:not(:disabled) { background: var(--brass-faint); color: #fff; }
	.onav:disabled { opacity: 0.25; cursor: default; }
	.ohead { display: flex; align-items: baseline; gap: 10px; }
	.ohead h2 { flex: 1; min-width: 0; }
	.ocount { flex: none; font-size: calc(12px * var(--fk, 1)); letter-spacing: 0.1em; color: var(--ink-3); }
	.odots { display: flex; flex-wrap: wrap; gap: 5px; margin-top: -4px; }
	.odots button { width: calc(8px * var(--fk, 1)); height: calc(8px * var(--fk, 1)); padding: 0; border-radius: 50%; border: 0; background: rgba(255, 255, 255, 0.18); cursor: pointer; }
	.odots button.on { background: var(--brass-hi); }
	.goal p { margin: 0 0 0.6em; }
	.goal p:last-child { margin-bottom: 0; }
	.opinfo h2 { margin: 0; font-weight: 400; font-size: calc(26px * var(--fk, 1)); color: #fff; line-height: 1.1; text-wrap: balance; }
	.ochips { display: flex; gap: 6px; }
	.ochips span { padding: 0.15em 0.85em; border-radius: 999px; font-size: calc(12px * var(--fk, 1)); color: var(--brass-hi); border: 1px solid var(--brass-line); }
	/* Current | New guide switch (beta) + the new guide's parts */
	.ghead { display: flex; align-items: center; justify-content: space-between; gap: 10px; }
	.gver { display: inline-flex; flex: none; border: 1px solid var(--hair); border-radius: 999px; overflow: hidden; }
	.gver button { padding: 3px 11px; border: 0; background: rgba(3, 10, 20, .5); font: inherit; font-size: 12px; letter-spacing: .06em; text-transform: uppercase; color: var(--ink-2); cursor: pointer; }
	.gver button.on { background: linear-gradient(180deg, var(--brass-hi), var(--brass)); color: var(--ink-dark, #1a1206); }
	.gsub { margin: 8px 0 2px; font-size: 12px; font-weight: 400; letter-spacing: .14em; text-transform: uppercase; color: var(--brass-hi); }
	.gtips { margin: 0; padding: 0; list-style: none; display: flex; flex-direction: column; gap: 5px; }
	.gtips li { position: relative; padding-left: 14px; font-size: 14px; line-height: 1.45; color: var(--ink); }
	.gtips li::before { content: ''; position: absolute; left: 1px; top: .55em; width: 6px; height: 6px; transform: rotate(45deg); background: var(--brass); }
	.gline { margin: 6px 0 0; font-size: 14px; line-height: 1.45; color: var(--ink); }
	.gline b { font-weight: 400; margin-right: 6px; font-size: 12px; letter-spacing: .12em; text-transform: uppercase; color: #c9a3ff; }
	.gline.warn b { color: #ff9a7a; }
	/* the new guide is longer: on the painting its box takes all the free height above it instead of the fixed --dh */
	.sw.hide { display: none !important; }
	.beta .swart.play { gap: 0; }
	.beta .swart.play .gsub { margin-top: 0; }
	.beta .swart.play .gtips li, .beta .swart.play .gline { font-size: 14px; line-height: 1.42; }
	/* on the painting at desktop widths the play notes live in .swart; elsewhere (≤ 1100 wide, phones' strip) under the overview */
	@media (min-width: 1101px) { .beta .guide.onart .g2more { display: none; } }
	/* the new overview is a single paragraph: its box fits the text instead of the fixed height */
	@media (min-width: 1101px) { .beta .guide.onart.gnew, .beta .guide.onart.gnew .gbody { flex: 0 0 auto; } }
	.fun { margin: 6px 0 0; font-size: 13px; line-height: 1.4; color: var(--ink-2); }
	.fun b { font-weight: 400; color: var(--brass-hi); margin-right: 4px; }
	.oprunes { display: flex; align-items: center; gap: 8px; font-size: calc(11px * var(--fk, 1)); letter-spacing: 0.12em; text-transform: uppercase; color: var(--ink-3); }
	.orc { display: flex; flex-direction: column; align-items: center; gap: 2px; padding: 3px; border-radius: 8px; }
	.orc.key { box-shadow: inset 0 0 0 1px #fde047; }
	.orc small { font-size: 10px; letter-spacing: 0; color: var(--brass-hi); }
	.orc i { font-style: normal; font-size: 10px; text-transform: none; letter-spacing: 0; }
	.goal { margin: 0; font-size: calc(14px * var(--fk, 1)); line-height: 1.45; max-width: 62ch; color: var(--ink-2); white-space: pre-wrap; }
	.steps { list-style: none; margin: 4px 0 0; padding: 0; display: flex; flex-direction: column; gap: calc(6px * var(--fk, 1)); }
	.steps button { width: 100%; display: grid; grid-template-columns: calc(62px * var(--fk, 1)) auto 1fr; align-items: center; gap: calc(4px * var(--fk, 1)) calc(10px * var(--fk, 1)); padding: calc(7px * var(--fk, 1)) calc(12px * var(--fk, 1)); border-radius: 11px; border: 1px solid var(--hair); background: rgba(255, 255, 255, 0.03); text-align: left; cursor: pointer; }
	.steps button.on { border-color: var(--brass); background: var(--brass-faint); }
	.steps .tn { font-size: calc(12px * var(--fk, 1)); letter-spacing: 0.1em; text-transform: uppercase; color: var(--brass-hi); }
	.steps b { font-weight: 400; font-size: calc(15px * var(--fk, 1)); color: #fff; }
	.steps small { grid-column: 1 / -1; font-size: calc(13px * var(--fk, 1)); line-height: 1.35; color: var(--ink-2); white-space: pre-wrap; }
	.steps .all { grid-template-columns: calc(62px * var(--fk, 1)) 1fr; }
	.dots { display: flex; gap: 3px; }
	.dots i { width: calc(12px * var(--fk, 1)); height: calc(12px * var(--fk, 1)); border-radius: 50%; box-shadow: 0 0 0 1.5px rgba(255, 255, 255, 0.8); }
	.muted { color: var(--ink-3); }

	/* the strip: the guide */
	/* the strip: the hand takes whatever the other two leave; nothing in it scrolls */
	.ov { position: absolute; inset: 0; display: grid; gap: 26px; padding: 14px 18px;
		/* the hand's column is just as wide as five cards of the strip's full height (it shrinks when the window can't
		   spare that); Matchups sits centred in what's left */
		--hw: calc((clamp(220px, 30vh, 300px) - 58px) * 1192 / 1664 * 5 + 32px);
		grid-template-columns: minmax(0, var(--hw)) minmax(330px, 1fr) auto; }
	.col.mu { justify-self: center; width: min(100%, 400px); }
	.col.hand, .col.mu, .col.gcol { overflow: hidden; }
	.col.gcol { width: clamp(330px, 26vw, 420px); justify-content: center; }
	.col.gcol .gbox { flex: 1; min-height: 0; justify-content: center; }
	.gcells { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 10px 18px; }
	.gcell { display: flex; flex-direction: column; gap: 5px; min-width: 0; }
	.gcell.wide { grid-column: 1 / -1; }
	/* narrower windows: the panel on the painting takes more of its width (room, not a scrollbar) */
	@media (max-width: 1280px) and (min-width: 761px) { .stage .id { width: min(880px, 82%); } }
	/* short windows: a tighter header on the painting so the guide below it fits without scrolling */
	@media (max-height: 860px) and (min-width: 761px) {
		.stage .id { top: 16px; bottom: 14px; gap: 7px; }
		.id .logo { width: 46px; height: 46px; }
		.id .name { font-size: clamp(34px, 7vh, 60px); }
		.id .stats { gap: 4px 22px; margin-top: 2px; }
		.id .guide.onart { margin-top: 4px; padding: 9px 12px; gap: 4px; }
		.id .guide .over p, .id .guide .sw li { font-size: 13px; line-height: 1.4; }
		.id .guide .sw ul { gap: 2px; }
	}
	/* narrower windows: the matchup labels go above their faces and the stats panel slims, so the hand keeps room */
	@media (max-width: 1280px) and (min-width: 761px) {
		.col.mu .mgrid { grid-template-columns: repeat(3, 34px); gap: 2px 8px; margin-top: 2px; }
		.col.mu .mgrid small { grid-column: 1 / -1; padding: 4px 0 0; }
		.col.mu .mgrid .mface { width: 34px; height: 34px; }
		.ov .col.gcol { width: 300px; }
		.strip .ov { gap: 18px; grid-template-columns: minmax(0, var(--hw)) minmax(190px, 1fr) auto; }
		.col.mu h3 { flex-wrap: nowrap; letter-spacing: 0.1em; }
		.col.mu .msw button { padding: 2px 6px; font-size: 9.5px; }
	}
	.col.gph { display: none; }
	/* the guide on the painting: fills what is left under the stats, scrolls if long */
	.guide { display: flex; flex-direction: column; gap: 6px; min-height: 0; }
	.guide.onart { flex: 0 1 auto; margin-top: 8px; padding: 12px 14px; border-radius: 12px; background: rgba(3, 10, 20, 0.55); border: 1px solid var(--hair); overflow-y: auto; scrollbar-width: thin; max-width: none; }
	.guide .sw { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; margin-top: 4px; }
	.guide .over { display: flex; flex-direction: column; gap: 6px; }
	.col { min-width: 0; min-height: 0; display: flex; flex-direction: column; gap: 6px; overflow-y: auto; scrollbar-width: thin; }
	h3 { margin: 0; font-weight: 400; font-size: 12px; letter-spacing: 0.16em; text-transform: uppercase; color: var(--brass-hi); }
	.over p { margin: 0; font-size: 14px; line-height: 1.5; color: var(--ink); }
	.over p.auto { color: var(--ink-2); }
	.sw ul { margin: 0 0 8px; padding: 0; list-style: none; display: flex; flex-direction: column; gap: 4px; }
	.sw li { font-size: 14px; padding-left: 14px; position: relative; }
	.sw li::before { content: ''; position: absolute; left: 0; top: 0.5em; width: 7px; height: 7px; border-radius: 50%; }
	.sw li.good::before { background: #35d07a; }
	.sw li.bad::before { background: #ef5a4b; }
	.hand { overflow: visible; }
	/* the hand's cards get a size from the strip's height (an aspect-ratio box sized by height alone has no width
	   for the grid to measure, and the cards spilled over Matchups) */
	/* the cards fill the column: as tall as the strip allows, unless five side by side would be too wide */
	.col.hand { container-type: size; }
	.spread { --ch: min(calc(100cqh - 30px), calc((100cqw - 32px) / 5 * 1664 / 1192)); display: flex; gap: 8px; }
	.hc { position: relative; flex: none; height: var(--ch); width: calc(var(--ch) * 1192 / 1664); padding: 0; border: 0; border-radius: 8px; background: none; cursor: pointer; transition: transform 0.15s; }
	.hc :global(.card) { position: absolute; inset: 0; }
	.hc:hover { transform: translateY(-3px); }
	.hc.on { box-shadow: 0 0 0 3px var(--brass); }
	.mu h3 { display: flex; align-items: center; flex-wrap: wrap; gap: 4px 0; }
	.msw { margin-left: auto; display: inline-flex; border: 1px solid var(--brass-line); border-radius: 6px; overflow: hidden; }
	.msw button { padding: 2px 8px; border: 0; background: none; color: var(--ink-3); font: inherit; font-size: 10.5px; letter-spacing: 0.06em; cursor: pointer; }
	.msw button.on { background: var(--brass-line); color: var(--brass-hi); }
	.mgrid { display: grid; grid-template-columns: auto repeat(3, 46px); justify-content: start; align-items: center; gap: 12px 10px; margin-top: 10px; }
	.mgrid small { padding-right: 8px; }
	.mgrid small { font-size: 12px; color: var(--ink-3); white-space: nowrap; }
	.mface.vac { background: none; box-shadow: none; border: 1px dashed var(--hair); }
	.mface { display: block; width: 46px; height: 46px; border-radius: 50%; background-repeat: no-repeat; background-color: #0b101a; box-shadow: 0 0 0 2px var(--brass-line); }


	/* ── the beta layout ── */
	/* the name, stats and overview sit at the foot of the painting (the face stays clear above) */
	.beta .stage .id { justify-content: flex-end; left: 66px; }
	.beta .id .logo { width: 116px; height: 116px; }
	/* the logo over the name; on short windows beside it (room for the overview, no scrolling) */
	.nmrow { display: flex; flex-direction: column; align-items: flex-start; gap: 10px; }
	@media (max-height: 860px) and (min-width: 761px) { .beta .nmrow { flex-direction: row; align-items: center; gap: 14px; } .beta .id .logo { width: 84px; height: 84px; } .beta .guide.onart .over p { font-size: 13.5px; line-height: 1.4; } .beta .id .meta { margin-top: -4px; } }
	@media (max-height: 790px) and (min-width: 761px) { .beta .id .logo { width: 72px; height: 72px; } .beta .stage .id { gap: 6px; } }
	/* ‹ › down the art box's sides: the previous / next hero */
	.hnav { position: absolute; top: 50%; z-index: 2; width: 46px; height: 46px; margin-top: -23px; display: grid; place-items: center; padding: 0;
		border-radius: 50%; border: 1px solid var(--brass-line); background: rgba(3, 10, 20, 0.72); color: var(--brass-hi); cursor: pointer;
		box-shadow: 0 4px 14px rgba(0, 0, 0, 0.45); transition: background-color 0.15s, color 0.15s, border-color 0.15s; }
	.hnav svg { width: 24px; height: 24px; fill: none; stroke: currentColor; stroke-width: 2.6; stroke-linecap: round; stroke-linejoin: round; }
	.hnav.l { left: 10px; }
	.hnav.r { right: 10px; }
	.hnav:hover { color: var(--ink-dark); background: linear-gradient(180deg, var(--brass-hi), var(--brass)); border-color: var(--brass-hi); }
	.beta .swart { position: absolute; right: 66px; bottom: 20px; width: var(--sww); display: flex; flex-direction: column; gap: 12px;
		padding: 14px 16px; border-radius: 12px; background: rgba(3, 10, 20, 0.72); border: 1px solid var(--hair); }
	.beta .swart ul { margin: 6px 0 0; padding: 0; list-style: none; display: flex; flex-direction: column; gap: 5px; }
	.beta .swart li { font-size: 15px; padding-left: 14px; position: relative; }
	.beta .swart li::before { content: ''; position: absolute; left: 0; top: 0.5em; width: 7px; height: 7px; border-radius: 50%; }
	.beta .swart li.good::before { background: #35d07a; }
	.beta .swart li.bad::before { background: #ef5a4b; }
	.beta .stage .id { width: min(760px, calc(100% - var(--sww) - 66px - 66px - 20px)); }
	.beta .stage { --sww: clamp(330px, 32%, 420px); }
	/* wide: strengths / weaknesses in their own panel on the art's right; narrow: back under the overview, full width */
	@media (min-width: 1101px) { .beta .guide.onart .sw { display: none; } }
	@media (max-width: 1100px) and (min-width: 761px) { .beta .swart { display: none; } .beta .stage .id { width: calc(100% - 132px); } }
	@media (max-width: 1280px) and (min-width: 761px) { .beta .stage { --sww: clamp(290px, 31%, 340px); } .beta .swart li { font-size: 14px; } }
	/* too narrow for two stats a row (the pips shrank to slivers): one column, the pips a fixed width */
	@container (max-width: 520px) { .beta .stats { grid-template-columns: max-content; gap: 3px 0; } .beta .stats .st { grid-template-columns: 22px 92px 170px; } }
	.beta .stage .id { container-type: inline-size; }
	.beta .guide.onart .over p { font-size: 15px; }
	.beta .mgrid { grid-template-columns: auto repeat(3, 44px); gap: 4px 12px; margin-top: 8px; }
	.mcell { display: flex; flex-direction: column; align-items: center; gap: 2px; }
	.mcell .mface { width: 40px; height: 40px; }
	@media (max-height: 860px) and (min-width: 761px) { .beta .mgrid { gap: 2px 10px; margin-top: 4px; } .mcell .mface { width: 36px; height: 36px; } }
	@media (max-width: 1280px) and (min-width: 761px) { .beta .col.mu .mgrid { grid-template-columns: repeat(3, 40px); gap: 0 10px; margin-top: 0; } .beta .col.mu .mgrid small { padding: 2px 0 0; } .beta .mcell .mface { width: 30px; height: 30px; } .beta .mcell em { height: 13px; line-height: 13px; font-size: 11px; } }
	/* make room, don't scroll: the beta's matchups carry a W–L under each face, so the strip is a little taller */
	@media (min-width: 761px) { .hpage.beta:not(.opt) { grid-template-rows: 52px minmax(0, 1fr) clamp(250px, 32vh, 300px); } }
	.mcell em { height: 14px; font-style: normal; font-size: 12px; line-height: 14px; color: var(--ink-2); font-variant-numeric: tabular-nums; }
	/* beta strip: three matching panels — the hand as wide as five full-height cards (≤ 52 %), Matchups and the stats
	   share the rest equally; the cards and the faces grow with the panel they sit in */
	/* every hero's detail boxes are the same size (≈ the median guide's overview): the text scrolls inside, no bar */
	.gbody { display: contents; }
	@media (min-width: 761px) {
		.beta .stage { --dh: clamp(120px, calc(100vh - 776px), 210px); }
		@media (max-height: 860px) { .beta .stage { --dh: clamp(112px, 19vh, 150px); } }
		.beta .guide.onart { flex: 0 0 var(--dh); min-height: 0; overflow: hidden; }
		.beta .guide.onart .gbody { display: flex; flex-direction: column; gap: 6px; flex: 1; min-height: 0;
			overflow-y: auto; scrollbar-width: none; overscroll-behavior: contain; }
		.beta .guide.onart .gbody::-webkit-scrollbar { display: none; }
		/* ≤ 1100 wide the strengths / weaknesses sit under the overview, outside its scrolling box: always in view */
		@media (max-width: 1100px) { .beta .guide.onart { flex: 0 0 auto; } .beta .guide.onart .gbody { flex: 0 0 calc(var(--dh) - 44px); } }
		.beta .gbody:global(.more) { mask-image: linear-gradient(to bottom, #000 calc(100% - 26px), transparent); -webkit-mask-image: linear-gradient(to bottom, #000 calc(100% - 26px), transparent); }
	}
	@media (min-width: 761px) {
		.hpage.beta:not(.opt) { --sh: clamp(260px, 33vh, 390px); grid-template-rows: 52px minmax(0, 1fr) var(--sh); }
		@media (max-width: 1100px) { .hpage.beta:not(.opt) { --sh: clamp(250px, 32vh, 330px); } }
		.beta .strip .ov { gap: 16px; padding: 14px 18px;
			grid-template-columns: min(calc((var(--sh) - 84px) * 1192 / 1664 * 5 + 62px), 52%) minmax(0, 1fr) minmax(0, 1fr); }
		.beta .strip .ov > .col.hand, .beta .strip .ov > .col.mu, .beta .strip .ov > .col.gcol {
			width: auto; justify-self: stretch; padding: 12px 14px; border-radius: 12px; border: 1px solid var(--hair); background: rgba(3, 10, 20, 0.6); }
		.beta .col.hand .spread { flex: 1; min-height: 0; justify-content: center; align-items: center; }
		.beta .col.gcol .gbox { border: 0; background: none; padding: 0; }
		.beta .col.mu { container-type: size; }
		.beta .col.mu .mgrid { --mf: clamp(30px, min(calc((100cqh - 112px) / 3), calc((100cqw - 150px) / 3)), 96px);
			grid-template-columns: auto repeat(3, var(--mf)); gap: 6px 14px; margin: auto 0; justify-content: center; }
		.beta .col.mu .mgrid small { grid-column: auto; padding: 0 6px 0 0; font-size: clamp(11px, calc(var(--mf) * 0.2), 14px); }
		.beta .col.mu .mcell .mface { width: var(--mf); height: var(--mf); }
		.beta .col.mu .mcell em { height: 18px; line-height: 18px; font-size: clamp(11px, calc(var(--mf) * 0.2), 15px); }
		/* a narrow panel: the labels go above their faces */
		@container (max-width: 240px) {
			.beta .col.mu .mgrid { --mf: clamp(24px, min(calc((100cqw - 28px) / 3), calc((100cqh - 146px) / 3)), 64px);
				grid-template-columns: repeat(3, var(--mf)); gap: 0 14px; }
			.beta .col.mu .mgrid small { grid-column: 1 / -1; padding: 2px 0 0; font-size: 11px; }
			.beta .col.mu .mcell em { height: 15px; line-height: 15px; font-size: 11px; }
		}
	}
	@media (max-width: 760px) {
		.beta .swart { display: none; }
		.beta .stage .id { left: 16px; width: calc(100% - 32px); }
		.beta .id .logo { width: 76px; height: 76px; }
		.hnav { top: 10px; width: 36px; height: 36px; margin-top: 0; } .hnav.l { left: 10px; } .hnav.r { right: 10px; }
		.hnav svg { width: 18px; height: 18px; }
	}

	@media (max-width: 760px) {
		/* the page scrolls: every row is as tall as what it holds (auto rows let the panels spill over each other) */
		.hpage, .hpage.beta:not(.opt) { position: absolute; min-height: 100%; grid-template-columns: 1fr; grid-template-rows: 52px 54vh max-content max-content; align-content: start; overflow-y: auto; }
		.bar { overflow-x: auto; gap: 8px; }
		.ttl { display: none; }
		.tabs button { padding: 0 9px; }
		.bctl { left: 8px; top: 8px; right: 8px; flex-wrap: wrap; gap: 6px; }
		.cb { height: 32px; padding: 0 9px; }
		.cb.turnb span { display: none; }
		.stepbadge b, .stepbadge em { white-space: nowrap; }
		.build { font-size: 0; padding: 7px; }
		.stage { grid-row: 2; }
		/* phones (2026-12-22, the user): the hero, then the details (strip), then the card viewer */
		.side { grid-column: 1; grid-row: 4; min-height: 280px; }
		/* the picked card large enough to read: as wide as the panel (never taller than the screen), the panel fits it */
		.side:not(:has(.opcard)) { min-height: max-content; }
		.prev { position: relative; inset: auto; padding: 14px; }
		.pcard { height: auto; width: min(calc(100vw - 54px), 440px, calc(88dvh * 1192 / 1664)); }
		.hpage.opt { grid-template-columns: 1fr; }
		.opt .stage { grid-row: 2; }
		/* the page scrolls: the panel keeps its full height (an overflow-hidden grid item could shrink to nothing) */
		.hpage.opt { grid-template-rows: 52px 46vh auto; }
		.opt .side { grid-row: 3; min-height: 0; overflow: visible; }
		.opt .opcard { position: relative; inset: auto; }
		.opt .opcard .opinfo { overflow: visible; }
		/* the page scrolls: the strip is as tall as what it holds (an overflow-hidden grid item in an auto row was
		   squeezed to its min-height and cut off Matchups and the Record) */
		.strip { grid-row: 3; min-height: max-content; overflow: visible; }
		.gcells { grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); }
		.gleg { display: grid; grid-template-columns: 1fr 1fr; gap: 4px 12px; }
		/* the whole starting hand in view: three cards a row, as wide as the panel allows */
		.spread { --ch: min(calc((100vw - 92px) / 3 * 1664 / 1192), 190px); flex-wrap: wrap; justify-content: center; overflow: visible; }
		.ov { position: relative; grid-template-columns: 1fr; }
		.col.hand { container-type: normal; }
		.col.gcol { width: auto; }
		.id { left: 16px; top: 16px; width: calc(100% - 32px); }
		.guide.onart { display: none; }
		.col.gph { display: flex; }
		/* phones (2026-12-22, the user): every part its own box — main (the art) · overview · card + hand · matchups · record;
		   the card viewer sits in the hand box (above the hand), so the side panel is hidden on the overview tab */
		.hpage:not(.opt) .side { display: none; }
		.strip { border: 0; background: none; border-radius: 0; }
		.strip .ov { padding: 0; gap: 12px; }
		.strip .ov > .col { padding: 14px 16px; border-radius: 16px; border: 1px solid var(--hair); background: var(--glass); overflow: visible; }
		.beta .col.gcol .gbox { border: 0; background: none; padding: 0; }
		.phcard { display: flex; justify-content: center; padding: 4px 0 10px; }
		.phcard .pcard { height: auto; width: min(calc(100vw - 70px), 380px, calc(70dvh * 1192 / 1664)); }
	}
</style>
