<script lang="ts">
	// Where one game's time went, opened from the back of its Matches card: everything the Hall's Time breakdown lists, in
	// the cards' own look (each player's row wears their hero's painting; the slowest in a column is gold), and the same game
	// round a clock face (TimeClock). Phones show the breakdown as two pages, so nothing scrolls. Numbers: src/lib/timing.ts.
	import { onMount } from 'svelte'
	import { fade } from 'svelte/transition'
	import { supabase } from '$lib/supabase'
	import { heroById, heroSplash, splashFace, portraitCss } from '$lib/heroes'
	import { colorHex } from '$lib/match'
	import { emblemUrl } from '$lib/teamEmblem'
	import { sharePct } from '$lib/share'
	import { tapTip } from './tapTip'
	import TimeClock from './TimeClock.svelte'
	import { timingOf, span, stretchLabel, type Phase, type PlayerTime, type Timing } from '$lib/timing'

	export let id: string
	export let winner: 'orange' | 'blue'
	/** the day it was played, as the card shows it */
	export let date = ''
	export let onClose: () => void
	/** games handed in (the local preview page); otherwise this one is read from goa2_games */
	export let rows: { id: string; ended_at?: string; data?: Record<string, unknown> }[] | null = null

	let t: Timing | null = null
	let state: 'load' | 'ready' | 'none' | 'error' = 'load'
	let closeBtn: HTMLButtonElement

	let page: 'game' | 'players' | 'clock' = 'game'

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

	// whole percentages that add up to 100
	$: shares = sharePct(phases.map((p) => p.ms))
	$: pctOf = Object.fromEntries(phases.map((p, k) => [p.id, p.ms && !shares[k] ? '<1%' : `${shares[k]}%`])) as Record<string, string>
	// what players see: the battle and waiting for the host are seconds a round, so they share one line
	const PARTS: { id: string; label: string; unit: string; note: string; of: Phase[] }[] = [
		{ id: 'plan', label: 'Picking cards', unit: 'a turn', note: 'From the start of a turn until everyone’s card is down and revealed', of: ['plan'] },
		{ id: 'act', label: 'Playing cards', unit: 'a card', note: 'From one player’s card starting to them ending their turn', of: ['act'] },
		{ id: 'level', label: 'Levelling up', unit: 'a round', note: 'After the minion battle, until the next round starts', of: ['level'] },
		{ id: 'rest', label: 'Everything else', unit: '', note: 'Minion battles, and waiting for the host to start the next turn', of: ['battle', 'next'] }
	]
	const sum = (by: Record<Phase, number>, of: Phase[]) => of.reduce((n, p) => n + by[p], 0)
	$: phases = PARTS.map((p) => { const xs = (t?.phases ?? []).filter((x) => p.of.includes(x.id)); return { ...p, ms: xs.reduce((n, x) => n + x.ms, 0), avg: xs[0]?.avg ?? 0 } })
	// Atlanteans, then Titans; the longest first in each
	$: players = t ? [...t.players].sort((a, b) => (a.team === b.team ? b.ms - a.ms : a.team === 'orange' ? -1 : 1)) : []
	$: rounds = (t?.rounds ?? []).filter((r) => r.ms >= 1000)
	$: maxR = Math.max(1, ...rounds.map((r) => r.ms))
	$: picks = players.some((p) => p.pick != null)
	type Col = { k: 'ms' | 'avg' | 'longest' | 'pick' | 'last'; label: string; sm: string; tip: string }
	const PLAY: Col[] = [
		{ k: 'ms', label: 'Total', sm: 'Total', tip: 'All the time they spent playing their cards' },
		{ k: 'avg', label: 'Per card', sm: 'Per card', tip: 'Their average time to play a card' },
		{ k: 'longest', label: 'Longest', sm: 'Longest card', tip: 'The card that took them the longest to play' }
	]
	const PICK: Col[] = [
		{ k: 'pick', label: 'Average', sm: 'Picks in', tip: 'How long into a turn they put their card down, on average' },
		{ k: 'last', label: 'Was last', sm: 'Last to pick', tip: 'How many turns everyone else had picked and was waiting for them' }
	]
	$: cols = picks ? [...PLAY, ...PICK] : PLAY
	$: top = Object.fromEntries(cols.map((c) => [c.k, Math.max(...players.map((p) => p[c.k] ?? 0))])) as Record<Col['k'], number>
	const cell = (p: PlayerTime, k: Col['k']) => (p[k] == null ? '–' : k === 'last' ? `${p[k]}×` : span(p[k]!))
	const pos = (h: string) => { const [x, y] = splashFace(h); return `${x * 100}% ${y * 100}%` }
	const heroOf = (pid: string | null) => t?.players.find((p) => p.pid === pid)?.hero ?? ''
	const teamOf = (pid: string | null) => t?.players.find((p) => p.pid === pid)?.team ?? ''
	const colOf = (p: { color: string; team: string } | undefined) => (p?.color ? colorHex(p.color) : p?.team === 'blue' ? '#2f7fe6' : '#ef7d22')
</script>

<svelte:window on:keydown={(e) => e.key === 'Escape' && onClose()} />

<div class="scrim" role="presentation" transition:fade={{ duration: 140 }} on:click|self={onClose}>
	<div class="tw" class:ck={page === 'clock'} class:six={players.length > 4} class:many={rounds.length > 5} role="dialog" aria-modal="true" aria-label="Time breakdown">
		<header>
			<div class="tt"><h3>Time breakdown</h3><small class="wn {winner}"><img src={emblemUrl(winner)} alt="" /><b>{winner === 'orange' ? 'Atlanteans' : 'Titans'} win</b><span>· {date}</span></small></div>
			{#if t}<div class="vw"><button class:on={page !== 'clock'} aria-pressed={page !== 'clock'} on:click={() => (page = 'game')}><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M3 5h9M3 10h14M3 15h6" /></svg>Breakdown</button><button class:on={page === 'clock'} aria-pressed={page === 'clock'} on:click={() => (page = 'clock')}><svg viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="10" r="7.500" /><path d="M10 5.500V10l3 2" /></svg>Clock</button></div>{/if}
			<button class="x" bind:this={closeBtn} aria-label="Close" on:click={onClose}>✕</button>
		</header>
		{#if state !== 'ready' || !t}
			<p class="msg">{state === 'load' ? 'Loading the game…' : state === 'none' ? 'This game was recorded before turn times were kept.' : 'Couldn’t load this game. Close this and try again.'}</p>
		{:else}
			<div class="tabs vw"><button class:on={page === 'game'} on:click={() => (page = 'game')}><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M3 5h9M3 10h14M3 15h6" /></svg>The game</button><button class:on={page === 'players'} on:click={() => (page = 'players')}><svg viewBox="0 0 20 20" aria-hidden="true"><circle cx="7" cy="7" r="3" /><path d="M2 16.500c.5-3 2.300-4.500 5-4.500s4.500 1.500 5 4.500M12.500 4.300a3 3 0 010 5.400M14.500 12.300c2 .6 3.100 2 3.500 4.200" /></svg>The players</button><button class:on={page === 'clock'} on:click={() => (page = 'clock')}><svg viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="10" r="7.500" /><path d="M10 5.500V10l3 2" /></svg>Clock</button></div>

			<section class="sum g" class:off={page !== 'game'}>
				<div class="kp"><p><b>{span(t.total)}</b><small>first turn to the win</small></p><p><b>{span(t.perTurn)}</b><small>average turn, {t.turns} turns</small></p></div>
				<div class="bar">{#each phases as p (p.id)}{#if p.ms}<span class={p.id} class:thin={p.ms / t.total < 0.06} style:flex-grow={p.ms} use:tapTip={{ title: `${p.label} · ${pctOf[p.id]}`, text: p.note }}><u>{pctOf[p.id]}</u></span>{/if}{/each}</div>
				<div class="ph">
					{#each phases as p (p.id)}<div class="pc" use:tapTip={{ title: `${p.label} · ${pctOf[p.id]}`, text: p.note }}><span><i class="hx {p.id}"></i>{p.label}</span><b>{p.ms ? span(p.ms) : '–'}</b><em class="ea">{p.unit && p.ms ? `${span(p.avg)} ${p.unit}` : ''}</em></div>{/each}
				</div>
			</section>

			<section class="pls p" class:off={page !== 'players'} style:--c={cols.length - 1}>
				<div class="row grp"><h4>Players</h4><small class="g1">Playing their cards</small>{#if picks}<small class="g2">Picking a card</small>{/if}</div>
				<div class="row hd"><span></span>{#each cols as c (c.k)}<small use:tapTip={{ title: c.label, text: c.tip }}><span class="l">{c.label}</span><span class="m">{c.sm}</span></small>{/each}</div>
				{#each players as p (p.pid)}
					<div class="row pl {p.team}" style:--pc={colOf(p)}>
						<span class="art"><img src={heroSplash(p.hero)} alt="" style:object-position={pos(p.hero)} /></span>
						<span class="nm"><span>{p.name}</span><small>{heroById(p.hero)?.name ?? p.hero}</small></span>
						{#each cols as c (c.k)}<span class="n {c.k}" class:mx={p[c.k] != null && p[c.k] === top[c.k]}><small>{c.sm}</small>{cell(p, c.k)}</span>{/each}
						<i class="ln" style:transform="scaleX({p.ms / top.ms})"></i>
					</div>
				{/each}
				<p class="fine"><i>Gold</i> = the slowest. Breaks count towards whatever was going on.</p>
			</section>

			<section class="rds g" class:off={page !== 'game'}>
				<h4>Round by round</h4>
				{#each rounds as r (r.r)}
					<div class="rr"><b class="no">{r.r}</b><div class="trk"><div class="rb" style:width="{(r.ms / maxR) * 100}%">{#each PARTS as p (p.id)}{#if sum(r.by, p.of)}<span class={p.id} style:flex-grow={sum(r.by, p.of)} use:tapTip={{ title: `Round ${r.r} · ${p.label}`, text: span(sum(r.by, p.of)) }}></span>{/if}{/each}</div></div><b>{span(r.ms)}</b></div>
				{/each}
			</section>

			<section class="lg g" class:off={page !== 'game'}>
				<h4>Longest waits</h4>
				<ol>{#each t.longest as s}<li><b>{span(s.ms)}</b>{#if s.pid}<i class="fc {teamOf(s.pid)}" style="{portraitCss(heroOf(s.pid))}; --pc:{colOf(t.players.find((p) => p.pid === s.pid))}"></i>{:else}<i class="hx {PARTS.find((p) => p.of.includes(s.phase))?.id}"></i>{/if}<span>{stretchLabel(t, s)}</span><small>R{s.r}T{s.t}</small></li>{/each}</ol>
			</section>

			{#if page === 'clock'}<section class="clk"><TimeClock {t} {rounds} /></section>{/if}
		{/if}
	</div>
</div>

<style>
	.scrim { --hair: rgba(216, 179, 106, 0.2); --line: rgba(216, 179, 106, 0.6); --hi: #f4dfa8; --gold: #ffd75e; --ink: #f7f2e6; --ink2: #b9c4d2;
		position: fixed; inset: 0; z-index: 60; display: grid; grid-template-columns: minmax(0, 1fr); grid-template-rows: minmax(0, 1fr); place-items: center; padding: 14px; background: rgba(2, 7, 14, 0.82); color: var(--ink); font-variant-numeric: tabular-nums; }
	.tw { position: relative; width: min(1060px, 100%); max-height: 100%; display: grid; grid-template-columns: minmax(0, 1.45fr) minmax(0, 1fr); gap: clamp(10px, 2vh, 20px) 30px; align-items: start; padding: clamp(10px, 2vh, 18px) 24px clamp(14px, 2.6vh, 24px); border: 1px solid var(--line); border-radius: 18px; background: linear-gradient(180deg, #10284a, #0a1a30 32%, #071324); box-shadow: 0 24px 60px rgba(0, 0, 0, 0.7); overflow: hidden; }
	header, .sum, .msg { grid-column: 1 / -1; }
	b { font-weight: 400; } i, em { font-style: normal; } p { margin: 0; }
	h3 { margin: 0; font-weight: 400; font-size: 21px; line-height: 1; color: var(--hi); white-space: nowrap; }
	h4 { margin: 0; font-weight: 400; font-size: 15px; line-height: 1.2; color: var(--hi); }
	header { display: flex; align-items: center; gap: 12px; } .tt { flex: 1; min-width: 0; display: flex; align-items: center; gap: 12px; } header small { min-width: 0; font-size: 13px; color: var(--ink2); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
	.x { flex: none; height: 34px; border: 1px solid var(--hair); border-radius: 999px; background: rgba(4, 13, 24, 0.55); color: var(--ink2); font: inherit; font-size: 13px; padding: 0 16px; cursor: pointer; } .x { width: 34px; padding: 0; font-size: 16px; }
	.wn { display: flex; align-items: center; gap: 6px; } .wn img { width: 21px; height: 21px; flex: none; } .wn b { font-size: 15px; color: #ff9a45; } .wn.blue b { color: #5ea6ff; } .wn span { overflow: hidden; text-overflow: ellipsis; }
	.msg { padding: 60px 10px; text-align: center; color: var(--ink2); }
	.plan { background: #16a39a; } .act { background: #c98f1e; } .rest { background: #6f8fb0; } .level { background: #9a7bea; }
	.hx { flex: none; width: 13px; height: 15px; clip-path: polygon(50% 0, 100% 25%, 100% 75%, 50% 100%, 0 75%, 0 25%); }
	/* the view switch: a brass-rimmed plate, the open view raised on it like a brass token */
	.vw { display: flex; gap: 3px; flex: none; padding: 3px; border: 1px solid #b98a3d; border-radius: 12px; background: linear-gradient(180deg, #050e1b, #0d2038); box-shadow: inset 0 2px 5px rgba(0, 0, 0, 0.7), 0 1px 0 rgba(255, 233, 180, 0.14); }
	.vw button { display: flex; align-items: center; justify-content: center; gap: 7px; min-height: 32px; padding: 0 15px; border: 0; border-radius: 9px; background: none; color: #cdb98d; font: inherit; font-size: 14px; white-space: nowrap; cursor: pointer; }
	.vw svg { width: 16px; height: 16px; flex: none; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }
	.vw .on { background: linear-gradient(180deg, #ffe9b4, #d5a955 55%, #b8863a); color: #241703; box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.65), inset 0 -2px 0 rgba(90, 55, 10, 0.35), 0 2px 5px rgba(0, 0, 0, 0.55); }
	.vw button:focus-visible { outline: 2px solid #fff; outline-offset: 1px; }
	@media (hover: hover) { .vw button:not(.on):hover { background: rgba(216, 179, 106, 0.14); color: var(--hi); } }
	.tabs { display: none; }

	.kp { display: flex; gap: 44px; margin-bottom: clamp(7px, 1.7vh, 15px); } .kp p { display: flex; align-items: baseline; gap: 10px; white-space: nowrap; }
	.kp b { font-size: clamp(25px, 3.9vh, 34px); line-height: 1; } .kp p:first-child b { color: var(--hi); } .kp small { font-size: 13px; color: var(--ink2); }
	.bar { display: flex; gap: 3px; height: clamp(20px, 3.6vh, 30px); border-radius: 8px; overflow: hidden; } .bar span { flex: 1 1 0; min-width: 4px; display: grid; place-items: center; overflow: hidden; } .bar u { text-decoration: none; font-size: 13px; line-height: 1; color: #fff; text-shadow: 0 1px 2px rgba(0, 0, 0, 0.85), 0 0 3px rgba(0, 0, 0, 0.5); }
	.ph { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); margin-top: clamp(8px, 1.6vh, 14px); }
	.pc { display: grid; grid-template-columns: minmax(0, 1fr); align-items: baseline; align-content: start; gap: 3px; justify-items: center; text-align: center; padding: 0 8px; border-left: 1px solid var(--hair); white-space: nowrap; cursor: default; } .pc:first-child { border: 0; }
	.pc span { grid-column: 1 / -1; display: flex; align-items: center; gap: 7px; font-size: 13px; color: var(--ink2); }
	.pc b { grid-column: 1; font-size: 18px; line-height: 1.1; } .pc .ea { grid-column: 1 / -1; font-size: 12.5px; color: var(--ink2); }

	.row { display: grid; grid-template-columns: minmax(0, 1fr) 84px repeat(var(--c), 68px); align-items: center; padding-right: 14px; }
	.grp { align-items: end; } .grp small { font-size: 12.5px; color: var(--ink); text-align: center; cursor: default; border-bottom: 1px solid var(--line); padding-bottom: 2px; } .grp .g1 { grid-column: 2 / 5; margin-left: 20px; } .grp .g2 { grid-column: 5 / 7; margin-left: 16px; }
	.m { display: none; }
	.fine { font-size: 12px; color: var(--ink2); } .fine i { color: var(--gold); }
	.row > small { text-align: right; font-size: 12px; color: var(--ink2); cursor: help; }
	.pls { display: grid; grid-template-columns: minmax(0, 1fr); gap: clamp(4px, 0.9vh, 8px); }
	.pl { --tc: #ef7d22; --tl: #ff9a45; position: relative; height: clamp(44px, 9vh, 66px); border-radius: 10px; border-left: 4px solid var(--tc); background: #0a1a30; overflow: hidden; isolation: isolate; } .pl.blue { --tc: #2f7fe6; --tl: #7db8ff; }
	.art { position: absolute; z-index: -1; inset: 0 auto 0 0; width: 56%; } .art img { width: 100%; height: 100%; max-width: none; object-fit: cover; }
	.art::after { content: ''; position: absolute; inset: 0 -2px 0 0; background: linear-gradient(90deg, rgba(10, 26, 48, 0.25), rgba(10, 26, 48, 0.5) 45%, #0a1a30 98%); }
	.nm { display: grid; padding-left: 14px; line-height: 1.08; min-width: 0; text-shadow: 0 1px 2px #000, 0 0 8px #000, 0 0 3px #000; } .nm > * { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
	.nm span { font-size: 16px; color: var(--ink); } .nm small { font-size: 12px; color: var(--tl); }
	.n { text-align: right; font-size: 13.5px; color: var(--ink); white-space: nowrap; } .n small { display: none; } .n.ms { font-size: 15.5px; } .n.mx { color: var(--gold); }
	.six .pl { height: clamp(34px, 6.9vh, 60px); } .six .nm span { font-size: 15px; } .six .nm small { font-size: 12px; }
	.ln { position: absolute; left: 0; right: 0; bottom: 0; height: 4px; background: var(--pc); box-shadow: 0 0 0 1px rgba(226, 232, 240, 0.35); transform-origin: left; }

	.rds { display: grid; gap: clamp(4px, 1vh, 10px); }
	.rr { display: grid; grid-template-columns: 26px minmax(0, 1fr) 66px; align-items: center; gap: 12px; font-size: 13.5px; } .rr > b:last-child { text-align: right; white-space: nowrap; }
	.no { width: 23px; height: 26px; display: grid; place-items: center; font-size: 13px; color: var(--hi); background: #1d3a5e; clip-path: polygon(50% 0, 100% 25%, 100% 75%, 50% 100%, 0 75%, 0 25%); }
	.rb { display: flex; gap: 2px; height: 15px; border-radius: 5px; overflow: hidden; } .rb span { flex: 1 1 0; min-width: 2px; }
	ol { list-style: none; margin: 4px 0 0; padding: 0; }
	li { display: grid; grid-template-columns: 62px 26px minmax(0, 1fr) auto; gap: 8px; align-items: center; min-height: clamp(23px, 3.7vh, 30px); font-size: 13.5px; white-space: nowrap; } li b { color: var(--hi); } li span { overflow: hidden; text-overflow: ellipsis; } li small { font-size: 12px; color: var(--ink2); } li .hx { justify-self: center; }
	.fc { width: 24px; height: 24px; border-radius: 50%; border: 2px solid var(--pc); box-shadow: 0 0 0 1.5px #ef7d22; background-color: #0a1626; } .fc.blue { box-shadow: 0 0 0 1.5px #2f7fe6; }
	.bar .thin u { font-size: 11px; }
	/* the two right-hand lists share the players' height */
	.pls { grid-column: 1; grid-row: 3 / 5; } .rds { grid-column: 2; grid-row: 3; } .lg { grid-column: 2; grid-row: 4; border-top: 1px solid var(--hair); padding-top: clamp(6px, 1.3vh, 12px); }

	/* the clock takes the breakdown's place in a window of the same size */
	@media (min-width: 761px) and (min-height: 521px) { .ck section:not(.clk) { visibility: hidden; } .clk { position: absolute; inset: 58px 0 0; align-self: stretch; justify-self: stretch; } }

	/* a short laptop window */
	@media (min-width: 761px) and (max-height: 720px) and (min-height: 521px) {
		.tw { gap: 9px 28px; padding-top: 10px; padding-bottom: 12px; } .kp { margin-bottom: 5px; } .kp b { font-size: 25px; } .bar { height: 20px; } .ph { margin-top: 7px; } .pc b { font-size: 17px; }
		.six .pl { height: clamp(33px, 5.8vh, 44px); } .six .nm span { font-size: 14.5px; } .six .nm small { font-size: 12px; } .six .nm { padding-bottom: 4px; line-height: 1; } .fine { display: none; }
		.pl { height: clamp(38px, 7.6vh, 56px); } .nm span { font-size: 15px; } .nm small { font-size: 12px; } .pls { gap: 4px; } .rds { gap: 2px; } .rb { height: 14px; } .no { width: 20px; height: 22px; font-size: 12.5px; } .rr { font-size: 13px; } .lg { padding-top: 6px; } ol { margin-top: 0; } li { min-height: 21px; font-size: 13px; } .fc { width: 20px; height: 20px; }
	}

	/* tablets, upright: one under the other */
	@media (min-width: 761px) and (max-width: 940px) { .tw { grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); } .pls { grid-column: 1 / -1; grid-row: 3; } .rds { grid-column: 1; grid-row: 4; } .lg { grid-column: 2; grid-row: 4; border: 0; padding: 0; } .pc span { font-size: 12.5px; gap: 5px; } .pc b { font-size: 17px; } }

	/* phones, either way up: two pages of the same size */
	@media (max-width: 760px), (orientation: landscape) and (max-height: 520px) {
		.scrim { padding: 0; }
		.tw { width: 100%; height: 100%; border: 0; border-radius: 0; grid-template-columns: minmax(0, 1fr); grid-template-rows: auto auto auto auto minmax(0, 1fr); gap: clamp(8px, 1.8vh, 18px); padding: calc(8px + env(safe-area-inset-top, 0px)) max(14px, env(safe-area-inset-right, 0px)) calc(12px + env(safe-area-inset-bottom, 0px)) max(14px, env(safe-area-inset-left, 0px)); }
		.off { display: none !important; } .row.grp { display: none; } .clk { grid-column: 1; grid-row: 3 / 6; height: 100%; min-height: 0; }
		header { gap: 9px; } .tt { display: grid; gap: 2px; } h3 { font-size: 18px; } header small { font-size: 12px; } .wn b { font-size: 13.5px; } .wn img { width: 17px; height: 17px; } .wn { gap: 5px; } .thin u { display: none; } .x { width: 36px; height: 36px; }
		header .vw { display: none; } .tabs { display: flex; } .tabs button { flex: 1 1 auto; min-height: 34px; padding: 0 6px; font-size: 13.5px; gap: 6px; }
		.sum, .pls, .rds, .lg { grid-column: 1; grid-row: auto; } .rds { align-content: start; } .lg { border-top: 1px solid var(--hair); padding-top: 8px; }
		.kp { justify-content: space-between; gap: 12px; } .kp p { display: grid; gap: 3px; } .kp b { font-size: clamp(23px, 3.9vh, 32px); } .kp small { font-size: 12px; }
		.bar { height: clamp(22px, 3.6vh, 32px); }
		.ph { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: clamp(7px, 1.4vh, 14px) 0; } .pc:nth-child(3) { border: 0; } .pc { gap: clamp(1px, 0.3vh, 3px); } .pc b { font-size: 16px; }
		.rb { height: clamp(14px, 2.4vh, 20px); } .rr { font-size: 13px; } .no { width: 21px; height: 24px; font-size: 12px; }
		/* a player: the name and the total over the painting, the rest in a line of its own */
		.row.hd { display: none; } .pls { grid-row: 3 / 6; height: 100%; grid-auto-rows: minmax(0, 156px); align-content: start; gap: clamp(5px, 1.1vh, 11px); }
		.pl, .six .pl { height: auto; }
		.pl { grid-template-columns: repeat(var(--c), minmax(0, 1fr)); align-content: space-evenly; padding: 0 0 3px; } .art { width: 78%; }
		.nm { grid-column: 1 / -2; grid-row: 1; padding: 0 0 0 12px; } .nm span { font-size: 15px; } .nm small { font-size: 12px; }
		.n.ms { grid-column: -2 / -1; grid-row: 1; padding-right: 12px; font-size: 17px; justify-self: end; } .n.ms small { display: none; }
		.n:not(.ms) { display: grid; text-align: center; font-size: 13.5px; line-height: 1.18; text-shadow: 0 1px 2px #000, 0 0 5px #000; } .n:not(.ms) small { display: block; font-size: 11px; color: var(--ink2); }
		li { grid-template-columns: 54px 24px minmax(0, 1fr) auto; gap: 7px; font-size: 13px; min-height: clamp(21px, 3.4vh, 28px); }
	}
	/* a long game (6+ rounds): slimmer rounds, so its longest stretches still fit */
	@media (max-width: 760px) and (orientation: portrait) { .many .rds { gap: 2px; } .many .no { width: 19px; height: 21px; font-size: 12px; } .many .rb { height: 14px; } }
	/* short phones: the three longest, then only the first */
	@media (max-width: 760px) and (max-height: 740px) and (orientation: portrait) { li:nth-child(n + 4) { display: none; } .rds { gap: 2px; } }
	@media (max-width: 760px) and (max-height: 740px) and (orientation: portrait) { .many li:nth-child(n + 3) { display: none; } .many .no { width: 17px; height: 19px; font-size: 11px; } .many .rds { gap: 1px; } }
	@media (min-width: 761px) and (max-height: 600px) and (min-height: 521px) { .many li:nth-child(n + 4) { display: none; } }
	@media (max-width: 760px) and (max-height: 620px) and (orientation: portrait) { .tw { gap: 6px; } li:nth-child(n + 2) { display: none; } .no { width: 18px; height: 20px; font-size: 11.5px; } .ph { gap: 4px 0; margin-top: 5px; } .pc { gap: 0; } .pc b { font-size: 14.5px; } .kp b { font-size: 21px; } .bar { height: 18px; } .tabs button { min-height: 28px; } .rds { gap: 1px; } }
	@media (orientation: landscape) and (max-height: 520px) {
		.tw { grid-template-columns: minmax(0, 1.15fr) minmax(0, 1fr); grid-template-rows: auto auto minmax(0, 1fr); gap: 7px 24px; padding-top: 6px; padding-bottom: 8px; }
		header { grid-column: 1 / -1; padding-left: 330px; } .tt { display: flex; align-items: center; gap: 12px; } h3 { font-size: 16px; } .x { width: 32px; height: 32px; }
		.tabs { position: absolute; top: 6px; left: max(14px, env(safe-area-inset-left, 0px)); } .tabs button { min-height: 25px; padding: 0 11px; font-size: 13px; }
		.sum { grid-column: 1; grid-row: 2 / 4; } .pls, .clk { grid-column: 1 / -1; grid-row: 2 / 4; } .fine { display: none; } .rds { grid-column: 2; grid-row: 2; gap: 1px; } .lg { grid-column: 2; grid-row: 3; padding-top: 4px; } li:nth-child(n + 4) { display: none; } ol { margin: 0; }
		.kp { margin-bottom: 5px; } .kp b { font-size: 21px; } .kp small { font-size: 11.5px; } .bar { height: 18px; } .ph { margin-top: 5px; } .ph { gap: 10px 0; } .rb { height: 14px; } .no { width: 20px; height: 22px; font-size: 12px; }
		.pls { gap: 4px; grid-template-rows: auto; grid-auto-rows: minmax(0, 66px); } .pl { grid-template-columns: minmax(0, 1fr) 84px repeat(var(--c), 88px); align-content: center; padding: 0 14px 0 0; } .row.hd { display: grid; grid-template-columns: minmax(0, 1fr) 84px repeat(var(--c), 88px); padding-right: 14px; } .row.hd > small { font-size: 11.5px; } .l { display: none; } .m { display: inline; }
		.nm, .n.ms { grid-column: auto; grid-row: auto; padding: 0 0 0 10px; } .n.ms { padding: 0; font-size: 15px; } .nm span { font-size: 15px; } .nm small { font-size: 12px; } .n:not(.ms) { display: block; text-align: right; font-size: 13px; } .n:not(.ms) small { display: none; } .art { width: 50%; }
		li { min-height: 21px; font-size: 13px; } .fc { width: 19px; height: 19px; }
	}
	/* a small phone on its side: the winners and the date say enough beside the tabs */
	@media (orientation: landscape) and (max-height: 520px) and (max-width: 760px) { h3 { display: none; } }
</style>
