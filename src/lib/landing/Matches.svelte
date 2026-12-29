<script lang="ts">
	// The landing's Matches window (2026-12-20, the user's pick 'Versus cards'): this season's games as cards — the
	// Atlanteans' paintings on top, the Titans' below, the winners in colour and the losers greyed out, the result on a
	// band between them. A tap flips a card to its scoreboard (K / D / M, level, the MVP) and ▶ Replay.
	import { onMount } from 'svelte'
	import { supabase } from '$lib/supabase'
	import { heroById, heroSplash, splashFace, portraitCss } from '$lib/heroes'
	import { LEAGUE_SELECT, rowOfSelect, WIN_LABEL, type LegacyIn } from '$lib/league'
	import { matchCards, cardDay, mvpScore, SEASON_START, seasonStats, hoursMin, WIN_TYPES, WIN_TOKEN, winHow, type MatchCard, type CardPlayer } from './matches'
	import { tapTip } from './tapTip'
	import { emblemUrl } from '$lib/teamEmblem'
	import { loadAliases, resolveAliases } from '$lib/aliases'
	import { REPORT_TABLE, reportOfRow, type Report } from '$lib/reports'
	import { availableMaps } from '$lib/maps'
	import type { WinType } from '$lib/league'
	import MinionMark from './MinionMark.svelte'
	import StatToken from './StatToken.svelte'
	import MatchStory from './MatchStory.svelte'
	import TimeWindow from './TimeWindow.svelte'
	import type { Team } from '$lib/match'

	export let onClose: () => void = () => {}
	export let onReplay: (id: string) => void = () => {}
	/** rows handed in (the local preview page); otherwise the window reads goa2_games itself */
	export let rows: Parameters<typeof matchCards>[0] | null = null
	/** … and the table games to go with them */
	export let reports: LegacyIn[] = []

	/** the game whose Time breakdown is open */
	let timed: MatchCard | null = null
	let cards: MatchCard[] = []
	let phase: 'loading' | 'ready' | 'error' = 'loading'
	let size = 0
	let win: Team | '' = ''
	const flipped = new Set<string>()
	let flipTick = 0

	let vt: WinType | '' = ''
	let mapF = ''
	const known = (id: string) => { try { return availableMaps().find((m) => m.id === id)?.label } catch { return undefined } }
	const TEAMS: Team[] = ['orange', 'blue']
	const TEAM: Record<Team, string> = { orange: 'Atlanteans', blue: 'Titans' }
	const seasonLabel = new Date(SEASON_START).toLocaleDateString(undefined, { day: 'numeric', month: 'short', year: 'numeric' })

	/** this season's table games (no access or no connection: just the online ones) */
	async function loadTable(): Promise<Report[]> {
		try {
			const { data, error } = await supabase.from(REPORT_TABLE).select('id,kind,game_id,played_on,data,updated_at').eq('kind', 'irl').gte('played_on', '2026-08-15')
			return error ? [] : (data ?? []).map(reportOfRow).filter((r): r is Report => !!r)
		} catch { return [] }
	}
	onMount(async () => {
		if (!rows) loadAliases().then((a) => (names = resolveAliases(a.rows)))
		if (rows) { cards = matchCards(rows, SEASON_START, known, reports); phase = 'ready'; return }
		try {
			const table = loadTable()
			const { data, error } = await supabase.from('goa2_games').select(LEAGUE_SELECT)
				.gte('ended_at', new Date(SEASON_START).toISOString()).order('ended_at', { ascending: false }).limit(400)
			if (error) throw error
			cards = matchCards((data ?? []).map(rowOfSelect), SEASON_START, known, await table)
			phase = 'ready'
		} catch { phase = 'error' }
	})

	$: shown = cards.filter((c) => (!size || c.side === size) && (!win || c.winner === win) && (!vt || c.type === vt) && (!mapF || c.map === mapF))
	$: maps = [...new Set(cards.map((c) => c.map).filter(Boolean))].sort()
	$: types = WIN_TYPES
	// phones: each filter is one button showing its choice; a tap opens its list
	type Opt = { v: string; text: string; tok?: (typeof WIN_TOKEN)[WinType] }
	$: groups = [
		{ id: 'size', cur: String(size), opts: [{ v: '0', text: 'All' }, ...sizes.map((n) => ({ v: String(n), text: `${n} v ${n}` }))] as Opt[], set: (v: string) => (size = Number(v)) },
		{ id: 'win', cur: win, opts: [{ v: '', text: 'Any winner' }, { v: 'orange', text: 'Atlanteans' }, { v: 'blue', text: 'Titans' }] as Opt[], set: (v: string) => (win = v as Team | '') },
		{ id: 'vt', cur: vt, opts: [{ v: '', text: 'Any victory' }, ...types.map((t) => ({ v: t, text: WIN_LABEL[t], tok: WIN_TOKEN[t] }))] as Opt[], set: (v: string) => (vt = v as WinType | '') },
		{ id: 'map', cur: mapF, opts: [{ v: '', text: 'Any map' }, ...maps.map((m) => ({ v: m, text: m }))] as Opt[], set: (v: string) => (mapF = v) }
	]
	let openF = ''
	function outside(e: PointerEvent) { if (openF && !(e.target as Element | null)?.closest?.('.dd, .pill')) openF = '' }
	$: sizes = [...new Set(cards.map((c) => c.side))].sort()
	// the season's numbers along the top (every game, whatever the filters show)
	let names: Record<string, string> = {}
	$: season = seasonStats(cards, names)
	$: over = (n = 0) => (season ? `From the ${n} of ${season.games} games that recorded it.` : 'Loading…')

	function flip(id: string) { flipped.has(id) ? flipped.delete(id) : flipped.add(id); flipTick++ }
	function key(e: KeyboardEvent, id: string) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); flip(id) } }
	function onKey(e: KeyboardEvent) { if (e.key !== 'Escape' || timed) return; if (openF) openF = ''; else onClose() }
	const pos = (h: string) => { const [x, y] = splashFace(h); return `${x * 100}% ${y * 100}%` }
	const time = (at: number) => new Date(at).toLocaleTimeString(undefined, { hour: 'numeric', minute: '2-digit' })
	/** touch screens have no hover: a card's strips run while it is (mostly) on screen instead — 'mostly' measured
	 *  against what CAN show (a card taller than the visible list counts once it fills 60 % of it) */
	const running = new Set<string>()
	let runTick = 0
	function inView(node: HTMLElement, id: string) {
		if (typeof IntersectionObserver === 'undefined' || !matchMedia('(hover: none), (pointer: coarse)').matches) return {}
		const set = (on: boolean) => { if (on === running.has(id)) return; on ? running.add(id) : running.delete(id); runTick++ }
		const io = new IntersectionObserver(([e]) => {
			const vis = e.intersectionRect.height, can = Math.min(e.boundingClientRect.height, e.rootBounds?.height ?? innerHeight)
			set(can > 0 && vis / can >= 0.6)
		}, { threshold: [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1] })
		io.observe(node)
		return { destroy: () => { io.disconnect(); set(false) } }
	}
	const sides = (c: MatchCard): { team: Team; ps: CardPlayer[] }[] => [{ team: 'orange', ps: c.orange }, { team: 'blue', ps: c.blue }]
	/** the best MVP score in the game — each row's impact bar is its share of it */
	/** a player colour too dark to see on the navy card (Black): its impact bar gets a pale edge */
	const darkHex = (h: string) => { const m = /^#?([0-9a-f]{6})$/i.exec(h ?? ''); if (!m) return false; const n = parseInt(m[1], 16); return 0.2126 * (n >> 16) + 0.7152 * ((n >> 8) & 255) + 0.0722 * (n & 255) < 60 }
	const best = (c: MatchCard) => Math.max(0, ...[...c.orange, ...c.blue].map(mvpScore).filter(Number.isFinite))
	/** a player's impact = their MVP score as a share of the game's best (a short stub, never nothing, for a score at or below 0) */
	// the four scores stand in the same columns on every row (and every card): kills / defeats / minions are sized for one
	// digit and gold for two; a card with a longer number widens that column for all its rows
	const scoreCols = (c: MatchCard) => {
		const all = [...c.orange, ...c.blue]
		const w = (v: (p: CardPlayer) => number | null | undefined, least: number) => `calc(17px + ${(Math.max(least, ...all.map((p) => String(v(p) ?? '').length)) * 0.74).toFixed(2)}em)`
		return [w((p) => p.kills, 1), w((p) => p.deaths, 1), w((p) => p.minions, 1), w((p) => p.coins, 2)].join(' ')
	}
	const impact = (c: MatchCard, p: CardPlayer) => { const b = best(c), s = mvpScore(p); return b > 0 && Number.isFinite(s) ? Math.min(1, Math.max(0.06, s / b)) : 0 }
	const impactText = (c: MatchCard, p: CardPlayer) => { const b = best(c), s = mvpScore(p); return b > 0 && Number.isFinite(s) ? `Impact: ${Math.max(0, Math.round((s / b) * 100))}% of the MVP's score` : '' }
</script>

<svelte:window on:keydown={onKey} on:pointerdown={outside} />

<div class="mw" role="dialog" aria-modal="true" aria-label="Matches">
	<header>
		<h2>Matches</h2>
		<span class="season">Season since {seasonLabel}</span>
		<button class="x" aria-label="Close" on:click={onClose}>✕</button>
		<!-- always there (dashes until the games are in), so nothing below it moves -->
		<div class="sum">
			<div class="kp"><b>{season?.games ?? '–'}</b><small>Games</small></div>
			<div class="kp"><b>{season?.players ?? '–'}</b><small>Players</small></div>
			<div class="kp" use:tapTip={{ title: 'Average game', text: over(season?.timed) }}><b>{season?.minutes != null ? hoursMin(season.minutes) : '–'}</b><small>Average game</small></div>
			<div class="kp" use:tapTip={{ title: 'Kills per game', text: over(season?.killGames) }}><b>{season?.kills != null ? season.kills.toFixed(1) : '–'}</b><small>Kills per game</small></div>
			<!-- one bar each: every stretch carries its symbol and its share (never narrower than those two) -->
			<div class="kp wins"><span class="sbar">{#if season}{#each TEAMS as tm (tm)}{#if season.wins[tm]}<span class="sg {tm}" style:flex-grow={season.wins[tm]} use:tapTip={{ title: `${TEAM[tm]} wins`, text: `${season.wins[tm]} of ${season.games} games` }}><img src={emblemUrl(tm)} alt={TEAM[tm]} />{season.winPct[tm]}%</span>{/if}{/each}{/if}</span><small>Team wins</small></div>
			<div class="kp types"><span class="sbar">{#if season}{#each season.types as y (y.type)}{#if y.n}<span class="sg {y.type}" style:flex-grow={y.n} use:tapTip={{ title: WIN_LABEL[y.type], text: `${y.n} of ${season.games} games` }}><StatToken kind={WIN_TOKEN[y.type]} size={18} />{y.pct}%</span>{/if}{/each}{/if}</span><small>Victory types</small></div>
		</div>
	</header>
	<div class="filt">
		<!-- desktop: each filter is one bubble showing its choice; a click opens it sideways into its options (one at a time) -->
		<div class="pills">
			{#each groups as g (g.id)}
				{@const pick = g.opts.find((o) => o.v === g.cur) ?? g.opts[0]}
				<div class="pill" class:open={openF === g.id} class:set={pick !== g.opts[0]}>
					{#if openF === g.id}
						{#each g.opts as o, k (o.v)}<button class="po" class:on={o.v === g.cur} style:--k={k} on:click={() => { g.set(o.v); openF = '' }}>{#if o.tok}<StatToken kind={o.tok} size={20} />{/if}{o.text}</button>{/each}
					{:else}
						<button class="pc" aria-expanded="false" on:click={() => (openF = g.id)}>{#if pick.tok}<StatToken kind={pick.tok} size={20} />{/if}<span>{pick.text}</span><i>▸</i></button>
					{/if}
				</div>
			{/each}
		</div>
		<div class="dds">
			{#each groups as g (g.id)}
				{@const pick = g.opts.find((o) => o.v === g.cur) ?? g.opts[0]}
				<div class="dd" class:open={openF === g.id}>
					<button class="ddb" class:set={pick !== g.opts[0]} aria-haspopup="listbox" aria-expanded={openF === g.id} on:click={() => (openF = openF === g.id ? '' : g.id)}>
						{#if pick.tok}<StatToken kind={pick.tok} size={18} />{/if}<span>{pick.text}</span><i>▾</i>
					</button>
					{#if openF === g.id}
						<ul class="ddl" role="listbox">
							{#each g.opts as o (o.v)}
								<li><button role="option" aria-selected={o.v === g.cur} class:on={o.v === g.cur} on:click={() => { g.set(o.v); openF = '' }}>{#if o.tok}<StatToken kind={o.tok} size={18} />{/if}{o.text}</button></li>
							{/each}
						</ul>
					{/if}
				</div>
			{/each}
		</div>
		<span class="hint">{phase === 'ready' ? `${shown.length} game${shown.length === 1 ? '' : 's'} · tap a card to flip it` : ''}</span>
	</div>

	<div class="list">
		{#if phase === 'loading'}<p class="msg">Loading this season's games…</p>
		{:else if phase === 'error'}<p class="msg">Couldn't load the games. Check the connection and try again.</p>
		{:else if !shown.length}<p class="msg">{cards.length ? 'No games like that this season.' : 'No games recorded this season yet.'}</p>
		{:else}
			<div class="grid">
				{#each shown as c (c.id)}
					{@const wc = c.winner === 'orange' ? 'var(--orl)' : 'var(--bll)'}
					<div class="tc" use:inView={c.id} class:run={runTick >= 0 && running.has(c.id)} class:flip={flipTick >= 0 && flipped.has(c.id)} style:--w={wc} role="button" tabindex="0" aria-label="{TEAM[c.winner]} win, {cardDay(c.at)}. Tap to flip" on:click={() => flip(c.id)} on:keydown={(e) => key(e, c.id)}>
						<div class="in">
							<div class="fa">
								{#each sides(c) as { team, ps }}
									<div class="half {team === 'orange' ? 'top' : 'bot'}" class:lose={c.winner !== team} style:--n={ps.length}>
										<!-- three copies side by side: the middle one shows (every hero the same width), the others fill the slanted
										     edges and let the strip loop while the card is highlighted -->
										<div class="track">{#each [0, 1, 2] as k}{#each ps as p}<span class="sl" style:--c={p.color}><img src={heroSplash(p.hero)} alt="" loading="lazy" decoding="async" style:object-position={pos(p.hero)} /><b class="pn" class:dk={darkHex(p.color)}>{p.name}</b></span>{/each}{/each}</div>
										{#if c.winner === team}<span class="vic">VICTORY</span>{/if}
										{#if team === 'orange'}<span class="size">{c.side} v {c.side}</span>{/if}
										<span class="lab {team}"><b>{TEAM[team]}</b></span>
									</div>
									{#if team === 'orange'}
										<div class="band">
											<span class="crest" use:tapTip={{ title: WIN_LABEL[c.type], text: winHow(c.winner, c.type) }}><StatToken kind={WIN_TOKEN[c.type]} size={38} /></span>
											<span class="mid"><b class="wl"><img src={emblemUrl(c.winner)} alt="" />{TEAM[c.winner]} win</b>{WIN_LABEL[c.type]}{c.rounds ? ` · R${c.rounds}` : ''}</span>
											<span class="date">{cardDay(c.at)}<br />{c.table ? 'Table game' : time(c.at)}</span>
										</div>
									{/if}
								{/each}
							</div>
							<div class="ba" class:s3={c.side >= 3} style:--art="url({heroSplash(c.mvpHero)})" style:--ap={pos(c.mvpHero)}>
									<div class="bhd">
										<span class="crest" use:tapTip={{ title: WIN_LABEL[c.type], text: winHow(c.winner, c.type) }}><StatToken kind={WIN_TOKEN[c.type]} size={34} /></span>
										<span class="bt"><b class="wl"><img src={emblemUrl(c.winner)} alt="" />{TEAM[c.winner]} win</b><small>{WIN_LABEL[c.type]}{c.rounds ? ` · round ${c.rounds}` : ''} · {c.table ? 'Table game' : c.map}</small></span>
										<span class="size bsz">{c.side} v {c.side}</span>
									</div>
									<div class="teams" style:--cols={scoreCols(c)}>
										{#each sides(c) as { team, ps }}
											<div class="tm {team}" class:won={c.winner === team}>
												<span class="cap"><span>{TEAM[team]}</span>{#if c.winner === team}<span class="wtag">Victory</span>{/if}</span>
												{#each ps as p}
													<div class="pr" class:star={p.key === c.mvp} class:dk={darkHex(p.color)} style:--c={p.color} style:--v={impact(c, p)} title={impactText(c, p)}>
														<span class="av" style={portraitCss(p.hero)}>{#if p.level}<span class="lv" title="Level">{p.level}</span>{/if}</span>
														<span class="nm"><span class="who">{#if p.key === c.mvp}<span class="mvp" title="MVP">★</span>{/if}{p.name}</span><small>{heroById(p.hero)?.name ?? p.hero}</small></span>
														{#if !c.table || p.kills != null}<span class="st">
															<i title="Kills"><StatToken kind="kill" size={16} />{p.kills ?? '–'}</i>
															<i class="dd" title="Defeats"><StatToken kind="death" size={16} />{p.deaths ?? '–'}</i>
															<i title="Minions"><MinionMark size={16} />{p.minions ?? '–'}</i>
															<i class="gd" title="Gold"><StatToken kind="gold" size={16} /><span>{#if p.coins != null && p.coins >= 0 && p.coins < 10}<span class="z0" aria-hidden="true">0</span>{/if}{p.coins ?? '–'}</span></i>
														</span>
														<span class="imp"></span>{/if}
													</div>
												{/each}
											</div>
										{/each}
									</div>
									{#if c.table}<p class="tnote">Played at the table, so only the players, heroes and result are on record.</p>
									{:else}<MatchStory story={c.story} moments={c.moments} winner={c.winner} type={c.type} />{/if}
									<div class="ft">
									<span class="when">{cardDay(c.at)}{#if c.minutes && !c.replayable}<span class="mins"> · {hoursMin(c.minutes)}</span>{/if}</span>
									<span class="acts">{#if c.replayable && c.minutes}<button class="rep tim" title="Where the time went" aria-label="Time breakdown, {hoursMin(c.minutes)}" on:click|stopPropagation={() => (timed = c)}><svg viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="11.2" r="6.6" /><path d="M10 7.4v3.8l2.6 1.7M8 2h4M10 2v2.600" /></svg>{hoursMin(c.minutes)}</button>{/if}
									{#if !c.table}<button class="rep" disabled={!c.replayable} title={c.replayable ? 'Watch this game again' : 'Recorded before the board was saved'} on:click|stopPropagation={() => onReplay(c.id)}>▶ Replay</button>{/if}</span>
								</div>
							</div>
						</div>
					</div>
				{/each}
			</div>
		{/if}
	</div>
</div>

{#if timed}<TimeWindow id={timed.id} winner={timed.winner} date={cardDay(timed.at)} rows={rows as never} onClose={() => (timed = null)} />{/if}

<style>
	.mw { --hair: rgba(216, 179, 106, 0.2); --line: rgba(216, 179, 106, 0.55); --brass: #d8b36a; --hi: #f4dfa8; --ink: #f5f1e8; --ink2: #aab6c6; --ink3: #7d8ba0; --or: #ef7d22; --orl: #ff9a45; --bl: #2f7fe6; --bll: #5ea6ff;
		position: fixed; inset: max(18px, 3vh) max(18px, 3vw); z-index: 40; display: grid; grid-template-rows: auto auto 1fr; grid-template-columns: minmax(0, 1fr); border: 1px solid var(--line); border-radius: 18px; background: linear-gradient(180deg, #10284a, #0a1a30 30%, #071324); box-shadow: 0 24px 60px rgba(0, 0, 0, 0.65); color: var(--ink); overflow: hidden; }
	header { display: flex; align-items: center; gap: 14px; padding: 16px 20px 8px; flex-wrap: wrap; }
	h2 { margin: 0; font-weight: 400; font-size: 30px; color: var(--hi); }
	.season { font-size: 14px; color: var(--ink2); border: 1px solid var(--hair); border-radius: 999px; padding: 4px 12px; }
	.sum { order: 9; flex: 1 0 100%; min-width: 0; display: flex; border: 1px solid var(--hair); border-radius: 12px; background: rgba(4, 13, 24, 0.45); }
	.kp { flex: 1 1 0; min-width: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 3px; padding: 8px 6px; white-space: nowrap; }
	.kp + .kp { border-left: 1px solid var(--hair); }
	.kp b { font-weight: 400; font-size: 22px; line-height: 1.1; color: var(--hi); }
	.kp small { font-size: 12.5px; line-height: 1.15; color: var(--ink2); }
	.kp.wins { flex-grow: 1.7; } .kp.types { flex-grow: 2; }
	.kp.wins, .kp.types { padding-left: 10px; padding-right: 10px; }
	.sbar { display: flex; gap: 1px; width: 100%; height: 24px; border-radius: 7px; overflow: hidden; background: rgba(216, 179, 106, 0.14); }
	.sg { flex: 0 0 auto; flex-basis: 0; min-width: max-content; display: flex; align-items: center; justify-content: center; gap: 4px; padding: 0 5px; font-size: 15px; color: #fff; text-shadow: 0 1px 2px rgba(0, 0, 0, 0.75); cursor: default; }
	/* each symbol on its own dark disc with a pale rim, so it stands off a bar of its own colour */
	.sg img, .sg :global(.stk) { flex: none; width: 20px; height: 20px; object-fit: contain; border-radius: 50%; background: #0a1424; box-shadow: 0 0 0 1px rgba(255, 246, 220, 0.8); }
	.sg.orange { background: #cf6414; } .sg.blue { background: #2b6fd0; }
	.sg.throne { background: #8a4fd0; } .sg.final { background: #1b8a65; } .sg.life { background: #bb1f2e; } .sg.other { background: #53678c; }
	@media (max-width: 1100px) { .kp b { font-size: 18px; } .kp small { font-size: 11.5px; } .sbar { height: 21px; } .sg { font-size: 13px; padding: 0 4px; gap: 3px; } .sg img, .sg :global(.stk) { width: 16px; height: 16px; } }
	@media (max-width: 960px) { .kp { padding: 7px 4px; } .kp small { font-size: 11px; } .kp.wins { flex-grow: 1.6; } .kp.types { flex-grow: 3; padding-left: 6px; padding-right: 6px; } .sg { padding: 0 3px; font-size: 12.5px; } }
	.x { margin-left: auto; width: 42px; height: 42px; border-radius: 50%; border: 1px solid var(--hair); background: rgba(4, 13, 24, 0.6); color: var(--ink2); font-size: 18px; cursor: pointer; }
	.filt { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; padding: 6px 20px 12px; border-bottom: 1px solid var(--hair); }
	/* one row, always: the open bubble may shrink (its options then scroll sideways inside it), the hint gives way first */
	.filt { flex-wrap: nowrap; min-width: 0; }
	.pills { display: flex; gap: 8px; min-width: 0; flex: 0 1 auto; }
	.pill { display: flex; flex: none; min-width: 0; border: 1px solid var(--hair); border-radius: 999px; overflow: hidden; }
	.pill.open { flex: 0 1 auto; overflow-x: auto; scrollbar-width: none; border-color: var(--line); }
	.pill.open::-webkit-scrollbar { display: none; }
	.pill.set:not(.open) { border-color: var(--line); background: rgba(216, 179, 106, 0.18); }
	.pc, .po { display: inline-flex; align-items: center; gap: 6px; flex: none; border: 0; background: none; padding: 7px 14px; font: inherit; font-size: 14px; color: var(--ink2); min-height: 38px; white-space: nowrap; cursor: pointer; }
	.pill.set .pc { color: var(--hi); }
	.pc i { font-style: normal; font-size: 11px; color: var(--ink3); }
	.po.on { background: rgba(216, 179, 106, 0.18); color: var(--hi); }
	.po { animation: popt 0.22s ease-out both; animation-delay: calc(var(--k) * 30ms); }
	/* narrower windows: tighter bubbles so the longest list still opens in full */
	@media (max-width: 1180px) { .pills { gap: 6px; } .pc, .po { padding: 6px 10px; font-size: 13px; gap: 5px; } }
	@media (max-width: 960px) { .filt { gap: 6px; } .hint { display: none; } .pc, .po { padding: 5px 7px; font-size: 12px; gap: 4px; min-height: 34px; } .pc :global(.stk), .po :global(.stk) { width: 16px; height: 16px; } }
	@media (max-width: 880px) { .mw { inset: 12px; } .filt { padding-left: 14px; padding-right: 14px; } .pills { gap: 4px; } .pc, .po { padding: 5px 6px; font-size: 11.5px; } }
	@keyframes popt { from { opacity: 0; transform: translateX(-8px); } to { opacity: 1; transform: none; } }
	.dds { display: none; }
	.dd { position: relative; min-width: 0; }
	.ddb { width: 100%; display: flex; align-items: center; gap: 6px; min-height: 38px; padding: 6px 10px; border: 1px solid var(--hair); border-radius: 999px; background: rgba(4, 13, 24, 0.55); color: var(--ink2); font: inherit; font-size: 13px; cursor: pointer; }
	.ddb span { flex: 1; min-width: 0; text-align: left; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
	.ddb i { font-style: normal; font-size: 11px; color: var(--ink3); transition: transform 0.15s; }
	.dd.open .ddb i { transform: rotate(180deg); }
	.ddb.set { border-color: var(--line); background: rgba(216, 179, 106, 0.18); color: var(--hi); }
	.ddl { position: absolute; z-index: 5; top: calc(100% + 6px); left: 0; min-width: 100%; margin: 0; padding: 4px; list-style: none; border: 1px solid var(--line); border-radius: 12px; background: #0b1a2e; box-shadow: 0 12px 28px rgba(0, 0, 0, 0.6); }
	.ddl { min-width: max(100%, 180px); }
	.dd:nth-child(n + 3) .ddl { left: auto; right: 0; }
	.ddl button { width: 100%; display: flex; align-items: center; gap: 8px; min-height: 40px; padding: 6px 12px; border: 0; border-radius: 8px; background: none; color: var(--ink2); font: inherit; font-size: 14px; text-align: left; white-space: nowrap; cursor: pointer; }
	.ddl button.on { background: rgba(216, 179, 106, 0.18); color: var(--hi); }
	.hint { margin-left: auto; font-size: 13px; color: var(--ink3); flex: 0 1000 auto; min-width: 0; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
	.list { container: mlist / size; overflow-y: auto; padding: 18px 20px 24px; scrollbar-width: thin; scrollbar-color: #2a3d58 transparent; }
	.msg { text-align: center; color: var(--ink2); margin-top: 40px; }
	.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 340px), 1fr)); gap: 18px; }

	/* big enough that a 3 v 3's back shows its rounds AND medals (476 px), never taller than the list's visible part */
	.tc { width: 100%; aspect-ratio: 5 / 7; min-height: min(476px, 100cqh); max-height: 100cqh; container: card / size; cursor: pointer; outline: none; }
	.tc:focus-visible .in { box-shadow: 0 0 0 3px var(--hi); border-radius: 16px; }
	.in { position: relative; width: 100%; height: 100%; }
	/* the flip is FLAT (no 3D): the face showing narrows to nothing, then the other widens out — a 3D turn let iPhone
	   Safari and some Android in-app browsers show the front through the back, mirrored */
	.fa { transform: scaleX(1); transition: transform 0.24s cubic-bezier(0.2, 0.7, 0.3, 1) 0.24s, visibility 0s 0.24s; }
	.ba { transform: scaleX(0); visibility: hidden; transition: transform 0.24s cubic-bezier(0.6, 0, 0.9, 0.4), visibility 0s 0.24s; }
	.tc.flip .fa { transform: scaleX(0); visibility: hidden; transition: transform 0.24s cubic-bezier(0.6, 0, 0.9, 0.4), visibility 0s 0.24s; }
	.tc.flip .ba { transform: scaleX(1); visibility: visible; transition: transform 0.24s cubic-bezier(0.2, 0.7, 0.3, 1) 0.24s, visibility 0s 0.24s; }
	/* only the face showing takes the pointer: some browsers hit-test the hidden face of a flipped card first, so the back's hovers never fired */
	.tc.flip .fa, .tc:not(.flip) .ba { pointer-events: none; }
	.fa, .ba { position: absolute; inset: 0; border-radius: 16px; overflow: hidden; border: 3px solid var(--w); box-shadow: 0 10px 24px rgba(0, 0, 0, 0.55); background: #081426; }
	.fa { display: grid; grid-template-rows: 1fr auto 1fr; }
	.half { position: relative; overflow: hidden; }
	.track { position: absolute; top: 0; bottom: 0; left: -100%; width: 300%; display: flex; }
	.sl { flex: 0 0 calc(100% / (3 * var(--n))); position: relative; overflow: hidden; border-right: 2px solid var(--c); margin-right: -1px; }
	.top .sl { transform: skewX(-8deg); } .bot .sl { transform: skewX(8deg); }
	.sl img { position: absolute; top: 0; bottom: 0; left: -30%; width: 160%; height: 100%; object-fit: cover; max-width: none; }
	.top .sl img { transform: skewX(8deg); } .bot .sl img { transform: skewX(-8deg); }
	/* highlighted: the Atlanteans' strip runs right, the Titans' left, looping (transform only) */
	/* a mouse: while the pointer is on the card; a touch screen: while the card is on screen (inView → .run) */
	@media (hover: hover) {
		.tc:hover .top .track { animation: runR calc(var(--n) * 3.2s) linear infinite; }
		.tc:hover .bot .track { animation: runL calc(var(--n) * 3.2s) linear infinite; }
	}
	.tc:focus-visible .top .track, .tc.run .top .track { animation: runR calc(var(--n) * 3.2s) linear infinite; }
	.tc:focus-visible .bot .track, .tc.run .bot .track { animation: runL calc(var(--n) * 3.2s) linear infinite; }
	.tc.flip .track { animation: none !important; }
	@keyframes runR { from { transform: translateX(0); } to { transform: translateX(33.3333%); } }
	@keyframes runL { from { transform: translateX(0); } to { transform: translateX(-33.3333%); } }
	.half.lose .sl img { filter: grayscale(0.8) brightness(0.5); }
	.half::after { content: ''; position: absolute; inset: 0; pointer-events: none; }
	.top::after { background: linear-gradient(0deg, rgba(5, 12, 22, 0.85), transparent 55%); }
	.bot::after { background: linear-gradient(180deg, rgba(5, 12, 22, 0.85), transparent 55%); }
	.lab { position: absolute; left: 10px; right: 10px; z-index: 1; font-size: 12px; line-height: 1.15; }
	.top .lab { bottom: 6px; } .bot .lab { top: 6px; }
	.lab b { font-weight: 400; font-size: 15px; display: block; }
	/* who played each hero: a small name riding on its slice (moves with the strip), at the slice's outer end — clear of the
	   team label by the band and of the VICTORY tag / size plate in the corners */
	.pn { position: absolute; z-index: 1; left: 6%; right: 6%; text-align: center; font-weight: 400; font-size: 13px; line-height: 1.1; color: var(--c); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; text-shadow: 0 1px 2px #000, 0 0 4px rgba(0, 0, 0, 0.9), 0 0 1px #000; pointer-events: none; }
	.top .pn { top: 38px; transform: skewX(8deg); } .bot .pn { bottom: 34px; transform: skewX(-8deg); }
	.pn.dk { text-shadow: 0 0 2px #e2e8f0, 0 0 4px rgba(226, 232, 240, 0.7), 0 1px 2px #000; }
	.lab.orange b { color: var(--orl); } .lab.blue b { color: var(--bll); }
	.vic { position: absolute; z-index: 2; font-size: 10px; letter-spacing: 0.08em; background: var(--brass); color: #1b1407; border-radius: 3px; padding: 1px 6px; }
	.top .vic { top: 8px; left: 8px; } .bot .vic { bottom: 8px; left: 8px; }
	.band { position: relative; z-index: 3; display: grid; grid-template-columns: auto 1fr auto; align-items: center; gap: 8px; padding: 6px 10px; background: linear-gradient(90deg, rgba(239, 125, 34, 0.35), #0b1a2e 35%, #0b1a2e 65%, rgba(47, 127, 230, 0.35)); border-block: 1px solid var(--line); }
	.crest { display: grid; place-items: center; flex: none; filter: drop-shadow(0 2px 3px rgba(0, 0, 0, 0.6)); }
	.crest :global(.stk) { width: 38px; height: 38px; }
	.bhd .crest :global(.stk) { width: 34px; height: 34px; }
	/* how many a side: a brass plate on the card's top edge and in the scoreboard's head */
	.size { position: absolute; z-index: 2; top: 8px; right: 8px; padding: 3px 9px; border-radius: 7px; font-size: 15px; letter-spacing: 0.06em; color: #1b1407; background: linear-gradient(180deg, #f4dfa8, #c9a052); box-shadow: 0 2px 6px rgba(0, 0, 0, 0.6), inset 0 0 0 1px rgba(255, 255, 255, 0.35); white-space: nowrap; }
	.size.bsz { position: static; margin-left: auto; font-size: 13px; padding: 2px 8px; }
	.band .mid { text-align: center; font-size: 11px; color: var(--ink2); line-height: 1.2; }
	.band .mid b { display: block; font-weight: 400; font-size: 14px; color: var(--w); }
	/* the winners' own tie-breaker coin beside '… win', on both faces */
	.wl { display: flex !important; align-items: center; gap: 5px; white-space: nowrap; } .wl img { width: 1.3em; height: 1.3em; flex: none; } .band .wl { justify-content: center; }
	.band .date { font-size: 11px; color: var(--ink3); text-align: right; line-height: 1.2; white-space: nowrap; }

	.ba { background: #071222; padding: 10px; display: grid; grid-template-rows: auto auto minmax(0, 1fr) auto; gap: 6px; font-size: 13px; isolation: isolate; }
	.ba::before { content: ''; position: absolute; inset: 0; z-index: -1; background: linear-gradient(180deg, rgba(7, 18, 34, 0.55), #071222 34%), var(--art) var(--ap) / cover; opacity: 0.9; }
	.bhd { display: flex; align-items: center; gap: 9px; }
		.bt { display: grid; line-height: 1.1; }
	.bt b { font-weight: 400; font-size: 17px; color: var(--w); letter-spacing: 0.02em; }
	.bt small { font-size: 11px; color: var(--ink2); }
	.teams { display: grid; gap: 6px; align-content: start; overflow: hidden; }
	.tm { display: grid; gap: 3px; padding: 4px 6px 5px; border-radius: 9px; background: rgba(4, 12, 24, 0.72); border-left: 3px solid var(--tc); }
	.tm.orange { --tc: var(--or); } .tm.blue { --tc: var(--bl); }
	.tm:not(.won) { opacity: 0.88; }
	.cap { font-size: 11px; color: var(--tc); display: flex; justify-content: space-between; align-items: center; letter-spacing: 0.04em; }
	.tm.orange .cap { color: var(--orl); } .tm.blue .cap { color: var(--bll); }
	.wtag { font-size: 9px; color: #1b1407; background: var(--brass); border-radius: 3px; padding: 0 5px; letter-spacing: 0.06em; }
	.pr { position: relative; display: grid; grid-template-columns: auto minmax(0, 1fr) auto; gap: 7px; align-items: center; padding: 2px 3px 4px; border-radius: 6px; }
	.pr.star { background: linear-gradient(90deg, rgba(216, 179, 106, 0.22), rgba(216, 179, 106, 0.04)); box-shadow: inset 0 0 0 1px rgba(216, 179, 106, 0.45); }
	.av { position: relative; width: 26px; height: 26px; border-radius: 50%; border: 2px solid var(--c); box-shadow: 0 0 0 1px var(--tc); background-color: #0a1626; flex: none; }
	.lv { position: absolute; right: -6px; bottom: -5px; min-width: 14px; height: 14px; padding: 0 2px; font-size: 9px; line-height: 14px; text-align: center; color: #1b1407; background: linear-gradient(180deg, #f4dfa8, #b8893f); clip-path: polygon(50% 0, 100% 25%, 100% 75%, 50% 100%, 0 75%, 0 25%); }
	.nm { display: grid; line-height: 1.1; }
	.who { font-size: 14px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
	.nm small { color: var(--ink2); font-size: 12px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
	.st { display: grid; grid-template-columns: var(--cols); font-size: 12px; column-gap: 5px; font-variant-numeric: tabular-nums; }
	.st i { font-style: normal; display: inline-flex; align-items: center; gap: 2px; font-size: 12px; color: var(--ink); min-width: 0; }
	.st :global(.stk) { width: 15px; height: 15px; }
	.st :global(.mm) { width: 15px; height: 15px; }
	.st .gd { color: #ffe39a; }
	.st .z0 { opacity: 0.45; }
	.imp { position: absolute; left: 36px; right: 3px; bottom: 0; height: 2px; border-radius: 2px; background: var(--c); transform-origin: left; transform: scaleX(var(--v)); opacity: 0.85; }
	.mvp { color: #ffd65c; margin-right: 3px; }
	.pr.star .who { color: var(--hi); }
	.pr.dk .imp { height: 4px; bottom: -1px; box-shadow: inset 0 0 0 1px rgba(226, 232, 240, 0.7); opacity: 1; }
	.ba.s3 .imp { left: 32px; } .ba.s3 .nm small { font-size: 11px; } .ba.s3 .av { width: 22px; height: 22px; } .ba.s3 .tm { gap: 1px; } .ba.s3 .pr { padding: 1px 3px 3px; }
	.tnote { margin: 0; align-self: center; text-align: center; text-wrap: balance; font-size: 14px; line-height: 1.3; color: var(--ink2); }
	.ft { display: flex; justify-content: space-between; align-items: center; gap: 6px; }
	.when { font-size: 12px; color: var(--ink3); }
	.rep { border: 1px solid var(--line); background: rgba(216, 179, 106, 0.14); color: var(--hi); border-radius: 999px; padding: 7px 14px; font: inherit; font-size: 14px; white-space: nowrap; min-height: 36px; cursor: pointer; }
	.acts { display: flex; gap: 6px; }
	.tim { display: inline-flex; align-items: center; gap: 5px; padding-left: 10px; padding-right: 12px; }
	.tim svg { width: 16px; height: 16px; fill: none; stroke: currentColor; stroke-width: 1.7; stroke-linecap: round; }
	.rep:disabled { opacity: 0.3; cursor: default; }

	@media (max-width: 760px) {
		.mw { inset: 0; border-radius: 0; border: 0; padding-top: env(safe-area-inset-top, 0px); padding-bottom: env(safe-area-inset-bottom, 0px); }
		header { padding: 12px 64px 6px 14px; gap: 6px 10px; position: relative; }
		.x { position: absolute; right: 12px; top: 10px; width: 38px; height: 38px; }
		.season { font-size: 12px; padding: 2px 9px; }
		h2 { font-size: 24px; }
		/* two rows: the four numbers, then the wins and the victory types */
		.sum { flex-wrap: wrap; margin-right: -50px; }
		.kp { flex: 1 1 21%; padding: 5px 3px; gap: 2px; }
		.kp b { font-size: 16px; } .kp small { font-size: 10.5px; }
		.kp.wins, .kp.types { border-top: 1px solid var(--hair); }
		.kp.wins { flex: 1 1 36%; border-left: 0; } .kp.types { flex: 1 1 56%; }
		.kp.wins, .kp.types { padding-left: 5px; padding-right: 5px; }
		.sbar { height: 19px; border-radius: 6px; } .sg { font-size: 11.5px; padding: 0 2px; gap: 2px; } .sg img, .sg :global(.stk) { width: 14px; height: 14px; }
		.filt { padding: 4px 14px 10px; }
		.hint { margin-left: 0; width: 100%; }
		.list { padding: 12px 12px 18px; }
		.grid { grid-template-columns: repeat(auto-fill, minmax(min(100%, 280px), 1fr)); gap: 12px; }
		.tc { max-width: 420px; width: 100%; justify-self: center; }
		/* phones: four small dropdowns on one row instead of the button rows */
		.pills { display: none; }
		.dds { display: flex; gap: 5px; width: 100%; }
		/* fixed shares sized to the default labels, so a longer pick ellipsizes instead of shifting the row */
		.dd { flex: 1.1 1 0; } .dd:nth-child(1) { flex-grow: 0.62; } .dd:nth-child(3) { flex-grow: 1.18; } .dd:nth-child(4) { flex-grow: 0.92; }
		.ddb { min-height: 32px; padding: 4px 6px 4px 8px; gap: 3px; font-size: 11px; }
		.ddb i { font-size: 9px; }
		.ddb :global(.stk) { width: 14px; height: 14px; }
		.hint { display: none; }
	}
	@media (min-width: 761px) and (max-width: 1179px) and (min-height: 521px) { .sg { font-size: 12px; padding: 0 2px; gap: 2px; } .sg img, .sg :global(.stk) { width: 15px; height: 15px; } }
	/* a short laptop window: the numbers sit beside the title, so the cards get the height */
	@media (min-width: 1180px) and (min-height: 521px) and (max-height: 830px) {
		header { flex-wrap: nowrap; padding-top: 10px; padding-bottom: 6px; }
		.season { display: none; }
		.sum { order: 0; flex: 1 1 0; margin: 0; }
		.x { order: 9; flex: none; }
		.filt { padding-top: 4px; padding-bottom: 8px; }
		.list { padding-top: 8px; padding-bottom: 8px; }
		.kp { flex: 1 0 auto; padding-left: 9px; padding-right: 9px; } .kp small { white-space: nowrap; }
		.kp.wins { flex: 1 1 130px; } .kp.types { flex: 2 1 250px; }
		.sg { font-size: 12px; padding: 0 2px; gap: 2px; } .sg img, .sg :global(.stk) { width: 16px; height: 16px; }
	}
	/* a phone on its side: the numbers sit beside the title on one row */
	@media (orientation: landscape) and (max-height: 520px) {
		header { flex-wrap: nowrap; padding: 6px 12px 4px; gap: 10px; }
		.season { display: none; }
		h2 { font-size: 20px; }
		.sum { order: 0; flex: 1 1 0; flex-wrap: nowrap; margin: 0; }
		.x { position: static; order: 9; flex: none; width: 34px; height: 34px; }
		.kp, .kp.wins, .kp.types { flex: 1 1 auto; padding: 3px 4px; gap: 1px; border-top: 0; }
		.kp.wins { border-left: 1px solid var(--hair); }
		.kp b { font-size: 14px; } .kp small { font-size: 9px; }
		.kp.wins { flex: 1 1 92px; } .kp.types { flex: 1.4 1 182px; }
		.sbar { height: 16px; } .sg { font-size: 10.5px; } .sg img, .sg :global(.stk) { width: 12px; height: 12px; }
	}
	/* phones, either way up: a card is never taller than the list's visible part, so a whole card is always on screen; its
	   back then packs itself by its own height (container "card") */
	@media (max-width: 760px), (orientation: landscape) and (max-height: 520px) {
		.list { padding: 8px 12px; scroll-snap-type: y proximity; scroll-padding: 8px; }
		.tc { aspect-ratio: auto; height: min(140cqw, 588px, 100cqh); min-height: 0; scroll-snap-align: start; }
	}
	/* a short portrait phone (an iPhone with the browser's bars): a tighter top, so the card gets the room */
	@media (max-width: 760px) and (max-height: 760px) and (orientation: portrait) {
		header { padding: 7px 56px 4px 14px; gap: 5px 10px; }
		h2 { font-size: 21px; }
		.x { top: 4px; width: 32px; height: 32px; font-size: 15px; }
		.sum { margin-right: -42px; }
		.kp { padding: 3px 3px; gap: 0; }
		.kp b { font-size: 15px; } .kp small { font-size: 9.5px; }
		.kp.wins small, .kp.types small { display: none; }
		.filt { padding: 3px 14px 6px; }
	}
	@media (orientation: landscape) and (max-height: 520px) {
		.filt { padding-top: 2px; padding-bottom: 5px; } .pc, .po { min-height: 30px; padding-top: 3px; padding-bottom: 3px; } .ddb { min-height: 30px; }
		.grid { grid-template-columns: minmax(0, 1fr); }
		.tc { max-width: 680px; height: 100cqh; width: 100%; justify-self: center; }
	}
	@container card (max-height: 520px) {
		.ba { padding: 6px 8px; gap: 4px; }
		.bhd .crest :global(.stk) { width: 30px; height: 30px; } .bt b { font-size: 16px; }
		.teams { gap: 4px; } .tm { padding: 2px 6px 3px; gap: 1px; } .cap { line-height: 1.1; }
		.pr { padding: 1px 3px 3px; } .av { width: 22px; height: 22px; } .imp { left: 32px; }
		.who { font-size: 13px; line-height: 1.05; } .nm small { font-size: 11px; line-height: 1.05; }
		.rep { min-height: 30px; padding: 4px 14px; }
	}
	@container card (max-height: 262px) {
		.ba { padding: 4px 8px; gap: 2px; }
		.bhd .crest :global(.stk) { width: 25px; height: 25px; } .bt b { font-size: 14px; } .bt small { font-size: 10px; }
		.rep { min-height: 26px; padding: 2px 14px; font-size: 13px; }
	}
	/* wide and low (a phone on its side): the teams side by side */
	@container card (min-aspect-ratio: 13 / 10) {
		.teams { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px; }
		.top .pn { top: 10px; } .bot .pn { bottom: 10px; }
	}
	@media (prefers-reduced-motion: reduce) { .fa, .ba, .tc.flip .fa, .tc.flip .ba { transition: none; } }
</style>
