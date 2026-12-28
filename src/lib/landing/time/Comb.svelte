<script lang="ts">
	// Look B: the game as a little hex board, one hex a turn; the brighter, the longer it took. Tap one to see who had the time.
	import { portraitCss } from '$lib/heroes'
	import { span, type Timing, type RoundTime, type Stretch } from '$lib/timing'
	export let whole: Timing
	export let rounds: RoundTime[]
	const X = 92, Y = 80, NUM = ['I', 'II', 'III', 'IV']
	type Cell = { r: number; t: number; ms: number; segs: Stretch[]; x: number; y: number }
	const main = (s: Stretch) => s.phase === 'plan' || s.phase === 'act' || s.phase === 'next'
	$: cells = rounds.flatMap((r, k) => [1, 2, 3, 4].map((t): Cell => {
		const segs = whole.segs.filter((s) => s.r === r.r && s.t === t)
		return { r: r.r, t, segs, ms: segs.filter(main).reduce((n, s) => n + s.ms, 0), x: 50 + (t - 1) * X + (k % 2) * (X / 2), y: 52 + k * Y }
	}))
	$: most = Math.max(1, ...cells.map((c) => c.ms))
	$: least = Math.min(...cells.filter((c) => c.ms >= 1000).map((c) => c.ms))
	let sel = ''
	$: if (!sel && cells.length) sel = keyOf(cells.find((c) => c.ms === most)!)
	const keyOf = (c: Cell) => `${c.r}-${c.t}`
	$: cur = cells.find((c) => keyOf(c) === sel) ?? null
	const RAMP = [[31, 54, 82], [92, 66, 44], [176, 100, 32], [240, 152, 44], [255, 222, 120]]
	const heat = (ms: number) => { const v = Math.max(0, Math.min(1, (ms - least) / Math.max(1, most - least))) * 4, i = Math.min(3, Math.floor(v)), f = v - i; return `rgb(${RAMP[i].map((a, k) => Math.round(a + (RAMP[i + 1][k] - a) * f)).join(' ')})` }
	const hot = (ms: number) => (ms - least) / Math.max(1, most - least) > 0.6
	const hex = (x: number, y: number, r = 48) => [0, 1, 2, 3, 4, 5].map((k) => { const a = (Math.PI / 180) * (60 * k - 90); return `${(x + r * Math.cos(a)).toFixed(1)},${(y + r * Math.sin(a)).toFixed(1)}` }).join(' ')
	const W = 50 + 3.5 * X + 50 + 88
	$: H = 104 + (rounds.length - 1) * Y
	type Line = { k: string; pid: string | null; label: string; ms: number; team: string }
	const join = (segs: Stretch[], label: string, ...ph: string[]): Line => ({ k: label, pid: null, label, team: '', ms: segs.filter((s) => ph.includes(s.phase)).reduce((n, s) => n + s.ms, 0) })
	/** in the order they acted (a whole game: the longest first) */
	$: lines = ((): Line[] => {
		const segs = cur ? cur.segs : whole.segs
		const seen = [...new Set(segs.filter((s) => s.pid).map((s) => s.pid!))]
		const order = cur ? [...seen, ...whole.players.map((p) => p.pid).filter((p) => !seen.includes(p))] : whole.players.map((p) => p.pid)
		return [join(segs, 'Picking cards', 'plan'), ...order.map((pid) => { const p = whole.players.find((x) => x.pid === pid); return { k: pid, pid, label: p?.name ?? '', team: p?.team ?? '', ms: segs.filter((s) => s.pid === pid).reduce((n, s) => n + s.ms, 0) } }), join(segs, 'Battle & levelling', 'battle', 'level', 'next')]
	})()
	$: top = Math.max(1, ...lines.map((l) => l.ms))
	const hero = (pid: string) => whole.players.find((p) => p.pid === pid)?.hero ?? ''
</script>

<div class="cb">
	<svg viewBox="0 0 {W} {H}" role="group" aria-label="Every turn, brighter = longer">
		{#each cells as c (keyOf(c))}
			{#if c.ms >= 1000}
				<g class="c" class:on={sel === keyOf(c)} role="button" tabindex="0" aria-label="Round {c.r}, turn {c.t}: {span(c.ms)}" on:click={() => (sel = keyOf(c))} on:keydown={(e) => (e.key === 'Enter' || e.key === ' ') && (e.preventDefault(), (sel = keyOf(c)))}>
					<polygon points={hex(c.x, c.y)} fill={heat(c.ms)} />
					<polygon class="in" points={hex(c.x, c.y, 41)} />
					<text class="m" class:dk={hot(c.ms)} x={c.x} y={c.y + 6}>{Math.max(1, Math.round(c.ms / 60000))}<tspan class="u">m</tspan></text>
					<text class="n" class:dk={hot(c.ms)} x={c.x} y={c.y + 25}>{NUM[c.t - 1]}</text>
				</g>
			{:else}<polygon class="no" points={hex(c.x, c.y, 44)} />{/if}
		{/each}
		{#if cur}<polygon class="ring" points={hex(cur.x, cur.y, 49)} />{/if}
		{#each rounds as r, k (r.r)}<text class="rt" x={W - 2} y={52 + k * Y - 1}>Round {r.r}</text><text class="rm" x={W - 2} y={52 + k * Y + 19}>{Math.round(r.ms / 60000)}m</text>{/each}
	</svg>
	<div class="dt">
		<div class="hd"><div><b>{span(cur ? cur.segs.reduce((n, s) => n + s.ms, 0) : whole.total)}</b><span>{cur ? `Round ${cur.r}, turn ${NUM[cur.t - 1]}` : 'Whole game'}</span></div>
			<button class:on={!cur} on:click={() => (sel = cur ? 'all' : '')}>{cur ? 'Whole game' : 'Longest turn'}</button></div>
		<ul>{#each lines as l (l.k)}
			<li class={l.team} class:off={!l.ms} class:big={l.ms === top}><span class="fc" style={l.pid ? portraitCss(hero(l.pid)) : ''}>{#if !l.pid}<svg viewBox="0 0 24 24">{#if l.k === 'Picking cards'}<rect x="8" y="4" width="10" height="14" rx="1.6" transform="rotate(12 13 11)" /><rect x="5" y="6" width="10" height="14" rx="1.6" transform="rotate(-8 10 13)" />{:else}<path d="M12 4l7 7h-4v9H9v-9H5z" />{/if}</svg>{/if}</span><span class="lb">{l.label}</span><b>{l.ms ? span(l.ms) : '–'}</b><i style:transform="scaleX({l.ms / top})"></i></li>
		{/each}</ul>
	</div>
</div>

<style>
	.cb { height: 100%; display: grid; grid-template-columns: minmax(0, 1.5fr) minmax(0, 1fr); gap: 26px; padding: 4px 24px 20px; align-items: center; }
	.cb > svg { width: 100%; height: 100%; min-height: 0; display: block; overflow: visible; }
	text { text-anchor: middle; fill: #f7f2e6; }
	.c { cursor: pointer; outline: none; }
	.in { fill: none; stroke: rgba(255, 255, 255, 0.16); stroke-width: 1.5; }
	.m { font-size: 32px; } .u { font-size: 17px; } .n { font-size: 14px; opacity: 0.75; }
	.dk { fill: #251503; }
	.no { fill: rgba(120, 150, 185, 0.05); stroke: rgba(150, 175, 205, 0.28); stroke-width: 1.5; stroke-dasharray: 5 6; }
	.ring { fill: none; stroke: #fff; stroke-width: 4; pointer-events: none; }
	.c:focus-visible polygon:first-child { stroke: #fff; stroke-width: 3; }
	.rt { text-anchor: end; font-size: 15px; fill: #c3cbd6; } .rm { text-anchor: end; font-size: 21px; fill: #f4dfa8; }
	.hd { display: flex; align-items: center; justify-content: space-between; gap: 10px; margin-bottom: 8px; }
	.hd b { display: block; font-weight: 400; font-size: 36px; line-height: 1; color: var(--hi); } .hd span { font-size: 15px; color: var(--ink2); }
	.hd button { border: 1px solid var(--line); border-radius: 999px; background: rgba(216, 179, 106, 0.14); color: var(--hi); font: inherit; font-size: 14px; padding: 6px 14px; min-height: 36px; white-space: nowrap; cursor: pointer; }
	ul { list-style: none; margin: 0; padding: 0; }
	li { position: relative; display: grid; grid-template-columns: 38px minmax(0, 1fr) auto; gap: 11px; align-items: center; padding: 6px 0 9px; --tc: #8fa3bc; }
	li.orange { --tc: #ef7d22; } li.blue { --tc: #2f7fe6; }
	li.off { opacity: 0.4; }
	.fc { width: 38px; height: 38px; border-radius: 50%; border: 2px solid var(--tc); background-color: #0c1c31; display: grid; place-items: center; }
	.fc svg { width: 21px; height: 21px; fill: #0c1c31; stroke: #dfe5ee; stroke-width: 1.8; stroke-linejoin: round; }
	.lb { font-size: 17px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; } li b { font-weight: 400; font-size: 18px; } .big b { color: #ffd75e; }
	li i { position: absolute; left: 49px; right: 0; bottom: 3px; height: 4px; border-radius: 3px; background: var(--tc); transform-origin: left; transition: transform 0.25s ease; }
	@container tbody (max-width: 700px) and (min-height: 381px) {
		.cb { grid-template-columns: minmax(0, 1fr); grid-template-rows: minmax(0, 1fr) auto; gap: 1.5cqh; padding: 2px 14px 10px; }
		.hd { margin-bottom: 2px; } .hd b { font-size: clamp(23px, 4cqh, 32px); } .hd span { font-size: 13.5px; } .hd button { min-height: 32px; padding: 4px 12px; font-size: 13px; }
		li { grid-template-columns: 26px minmax(0, 1fr) auto; gap: 9px; padding: clamp(1px, 0.4cqh, 4px) 0 clamp(5px, 0.8cqh, 8px); } .fc { width: 26px; height: 26px; } .fc svg { width: 15px; height: 15px; } .lb { font-size: 14px; } li b { font-size: 14.5px; } li i { left: 35px; height: 3px; bottom: 1px; }
	}
	@container tbody (max-height: 380px) {
		.cb { gap: 16px; padding: 0 12px 6px; }
		.hd { margin-bottom: 0; } .hd b { font-size: 23px; } .hd span { font-size: 12.5px; } .hd button { min-height: 28px; padding: 2px 12px; font-size: 12.5px; }
		li { grid-template-columns: 24px minmax(0, 1fr) auto; gap: 8px; padding: 1px 0 5px; } .fc { width: 24px; height: 24px; } .fc svg { width: 14px; height: 14px; } .lb { font-size: 13.5px; } li b { font-size: 14px; } li i { left: 32px; height: 3px; bottom: 1px; }
	}
</style>
