<script lang="ts">
	// Look A: the match card's own slanted paintings, each hero as WIDE as the time they took on their cards.
	import { heroSplash, splashFace, heroById } from '$lib/heroes'
	import { span, type Timing, type RoundTime } from '$lib/timing'
	export let whole: Timing
	export let t: Timing
	export let rounds: RoundTime[]
	export let round: number | null = null
	const TEAMS = ['orange', 'blue']
	/** keep the hero's face in the middle of their slice, however wide it is (the splashes are 1456 × 720) */
	function face(img: HTMLImageElement, h: string) {
		const [x, y] = splashFace(h), AR = 1456 / 720
		const at = (f: number, full: number, box: number, to: number) => (full - box < 1 ? 50 : Math.max(0, Math.min(1, (f * full - box * to) / (full - box))) * 100)
		const set = () => { const w = img.clientWidth, H = img.clientHeight, W = Math.max(w, H * AR); if (w && H) img.style.objectPosition = `${at(x, W, w, 0.5)}% ${at(y, W / AR, H, 0.36)}%` }
		const ro = new ResizeObserver(set); ro.observe(img); set()
		return { destroy: () => ro.disconnect() }
	}
	const of = (tm: string, now: Timing) => whole.players.filter((p) => p.team === tm).map((w) => now.players.find((p) => p.pid === w.pid) ?? w).sort((a, b) => a.pid.localeCompare(b.pid))
	$: teams = TEAMS.map((id) => ({ id, ps: of(id, t) }))
	$: most = Math.max(...t.players.map((p) => p.ms))
	const ph = (x: Timing, ...ids: string[]) => x.phases.filter((p) => ids.includes(p.id)).reduce((n, p) => n + p.ms, 0)
	// a hero is never too thin to see: the width runs from about half of the longest up
	const grow = (ms: number, top: number) => 0.55 + 0.45 * (top ? ms / top : 0)
</script>

<div class="sl0" style:--n={Math.max(...teams.map((x) => x.ps.length))}>
	{#each teams as tm (tm.id)}
		<div class="half {tm.id}">
			{#each tm.ps as p (p.pid)}
				<div class="s" class:top={p.ms === most && p.ms > 0} style:flex-grow={grow(p.ms, most)}>
					<div class="art"><img src={heroSplash(p.hero)} alt={heroById(p.hero)?.name ?? p.hero} use:face={p.hero} /></div>
					<div class="tx"><span>{p.name}</span><b>{p.n ? span(p.ms) : '–'}</b><small>{p.n ? `${span(p.avg)} each` : ''}</small></div>
				</div>
			{/each}
		</div>
		{#if tm.id === 'orange'}
			<div class="band">
				<div class="tot"><b>{span(t.total)}</b><small>{round == null ? 'Whole game' : `Round ${round}`}</small></div>
				<div class="f"><b>{span(ph(t, 'plan'))}</b><small>picking cards</small></div>
				<div class="f"><b>{span(ph(t, 'act'))}</b><small>playing them</small></div>
				<div class="f"><b>{ph(t, 'level') ? span(ph(t, 'level')) : '–'}</b><small>levelling up</small></div>
			</div>
		{/if}
	{/each}
	<div class="rs">
		<button class:on={round == null} on:click={() => (round = null)}><i class="w">All</i><span>{span(whole.total)}</span></button>
		{#each rounds as r (r.r)}<button class:on={round === r.r} aria-label="Round {r.r}, {span(r.ms)}" on:click={() => (round = r.r)}><i>{r.r}</i><span>{Math.max(1, Math.round(r.ms / 60000))}m</span></button>{/each}
	</div>
</div>

<style>
	.sl0 { height: 100%; display: grid; grid-template-columns: minmax(0, 1fr); grid-template-rows: minmax(0, 1fr) auto minmax(0, 1fr) auto; }
	.half { position: relative; display: flex; overflow: hidden; margin: 0; padding: 0; --tc: #ef7d22; --tl: #ff9a45; --k: -8deg; --e1: 62px; --e2: 22px; }
	.blue { --tc: #2f7fe6; --tl: #7db8ff; --k: 8deg; --e1: 22px; --e2: 62px; }
	.s { position: relative; flex: 1 1 0; min-width: 0; overflow: hidden; transform: skewX(var(--k)); border-right: 3px solid var(--tc); transition: flex-grow 0.35s ease; }
	.s:first-child { margin-left: -36px; } .s:last-child { margin-right: -36px; border-right: 0; }
	.s:first-child .tx { padding-left: var(--e1); } .s:last-child .tx { padding-right: var(--e2); }
	.art { position: absolute; inset: 0 -50px; transform: skewX(calc(var(--k) * -1)); }
	.art img { width: 100%; height: 100%; max-width: none; object-fit: cover; display: block; }
	.s::after { content: ''; position: absolute; inset: 0; background: linear-gradient(0deg, rgba(4, 10, 20, 0.92), rgba(4, 10, 20, 0.25) 48%, transparent 70%); }
	.tx { position: absolute; z-index: 1; left: 0; right: 0; bottom: 0; padding: 0 5px 9px; transform: skewX(calc(var(--k) * -1)); text-align: center; line-height: 1.06; text-shadow: 0 1px 3px #000, 0 0 8px rgba(0, 0, 0, 0.8); white-space: nowrap; }
	.tx span { display: block; font-size: clamp(13px, 2.2cqw, 17px); color: var(--tl); overflow: hidden; text-overflow: ellipsis; }
	.tx b { display: block; font-weight: 400; font-size: clamp(17px, calc(15cqw / var(--n)), 38px); }
	.tx small { font-size: clamp(11.5px, 2cqw, 15px); color: #dfe5ee; }
	.s.top b { color: #ffd75e; }
	.band { position: relative; z-index: 2; display: flex; align-items: center; justify-content: center; gap: clamp(12px, 5cqw, 52px); padding: clamp(5px, 1.4cqh, 11px) 14px; background: linear-gradient(90deg, #3d220d, #0b1a2e 28%, #0b1a2e 72%, #10305c); border-block: 2px solid #d8b36a; line-height: 1.05; white-space: nowrap; }
	.band b { display: block; font-weight: 400; font-size: clamp(15px, 2.6cqw, 23px); color: var(--ink); }
	.band small { font-size: clamp(11.5px, 1.7cqw, 14px); color: var(--ink2); }
	.tot b { font-size: clamp(25px, 5cqw, 44px); color: var(--hi); }
	.rs { display: flex; justify-content: center; gap: clamp(2px, 1cqw, 12px); padding: clamp(4px, 1.3cqh, 10px) 8px; background: #071222; }
	.rs button { flex: 0 1 74px; min-width: 0; display: grid; justify-items: center; gap: 3px; padding: 3px 0; border: 0; background: none; color: var(--ink2); font: inherit; font-size: 13px; line-height: 1; white-space: nowrap; cursor: pointer; }
	.rs i { width: 32px; height: 36px; display: grid; place-items: center; font-style: normal; font-size: 17px; color: var(--hi); background: #1d3a5e; clip-path: polygon(50% 0, 100% 25%, 100% 75%, 50% 100%, 0 75%, 0 25%); }
	.rs .w { font-size: 13px; }
	.rs .on { color: var(--hi); } .rs .on i { background: linear-gradient(180deg, #f4dfa8, #b8893f); color: #1b1407; }
	@container tbody (max-width: 480px) { .band { gap: 0; justify-content: space-between; padding-left: 12px; padding-right: 12px; } .band b { font-size: 14px; } .band .tot b { font-size: 24px; } .band small { font-size: 11px; } .tx small { font-size: 11px; } }
	/* a phone on its side: the rounds stand beside the paintings */
	@container tbody (max-height: 380px) {
		.sl0 { grid-template-columns: minmax(0, 1fr) auto; grid-template-rows: minmax(0, 1fr) auto minmax(0, 1fr); }
		.half, .band { grid-column: 1; }
		.rs { grid-column: 2; grid-row: 1 / 4; flex-direction: column; justify-content: center; gap: 2px; }
		.rs button { grid-template-columns: auto 46px; align-items: center; justify-items: start; gap: 5px; flex: 0 1 34px; padding: 0; } .rs i { width: 24px; height: 27px; font-size: 13px; } .rs .w { font-size: 10px; }
		.tx b { font-size: 22px; } .tx span { font-size: 13px; } .tx small { font-size: 11.5px; } .tx { padding-bottom: 4px; }
		.tot b { font-size: 25px; } .band b { font-size: 16px; } .band .tot b { font-size: 25px; } .band small { font-size: 11.5px; }
	}
</style>
