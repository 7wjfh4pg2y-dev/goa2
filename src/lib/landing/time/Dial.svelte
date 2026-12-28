<script lang="ts">
	// Look C: the whole game once round a brass clock face, in the order it happened. Orange / blue = that team playing.
	import { portraitCss } from '$lib/heroes'
	import { span, type Timing, type RoundTime, type Stretch } from '$lib/timing'
	export let whole: Timing
	export let t: Timing
	export let rounds: RoundTime[]
	export let round: number | null = null
	const COL: Record<string, string> = { plan: '#e8dcc0', level: '#a586f0', battle: '#5b6f88', next: '#5b6f88', orange: '#ef7d22', blue: '#2f7fe6' }
	const C = 200, GAP = 0.05
	const pt = (r: number, a: number) => `${(C + r * Math.sin(a)).toFixed(2)} ${(C - r * Math.cos(a)).toFixed(2)}`
	const arc = (a: number, b: number, r0: number, r1: number) => `M${pt(r1, a)}A${r1} ${r1} 0 ${b - a > Math.PI ? 1 : 0} 1 ${pt(r1, b)}L${pt(r0, b)}A${r0} ${r0} 0 ${b - a > Math.PI ? 1 : 0} 0 ${pt(r0, a)}Z`
	const team = (pid: string | null) => whole.players.find((p) => p.pid === pid)?.team ?? ''
	const colour = (s: Stretch) => (s.phase === 'act' ? COL[team(s.pid)] : COL[s.phase])
	$: laid = (() => {
		const all = rounds.reduce((n, r) => n + r.ms, 0) || 1, k = (2 * Math.PI - GAP * rounds.length) / all
		let a = GAP / 2
		return rounds.map((r) => {
			const from = a, segs = whole.segs.filter((s) => s.r === r.r && s.ms > 0).map((s) => { const x = a; a += s.ms * k; return { d: arc(x, a, 118, 158), c: colour(s) } })
			const out = { r: r.r, ms: r.ms, from, to: a, segs }; a += GAP; return out
		})
	})()
	const TEAMS = ['orange', 'blue']
	$: hand = laid.find((l) => l.r === round)
	$: angle = hand ? ((hand.from + hand.to) / 2) * (180 / Math.PI) : 0
	const ph = (x: Timing, ...ids: string[]) => x.phases.filter((p) => ids.includes(p.id)).reduce((n, p) => n + p.ms, 0)
	const pick = (r: number) => (round = round === r ? null : r)
	$: most = Math.max(...t.players.map((p) => p.ms))
</script>

<div class="dl">
	<svg viewBox="0 0 400 400" role="group" aria-label="The game round a clock face">
		<defs><linearGradient id="tdb" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffe9b4" /><stop offset=".45" stop-color="#b98a3d" /><stop offset=".7" stop-color="#7c5520" /><stop offset="1" stop-color="#e8c47a" /></linearGradient><radialGradient id="tdf"><stop offset="0" stop-color="#16314f" /><stop offset="1" stop-color="#081424" /></radialGradient></defs>
		<circle cx="200" cy="200" r="192" fill="#0a1728" stroke="url(#tdb)" stroke-width="12" />
		<circle cx="200" cy="200" r="110" fill="url(#tdf)" stroke="url(#tdb)" stroke-width="3" />
		{#each Array(60) as _, i}<line x1="200" y1={i % 5 ? 101 : 97} x2="200" y2="105" stroke="#d8b36a" stroke-width={i % 5 ? 1 : 2.4} transform="rotate({i * 6} 200 200)" />{/each}
		{#each laid as l (l.r)}
			<g class="w" class:dim={round != null && round !== l.r} role="button" tabindex="0" aria-label="Round {l.r}, {span(l.ms)}" on:click={() => pick(l.r)} on:keydown={(e) => (e.key === 'Enter' || e.key === ' ') && (e.preventDefault(), pick(l.r))}>
				<path d={arc(l.from, l.to, 112, 185)} fill="transparent" />
				{#each l.segs as s}<path d={s.d} fill={s.c} stroke="#0a1728" stroke-width=".9" />{/each}
				<text x={C + 173 * Math.sin((l.from + l.to) / 2)} y={C - 173 * Math.cos((l.from + l.to) / 2) + 7}>{['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X'][l.r] ?? l.r}</text>
			</g>
		{/each}
		<path class="hd" class:off={!hand} d="M200 88l-9 19h18z" fill="#ffe9b4" stroke="#3b2608" stroke-width="1.5" style:transform="rotate({angle}deg)" />
		<text class="big" x="200" y="205">{span(t.total)}</text>
		<text class="sm" x="200" y="230">{round == null ? 'whole game' : `round ${round}`}</text>
	</svg>
	<div class="rgt">
		<div class="key"><span><i style:background={COL.plan}></i>Picking<b>{span(ph(t, 'plan'))}</b></span><span><i class="two"></i>Playing<b>{span(ph(t, 'act'))}</b></span><span><i style:background={COL.level}></i>Levelling up<b>{span(ph(t, 'level'))}</b></span></div>
		{#each TEAMS as tm}
			<div class="tm {tm}">{#each whole.players.filter((p) => p.team === tm) as w (w.pid)}{@const p = t.players.find((x) => x.pid === w.pid) ?? w}
				<div class="p"><span class="fc" style={portraitCss(p.hero)}></span><span class="nm">{p.name}</span><b class:top={p.ms === most && p.ms > 0}>{p.n ? span(p.ms) : '–'}</b><small>{p.n ? `${span(p.avg)} each` : ''}</small></div>
			{/each}</div>
		{/each}
	</div>
</div>

<style>
	.dl { height: 100%; display: grid; grid-template-columns: minmax(0, 1.2fr) minmax(0, 1fr); gap: 30px; align-items: center; padding: 0 26px 18px; }
	.dl > svg { width: 100%; height: 100%; min-height: 0; display: block; filter: none; }
	text { text-anchor: middle; fill: #f4dfa8; font-size: 20px; }
	.big { font-size: 42px; } .sm { font-size: 18px; fill: #c3cbd6; }
	.w { cursor: pointer; outline: none; transition: opacity 0.2s; } .w.dim { opacity: 0.28; } .w:focus-visible text { fill: #fff; }
	.hd { transform-origin: 200px 200px; transition: transform 0.45s cubic-bezier(0.3, 1.3, 0.5, 1), opacity 0.2s; pointer-events: none; } .hd.off { opacity: 0; }
	.rgt { display: grid; gap: 14px; min-width: 0; }
	.key { display: grid; gap: 5px; padding-bottom: 12px; border-bottom: 1px solid var(--hair); }
	.key span { display: flex; align-items: center; gap: 9px; font-size: 16px; color: var(--ink2); } .key b { margin-left: auto; font-weight: 400; font-size: 18px; color: var(--ink); }
	.key i { width: 15px; height: 15px; border-radius: 50%; } .key .two { background: linear-gradient(90deg, #ef7d22 50%, #2f7fe6 50%); }
	.tm { --tc: #ef7d22; --tl: #ff9a45; display: grid; grid-template-columns: repeat(auto-fit, minmax(0, 1fr)); grid-auto-flow: column; gap: 8px; } .tm.blue { --tc: #2f7fe6; --tl: #7db8ff; }
	.p { display: grid; justify-items: center; line-height: 1.1; min-width: 0; text-align: center; }
	.fc { width: 74px; height: 74px; border-radius: 50%; border: 3px solid var(--tc); box-shadow: 0 0 0 2px #0a1626, 0 5px 14px rgba(0, 0, 0, 0.55); background-color: #0a1626; margin-bottom: 6px; }
	.nm { max-width: 100%; font-size: 15px; color: var(--tl); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
	.p b { font-weight: 400; font-size: 21px; white-space: nowrap; } .p .top { color: #ffd75e; } .p small { font-size: 13px; color: var(--ink2); white-space: nowrap; }
	@container tbody (max-width: 700px) and (min-height: 381px) {
		.dl { grid-template-columns: minmax(0, 1fr); grid-template-rows: minmax(0, 1fr) auto; gap: 1.6cqh; padding: 0 12px 12px; }
		.rgt { gap: clamp(5px, 1.3cqh, 14px); }
		.key { grid-template-columns: repeat(3, auto); justify-content: space-between; gap: 6px; padding-bottom: clamp(4px, 1cqh, 10px); } .key span { display: grid; grid-template-columns: auto auto; gap: 1px 6px; font-size: 12.5px; } .key b { grid-column: 1 / -1; margin: 0; font-size: 16px; } .key i { width: 11px; height: 11px; }
		.fc { width: clamp(36px, 8cqh, 62px); height: clamp(36px, 8cqh, 62px); margin-bottom: 3px; } .nm { font-size: 13px; } .p b { font-size: 17px; } .p small { font-size: 11.5px; }
	}
	@container tbody (max-height: 380px) {
		.dl { gap: 18px; padding: 0 12px 6px; grid-template-columns: minmax(0, 1fr) minmax(0, 1.1fr); }
		.rgt { gap: 5px; } .key { grid-template-columns: repeat(3, auto); justify-content: space-between; padding-bottom: 5px; gap: 6px; } .key span { font-size: 12px; gap: 5px; } .key b { margin: 0; font-size: 13.5px; } .key i { width: 10px; height: 10px; }
		.fc { width: 46px; height: 46px; margin-bottom: 2px; } .nm { font-size: 12.5px; } .p b { font-size: 16px; } .p small { font-size: 11px; }
	}
</style>
