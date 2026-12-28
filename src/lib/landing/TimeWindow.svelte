<script lang="ts">
	// Where one game's time went, opened from the back of its Matches card: four phases, every round as a column (a tap
	// shows that round alone), each player's own goes and the longest stretches. Numbers: src/lib/timing.ts. The window
	// never changes size: a round fills the same slots as the whole game.
	import { onMount } from 'svelte'
	import { fade } from 'svelte/transition'
	import { supabase } from '$lib/supabase'
	import { heroById, portraitCss } from '$lib/heroes'
	import { tapTip } from './tapTip'
	import { timingOf, span, stretchLabel, type Phase, type Timing } from '$lib/timing'

	export let id: string
	export let title = ''
	export let onClose: () => void
	/** games handed in (the local preview page); otherwise this one is read from goa2_games */
	export let rows: { id: string; ended_at?: string; data?: Record<string, unknown> }[] | null = null

	type Row = Parameters<typeof timingOf>[0]
	let row: Row | null = null
	let state: 'load' | 'ready' | 'none' | 'error' = 'load'
	let round: number | null = null
	let closeBtn: HTMLButtonElement

	// the two short phases (the battle, waiting for the host) count as one: together they are minutes in a whole game
	const PARTS: { id: string; label: string; note: string; of: Phase[] }[] = [
		{ id: 'plan', label: 'Picking', note: 'From the start of a turn until the cards are revealed', of: ['plan'] },
		{ id: 'act', label: 'Playing', note: 'Each player resolving their card', of: ['act'] },
		{ id: 'level', label: 'Levelling up', note: 'From the end of the minion battle to the next round', of: ['level'] },
		{ id: 'rest', label: 'Battle & waits', note: 'Minion battles, and turns where everyone had acted but the next had not begun', of: ['battle', 'next'] }
	]
	const TEAMS = [{ id: 'orange', name: 'Atlanteans' }, { id: 'blue', name: 'Titans' }]

	onMount(() => {
		closeBtn?.focus()
		void (async () => {
			try {
				if (rows) row = rows.find((r) => r.id === id) ?? null
				else {
					const { data, error } = await supabase.from('goa2_games').select('ended_at,players:data->players,final:data->final,shots:data->shots').eq('id', id).single()
					if (error || !data) { state = 'error'; return }
					const r = data as unknown as { ended_at: string; players: unknown; final: unknown; shots: unknown }
					row = { ended_at: r.ended_at, data: { players: r.players, final: r.final, shots: r.shots } }
				}
				state = row && timingOf(row) ? 'ready' : 'none'
			} catch { state = 'error' }
		})()
	})

	$: whole = row ? timingOf(row) : null
	$: t = row ? timingOf(row, round) : null
	$: rounds = (whole?.rounds ?? []).filter((r) => r.ms >= 1000)
	$: maxR = Math.max(1, ...rounds.map((r) => r.ms))
	$: maxP = Math.max(1, ...(t?.players ?? []).map((p) => p.ms))
	$: picks = !!whole?.players.some((p) => p.pick != null)
	$: parts = PARTS.map((p) => ({ ...p, ms: (t?.phases ?? []).filter((x) => p.of.includes(x.id)).reduce((n, x) => n + x.ms, 0) }))
	// shares that add up to 100 whatever the rounding (the biggest one takes the difference)
	$: pct = shares(parts.map((p) => p.ms))
	function shares(ms: number[]): number[] {
		const all = ms.reduce((a, b) => a + b, 0)
		if (!all) return ms.map(() => 0)
		const out = ms.map((x) => Math.round((x / all) * 100))
		out[ms.indexOf(Math.max(...ms))] += 100 - out.reduce((a, b) => a + b, 0)
		return out
	}
	const partOf = (r: Timing['rounds'][number], of: Phase[]) => of.reduce((n, p) => n + r.by[p], 0)
	const mins = (ms: number) => (ms >= 60000 ? `${Math.round(ms / 60000)}m` : `${Math.round(ms / 1000)}s`)
	const pick = (r: number) => (round = round === r ? null : r)
	function onKey(e: KeyboardEvent) {
		if (e.key === 'Escape') onClose()
		else if ((e.key === 'ArrowRight' || e.key === 'ArrowLeft') && rounds.length) {
			// whole game → round 1 → … → the last → whole game
			const list = [null, ...rounds.map((r) => r.r)], k = list.indexOf(round) + (e.key === 'ArrowRight' ? 1 : -1)
			round = list[(k + list.length) % list.length]
		}
	}
</script>

<svelte:window on:keydown={onKey} />

<div class="scrim" role="presentation" transition:fade={{ duration: 140 }} on:click|self={onClose}>
	<div class="tw" role="dialog" aria-modal="true" aria-label="Time breakdown">
		<header>
			<svg class="clk" viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="11.2" r="6.6" /><path d="M10 7.4v3.8l2.600 1.7M8 2h4M10 2v2.600" /></svg>
			<div class="hd"><h3>Time breakdown</h3><small>{title}</small></div>
			<button class="x" bind:this={closeBtn} aria-label="Close" on:click={onClose}>✕</button>
		</header>
		{#if state !== 'ready' || !t || !whole}
			<p class="msg">{state === 'load' ? 'Loading the game…' : state === 'none' ? 'This game was recorded before turn times were kept.' : 'Couldn’t load this game. Close this and try again.'}</p>
		{:else}
			<section class="top">
				<div class="big">
					<b>{span(t.total)}</b>
					<span>{round == null ? 'Whole game' : `Round ${round}`}<br /><i>{t.turns} turn{t.turns === 1 ? '' : 's'} · {span(t.perTurn)} each</i></span>
				</div>
				<div class="bar">{#each parts as p, k (p.id)}{#if p.ms}<span class="sg {p.id}" style:flex-grow={p.ms} use:tapTip={{ title: `${p.label} · ${pct[k]}%`, text: p.note }}>{pct[k] >= 9 ? `${pct[k]}%` : ''}</span>{/if}{/each}</div>
				<div class="keys">
					{#each parts as p, k (p.id)}
						<div class="kv" use:tapTip={{ title: `${p.label} · ${pct[k]}%`, text: p.note }}><span class="lb"><i class="dot {p.id}"></i>{p.label}</span><b>{p.ms ? span(p.ms) : '–'}</b></div>
					{/each}
				</div>
			</section>

			<section class="rds">
				<div class="sh"><h4>Rounds</h4><small>tap one for its own times</small><button class="all" class:on={round == null} on:click={() => (round = null)}>Whole game</button></div>
				<div class="cols">
					{#each rounds as r (r.r)}
						<button class="col" class:on={round === r.r} class:dim={round != null && round !== r.r} aria-pressed={round === r.r} aria-label="Round {r.r}, {span(r.ms)}" on:click={() => pick(r.r)}>
							<span class="plot"><small>{mins(r.ms)}</small><span class="stk" style:height="{(r.ms / maxR) * 100}%">{#each [...PARTS].reverse() as p (p.id)}{#if partOf(r, p.of)}<i class={p.id} style:flex-grow={partOf(r, p.of)}></i>{/if}{/each}</span></span>
							<span class="hex">{r.r}</span>
						</button>
					{/each}
				</div>
			</section>

			<section class="pls" class:np={!picks}>
				<div class="sh ph"><h4>Players</h4>{#if picks}<small use:tapTip={{ title: 'Pick', text: 'Average time to choose a card' }}>Pick</small>{/if}<small use:tapTip={{ title: 'Play', text: 'Average time to resolve a card' }}>Play</small><small use:tapTip={{ title: 'Total', text: 'All their own turns added up' }}>Total</small></div>
				{#each TEAMS as tm (tm.id)}
					<div class="team {tm.id}">
						{#each whole.players.filter((p) => p.team === tm.id) as w (w.pid)}
							{@const p = t.players.find((x) => x.pid === w.pid) ?? w}
							<div class="pr">
								<span class="av" style={portraitCss(p.hero)}></span>
								<span class="nm"><span>{p.name}</span><small>{heroById(p.hero)?.name ?? p.hero}</small></span>
								{#if picks}<span class="n">{p.pick != null ? span(p.pick) : '–'}</span>{/if}
								<span class="n">{p.n ? span(p.avg) : '–'}</span>
								<b class="n">{p.n ? span(p.ms) : '–'}</b>
								<span class="ln"><i style:transform="scaleX({p.ms / maxP})"></i></span>
							</div>
						{/each}
					</div>
				{/each}
			</section>

			<section class="lgs">
				<div class="sh"><h4>Longest stretches</h4></div>
				<ol>{#each [0, 1, 2] as k}{@const s = t.longest[k]}<li>{#if s?.ms}<b>{span(s.ms)}</b><span>{stretchLabel(t, s)}</span><small>R{s.r} · T{s.t}</small>{/if}</li>{/each}</ol>
			</section>
		{/if}
	</div>
</div>

<style>
	.scrim { --hair: rgba(216, 179, 106, 0.2); --line: rgba(216, 179, 106, 0.55); --hi: #f4dfa8; --ink: #f5f1e8; --ink2: #b4bfce; --ink3: #8b98ab;
		--plan: #16a39a; --act: #c98f1e; --level: #9a7bea; --rest: #e0527f;
		position: fixed; inset: 0; z-index: 60; display: grid; place-items: center; padding: 14px; background: rgba(2, 7, 14, 0.78); color: var(--ink); }
	.tw { width: min(940px, 100%); max-height: 100%; display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); grid-template-rows: auto auto auto auto; gap: 14px 26px; padding: 16px 22px 20px; border: 1px solid var(--line); border-radius: 18px; background: linear-gradient(180deg, #10284a, #0a1a30 34%, #071324); box-shadow: 0 24px 60px rgba(0, 0, 0, 0.7); overflow: hidden; }
	header { grid-column: 1 / -1; display: flex; align-items: center; gap: 12px; }
	.clk { width: 34px; height: 34px; flex: none; fill: none; stroke: #d8b36a; stroke-width: 1.4; stroke-linecap: round; }
	.hd { min-width: 0; line-height: 1.12; }
	h3 { margin: 0; font-weight: 400; font-size: 24px; color: var(--hi); }
	.hd small { font-size: 13.5px; color: var(--ink2); }
	.x { margin-left: auto; flex: none; width: 40px; height: 40px; border-radius: 50%; border: 1px solid var(--hair); background: rgba(4, 13, 24, 0.6); color: var(--ink2); font-size: 17px; cursor: pointer; }
	.msg { grid-column: 1 / -1; padding: 60px 10px; margin: 0; text-align: center; color: var(--ink2); }
	h4 { margin: 0; font-weight: 400; font-size: 17px; color: var(--hi); }
	b { font-weight: 400; }
	.sh { display: flex; align-items: center; gap: 8px; min-height: 28px; }
	.rds .sh small { padding-top: 2px; font-size: 13px; color: var(--ink3); white-space: nowrap; }

	.plan { background: var(--plan); } .act { background: var(--act); } .level { background: var(--level); } .rest { background: var(--rest); }
	.top { grid-column: 1 / -1; display: grid; grid-template-columns: auto minmax(0, 1fr); gap: 10px 26px; align-items: center; padding: 14px 16px; border: 1px solid var(--hair); border-radius: 14px; background: rgba(4, 13, 24, 0.45); }
	.big { grid-row: 1 / 3; min-width: 196px; }
	.big b { display: block; font-size: 42px; line-height: 1; color: var(--hi); font-variant-numeric: tabular-nums; }
	.big span { display: block; margin-top: 6px; font-size: 15px; line-height: 1.25; }
	.big i { font-style: normal; font-size: 13.5px; color: var(--ink2); }
	.bar { display: flex; gap: 2px; height: 24px; border-radius: 7px; overflow: hidden; }
	.sg { flex: 1 1 0; min-width: 3px; display: grid; place-items: center; overflow: hidden; font-size: 14.5px; line-height: 1; color: #fff; text-shadow: 0 1px 2px rgba(0, 0, 0, 0.8), 0 0 3px rgba(0, 0, 0, 0.45); }
	.keys { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 4px 12px; }
	.kv { display: grid; gap: 1px; white-space: nowrap; }
	.lb { display: flex; align-items: center; gap: 6px; font-size: 13.5px; color: var(--ink2); }
	.dot { width: 10px; height: 10px; border-radius: 3px; flex: none; }
	.kv b { font-size: 18px; }

	.rds { grid-column: 1; grid-row: 3 / 5; display: flex; flex-direction: column; min-height: 0; }
	.all { margin-left: auto; border: 1px solid var(--hair); border-radius: 999px; background: none; color: var(--ink2); padding: 3px 12px; font: inherit; font-size: 13px; min-height: 28px; white-space: nowrap; cursor: pointer; }
	.all.on { border-color: var(--line); background: rgba(216, 179, 106, 0.18); color: var(--hi); }
	.cols { flex: 1; min-height: 168px; display: flex; gap: 6px; margin-top: 6px; }
	.col { flex: 1 1 0; min-width: 0; max-width: 92px; display: flex; flex-direction: column; align-items: center; gap: 6px; padding: 4px 2px; border: 1px solid transparent; border-radius: 10px; background: none; color: var(--ink); font: inherit; cursor: pointer; transition: opacity 0.15s; }
	.col.on { border-color: var(--line); background: rgba(216, 179, 106, 0.12); }
	.col.dim { opacity: 0.5; }
	.col:focus-visible, .all:focus-visible, .x:focus-visible { outline: 2px solid var(--hi); outline-offset: 1px; }
	.plot { flex: 1; min-height: 0; width: 100%; display: flex; flex-direction: column; align-items: center; justify-content: flex-end; padding-top: 20px; }
	.plot small { font-size: 13.5px; line-height: 1; margin: -18px 0 5px; }
	.stk { display: flex; flex-direction: column; gap: 2px; width: min(30px, 74%); min-height: 6px; border-radius: 4px 4px 0 0; overflow: hidden; }
	.stk i { flex: 1 1 0; min-height: 2px; }
	.hex { width: 25px; height: 28px; display: grid; place-items: center; font-size: 14px; color: var(--hi); background: #1d3a5e; clip-path: polygon(50% 0, 100% 25%, 100% 75%, 50% 100%, 0 75%, 0 25%); }
	.col.on .hex { background: linear-gradient(180deg, #f4dfa8, #b8893f); color: #1b1407; }
	@media (hover: hover) { .col:hover:not(.on) { background: rgba(216, 179, 106, 0.07); opacity: 1; } }

	.pls { grid-column: 2; grid-row: 3; }
	.ph, .pr { display: grid; grid-template-columns: 34px minmax(0, 1fr) 62px 62px 66px; column-gap: 9px; align-items: center; }
	.np .ph, .np .pr { grid-template-columns: 34px minmax(0, 1fr) 62px 66px; }
	.ph { padding: 0 10px 0 11px; } .ph h4 { grid-column: 1 / 3; }
	.ph small { text-align: right; font-size: 13px; color: var(--ink2); cursor: help; }
	.team { display: grid; gap: 2px; margin-top: 6px; padding: 5px 8px; border-left: 3px solid var(--tc); border-radius: 10px; background: rgba(4, 12, 24, 0.6); }
	.team.orange { --tc: #ef7d22; } .team.blue { --tc: #2f7fe6; }
	.pr { padding: 5px 2px 7px; position: relative; }
	.av { width: 32px; height: 32px; border-radius: 50%; border: 2px solid var(--tc); background-color: #0a1626; }
	.nm { display: grid; line-height: 1.1; min-width: 0; }
	.nm span, .nm small { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
	.nm span { font-size: 15px; } .nm small { font-size: 12.5px; color: var(--ink2); }
	.n { text-align: right; font-size: 14px; color: var(--ink2); white-space: nowrap; font-variant-numeric: tabular-nums; }
	b.n { color: var(--ink); font-size: 15px; }
	.ln { position: absolute; left: 45px; right: 2px; bottom: 1px; height: 3px; border-radius: 2px; background: rgba(201, 143, 30, 0.16); overflow: hidden; }
	.ln i { display: block; height: 100%; background: var(--act); transform-origin: left; border-radius: 2px; }

	.lgs { grid-column: 2; grid-row: 4; border-top: 1px solid var(--hair); padding-top: 8px; }
	ol { list-style: none; margin: 2px 0 0; padding: 0; }
	li { display: grid; grid-template-columns: 62px minmax(0, 1fr) auto; gap: 8px; align-items: baseline; height: 24px; font-size: 14px; }
	li b { color: var(--hi); } li span { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; } li small { font-size: 12.5px; color: var(--ink2); }

	/* a short laptop window */
	@media (min-width: 761px) and (max-height: 680px) and (min-height: 521px) { .tw { padding: 10px 18px 12px; gap: 9px 22px; } .top { padding: 9px 14px; } .big b { font-size: 34px; } .cols { min-height: 130px; } .pr { padding: 3px 2px 5px; } }

	/* phones: the whole screen, one column, sized by its height so nothing scrolls */
	@media (max-width: 760px) and (orientation: portrait) {
		.scrim { padding: 0; }
		.tw { width: 100%; height: 100%; border: 0; border-radius: 0; grid-template-columns: minmax(0, 1fr); grid-template-rows: auto auto minmax(0, 1fr) auto auto; gap: clamp(6px, 1.3dvh, 14px); padding: calc(8px + env(safe-area-inset-top, 0px)) 14px calc(10px + env(safe-area-inset-bottom, 0px)); }
		.clk { width: 28px; height: 28px; } h3 { font-size: 20px; line-height: 1.05; } .hd small { font-size: 12.5px; } .x { width: 36px; height: 36px; }
		h4 { font-size: 15.5px; } .sh { min-height: 24px; }
		.top { grid-template-columns: minmax(0, 1fr); gap: clamp(5px, 1dvh, 10px); padding: clamp(7px, 1.3dvh, 12px) 12px; }
		.big { grid-row: auto; display: flex; align-items: center; justify-content: space-between; gap: 12px; }
		.big b { font-size: clamp(28px, 5dvh, 38px); white-space: nowrap; } .big span { margin: 0; text-align: right; font-size: 14px; line-height: 1.15; } .big i { font-size: 12.5px; }
		.bar { height: clamp(17px, 2.8dvh, 22px); } .sg { font-size: 12.5px; }
		.keys { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: clamp(2px, 0.7dvh, 7px) 16px; }
		.kv { grid-template-columns: minmax(0, 1fr) auto; align-items: baseline; gap: 5px; } .lb { font-size: 12.5px; gap: 5px; } .kv b { font-size: 13.5px; }
		.rds, .pls, .lgs { grid-column: 1; grid-row: auto; }
		.cols { min-height: 0; margin-top: 3px; } .col { gap: 4px; padding: 2px 1px; } .plot small { font-size: 12.5px; } .hex { width: 21px; height: 23px; font-size: 12.5px; }
		.all { min-height: 26px; }
		.ph, .pr { grid-template-columns: 28px minmax(0, 1fr) 54px 54px 58px; column-gap: 7px; } .np .ph, .np .pr { grid-template-columns: 28px minmax(0, 1fr) 54px 58px; }
		.team { margin-top: 3px; padding: 2px 6px; gap: 0; } .ph { padding: 0 8px 0 9px; } .ph small { font-size: 12px; }
		.pr { padding: clamp(2px, 0.5dvh, 6px) 2px clamp(5px, 0.7dvh, 8px); } .av { width: 26px; height: 26px; } .ln { left: 37px; }
		.nm { line-height: 1.02; } .nm span { font-size: 13.5px; } .nm small { font-size: 11.5px; } .n { font-size: 12.5px; } b.n { font-size: 13.5px; }
		.lgs { padding-top: 4px; } li { height: 20px; font-size: 13px; grid-template-columns: 56px minmax(0, 1fr) auto; } li small { font-size: 12px; }
	}
	/* a short phone keeps the single longest moment */
	@media (max-width: 760px) and (max-height: 700px) and (orientation: portrait) { li:nth-child(n + 2) { display: none; } .lgs { display: grid; grid-template-columns: auto minmax(0, 1fr); gap: 10px; align-items: center; } .lgs h4 { font-size: 0; } .lgs h4::before { content: 'Longest'; font-size: 14px; } ol { margin: 0; } }
	@media (max-width: 374px) and (orientation: portrait) { .rds .sh small { font-size: 11.5px; } .all { padding: 2px 9px; font-size: 12px; } .keys { column-gap: 10px; } .lb { font-size: 11px; gap: 4px; } .dot { width: 8px; height: 8px; } .kv { gap: 3px; } .kv b { font-size: 12.5px; } }
	@media (max-width: 760px) and (max-height: 600px) and (orientation: portrait) { .tw { grid-template-rows: auto auto minmax(0, 1fr) auto; } .lgs { display: none; } }
	/* a phone on its side */
	@media (orientation: landscape) and (max-height: 520px) {
		.scrim { padding: 0; }
		.tw { width: 100%; height: 100%; border: 0; border-radius: 0; grid-template-rows: auto auto minmax(0, 1fr); gap: 5px 16px; padding: 6px max(12px, env(safe-area-inset-right, 0px)) 6px max(12px, env(safe-area-inset-left, 0px)); }
		header { grid-column: 1; } .clk { display: none; } h3 { font-size: 17px; line-height: 1.05; } .hd small { font-size: 11.5px; }
		.x { position: fixed; z-index: 2; top: 5px; right: max(10px, env(safe-area-inset-right, 0px)); width: 32px; height: 32px; }
		.top { grid-column: 1; grid-row: 2; padding: 6px 10px; gap: 5px 12px; grid-template-columns: minmax(0, 1fr); }
		.big { grid-row: auto; min-width: 0; display: flex; align-items: center; justify-content: space-between; } .big b { font-size: 24px; } .big span { margin: 0; text-align: right; font-size: 12.5px; line-height: 1.1; } .big i { font-size: 11.5px; }
		.bar { height: 15px; } .sg { font-size: 11.5px; } .keys { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 1px 14px; } .kv { grid-template-columns: minmax(0, 1fr) auto; align-items: baseline; gap: 5px; } .lb { font-size: 11.5px; gap: 5px; } .dot { width: 8px; height: 8px; } .kv b { font-size: 12.5px; }
		.rds { grid-row: 3; } .sh { min-height: 20px; } h4 { font-size: 14px; } .all { min-height: 20px; padding: 1px 10px; font-size: 11.5px; }
		.cols { min-height: 0; margin-top: 0; } .col { gap: 2px; padding: 1px; flex-direction: column; } .plot { padding-top: 15px; } .plot small { font-size: 11.5px; margin: -14px 0 3px; } .hex { width: 18px; height: 20px; font-size: 11.5px; }
		.pls { grid-row: 1 / 4; } .ph { min-height: 32px; padding-right: 46px; } .rds .sh small { font-size: 11.5px; }
		.lgs { grid-row: 3; align-self: end; padding-top: 3px; } li { height: 18px; font-size: 12.5px; grid-template-columns: 52px minmax(0, 1fr) auto; } li small { font-size: 11.5px; }
		.pr, .ph { grid-template-columns: 26px minmax(0, 1fr) 50px 50px 54px; column-gap: 6px; } .np .ph, .np .pr { grid-template-columns: 26px minmax(0, 1fr) 50px 54px; }
		.team { margin-top: 4px; padding: 2px 6px; gap: 0; } .pr { padding: 2px 2px 5px; } .av { width: 25px; height: 25px; } .ln { left: 34px; }
		.nm { line-height: 1.02; } .nm span { font-size: 13px; } .nm small { font-size: 11px; } .n { font-size: 12px; } b.n { font-size: 13px; }
	}
</style>
