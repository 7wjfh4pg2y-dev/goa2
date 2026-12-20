<script lang="ts">
	// The landing's Matches window (2026-12-20, the user's pick 'Versus cards'): this season's games as cards — the
	// Atlanteans' paintings on top, the Titans' below, the winners in colour and the losers greyed out, the result on a
	// band between them. A tap flips a card to its scoreboard (K / D / M, level, the MVP) and ▶ Replay.
	import { onMount } from 'svelte'
	import { supabase } from '$lib/supabase'
	import { heroById, heroSplash, splashFace, portraitCss } from '$lib/heroes'
	import { LEAGUE_SELECT, rowOfSelect, WIN_LABEL } from '$lib/league'
	import { matchCards, cardDay, mvpScore, SEASON_START, type MatchCard, type CardPlayer } from './matches'
	import { ICON_PATHS } from '$lib/rewatch/iconPaths'
	import minionO from '$lib/images/minions/orange_melee.png'
	import minionB from '$lib/images/minions/blue_melee.png'
	import type { Team } from '$lib/match'

	export let onClose: () => void = () => {}
	export let onReplay: (id: string) => void = () => {}
	/** rows handed in (the local preview page); otherwise the window reads goa2_games itself */
	export let rows: Parameters<typeof matchCards>[0] | null = null

	let cards: MatchCard[] = []
	let phase: 'loading' | 'ready' | 'error' = 'loading'
	let size = 0
	let win: Team | '' = ''
	const flipped = new Set<string>()
	let flipTick = 0

	const ICON: Record<string, string> = { throne: '♛', final: '⚑', life: '☠', other: '⚐' }
	const TEAM: Record<Team, string> = { orange: 'Atlanteans', blue: 'Titans' }
	const seasonLabel = new Date(SEASON_START).toLocaleDateString(undefined, { day: 'numeric', month: 'short', year: 'numeric' })

	onMount(async () => {
		if (rows) { cards = matchCards(rows); phase = 'ready'; return }
		try {
			const { data, error } = await supabase.from('goa2_games').select(LEAGUE_SELECT)
				.gte('ended_at', new Date(SEASON_START).toISOString()).order('ended_at', { ascending: false }).limit(400)
			if (error) throw error
			cards = matchCards((data ?? []).map(rowOfSelect))
			phase = 'ready'
		} catch { phase = 'error' }
	})

	$: shown = cards.filter((c) => (!size || c.side === size) && (!win || c.winner === win))
	$: sizes = [...new Set(cards.map((c) => c.side))].sort()
	$: oWins = cards.filter((c) => c.winner === 'orange').length

	function flip(id: string) { flipped.has(id) ? flipped.delete(id) : flipped.add(id); flipTick++ }
	function key(e: KeyboardEvent, id: string) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); flip(id) } }
	function onKey(e: KeyboardEvent) { if (e.key === 'Escape') onClose() }
	const pos = (h: string) => { const [x, y] = splashFace(h); return `${x * 100}% ${y * 100}%` }
	const time = (at: number) => new Date(at).toLocaleTimeString(undefined, { hour: 'numeric', minute: '2-digit' })
	const sides = (c: MatchCard): { team: Team; ps: CardPlayer[] }[] => [{ team: 'orange', ps: c.orange }, { team: 'blue', ps: c.blue }]
	const minionImg: Record<Team, string> = { orange: minionO, blue: minionB }
	/** the best MVP score in the game — each row's impact bar is its share of it */
	const best = (c: MatchCard) => Math.max(0, ...[...c.orange, ...c.blue].map(mvpScore))
</script>

<svelte:window on:keydown={onKey} />

<div class="mw" role="dialog" aria-modal="true" aria-label="Matches">
	<header>
		<h2>Matches</h2>
		<span class="season">Season since {seasonLabel}</span>
		{#if phase === 'ready' && cards.length}
			<span class="tally"><b class="o">{oWins}</b><i style:--o="{(oWins / cards.length) * 100}%"></i><b class="b">{cards.length - oWins}</b></span>
		{/if}
		<button class="x" aria-label="Close" on:click={onClose}>✕</button>
	</header>
	<div class="filt">
		<div class="seg">
			<button class:on={!size} on:click={() => (size = 0)}>All</button>
			{#each sizes as n}<button class:on={size === n} on:click={() => (size = n)}>{n} v {n}</button>{/each}
		</div>
		<div class="seg">
			<button class:on={!win} on:click={() => (win = '')}>Any winner</button>
			<button class:on={win === 'orange'} on:click={() => (win = 'orange')}>Atlanteans</button>
			<button class:on={win === 'blue'} on:click={() => (win = 'blue')}>Titans</button>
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
					<div class="tc" class:flip={flipTick >= 0 && flipped.has(c.id)} style:--w={wc} role="button" tabindex="0" aria-label="{TEAM[c.winner]} win, {cardDay(c.at)}. Tap to flip" on:click={() => flip(c.id)} on:keydown={(e) => key(e, c.id)}>
						<div class="in">
							<div class="fa">
								{#each sides(c) as { team, ps }}
									<div class="half {team === 'orange' ? 'top' : 'bot'}" class:lose={c.winner !== team} style:--n={ps.length}>
										<!-- three copies side by side: the middle one shows (every hero the same width), the others fill the slanted
										     edges and let the strip loop while the card is highlighted -->
										<div class="track">{#each [0, 1, 2] as k}{#each ps as p}<span class="sl" style:--c={p.color}><img src={heroSplash(p.hero)} alt="" loading="lazy" decoding="async" style:object-position={pos(p.hero)} /></span>{/each}{/each}</div>
										{#if c.winner === team}<span class="vic">VICTORY</span>{/if}
										<span class="lab {team}"><b>{TEAM[team]}</b><small>{ps.map((p) => p.name).join(' · ')}</small></span>
									</div>
									{#if team === 'orange'}
										<div class="band">
											<span class="crest">{ICON[c.type]}</span>
											<span class="mid"><b>{TEAM[c.winner]} win</b>{WIN_LABEL[c.type]}{c.rounds ? ` · R${c.rounds}` : ''}</span>
											<span class="date">{cardDay(c.at)}<br />{time(c.at)}</span>
										</div>
									{/if}
								{/each}
							</div>
							<div class="ba" class:s3={c.side >= 3} style:--art="url({heroSplash(c.mvpHero)})" style:--ap={pos(c.mvpHero)}>
									<div class="bhd">
										<span class="crest">{ICON[c.type]}</span>
										<span class="bt"><b>{TEAM[c.winner]} win</b><small>{WIN_LABEL[c.type]}{c.rounds ? ` · round ${c.rounds}` : ''}</small></span>
									</div>
									<div class="teams">
										{#each sides(c) as { team, ps }}
											<div class="tm {team}" class:won={c.winner === team}>
												<span class="cap"><span>{TEAM[team]}</span>{#if c.winner === team}<span class="wtag">Victory</span>{/if}</span>
												{#each ps as p}
													<div class="pr" class:star={p.key === c.mvp} style:--c={p.color} style:--v={best(c) ? Math.max(0.04, mvpScore(p) / best(c)) : 0}>
														<span class="av" style={portraitCss(p.hero)}><span class="lv" title="Level">{p.level}</span></span>
														<span class="nm"><span class="who">{#if p.key === c.mvp}<span class="mvp" title="MVP">★</span>{/if}{p.name}</span><small>{heroById(p.hero)?.name ?? p.hero}</small></span>
														<span class="st">
															<i title="Kills"><svg viewBox="0 0 512 512" aria-hidden="true"><path d={ICON_PATHS.swords} /></svg>{p.kills ?? '–'}</i>
															<i class="dd" title="Defeats"><svg viewBox="0 0 512 512" aria-hidden="true"><path d={ICON_PATHS.skull} /></svg>{p.deaths ?? '–'}</i>
															<i title="Minions"><img src={minionImg[team]} alt="" />{p.minions ?? '–'}</i>
															<i class="gd" title="Gold"><span class="coin"></span>{p.coins ?? '–'}</i>
														</span>
														<span class="imp"></span>
													</div>
												{/each}
											</div>
										{/each}
									</div>
									<div class="ft">
									<span class="when">{cardDay(c.at)}{#if c.minutes}<span class="mins"> · {c.minutes} min</span>{/if}</span>
									<button class="rep" disabled={!c.replayable} title={c.replayable ? 'Watch this game again' : 'Recorded before the board was saved'} on:click|stopPropagation={() => onReplay(c.id)}>▶ Replay</button>
								</div>
							</div>
						</div>
					</div>
				{/each}
			</div>
		{/if}
	</div>
</div>

<style>
	.mw { --hair: rgba(216, 179, 106, 0.2); --line: rgba(216, 179, 106, 0.55); --brass: #d8b36a; --hi: #f4dfa8; --ink: #f5f1e8; --ink2: #aab6c6; --ink3: #7d8ba0; --or: #ef7d22; --orl: #ff9a45; --bl: #2f7fe6; --bll: #5ea6ff;
		position: fixed; inset: max(18px, 3vh) max(18px, 3vw); z-index: 40; display: grid; grid-template-rows: auto auto 1fr; border: 1px solid var(--line); border-radius: 18px; background: linear-gradient(180deg, #10284a, #0a1a30 30%, #071324); box-shadow: 0 24px 60px rgba(0, 0, 0, 0.65); color: var(--ink); overflow: hidden; }
	header { display: flex; align-items: center; gap: 14px; padding: 16px 20px 8px; flex-wrap: wrap; }
	h2 { margin: 0; font-weight: 400; font-size: 30px; color: var(--hi); }
	.season { font-size: 14px; color: var(--ink2); border: 1px solid var(--hair); border-radius: 999px; padding: 4px 12px; }
	.tally { display: flex; align-items: center; gap: 8px; }
	.tally b { font-weight: 400; font-size: 20px; }
	.tally i { width: 120px; height: 8px; border-radius: 5px; background: linear-gradient(90deg, var(--or) var(--o), var(--bl) var(--o)); }
	.o { color: var(--orl); } .b { color: var(--bll); }
	.x { margin-left: auto; width: 42px; height: 42px; border-radius: 50%; border: 1px solid var(--hair); background: rgba(4, 13, 24, 0.6); color: var(--ink2); font-size: 18px; cursor: pointer; }
	.filt { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; padding: 6px 20px 12px; border-bottom: 1px solid var(--hair); }
	.seg { display: flex; border: 1px solid var(--hair); border-radius: 999px; overflow: hidden; }
	.seg button { border: 0; background: none; padding: 7px 14px; font: inherit; font-size: 14px; color: var(--ink2); min-height: 38px; cursor: pointer; }
	.seg button.on { background: rgba(216, 179, 106, 0.18); color: var(--hi); }
	.hint { margin-left: auto; font-size: 13px; color: var(--ink3); }
	.list { overflow-y: auto; padding: 18px 20px 24px; scrollbar-width: thin; scrollbar-color: #2a3d58 transparent; }
	.msg { text-align: center; color: var(--ink2); margin-top: 40px; }
	.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: 18px; }

	.tc { perspective: 1000px; aspect-ratio: 5 / 7; cursor: pointer; outline: none; }
	.tc:focus-visible .in { box-shadow: 0 0 0 3px var(--hi); border-radius: 16px; }
	.in { position: relative; width: 100%; height: 100%; transition: transform 0.55s; transform-style: preserve-3d; }
	.tc.flip .in { transform: rotateY(180deg); }
	.fa, .ba { position: absolute; inset: 0; border-radius: 16px; overflow: hidden; backface-visibility: hidden; border: 3px solid var(--w); box-shadow: 0 10px 24px rgba(0, 0, 0, 0.55); background: #081426; }
	.fa { display: grid; grid-template-rows: 1fr auto 1fr; }
	.half { position: relative; overflow: hidden; }
	.track { position: absolute; top: 0; bottom: 0; left: -100%; width: 300%; display: flex; }
	.sl { flex: 0 0 calc(100% / (3 * var(--n))); position: relative; overflow: hidden; border-right: 2px solid var(--c); margin-right: -1px; }
	.top .sl { transform: skewX(-8deg); } .bot .sl { transform: skewX(8deg); }
	.sl img { position: absolute; top: 0; bottom: 0; left: -30%; width: 160%; height: 100%; object-fit: cover; max-width: none; }
	.top .sl img { transform: skewX(8deg); } .bot .sl img { transform: skewX(-8deg); }
	/* highlighted: the Atlanteans' strip runs right, the Titans' left, looping (transform only) */
	.tc:hover .top .track, .tc:focus-visible .top .track { animation: runR calc(var(--n) * 3.2s) linear infinite; }
	.tc:hover .bot .track, .tc:focus-visible .bot .track { animation: runL calc(var(--n) * 3.2s) linear infinite; }
	@keyframes runR { from { transform: translateX(0); } to { transform: translateX(33.3333%); } }
	@keyframes runL { from { transform: translateX(0); } to { transform: translateX(-33.3333%); } }
	.half.lose .sl img { filter: grayscale(0.8) brightness(0.5); }
	.half::after { content: ''; position: absolute; inset: 0; pointer-events: none; }
	.top::after { background: linear-gradient(0deg, rgba(5, 12, 22, 0.85), transparent 55%); }
	.bot::after { background: linear-gradient(180deg, rgba(5, 12, 22, 0.85), transparent 55%); }
	.lab { position: absolute; left: 10px; right: 10px; z-index: 1; font-size: 12px; line-height: 1.15; }
	.top .lab { bottom: 6px; } .bot .lab { top: 6px; }
	.lab b { font-weight: 400; font-size: 15px; display: block; }
	.lab small { color: var(--ink2); display: block; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
	.lab.orange b { color: var(--orl); } .lab.blue b { color: var(--bll); }
	.vic { position: absolute; z-index: 2; font-size: 10px; letter-spacing: 0.08em; background: var(--brass); color: #1b1407; border-radius: 3px; padding: 1px 6px; }
	.top .vic { top: 8px; left: 8px; } .bot .vic { bottom: 8px; left: 8px; }
	.band { position: relative; z-index: 3; display: grid; grid-template-columns: auto 1fr auto; align-items: center; gap: 8px; padding: 6px 10px; background: linear-gradient(90deg, rgba(239, 125, 34, 0.35), #0b1a2e 35%, #0b1a2e 65%, rgba(47, 127, 230, 0.35)); border-block: 1px solid var(--line); }
	.crest { width: 34px; height: 34px; border-radius: 50%; display: grid; place-items: center; border: 2px solid var(--w); color: var(--w); background: #081426; font-size: 16px; }
	.band .mid { text-align: center; font-size: 11px; color: var(--ink2); line-height: 1.2; }
	.band .mid b { display: block; font-weight: 400; font-size: 14px; color: var(--w); }
	.band .date { font-size: 11px; color: var(--ink3); text-align: right; line-height: 1.2; white-space: nowrap; }

	.ba { transform: rotateY(180deg); background: #071222; padding: 10px; display: grid; grid-template-rows: auto 1fr auto; gap: 8px; font-size: 13px; isolation: isolate; }
	.ba::before { content: ''; position: absolute; inset: 0; z-index: -1; background: linear-gradient(180deg, rgba(7, 18, 34, 0.55), #071222 34%), var(--art) var(--ap) / cover; opacity: 0.9; }
	.bhd { display: flex; align-items: center; gap: 9px; }
	.bhd .crest { width: 30px; height: 30px; font-size: 14px; flex: none; }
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
	.who { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
	.nm small { color: var(--ink3); font-size: 10px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
	.st { display: flex; gap: 6px; font-variant-numeric: tabular-nums; }
	.st i { font-style: normal; display: inline-flex; align-items: center; gap: 2px; font-size: 12px; color: var(--ink); min-width: 1.9em; }
	.st svg { width: 11px; height: 11px; fill: #e8d3a2; flex: none; }
	.st .dd svg { fill: #e08a80; }
	.st img { width: 13px; height: 13px; object-fit: contain; }
	.coin { width: 10px; height: 10px; border-radius: 50%; background: radial-gradient(circle at 35% 30%, #ffe9a3, #c9962e 70%); box-shadow: 0 0 0 1px #7a5a18; flex: none; }
	.st .gd { color: #ffe39a; }
	.imp { position: absolute; left: 3px; right: 3px; bottom: 0; height: 2px; border-radius: 2px; background: var(--c); transform-origin: left; transform: scaleX(var(--v)); opacity: 0.85; }
	.mvp { color: #ffd65c; margin-right: 3px; }
	.pr.star .who { color: var(--hi); }
	.ba.s3 .nm small { display: none; } .ba.s3 .av { width: 22px; height: 22px; } .ba.s3 .tm { gap: 1px; } .ba.s3 .pr { padding: 1px 3px 3px; }
	.ft { display: flex; justify-content: space-between; align-items: center; gap: 6px; }
	.when { font-size: 12px; color: var(--ink3); }
	.rep { border: 1px solid var(--line); background: rgba(216, 179, 106, 0.14); color: var(--hi); border-radius: 999px; padding: 7px 14px; font: inherit; font-size: 14px; white-space: nowrap; min-height: 36px; cursor: pointer; }
	.rep:disabled { opacity: 0.3; cursor: default; }

	@media (max-width: 760px) {
		.mw { inset: 0; border-radius: 0; border: 0; padding-top: env(safe-area-inset-top, 0px); padding-bottom: env(safe-area-inset-bottom, 0px); }
		header { padding: 12px 64px 6px 14px; gap: 6px 10px; position: relative; }
		.x { position: absolute; right: 12px; top: 10px; width: 38px; height: 38px; }
		.season { font-size: 12px; padding: 2px 9px; }
		.seg button { padding: 6px 11px; font-size: 13px; min-height: 36px; }
		h2 { font-size: 24px; }
		.tally i { width: 70px; }
		.filt { padding: 4px 14px 10px; }
		.hint { margin-left: 0; width: 100%; }
		.list { padding: 12px 12px 18px; }
		.grid { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; }
		.lab b { font-size: 12px; } .lab small { display: none; }
		.band { grid-template-columns: auto 1fr; padding: 5px 6px; } .band .date { display: none; }
		.crest { width: 26px; height: 26px; font-size: 12px; }
		.ba { padding: 6px; gap: 5px; font-size: 11px; } .nm small { display: none; }
		.bhd .crest { width: 24px; height: 24px; font-size: 11px; } .bt b { font-size: 14px; } .bt small { font-size: 10px; }
		.tm { padding: 3px 4px 4px; } .cap { font-size: 9px; }
		.pr { gap: 4px; } .av, .ba.s3 .av { width: 18px; height: 18px; border-width: 1px; } .lv { min-width: 11px; height: 11px; font-size: 7px; line-height: 11px; right: -5px; bottom: -4px; }
		.st { gap: 3px; } .st i { font-size: 10px; min-width: 0; gap: 1px; } .st svg { width: 8px; height: 8px; } .st img { width: 9px; height: 9px; } .coin { width: 7px; height: 7px; }
		.ba.s3 .gd { display: none; } .mins { display: none; } .when { font-size: 10px; }
		.ba.s3 .teams { gap: 3px; } .ba.s3 .tm { padding: 2px 4px 3px; gap: 0; } .ba.s3 .pr { padding: 0 2px 2px; } .ba.s3 .cap { line-height: 1.1; } .ba.s3 .bhd .crest { width: 20px; height: 20px; } .ba.s3 .bt b { font-size: 13px; }
		.rep { padding: 5px 10px; font-size: 12px; min-height: 30px; }
	}
	@media (prefers-reduced-motion: reduce) { .in { transition: none; } }
</style>
