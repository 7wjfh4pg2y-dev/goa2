<script lang="ts">
	// Where one game's time went, opened from the back of its Matches card: everything the Hall's Time breakdown lists, in
	// the cards' own look (each player's row wears their hero's painting; the slowest in a column is gold). Phones show it
	// as two pages, so nothing scrolls. Numbers: src/lib/timing.ts.
	import { onMount } from 'svelte'
	import { fade } from 'svelte/transition'
	import { supabase } from '$lib/supabase'
	import { heroById, heroSplash, splashFace, portraitCss } from '$lib/heroes'
	import { tapTip } from './tapTip'
	import { timingOf, timingText, span, stretchLabel, phaseLabel, PHASES, type Phase, type PlayerTime, type Timing } from '$lib/timing'

	export let id: string
	export let title = ''
	export let onClose: () => void
	/** games handed in (the local preview page); otherwise this one is read from goa2_games */
	export let rows: { id: string; ended_at?: string; data?: Record<string, unknown> }[] | null = null

	let t: Timing | null = null
	let state: 'load' | 'ready' | 'none' | 'error' = 'load'
	let closeBtn: HTMLButtonElement

	let page: 'game' | 'players' = 'game'
	let copied = ''

	onMount(() => {
		closeBtn?.focus()
		void (async () => {
			try {
				let row: Parameters<typeof timingOf>[0] | null
				if (rows) row = rows.find((r) => r.id === id) ?? null
				else {
					const { data, error } = await supabase.from('goa2_games').select('ended_at,players:data->players,final:data->final,shots:data->shots').eq('id', id).single()
					if (error || !data) { state = 'error'; return }
					const r = data as unknown as { ended_at: string; players: unknown; final: unknown; shots: unknown }
					row = { ended_at: r.ended_at, data: { players: r.players, final: r.final, shots: r.shots } }
				}
				t = row && timingOf(row)
				state = t ? 'ready' : 'none'
			} catch { state = 'error' }
		})()
	})

	const pct = (ms: number) => { const v = (ms / (t?.total || 1)) * 100; return v > 0 && v < 1 ? '<1%' : `${Math.round(v)}%` }
	$: phases = (t?.phases ?? []).map((p) => ({ ...p, label: phaseLabel(p.id), note: PHASES.find((x) => x.id === p.id)?.note ?? '' }))
	// Atlanteans, then Titans; the longest first in each
	$: players = t ? [...t.players].sort((a, b) => (a.team === b.team ? b.ms - a.ms : a.team === 'orange' ? -1 : 1)) : []
	$: rounds = (t?.rounds ?? []).filter((r) => r.ms >= 1000)
	$: maxR = Math.max(1, ...rounds.map((r) => r.ms))
	$: picks = players.some((p) => p.pick != null)
	type Col = { k: 'ms' | 'avg' | 'longest' | 'pick' | 'last'; label: string; tip: string }
	$: cols = ([
		{ k: 'ms', label: 'Total', tip: 'All their own turns added up' },
		{ k: 'avg', label: 'Per card', tip: 'Average time to resolve a card' },
		{ k: 'longest', label: 'Longest', tip: 'Their longest single turn' },
		{ k: 'pick', label: 'Pick', tip: 'Average time to put a card down' },
		{ k: 'last', label: 'Last', tip: 'Turns where theirs was the last card down' }
	] as Col[]).filter((c) => picks || (c.k !== 'pick' && c.k !== 'last'))
	$: top = Object.fromEntries(cols.map((c) => [c.k, Math.max(...players.map((p) => p[c.k] ?? 0))])) as Record<Col['k'], number>
	const cell = (p: PlayerTime, k: Col['k']) => (p[k] == null ? '–' : k === 'last' ? `${p[k]}×` : span(p[k]!))
	const pos = (h: string) => { const [x, y] = splashFace(h); return `${x * 100}% ${y * 100}%` }
	const heroOf = (pid: string | null) => t?.players.find((p) => p.pid === pid)?.hero ?? ''
	const teamOf = (pid: string | null) => t?.players.find((p) => p.pid === pid)?.team ?? ''
	async function copy() {
		if (!t) return
		try { await navigator.clipboard.writeText(timingText(t, title)); copied = 'Copied' } catch { copied = 'Couldn’t copy' }
		setTimeout(() => (copied = ''), 2000)
	}
</script>

<svelte:window on:keydown={(e) => e.key === 'Escape' && onClose()} />

<div class="scrim" role="presentation" transition:fade={{ duration: 140 }} on:click|self={onClose}>
	<div class="tw" class:many={rounds.length > 5} role="dialog" aria-modal="true" aria-label="Time breakdown">
		<header>
			<div class="tt"><h3>Time breakdown</h3><small>{title}</small></div>
			{#if t}<button class="cp" on:click={copy}>{copied || 'Copy'}</button>{/if}
			<button class="x" bind:this={closeBtn} aria-label="Close" on:click={onClose}>✕</button>
		</header>
		{#if state !== 'ready' || !t}
			<p class="msg">{state === 'load' ? 'Loading the game…' : state === 'none' ? 'This game was recorded before turn times were kept.' : 'Couldn’t load this game. Close this and try again.'}</p>
		{:else}
			<div class="tabs"><button class:on={page === 'game'} on:click={() => (page = 'game')}>The game</button><button class:on={page === 'players'} on:click={() => (page = 'players')}>The players</button></div>

			<section class="sum g" class:off={page !== 'game'}>
				<div class="kp"><p><b>{span(t.total)}</b><small>first turn to the win</small></p><p><b>{span(t.perTurn)}</b><small>a turn, over {t.turns} turns</small></p></div>
				<div class="bar">{#each phases as p (p.id)}{#if p.ms}<span class={p.id} style:flex-grow={p.ms} use:tapTip={{ title: `${p.label} · ${pct(p.ms)}`, text: p.note }}></span>{/if}{/each}</div>
				<div class="ph">
					<div class="hd"><span></span><small>Time</small><small>Share</small><small>Each time</small></div>
					{#each phases as p (p.id)}<div class="pc" use:tapTip={{ title: p.label, text: p.note }}><span><i class="hx {p.id}"></i>{p.label}</span><b>{p.n ? span(p.ms) : '–'}</b><em>{p.n ? pct(p.ms) : '–'}</em><em class="ea">{p.n ? span(p.avg) : '–'}<u>&nbsp;each</u></em></div>{/each}
				</div>
			</section>

			<section class="pls p" class:off={page !== 'players'} style:--c={cols.length - 1}>
				<div class="row hd"><h4>Playing cards</h4>{#each cols as c (c.k)}<small use:tapTip={{ title: c.label, text: c.tip }}>{c.label}</small>{/each}</div>
				{#each players as p (p.pid)}
					<div class="row pl {p.team}">
						<span class="art"><img src={heroSplash(p.hero)} alt="" style:object-position={pos(p.hero)} /></span>
						<span class="nm"><span>{p.name}</span><small>{heroById(p.hero)?.name ?? p.hero}</small></span>
						{#each cols as c (c.k)}<span class="n {c.k}" class:mx={p[c.k] != null && p[c.k] === top[c.k]}><small>{c.label}</small>{cell(p, c.k)}</span>{/each}
						<i class="ln" style:transform="scaleX({p.ms / top.ms})"></i>
					</div>
				{/each}
			</section>

			<section class="rds g" class:off={page !== 'game'}>
				<h4>Round by round</h4>
				{#each rounds as r (r.r)}
					<div class="rr"><b class="no">{r.r}</b><div class="trk"><div class="rb" style:width="{(r.ms / maxR) * 100}%">{#each PHASES as p (p.id)}{#if r.by[p.id]}<span class={p.id} style:flex-grow={r.by[p.id]} use:tapTip={{ title: `Round ${r.r} · ${p.label}`, text: span(r.by[p.id]) }}></span>{/if}{/each}</div></div><b>{span(r.ms)}</b></div>
				{/each}
			</section>

			<section class="lg g" class:off={page !== 'game'}>
				<h4>Longest stretches</h4>
				<ol>{#each t.longest as s}<li><b>{span(s.ms)}</b>{#if s.pid}<i class="fc {teamOf(s.pid)}" style={portraitCss(heroOf(s.pid))}></i>{:else}<i class="hx {s.phase}"></i>{/if}<span>{stretchLabel(t, s)}</span><small>R{s.r} · T{s.t}</small></li>{/each}</ol>
			</section>
		{/if}
	</div>
</div>

<style>
	.scrim { --hair: rgba(216, 179, 106, 0.2); --line: rgba(216, 179, 106, 0.6); --hi: #f4dfa8; --gold: #ffd75e; --ink: #f7f2e6; --ink2: #b9c4d2;
		position: fixed; inset: 0; z-index: 60; display: grid; grid-template-columns: minmax(0, 1fr); grid-template-rows: minmax(0, 1fr); place-items: center; padding: 14px; background: rgba(2, 7, 14, 0.82); color: var(--ink); font-variant-numeric: tabular-nums; }
	.tw { width: min(1060px, 100%); max-height: 100%; display: grid; grid-template-columns: minmax(0, 1.45fr) minmax(0, 1fr); gap: clamp(10px, 2vh, 20px) 30px; align-items: start; padding: clamp(10px, 2vh, 18px) 24px clamp(14px, 2.6vh, 24px); border: 1px solid var(--line); border-radius: 18px; background: linear-gradient(180deg, #10284a, #0a1a30 32%, #071324); box-shadow: 0 24px 60px rgba(0, 0, 0, 0.7); overflow: hidden; }
	header, .sum, .msg { grid-column: 1 / -1; }
	b { font-weight: 400; } i, em { font-style: normal; } u { text-decoration: none; } p { margin: 0; }
	h3 { margin: 0; font-weight: 400; font-size: 25px; line-height: 1; color: var(--hi); white-space: nowrap; }
	h4 { margin: 0; font-weight: 400; font-size: 17px; line-height: 1.2; color: var(--hi); }
	header { display: flex; align-items: center; gap: 12px; } .tt { flex: 1; min-width: 0; display: flex; align-items: center; gap: 12px; } header small { min-width: 0; font-size: 15px; color: var(--ink2); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
	.cp, .x { flex: none; height: 38px; border: 1px solid var(--hair); border-radius: 999px; background: rgba(4, 13, 24, 0.55); color: var(--ink2); font: inherit; font-size: 14px; padding: 0 16px; cursor: pointer; } .x { width: 38px; padding: 0; font-size: 16px; }
	.msg { padding: 60px 10px; text-align: center; color: var(--ink2); }
	.plan { background: #16a39a; } .act { background: #c98f1e; } .next { background: #6f8fb0; } .battle { background: #e0527f; } .level { background: #9a7bea; }
	.hx { flex: none; width: 13px; height: 15px; clip-path: polygon(50% 0, 100% 25%, 100% 75%, 50% 100%, 0 75%, 0 25%); }
	.tabs, .ph .hd { display: none; }

	.kp { display: flex; gap: 44px; margin-bottom: clamp(6px, 1.4vh, 12px); } .kp p { display: flex; align-items: baseline; gap: 10px; white-space: nowrap; }
	.kp b { font-size: clamp(30px, 5.4vh, 44px); line-height: 1; } .kp p:first-child b { color: var(--hi); } .kp small { font-size: 15px; color: var(--ink2); }
	.bar { display: flex; gap: 3px; height: clamp(20px, 3.6vh, 30px); border-radius: 8px; overflow: hidden; } .bar span { flex: 1 1 0; min-width: 4px; }
	.ph { display: grid; grid-template-columns: 1fr 1fr 1.18fr 1fr 1fr; margin-top: clamp(8px, 1.6vh, 14px); }
	.pc { display: grid; grid-template-columns: auto auto 1fr; align-items: baseline; gap: 2px 9px; padding-left: 16px; border-left: 1px solid var(--hair); white-space: nowrap; cursor: default; } .pc:nth-child(2) { padding-left: 0; border: 0; }
	.pc span { grid-column: 1 / -1; display: flex; align-items: center; gap: 7px; font-size: 14.5px; color: var(--ink2); }
	.pc b { grid-column: 1; font-size: 23px; line-height: 1.1; } .pc em { font-size: 15px; } .pc .ea { grid-column: 1 / -1; font-size: 13.5px; color: var(--ink2); }

	.row { display: grid; grid-template-columns: minmax(0, 1fr) 84px repeat(var(--c), 68px); align-items: center; padding-right: 14px; }
	.row > small { text-align: right; font-size: 13.5px; color: var(--ink2); cursor: help; }
	.pls { display: grid; grid-template-columns: minmax(0, 1fr); gap: clamp(4px, 0.9vh, 8px); }
	.pl { --tc: #ef7d22; --tl: #ff9a45; position: relative; height: clamp(44px, 9vh, 66px); border-radius: 10px; border-left: 4px solid var(--tc); background: #0a1a30; overflow: hidden; isolation: isolate; } .pl.blue { --tc: #2f7fe6; --tl: #7db8ff; }
	.art { position: absolute; z-index: -1; inset: 0 auto 0 0; width: 56%; } .art img { width: 100%; height: 100%; max-width: none; object-fit: cover; }
	.art::after { content: ''; position: absolute; inset: 0 -2px 0 0; background: linear-gradient(90deg, rgba(10, 26, 48, 0.25), rgba(10, 26, 48, 0.5) 45%, #0a1a30 98%); }
	.nm { display: grid; padding-left: 14px; line-height: 1.08; min-width: 0; text-shadow: 0 1px 2px #000, 0 0 8px #000, 0 0 3px #000; } .nm > * { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
	.nm span { font-size: 19px; color: var(--ink); } .nm small { font-size: 14px; color: var(--tl); }
	.n { text-align: right; font-size: 15.5px; color: var(--ink); white-space: nowrap; } .n small { display: none; } .n.ms { font-size: 19px; } .n.mx { color: var(--gold); }
	.ln { position: absolute; left: 0; right: 0; bottom: 0; height: 3px; background: #c98f1e; transform-origin: left; }

	.rds { display: grid; gap: clamp(3px, 0.8vh, 8px); }
	.rr { display: grid; grid-template-columns: 26px minmax(0, 1fr) 66px; align-items: center; gap: 10px; font-size: 15.5px; } .rr > b:last-child { text-align: right; white-space: nowrap; }
	.no { width: 25px; height: 28px; display: grid; place-items: center; font-size: 14px; color: var(--hi); background: #1d3a5e; clip-path: polygon(50% 0, 100% 25%, 100% 75%, 50% 100%, 0 75%, 0 25%); }
	.rb { display: flex; gap: 2px; height: 18px; border-radius: 5px; overflow: hidden; } .rb span { flex: 1 1 0; min-width: 2px; }
	ol { list-style: none; margin: 4px 0 0; padding: 0; }
	li { display: grid; grid-template-columns: 62px 26px minmax(0, 1fr) auto; gap: 8px; align-items: center; min-height: clamp(23px, 3.7vh, 30px); font-size: 15px; white-space: nowrap; } li b { color: var(--hi); } li span { overflow: hidden; text-overflow: ellipsis; } li small { font-size: 13px; color: var(--ink2); } li .hx { justify-self: center; }
	.fc { width: 24px; height: 24px; border-radius: 50%; border: 2px solid #ef7d22; background-color: #0a1626; } .fc.blue { border-color: #2f7fe6; }
	/* the two right-hand lists share the players' height */
	.pls { grid-column: 1; grid-row: 3 / 5; } .rds { grid-column: 2; grid-row: 3; } .lg { grid-column: 2; grid-row: 4; border-top: 1px solid var(--hair); padding-top: clamp(6px, 1.3vh, 12px); }

	/* a short laptop window */
	@media (min-width: 761px) and (max-height: 720px) and (min-height: 521px) {
		.tw { gap: 9px 28px; padding-top: 10px; padding-bottom: 12px; } .kp { margin-bottom: 5px; } .kp b { font-size: 29px; } .bar { height: 20px; } .ph { margin-top: 7px; } .pc b { font-size: 20px; }
		.pl { height: clamp(38px, 7.6vh, 56px); } .nm span { font-size: 16.5px; } .nm small { font-size: 13px; } .pls { gap: 4px; } .rds { gap: 2px; } .rb { height: 14px; } .no { width: 20px; height: 22px; font-size: 12.5px; } .rr { font-size: 14.5px; } .lg { padding-top: 6px; } ol { margin-top: 0; } li { min-height: 21px; font-size: 14px; } .fc { width: 20px; height: 20px; }
	}

	/* tablets, upright: one under the other */
	@media (min-width: 761px) and (max-width: 940px) { .tw { grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); } .pls { grid-column: 1 / -1; grid-row: 3; } .rds { grid-column: 1; grid-row: 4; } .lg { grid-column: 2; grid-row: 4; border: 0; padding: 0; } .pc { padding-left: 10px; } .pc span { font-size: 13px; gap: 5px; } .pc b { font-size: 20px; } }

	/* phones, either way up: two pages of the same size */
	@media (max-width: 760px), (orientation: landscape) and (max-height: 520px) {
		.scrim { padding: 0; }
		.tw { width: 100%; height: 100%; border: 0; border-radius: 0; grid-template-columns: minmax(0, 1fr); grid-template-rows: auto auto auto auto minmax(0, 1fr); gap: clamp(8px, 1.8vh, 18px); padding: calc(8px + env(safe-area-inset-top, 0px)) max(14px, env(safe-area-inset-right, 0px)) calc(12px + env(safe-area-inset-bottom, 0px)) max(14px, env(safe-area-inset-left, 0px)); }
		.off { display: none !important; }
		header { gap: 9px; } .tt { display: grid; gap: 2px; } h3 { font-size: 20px; } header small { font-size: 13px; } .cp { height: 34px; padding: 0 12px; font-size: 13px; } .x { width: 36px; height: 36px; }
		.tabs { display: flex; border: 1px solid var(--hair); border-radius: 999px; overflow: hidden; } .tabs button { flex: 1; min-height: 36px; border: 0; background: none; color: var(--ink2); font: inherit; font-size: 15px; cursor: pointer; } .tabs .on { background: rgba(216, 179, 106, 0.2); color: var(--hi); }
		.sum, .pls, .rds, .lg { grid-column: 1; grid-row: auto; } .rds { align-content: start; } .lg { border-top: 1px solid var(--hair); padding-top: 8px; }
		.kp { justify-content: space-between; gap: 12px; } .kp p { display: grid; gap: 3px; } .kp b { font-size: clamp(27px, 4.8vh, 40px); } .kp small { font-size: 13px; }
		.bar { height: clamp(22px, 3.6vh, 32px); }
		.ph { grid-template-columns: minmax(0, 1fr); } .ph .hd, .pc, .pc:nth-child(2) { display: grid; grid-template-columns: minmax(0, 1fr) 72px 50px 68px; gap: 0; align-items: center; padding: 0; border: 0; } .ph .hd small { text-align: right; font-size: 12px; color: var(--ink2); }
		.pc, .pc:nth-child(2) { min-height: clamp(23px, 4vh, 36px); border-top: 1px solid rgba(216, 179, 106, 0.13); } .pc span, .pc b, .pc .ea, .pc em { grid-column: auto; text-align: right; } .pc span { font-size: 14.5px; color: var(--ink); } .pc b { font-size: 16px; } .pc em, .pc .ea { font-size: 14px; color: var(--ink2); } .pc u { display: none; }
		.rb { height: clamp(14px, 2.4vh, 20px); } .rr { font-size: 14px; } .no { width: 22px; height: 25px; font-size: 13px; }
		/* a player: the name and the total over the painting, the rest in a line of its own */
		.row.hd { display: none; } .pls { grid-row: 3 / 6; height: 100%; grid-auto-rows: minmax(0, 156px); align-content: start; gap: clamp(5px, 1.1vh, 11px); }
		.pl { height: auto; grid-template-columns: repeat(var(--c), minmax(0, 1fr)); align-content: space-evenly; padding: 0 0 3px; } .art { width: 78%; }
		.nm { grid-column: 1 / -2; grid-row: 1; padding: 0 0 0 12px; } .nm span { font-size: 17px; } .nm small { font-size: 13px; }
		.n.ms { grid-column: -2 / -1; grid-row: 1; padding-right: 12px; font-size: 21px; justify-self: end; } .n.ms small { display: none; }
		.n:not(.ms) { display: grid; text-align: center; font-size: 15.5px; line-height: 1.12; text-shadow: 0 1px 2px #000, 0 0 5px #000; } .n:not(.ms) small { display: block; font-size: 11px; color: var(--ink2); }
		li { font-size: 14px; min-height: clamp(21px, 3.4vh, 28px); }
	}
	/* a long game (6+ rounds): slimmer rounds, so its longest stretches still fit */
	@media (max-width: 760px) and (orientation: portrait) { .many .rds { gap: 2px; } .many .no { width: 19px; height: 21px; font-size: 12px; } .many .rb { height: 14px; } }
	@media (max-width: 380px) and (orientation: portrait) { .ph .hd, .pc, .pc:nth-child(2) { grid-template-columns: minmax(0, 1fr) 62px 42px 62px; } .pc span { font-size: 13px; gap: 5px; } .pc b { font-size: 15px; } }
	/* short phones: the three longest, then only the first */
	@media (max-width: 760px) and (max-height: 740px) and (orientation: portrait) { li:nth-child(n + 4) { display: none; } .rds { gap: 2px; } }
	@media (max-width: 760px) and (max-height: 740px) and (orientation: portrait) { .many li:nth-child(n + 3) { display: none; } .many .pc { min-height: 22px; } .many .no { width: 17px; height: 19px; font-size: 11px; } .many .rds { gap: 1px; } }
	@media (min-width: 761px) and (max-height: 600px) and (min-height: 521px) { .many li:nth-child(n + 4) { display: none; } }
	@media (max-width: 760px) and (max-height: 620px) and (orientation: portrait) { .tw { gap: 6px; } li:nth-child(n + 2) { display: none; } .no { width: 18px; height: 20px; font-size: 11.5px; } .pc, .pc:nth-child(2) { min-height: 21px; } .kp b { font-size: 24px; } .bar { height: 18px; } .tabs button { min-height: 32px; } .rds { gap: 1px; } }
	@media (orientation: landscape) and (max-height: 520px) {
		.tw { grid-template-columns: minmax(0, 1.15fr) minmax(0, 1fr); grid-template-rows: auto auto minmax(0, 1fr); gap: 7px 24px; padding-top: 6px; padding-bottom: 8px; }
		header { grid-column: 1 / -1; padding-left: 232px; } .tt { display: flex; align-items: center; gap: 12px; } h3 { font-size: 17px; } .x { width: 32px; height: 32px; } .cp { height: 32px; }
		.tabs { position: absolute; top: 6px; left: max(14px, env(safe-area-inset-left, 0px)); width: 218px; } .tabs button { min-height: 30px; font-size: 13.5px; }
		.sum { grid-column: 1; grid-row: 2 / 4; } .pls { grid-column: 1 / -1; grid-row: 2 / 4; } .rds { grid-column: 2; grid-row: 2; gap: 1px; } .lg { grid-column: 2; grid-row: 3; padding-top: 4px; } li:nth-child(n + 4) { display: none; } ol { margin: 0; }
		.kp { margin-bottom: 5px; } .kp b { font-size: 25px; } .kp small { font-size: 12px; } .bar { height: 18px; } .ph { margin-top: 5px; } .pc, .pc:nth-child(2) { min-height: 25px; } .rb { height: 14px; } .no { width: 20px; height: 22px; font-size: 12px; }
		.pls { gap: 4px; grid-template-rows: auto; grid-auto-rows: minmax(0, 66px); } .pl { grid-template-columns: minmax(0, 1fr) 84px repeat(var(--c), 74px); align-content: center; padding: 0 14px 0 0; } .row.hd { display: grid; grid-template-columns: minmax(0, 1fr) 84px repeat(var(--c), 74px); padding-right: 14px; } .row.hd > small { font-size: 12.5px; }
		.nm, .n.ms { grid-column: auto; grid-row: auto; padding: 0 0 0 10px; } .n.ms { padding: 0; font-size: 17px; } .nm span { font-size: 15px; } .nm small { font-size: 12px; } .n:not(.ms) { display: block; text-align: right; font-size: 14.5px; } .n:not(.ms) small { display: none; } .art { width: 50%; }
		li { min-height: 21px; font-size: 13px; } .fc { width: 19px; height: 19px; }
	}
</style>
