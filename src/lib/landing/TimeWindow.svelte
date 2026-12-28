<script lang="ts">
	// Where one game's time went, opened from the back of its Matches card. What the Hall's Time breakdown says, told with
	// the game's own things: the slowest hero's painting behind the total, a face for each player (bigger = longer) and a
	// hex for each round (brighter = longer). A tap on any of them gives the rest. Numbers: src/lib/timing.ts.
	import { onMount } from 'svelte'
	import { fade } from 'svelte/transition'
	import { supabase } from '$lib/supabase'
	import { heroById, heroSplash, splashFace, portraitCss } from '$lib/heroes'
	import { tapTip } from './tapTip'
	import { timingOf, span, stretchLabel, type Phase, type PlayerTime, type RoundTime, type Timing } from '$lib/timing'

	export let id: string
	export let title = ''
	export let onClose: () => void
	/** games handed in (the local preview page); otherwise this one is read from goa2_games */
	export let rows: { id: string; ended_at?: string; data?: Record<string, unknown> }[] | null = null

	let t: Timing | null = null
	let state: 'load' | 'ready' | 'none' | 'error' = 'load'
	let closeBtn: HTMLButtonElement

	const PARTS: { id: string; label: string; note: string; of: Phase[] }[] = [
		{ id: 'plan', label: 'Picking cards', note: 'From the start of a turn until the cards are revealed', of: ['plan'] },
		{ id: 'act', label: 'Playing cards', note: 'Each player resolving their card', of: ['act'] },
		{ id: 'level', label: 'Levelling up', note: 'From the end of the minion battle to the next round', of: ['level'] },
		{ id: 'rest', label: 'Battle & waits', note: 'Minion battles, and waiting for the host to start the next turn', of: ['battle', 'next'] }
	]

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

	const sum = (by: Record<Phase, number>, of: Phase[]) => of.reduce((n, p) => n + by[p], 0)
	$: by = Object.fromEntries((t?.phases ?? []).map((p) => [p.id, p.ms])) as Record<Phase, number>
	$: parts = t ? PARTS.map((p) => ({ ...p, ms: sum(by, p.of) })) : []
	$: pct = shares(parts.map((p) => p.ms))
	/** whole percentages that add up to 100 (the biggest takes the rounding) */
	function shares(ms: number[]): number[] {
		const all = ms.reduce((a, b) => a + b, 0)
		if (!all) return ms.map(() => 0)
		const out = ms.map((x) => Math.round((x / all) * 100))
		out[ms.indexOf(Math.max(...ms))] += 100 - out.reduce((a, b) => a + b, 0)
		return out
	}
	// Atlanteans, then Titans; the longest first in each
	$: players = t ? ['orange', 'blue'].map((tm) => t!.players.filter((p) => p.team === tm)) : []
	$: slow = t?.players[0] ?? null // players come longest first
	$: rounds = (t?.rounds ?? []).filter((r) => r.ms >= 1000)
	$: maxR = Math.max(1, ...rounds.map((r) => r.ms))
	$: minR = Math.min(maxR, ...rounds.map((r) => r.ms))
	const RAMP = [[36, 66, 100], [122, 78, 42], [214, 128, 38], [255, 214, 104]]
	const heat = (r: RoundTime, lo: number, hi: number) => { const v = hi > lo ? ((r.ms - lo) / (hi - lo)) * 3 : 0, i = Math.min(2, Math.floor(v)); return `rgb(${RAMP[i].map((a, k) => Math.round(a + (RAMP[i + 1][k] - a) * (v - i))).join(' ')})` }
	const bright = (r: RoundTime, lo: number, hi: number) => hi > lo && (r.ms - lo) / (hi - lo) > 0.72
	const pos = (h: string) => { const [x, y] = splashFace(h); return `${x * 100}% ${y * 100}%` }
	const who = (p: PlayerTime) => ({ title: `${p.name} · ${heroById(p.hero)?.name ?? p.hero}`, text: [`${p.n} cards, ${span(p.avg)} each, longest ${span(p.longest)}`, p.pick != null ? `picks a card in ${span(p.pick)}, last to pick ${p.last === 1 ? 'once' : `${p.last} times`}` : ''].filter(Boolean).join(' · ') })
	const rnd = (r: RoundTime) => ({ title: `Round ${r.r} · ${span(r.ms)}`, text: PARTS.filter((p) => sum(r.by, p.of) >= 1000).map((p) => `${p.label} ${span(sum(r.by, p.of))}`).join(' · ') })
</script>

<svelte:window on:keydown={(e) => e.key === 'Escape' && onClose()} />

<div class="scrim" role="presentation" transition:fade={{ duration: 140 }} on:click|self={onClose}>
	<div class="tw" role="dialog" aria-modal="true" aria-label="Time breakdown">
		<button class="x" bind:this={closeBtn} aria-label="Close" on:click={onClose}>✕</button>
		{#if state !== 'ready' || !t}
			<p class="msg">{state === 'load' ? 'Loading the game…' : state === 'none' ? 'This game was recorded before turn times were kept.' : 'Couldn’t load this game. Close this and try again.'}</p>
		{:else}
			<div class="top">
				{#if slow}<img src={heroSplash(slow.hero)} alt="" style:object-position={pos(slow.hero)} />{/if}
				<small>{title}</small>
				<b>{span(t.total)}</b>
				<span>{t.turns} turns · {span(t.perTurn)} a turn</span>
			</div>
			<div class="bd">
				<section>
					<div class="bar">{#each parts as p, k (p.id)}{#if p.ms}<span class={p.id} style:flex-grow={p.ms} use:tapTip={{ title: `${p.label} · ${pct[k]}%`, text: p.note }}>{pct[k] >= 9 ? `${pct[k]}%` : ''}</span>{/if}{/each}</div>
					<div class="keys">{#each parts as p (p.id)}<span><i class={p.id}></i>{p.label}<b>{p.ms ? span(p.ms) : '–'}</b></span>{/each}</div>
				</section>
				<section class="pls" class:six={t.players.length > 4}>
					{#each players as ps, k}
						{#if k}<i class="vs"></i>{/if}
						{#each ps as p (p.pid)}
							<div class="p {p.team}" class:slow={p === slow} use:tapTip={who(p)}>
								<span class="fw"><span class="fc" style="{portraitCss(p.hero)}; --z:{0.62 + 0.38 * (slow?.ms ? p.ms / slow.ms : 0)}"></span></span>
								<span class="nm">{p.name}</span><b>{span(p.ms)}</b><small>{span(p.avg)} each</small>
							</div>
						{/each}
					{/each}
				</section>
				<section class="rds">
					{#each rounds as r (r.r)}<div class="r" use:tapTip={rnd(r)}><b class:dk={bright(r, minR, maxR)} style:background={heat(r, minR, maxR)}>{Math.max(1, Math.round(r.ms / 60000))}<i>m</i></b><small>R{r.r}</small></div>{/each}
				</section>
				<section class="lg">
					<h4>Longest waits</h4>
					<ol>{#each t.longest.slice(0, 3) as s}<li><b>{span(s.ms)}</b><span>{stretchLabel(t, s)}</span><small>Round {s.r}, turn {s.t}</small></li>{/each}</ol>
				</section>
			</div>
		{/if}
	</div>
</div>

<style>
	.scrim { --hair: rgba(216, 179, 106, 0.22); --line: rgba(216, 179, 106, 0.6); --hi: #f4dfa8; --ink: #f7f2e6; --ink2: #c3cbd6;
		position: fixed; inset: 0; z-index: 60; display: grid; grid-template-columns: minmax(0, 1fr); grid-template-rows: minmax(0, 1fr); place-items: center; padding: 14px; background: rgba(2, 7, 14, 0.8); color: var(--ink); }
	.tw { position: relative; width: min(560px, 100%); max-height: 100%; min-height: 200px; border: 1px solid var(--line); border-radius: 18px; background: linear-gradient(180deg, #0f2745, #081527 60%); box-shadow: 0 24px 60px rgba(0, 0, 0, 0.7); overflow: hidden; }
	.x { position: absolute; z-index: 2; top: 10px; right: 10px; width: 38px; height: 38px; border-radius: 50%; border: 1px solid var(--hair); background: rgba(4, 13, 24, 0.72); color: var(--ink); font-size: 16px; cursor: pointer; }
	.msg { padding: 80px 16px 60px; margin: 0; text-align: center; color: var(--ink2); }
	b { font-weight: 400; } i { font-style: normal; }
	.plan { background: #16a39a; } .act { background: #c98f1e; } .level { background: #9a7bea; } .rest { background: #e0527f; }

	/* the slowest hero, with the total standing on their painting */
	.top { position: relative; display: grid; align-content: end; gap: 1px; height: clamp(118px, 25vh, 190px); padding: 0 20px 10px; isolation: isolate; line-height: 1.1; text-shadow: 0 1px 3px #000, 0 0 10px rgba(0, 0, 0, 0.75); }
	.top img { position: absolute; z-index: -2; inset: 0; width: 100%; height: 100%; max-width: none; object-fit: cover; }
	.top::after { content: ''; position: absolute; z-index: -1; inset: 0; background: linear-gradient(0deg, #0d2340 2%, rgba(9, 24, 44, 0.55) 45%, rgba(9, 24, 44, 0.05)), linear-gradient(90deg, rgba(8, 20, 38, 0.8), transparent 60%); }
	.top small { font-size: 14px; color: var(--ink); }
	.top b { font-size: clamp(38px, 7vh, 56px); line-height: 1; color: var(--hi); }
	.top span { font-size: 15.5px; }

	.bd { display: grid; gap: clamp(9px, 1.9vh, 17px); padding: 10px 20px clamp(11px, 2vh, 18px); }
	.bar { display: flex; gap: 2px; height: clamp(22px, 3.4vh, 28px); border-radius: 8px; overflow: hidden; }
	.bar span { flex: 1 1 0; min-width: 4px; display: grid; place-items: center; overflow: hidden; font-size: 15px; line-height: 1; color: #fff; text-shadow: 0 1px 2px rgba(0, 0, 0, 0.8); }
	.keys { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: clamp(1px, 0.5vh, 4px) 26px; margin-top: 7px; font-size: 14.5px; color: var(--ink2); white-space: nowrap; }
	.keys span { display: flex; align-items: center; gap: 7px; } .keys i { width: 10px; height: 10px; border-radius: 3px; flex: none; } .keys b { margin-left: auto; color: var(--ink); }

	.pls { display: flex; align-items: end; --f: clamp(52px, 10.5vh, 84px); padding-top: clamp(8px, 1.6vh, 14px); border-top: 1px solid var(--hair); }
	.pls.six { --f: clamp(44px, 9vh, 70px); }
	.vs { flex: none; align-self: stretch; width: 1px; margin: 4px 3px; background: var(--hair); }
	.p { --tc: #ef7d22; --tl: #ff9a45; flex: 1 1 0; min-width: 0; display: grid; justify-items: center; line-height: 1.12; text-align: center; white-space: nowrap; cursor: default; } .p.blue { --tc: #2f7fe6; --tl: #7db8ff; }
	.fw { display: grid; align-items: end; justify-items: center; height: var(--f); margin-bottom: 5px; }
	.fc { width: calc(var(--f) * var(--z)); height: calc(var(--f) * var(--z)); border-radius: 50%; border: 3px solid var(--tc); background-color: #0a1626; box-shadow: 0 0 0 2px #0a1626, 0 5px 12px rgba(0, 0, 0, 0.5); }
	.nm { max-width: 100%; overflow: hidden; text-overflow: ellipsis; font-size: 14.5px; color: var(--tl); }
	.p b { font-size: 19px; } .p small { font-size: 12.5px; color: var(--ink2); } .slow b { color: #ffd75e; }
	.six .p b { font-size: 17px; }

	.rds { display: flex; justify-content: center; gap: clamp(3px, 1.6vw, 14px); padding-top: clamp(8px, 1.6vh, 14px); border-top: 1px solid var(--hair); }
	.r { flex: 0 1 50px; min-width: 0; display: grid; justify-items: center; gap: 2px; cursor: default; }
	.r b { width: 100%; max-width: 50px; aspect-ratio: 0.88; display: flex; align-items: center; justify-content: center; font-size: 19px; line-height: 1; clip-path: polygon(50% 0, 100% 25%, 100% 75%, 50% 100%, 0 75%, 0 25%); }
	.r b i { font-size: 12px; padding-top: 5px; } .r .dk { color: #241403; } .r small { font-size: 12.5px; color: var(--ink2); }

	.lg { padding-top: clamp(6px, 1.3vh, 12px); border-top: 1px solid var(--hair); }
	h4 { margin: 0 0 2px; font-weight: 400; font-size: 15px; color: var(--hi); }
	ol { list-style: none; margin: 0; padding: 0; font-size: 14.5px; }
	li { display: grid; grid-template-columns: 62px minmax(0, 1fr) auto; gap: 8px; align-items: baseline; line-height: 1.45; white-space: nowrap; } li b { color: var(--hi); } li span { overflow: hidden; text-overflow: ellipsis; } li small { font-size: 12.5px; color: var(--ink2); }

	@media (max-width: 480px) {
		.scrim { padding: 8px; }
		.top { padding: 0 14px 8px; } .bd { padding-left: 14px; padding-right: 14px; }
		.keys { font-size: 12.5px; column-gap: 14px; } .keys span { gap: 5px; }
		.nm { font-size: 13px; } .p b { font-size: 16px; } .p small { font-size: 11.5px; }
		.pls.six { --f: clamp(40px, 7.5vh, 52px); } .six .nm { font-size: 12px; } .six .p b { font-size: 13.5px; } .six .p small { display: none; }
		.r b { font-size: 17px; }
	}
	@media (max-width: 374px) { .keys { font-size: 11.5px; column-gap: 11px; } .six .p b { font-size: 12.5px; } }
	/* a short window: smaller rounds and the single longest wait */
	@media (max-height: 640px) and (min-height: 521px) { .r { flex-basis: 40px; } .r b { font-size: 15px; } li { line-height: 1.3; } }
	@media (max-height: 610px) and (min-height: 521px) { li:nth-child(n + 2) { display: none; } }
	/* a phone on its side: the painting on the left, the rest beside it */
	@media (orientation: landscape) and (max-height: 520px) {
		.scrim { padding: 8px max(12px, env(safe-area-inset-right, 0px)) 8px max(12px, env(safe-area-inset-left, 0px)); }
		.tw { width: min(780px, 100%); height: 100%; min-height: 0; display: grid; grid-template-columns: 30% minmax(0, 1fr); }
		.top { height: 100%; padding: 0 12px 14px; } .top b { font-size: 36px; } .top span { font-size: 13px; }
		.bd { align-content: space-evenly; gap: 6px; padding: 8px 16px; } .bd section:first-child { padding-right: 40px; }
		.bar { height: 20px; } .keys { font-size: 12.5px; margin-top: 4px; gap: 0 20px; } .pls, .pls.six { --f: 50px; padding-top: 5px; } .fw { margin-bottom: 2px; } .nm { font-size: 12.5px; } .p b, .six .p b { font-size: 15px; } .p small { font-size: 11px; } .six .p small { display: none; }
		.rds { padding-top: 5px; } .r { flex-basis: 36px; grid-template-columns: auto; } .r b { font-size: 14px; } .r b i { font-size: 10px; padding-top: 3px; } .r small { font-size: 11px; }
		.lg { display: grid; grid-template-columns: auto minmax(0, 1fr); gap: 12px; align-items: baseline; padding-top: 4px; } h4 { margin: 0; font-size: 13.5px; } li { font-size: 13px; grid-template-columns: auto minmax(0, 1fr) auto; } li:nth-child(n + 2) { display: none; } .msg { grid-column: 1 / -1; }
	}
</style>
