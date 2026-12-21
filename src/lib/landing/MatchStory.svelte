<script lang="ts">
	// The back of a Matches card, under the scoreboard (2026-12-21, the user's pick 'Fallen faces'): one hex per round —
	// filled with the winners' symbol (Atlantean gear / Titan star) when a wave was won in it, the last one showing how
	// the game was won — each team's Life after the round either side of it (above the line), the heroes who fell that
	// round under it (tinted red, ringed in the colour of the team that defeated them; first blood has a brass halo),
	// then the moments earned as medals. Both rows swipe sideways when they don't fit.
	import { portraitCss } from '$lib/heroes'
	import { WIN_LABEL, type WinType } from '$lib/league'
	import type { Team } from '$lib/match'
	import { WIN_TOKEN, type CardMoment, type StoryRound } from './matches'
	import StatToken from './StatToken.svelte'

	export let story: StoryRound[] | null = null
	export let moments: CardMoment[] = []
	export let winner: Team
	export let type: WinType

	/** too short for two rows (a 3 v 3 card on a wide screen): rounds and medals share one row */
	let h = 0
	/** the win token on the last round says how the game was won (hover; a tap on touch screens) */
	let showWin = false
	let byMouse = false, wasOn = false
	$: loser = (winner === 'orange' ? 'blue' : 'orange') as Team
	$: winWhy = ({ throne: `The ${TEAM[winner]} pushed into the ${TEAM_ADJ[loser]} Throne`, final: `The ${TEAM[winner]} won the Final Push — the last wave`, life: `The ${TEAM[loser]} ran out of Life`, other: `The ${TEAM[loser]} forfeited` } as Record<WinType, string>)[type]
	$: winText = `${WIN_LABEL[type]}: ${winWhy}`
	$: one = h > 0 && h < 128

	const ART = import.meta.glob('../images/medals/m-*.webp', { eager: true, import: 'default' }) as Record<string, string>
	const medal = (id: string) => ART[`../images/medals/m-${id}.webp`] ?? ''
	const TEAM: Record<Team, string> = { orange: 'Atlanteans', blue: 'Titans' }
	const TEAM_ADJ: Record<Team, string> = { orange: 'Atlantean', blue: 'Titan' }

	// the two teams' symbols (the tie-breaker coin's faces), in a 20-unit box round 0,0
	const GEAR = (() => {
		const p: string[] = []
		for (let i = 0; i < 48; i++) { const a = (i / 48) * 2 * Math.PI, r = i % 4 < 2 ? 8.2 : 6.4; p.push(`${(r * Math.sin(a)).toFixed(2)} ${(-r * Math.cos(a)).toFixed(2)}`) }
		return `M${p.join(' L')}Z M0 -3.2A3.2 3.2 0 1 0 0 3.2A3.2 3.2 0 1 0 0 -3.2Z`
	})()
	const STAR = `M${[0, 1, 2, 3, 4].map((i) => `${(6.6 * Math.sin((i * 4 * Math.PI) / 5)).toFixed(2)} ${(-6.6 * Math.cos((i * 4 * Math.PI) / 5)).toFixed(2)}`).join(' L')}Z`
	const HEX = 'M0 -15 13 -7.5 13 7.5 0 15 -13 7.5 -13 -7.5Z'

	function lostLife(s: StoryRound[], i: number, t: Team) {
		const now = s[i].life?.[t], was = i ? s[i - 1].life?.[t] : undefined
		return now != null && was != null ? was - now : 0
	}
	const tip = (s: StoryRound[], i: number) => {
		const r = s[i], last = i === s.length - 1
		const bits = [`Round ${r.r}`]
		if (last) bits.push(`${TEAM[winner]} win — ${WIN_LABEL[type]}`)
		else if (r.push) bits.push(`the ${TEAM[r.push]} win a wave`)
		if (r.life) bits.push(`Life: Atlanteans ${r.life.orange}, Titans ${r.life.blue}`)
		for (const f of r.fallen) bits.push(`${f.killer} defeats ${f.name}${f.first ? ' (first blood)' : ''}`)
		return bits.join(' · ')
	}

	/** a row that can move: the mouse wheel moves it sideways, and the edge with more to see fades */
	function side(node: HTMLElement) {
		const wrap = node.parentElement!
		const u = () => { wrap.classList.toggle('fl', node.scrollLeft > 2); wrap.classList.toggle('fr', node.scrollLeft + node.clientWidth < node.scrollWidth - 2) }
		const wheel = (e: WheelEvent) => { if (Math.abs(e.deltaY) > Math.abs(e.deltaX) && node.scrollWidth > node.clientWidth + 2) { node.scrollLeft += e.deltaY; e.preventDefault() } }
		node.addEventListener('scroll', u, { passive: true })
		node.addEventListener('wheel', wheel, { passive: false })
		const ro = typeof ResizeObserver !== 'undefined' ? new ResizeObserver(u) : null
		ro?.observe(node)
		u()
		return { destroy: () => { node.removeEventListener('scroll', u); node.removeEventListener('wheel', wheel); ro?.disconnect() } }
	}
</script>

{#snippet rounds(story: StoryRound[])}
<div class="march">
					{#each story as r, i}
						{@const last = i === story.length - 1}
						{@const tm = r.push}
						<div class="rd" title={tip(story, i)}>
							<span class="hw">
								<b class="lf o" class:out={r.life?.orange === 0} class:dn={lostLife(story, i, 'orange') > 0}>{r.life?.orange ?? ''}</b>
								{#if last}<span class="end" class:on={showWin} role="button" tabindex="0" aria-label={winText} title={winText} on:pointerenter={(e) => e.pointerType === 'mouse' && (showWin = true)} on:pointerleave={(e) => e.pointerType === 'mouse' && (showWin = false)} on:focus={() => (showWin = true)} on:blur={() => (showWin = false)} on:pointerdown={(e) => { byMouse = e.pointerType === 'mouse'; wasOn = showWin }} on:click|stopPropagation={() => { if (!byMouse) showWin = !wasOn }} on:keydown|stopPropagation={(e) => (e.key === 'Enter' || e.key === ' ') && (e.preventDefault(), (showWin = !showWin))}><StatToken kind={WIN_TOKEN[type]} size={30} /></span>
								{:else}
<svg class="hx" viewBox="-17 -17 34 34" aria-hidden="true">
									<path d={HEX} class="hf {tm ?? 'none'}" />
									<path d="M0 -12 10.4 -6 10.4 6 0 12 -10.4 6 -10.4 -6Z" class="hin" />
									{#if r.push === 'orange'}<path d={GEAR} class="sym" fill-rule="evenodd" />
									{:else if r.push === 'blue'}<circle r="8.4" class="sym st thin" /><path d={STAR} class="sym st thin" />
									{:else}<text y="4" class="num">{r.r}</text>{/if}
								</svg>{/if}
								<b class="lf b" class:out={r.life?.blue === 0} class:dn={lostLife(story, i, 'blue') > 0}>{r.life?.blue ?? ''}</b>
							</span>
							<span class="fall">
								{#each r.fallen as f}<span class="fc {f.by}" class:fb={f.first}><span class="fi" style={portraitCss(f.hero)}></span></span>{/each}
							</span>
							<em>R{r.r}</em>
						</div>
					{/each}
				</div>
{/snippet}
{#snippet medals()}
<div class="shelf">
					{#each moments as m}
						<div class="md {m.team}" title="{m.title}{m.n > 1 ? ` ×${m.n}` : ''} · {m.names.join(', ')} — {m.blurb}">
							<span class="mi"><img src={medal(m.id)} alt="" loading="lazy" decoding="async" />{#if m.n > 1}<i>×{m.n}</i>{/if}</span>
							<b>{m.title}</b>
							<small>{m.names.join(' · ')}</small>
						</div>
					{/each}
				</div>
{/snippet}

<div class="ms" class:one bind:clientHeight={h}>
	{#if showWin}<span class="wtip {winner}" role="status"><StatToken kind={WIN_TOKEN[type]} size={30} /><span><b>{WIN_LABEL[type]}</b>{winWhy}</span></span>{/if}
	{#if one && story?.length && moments.length}
		<div class="sw"><span class="hn l">‹</span>
			<div class="sc" use:side><div class="row">{@render rounds(story)}<span class="div"></span>{@render medals()}</div></div>
		<span class="hn r">›</span></div>
	{:else}
		{#if story?.length}
			<div class="sw"><span class="hn l">‹</span><div class="sc" use:side>{@render rounds(story)}</div><span class="hn r">›</span></div>
		{/if}
		{#if moments.length}
			<div class="sw"><span class="hn l">‹</span><div class="sc" use:side>{@render medals()}</div><span class="hn r">›</span></div>
		{/if}
	{/if}
</div>

<style>
	.ms { min-height: 0; display: flex; flex-direction: column; justify-content: space-evenly; gap: 6px; overflow: hidden; position: relative; padding-top: 4px; }
	.ms::before { content: ''; position: absolute; left: 8%; right: 8%; top: 0; height: 1px; background: linear-gradient(90deg, transparent, rgba(216, 179, 106, 0.55), transparent); }
	.sw { position: relative; margin: 0 -6px; }
	.sc { overflow-x: auto; overflow-y: hidden; scrollbar-width: none; overscroll-behavior-x: contain; scroll-snap-type: x proximity; scroll-padding-inline: 8px; padding: 0 8px; -webkit-mask: linear-gradient(90deg, transparent 0, #000 var(--fl, 0px), #000 calc(100% - var(--fr, 0px)), transparent 100%); mask: linear-gradient(90deg, transparent 0, #000 var(--fl, 0px), #000 calc(100% - var(--fr, 0px)), transparent 100%); }
	.sc::-webkit-scrollbar { display: none; }
	.sw:global(.fl) .sc { --fl: 26px; } .sw:global(.fr) .sc { --fr: 26px; }
	.hn { position: absolute; top: 50%; z-index: 1; width: 18px; height: 18px; margin-top: -9px; border-radius: 50%; background: #13213a; border: 1px solid rgba(216, 179, 106, 0.45); color: #d8b36a; font-size: 12px; line-height: 16px; text-align: center; opacity: 0; transition: opacity 0.2s; pointer-events: none; }
	.hn.l { left: 2px; } .hn.r { right: 2px; }
	.sw:global(.fl) .hn.l, .sw:global(.fr) .hn.r { opacity: 1; }

	/* the march of rounds */
	.march { position: relative; display: flex; gap: 6px; justify-content: space-around; width: max-content; min-width: 100%; }
	.march::before { content: ''; position: absolute; left: 30px; right: 30px; top: 15px; height: 2px; border-radius: 2px; background: linear-gradient(90deg, #ef7d22, #d8b36a 50%, #2f7fe6); opacity: 0.35; }
	.rd { position: relative; display: grid; justify-items: center; gap: 2px; flex: none; min-width: 64px; scroll-snap-align: start; }
	.hw { display: flex; align-items: flex-start; gap: 1px; }
	.lf { font-weight: 400; font-size: 12px; line-height: 13px; min-width: 14px; text-align: center; margin-top: -1px; }
	.lf.o { color: #ff9a45; } .lf.b { color: #5ea6ff; }
	.lf.out { color: #ff5a4a; }
	.hx { width: 30px; height: 30px; display: block; overflow: visible; filter: drop-shadow(0 2px 2px rgba(0, 0, 0, 0.6)); }
	.hf { stroke-width: 2; }
	.hf.none { fill: #16203a; stroke: #6b5a35; }
	.hf.orange { fill: #ef7d22; stroke: #d8b36a; } .hf.blue { fill: #2f7fe6; stroke: #d8b36a; }
	.end { display: grid; place-items: center; width: 30px; height: 30px; filter: drop-shadow(0 2px 2px rgba(0, 0, 0, 0.6)); }
	.end :global(.stk) { width: 30px; height: 30px; }
	.end { cursor: help; border-radius: 50%; outline: none; transition: transform 0.15s; }
	.end.on, .end:focus-visible { transform: scale(1.12); }
	.end:focus-visible { box-shadow: 0 0 0 2px #f4dfa8; }
	/* how the game was won: a brass plate over the top of the story while the token is hovered / tapped */
	.wtip { position: absolute; z-index: 3; inset: 3px 0; display: flex; align-items: center; justify-content: center; gap: 9px; padding: 4px 10px; border-radius: 10px; border: 1px solid rgba(216, 179, 106, 0.7); background: #0b1a2e; box-shadow: 0 6px 16px rgba(0, 0, 0, 0.7); pointer-events: none; animation: wtin 0.15s ease-out both; }
	.wtip span { display: grid; line-height: 1.2; font-size: 12px; color: #d5dce6; min-width: 0; }
	.wtip b { display: block; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
	.wtip span { display: -webkit-box; -webkit-line-clamp: 3; line-clamp: 3; -webkit-box-orient: vertical; overflow: hidden; }
	.wtip b { font-weight: 400; font-size: 15px; }
	.wtip.orange b { color: #ff9a45; } .wtip.blue b { color: #5ea6ff; }
	.wtip :global(.stk) { flex: none; }
	@keyframes wtin { from { opacity: 0; transform: translateY(-4px); } to { opacity: 1; transform: none; } }
	.hin { fill: none; stroke: rgba(255, 255, 255, 0.18); }
	.sym { fill: #fff; } .sym.st { fill: none; stroke: #fff; stroke-width: 2.6; stroke-linecap: round; stroke-linejoin: round; } .sym.thin { stroke-width: 1.7; }
	.num { font: 11px 'Modesto Poster', serif; fill: #8f9ab0; text-anchor: middle; }
	.fall { display: flex; min-height: 20px; align-items: center; }
	.fc { position: relative; width: 20px; height: 20px; border-radius: 50%; overflow: hidden; flex: none; box-shadow: 0 0 0 2px var(--k), 0 1px 3px #000; }
	.fc + .fc { margin-left: -5px; }
	.fc.orange { --k: #ff9a45; } .fc.blue { --k: #5ea6ff; }
	.fc.fb { box-shadow: 0 0 0 2px var(--k), 0 0 0 3.5px #d8b36a, 0 1px 3px #000; }
	/* the fallen: their face tinted blood red (the killer's colour stays clean on the ring) */
	.fi { position: absolute; inset: 0; background-color: #2a0604; background-repeat: no-repeat; filter: grayscale(1) sepia(1) saturate(7) hue-rotate(-48deg) brightness(0.82) contrast(1.15); }
	.fc::after { content: ''; position: absolute; inset: 0; border-radius: 50%; background: radial-gradient(transparent 50%, rgba(90, 6, 4, 0.65)); }
	.rd em { font-style: normal; font-size: 9px; line-height: 1; color: #7d8ba0; }

	.row { display: flex; align-items: flex-start; gap: 8px; width: max-content; min-width: 100%; }
	.row .march, .row .shelf { min-width: 0; }
	.div { flex: none; align-self: stretch; width: 1px; margin: 2px 2px 0; background: linear-gradient(180deg, transparent, rgba(216, 179, 106, 0.6), transparent); }
	.one .md { width: 60px; } .one .mi img { width: 30px; height: 30px; } .one .md b { -webkit-line-clamp: 1; line-clamp: 1; white-space: nowrap; text-overflow: ellipsis; max-width: 100%; display: block; }
	.ms.one { justify-content: center; padding-top: 2px; }
	.one .rd { gap: 1px; } .one .fall { min-height: 18px; } .one .fc { width: 18px; height: 18px; }
	/* the moments, as medals on a shelf */
	.shelf { display: flex; gap: 4px; width: max-content; min-width: 100%; justify-content: space-around; }
	.md { width: 64px; flex: none; display: grid; justify-items: center; text-align: center; scroll-snap-align: start; }
	.mi { position: relative; }
	.mi img { width: 38px; height: 38px; object-fit: contain; display: block; filter: drop-shadow(0 2px 3px rgba(0, 0, 0, 0.65)); }
	.mi i { position: absolute; top: -2px; right: -10px; font-style: normal; font-size: 9px; line-height: 12px; padding: 0 3px; border-radius: 6px; background: #d8b36a; color: #1b1407; }
	.md b { font-weight: 400; font-size: 10px; line-height: 1.05; color: #f5f1e8; display: -webkit-box; -webkit-line-clamp: 2; line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; margin-top: 1px; }
	.md small { font-size: 10px; line-height: 1.1; max-width: 100%; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
	.md.orange small { color: #ff9a45; } .md.blue small { color: #5ea6ff; }
</style>
