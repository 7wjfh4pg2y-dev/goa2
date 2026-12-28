<script lang="ts">
	// One game round a brass clock face, in the order it happened. A player's go stands tall: their own colour, with their
	// team's colour along its outer edge; everything the table did together stays low and quiet. A tap on a player, a round
	// or a single slice puts it in the middle; a tap on the middle goes back to the whole game. A mouse gets the
	// same just by pointing; what was tapped comes back when it leaves.
	import { heroById, portraitCss } from '$lib/heroes'
	import { colorHex } from '$lib/match'
	import { goOf, span, stretchLabel, type RoundTime, type Stretch, type Timing } from '$lib/timing'
	export let t: Timing
	export let rounds: RoundTime[]

	type Sel = { k: 'pid'; pid: string } | { k: 'round'; r: number } | { k: 'seg'; i: number } | null
	const hover = typeof matchMedia !== 'undefined' && matchMedia('(hover: hover)').matches
	let picked: Sel = null
	let over: Sel = null
	$: sel = over ?? picked
	const point = (e: PointerEvent, x: Sel) => { if (e.pointerType === 'mouse') over = x }
	const leave = () => (over = null)
	const TEAM: Record<string, string> = { orange: '#ff8a2a', blue: '#3b8dff' }
	const LOW: Record<string, string> = { plan: '#3f5a78', level: '#6d5aa8', battle: '#27394f', next: '#27394f' }
	const C = 200, GAP = 0.055
	const pt = (r: number, a: number) => `${(C + r * Math.sin(a)).toFixed(2)} ${(C - r * Math.cos(a)).toFixed(2)}`
	const arc = (a: number, b: number, r0: number, r1: number) => { const big = b - a > Math.PI ? 1 : 0; return `M${pt(r1, a)}A${r1} ${r1} 0 ${big} 1 ${pt(r1, b)}L${pt(r0, b)}A${r0} ${r0} 0 ${big} 0 ${pt(r0, a)}Z` }
	const player = (pid: string | null) => t.players.find((p) => p.pid === pid)
	const own = (pid: string | null) => { const p = player(pid); return p?.color ? colorHex(p.color) : TEAM[p?.team ?? 'orange'] }

	type Slice = { i: number; s: Stretch; body: string; edge: string; from: number; to: number }
	$: laid = (() => {
		const all = rounds.reduce((n, r) => n + r.ms, 0) || 1, k = (2 * Math.PI - GAP * rounds.length) / all
		let a = GAP / 2
		return rounds.map((r) => {
			const from = a, segs: Slice[] = []
			t.segs.forEach((s, i) => { if (s.r !== r.r || s.ms <= 0) return; const x = a; a += s.ms * k; const act = s.phase === 'act'; segs.push({ i, s, from: x, to: a, body: arc(x, a, 114, act ? 150 : 134), edge: act ? arc(x, a, 151, 158) : '' }) })
			const out = { r: r.r, ms: r.ms, from, to: a, segs }; a += GAP; return out
		})
	})()
	const lit = (x: Slice, sel: Sel) => !sel || (sel.k === 'pid' ? x.s.pid === sel.pid : sel.k === 'round' ? x.s.r === sel.r : x.i === sel.i)
	const same = (a: Sel, b: Sel) => JSON.stringify(a) === JSON.stringify(b)
	const pick = (x: Sel) => { over = null; picked = same(picked, x) ? null : x }
	const key = (e: KeyboardEvent, x: Sel) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); pick(x) } }
	const count = (n: number, w: string) => `${n} ${w}${n === 1 ? '' : 's'}`
	$: mid = ((): { big: string; a: string; b: string } => {
		if (sel?.k === 'pid') { const p = player(sel.pid)!; return { big: span(p.ms), a: p.name, b: `${count(p.n, 'card')}, ${span(p.avg)} each` } }
		if (sel?.k === 'round') { const r = sel.r; return { big: span(rounds.find((x) => x.r === r)?.ms ?? 0), a: `Round ${r}`, b: count(new Set(t.segs.filter((s) => s.r === r && s.ms >= 1000).map((s) => s.t)).size, 'turn') } }
		if (sel?.k === 'seg') { const s = t.segs[sel.i], go = goOf(t, s); return { big: span(s.ms), a: go?.card ?? stretchLabel(t, s), b: `${go ? `${go.name} · ` : ''}Round ${s.r}, turn ${s.t}` } }
		return { big: span(t.total), a: 'Whole game', b: count(t.turns, 'turn') }
	})()
	// long card names shrink to stay inside the face
	const fit = (x: string, max: number, room: number) => Math.min(max, room / Math.max(1, x.length))
	$: teams = ['orange', 'blue'].map((tm) => ({ tm, ps: t.players.filter((p) => p.team === tm) }))
</script>

<div class="tc0">
	<svg viewBox="0 0 400 400" role="group" aria-label="The game round a clock face">
		<defs><linearGradient id="tkb" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffe9b4" /><stop offset=".45" stop-color="#b98a3d" /><stop offset=".7" stop-color="#7c5520" /><stop offset="1" stop-color="#e8c47a" /></linearGradient><radialGradient id="tkf"><stop offset="0" stop-color="#17355a" /><stop offset="1" stop-color="#081424" /></radialGradient></defs>
		<circle cx="200" cy="200" r="193" fill="#0a1728" stroke="url(#tkb)" stroke-width="11" />
		{#each laid as l (l.r)}
			{#each l.segs as x (x.i)}
				<!-- svelte-ignore a11y_click_events_have_key_events -->
				<g class="s" class:dim={!lit(x, sel)} role="button" tabindex="-1" aria-label="{stretchLabel(t, x.s)}, {span(x.s.ms)}" on:click={() => pick({ k: 'seg', i: x.i })} on:pointerenter={(e) => point(e, { k: 'seg', i: x.i })} on:pointerleave={leave}>
					<path d={arc(x.from, x.to, 112, 160)} fill="transparent" />
					<path d={x.body} fill={x.s.pid ? own(x.s.pid) : LOW[x.s.phase]} stroke={x.s.pid ? '#dfe7f1' : '#0a1728'} stroke-width={x.s.pid ? 0.5 : 0.9} />
					{#if x.edge}<path d={x.edge} fill={TEAM[player(x.s.pid)?.team ?? 'orange']} />{/if}
				</g>
			{/each}
			{@const m = (l.from + l.to) / 2}
			<g class="n" class:on={sel?.k === 'round' && sel.r === l.r} role="button" tabindex="0" aria-label="Round {l.r}, {span(l.ms)}" transform="translate({C + 173 * Math.sin(m)} {C - 173 * Math.cos(m)})" on:click={() => pick({ k: 'round', r: l.r })} on:pointerenter={(e) => point(e, { k: 'round', r: l.r })} on:pointerleave={leave} on:keydown={(e) => key(e, { k: 'round', r: l.r })}>
				<circle r="20" fill="transparent" /><path d="M0-13 11.300-6.500V6.500L0 13-11.300 6.500V-6.500Z" /><text y="5">{l.r}</text>
			</g>
		{/each}
		<g class="face" role="button" tabindex="-1" aria-label="Whole game" on:click={() => (over = picked = null)} on:keydown={() => {}}>
			<circle cx="200" cy="200" r="108" fill="url(#tkf)" stroke="url(#tkb)" stroke-width="3" />
			{#each Array(60) as _, i}<line x1="200" y1={i % 5 ? 99 : 103} x2="200" y2="95" stroke="#d8b36a" stroke-width={i % 5 ? 1 : 2.2} transform="rotate({i * 6} 200 200)" />{/each}
			<text class="a" x="200" y="167" style:font-size="{fit(mid.a, 17, 270)}px">{mid.a}</text>
			<text class="big" x="200" y="209">{mid.big}</text>
			<text class="b" x="200" y="235" style:font-size="{fit(mid.b, 14, 290)}px">{mid.b}</text>
		</g>
	</svg>
	<div class="rt">
		{#each teams as { tm, ps } (tm)}
			<div class="tm {tm}">{#each ps as p (p.pid)}
				<button class:on={sel?.k === 'pid' && sel.pid === p.pid} class:dim={sel?.k === 'pid' && sel.pid !== p.pid} style:--pc={own(p.pid)} on:click={() => pick({ k: 'pid', pid: p.pid })} on:pointerenter={(e) => point(e, { k: 'pid', pid: p.pid })} on:pointerleave={leave}>
					<span class="fc" style={portraitCss(p.hero)}></span><span class="nm">{p.name}</span><small>{heroById(p.hero)?.name ?? p.hero}</small><b>{span(p.ms)}</b>
				</button>
			{/each}</div>
		{/each}
		<div class="key"><span><i style:background={LOW.plan}></i>Picking</span><span><i style:background={LOW.level}></i>Levelling up</span><span><i style:background={LOW.next}></i>Other</span></div>
		<p>{hover ? 'Point at' : 'Tap'} a player, a round or any slice.</p>
	</div>
</div>

<style>
	.tc0 { height: 100%; display: grid; grid-template-columns: minmax(0, 1.25fr) minmax(0, 1fr); grid-template-rows: minmax(0, 1fr); gap: 28px; align-items: center; padding: 0 28px 20px 24px; }
	svg { width: 100%; height: 100%; min-height: 0; display: block; }
	text { text-anchor: middle; }
	.s { cursor: pointer; outline: none; transition: opacity 0.12s; } .s.dim { opacity: 0.14; }
	.n { cursor: pointer; outline: none; } .n path { fill: #1d3a5e; } .n text { font-size: 15px; fill: #f4dfa8; } .n.on path, .n:focus-visible path { fill: #e8c47a; } .n.on text, .n:focus-visible text { fill: #1b1407; }
	.face { cursor: pointer; outline: none; } .a { fill: #f7f2e6; } .big { font-size: 37px; fill: #f4dfa8; } .b { fill: #b9c4d2; }
	.rt { display: grid; gap: clamp(8px, 2vh, 20px); min-width: 0; }
	.tm { display: flex; gap: 8px; --tc: #ef7d22; --tl: #ff9a45; } .tm.blue { --tc: #2f7fe6; --tl: #7db8ff; }
	button { flex: 1 1 0; min-width: 0; display: grid; justify-items: center; padding: clamp(5px, 1vh, 9px) 3px; border: 1px solid transparent; border-radius: 12px; background: none; color: #f7f2e6; font: inherit; line-height: 1.12; white-space: nowrap; cursor: pointer; transition: opacity 0.2s; }
	button.on { border-color: rgba(216, 179, 106, 0.6); background: rgba(216, 179, 106, 0.13); } button.dim { opacity: 0.45; }
	/* the board token's own rings: the player's colour outside, the team's inside */
	.fc { width: clamp(46px, 9.5vh, 74px); height: clamp(46px, 9.5vh, 74px); margin: 5px 5px 9px; border-radius: 50%; border: 3px solid var(--tc); box-shadow: 0 0 0 5px var(--pc), 0 0 0 6px rgba(226, 232, 240, 0.5); background-color: #0a1626; }
	.nm, small { max-width: 100%; overflow: hidden; text-overflow: ellipsis; } .nm { font-size: 14.5px; } small { font-size: 12px; color: var(--tl); } b { font-weight: 400; font-size: 15.5px; }
	.key { display: flex; flex-wrap: wrap; justify-content: center; gap: 4px 18px; padding-top: clamp(6px, 1.4vh, 14px); border-top: 1px solid rgba(216, 179, 106, 0.2); font-size: 12.5px; color: #b9c4d2; } .key span { display: flex; align-items: center; gap: 6px; } .key i { width: 13px; height: 13px; border-radius: 3px; }
	p { margin: 0; text-align: center; font-size: 12.5px; color: #b9c4d2; }
	@media (max-width: 760px) and (orientation: portrait) {
		.tc0 { grid-template-columns: minmax(0, 1fr); grid-template-rows: minmax(0, 1fr) auto; gap: clamp(6px, 1.4vh, 16px); padding: 0; }
		.rt { gap: clamp(4px, 1vh, 12px); } .fc { width: clamp(32px, 6.6vh, 58px); height: clamp(32px, 6.6vh, 58px); margin-bottom: 7px; border-width: 2.5px; box-shadow: 0 0 0 4px var(--pc), 0 0 0 5px rgba(226, 232, 240, 0.5); } button { padding: 3px 2px; } .nm { font-size: 13px; } small { font-size: 11.5px; } b { font-size: 14px; } .key { font-size: 12px; gap: 4px 14px; } p { font-size: 12.5px; }
	}
	@media (max-width: 760px) and (max-height: 640px) and (orientation: portrait) { small, p { display: none; } }
	@media (orientation: landscape) and (max-height: 520px) {
		.tc0 { padding: 0; gap: 18px; grid-template-columns: minmax(0, 1fr) minmax(0, 1.15fr); } .rt { gap: 5px; } .fc { width: 40px; height: 40px; margin-bottom: 7px; box-shadow: 0 0 0 4px var(--pc), 0 0 0 5px rgba(226, 232, 240, 0.5); } button { padding: 2px; } .nm { font-size: 13.5px; } small { font-size: 11.5px; } b { font-size: 15px; } .key { font-size: 12px; padding-top: 5px; } p { font-size: 11.5px; }
	}
</style>
