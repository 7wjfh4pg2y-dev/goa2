<script lang="ts">
	// Where one game's time went (GMs; Matches → a game → Time breakdown): the phases, each player's own goes,
	// every round, and the longest stretches. Numbers: src/lib/timing.ts.
	import { onMount } from 'svelte';
	import { supabase } from '$lib/supabase';
	import { heroById, portraitCss } from '$lib/heroes';
	import { tapTip } from '$lib/landing/tapTip';
	import { timingOf, timingText, span, stretchLabel, phaseLabel, PHASES, type Phase, type Timing } from '$lib/timing';

	export let id: string;
	export let sub = '';
	export let onClose: () => void;

	let t: Timing | null = null;
	let state: 'load' | 'ready' | 'none' | 'error' = 'load';
	let copied = '';
	let closeBtn: HTMLButtonElement;

	// five phases, checked for colour-blind separation on the Hall's card colour
	const COL: Record<Phase, string> = { plan: '#338ced', act: '#e76624', next: '#00a888', battle: '#d28e05', level: '#9887ef' };
	const pct = (ms: number) => Math.round((ms / (t?.total || 1)) * 100);

	onMount(() => {
		closeBtn?.focus();
		void (async () => {
			try {
				const { data, error } = await supabase.from('goa2_games').select('ended_at,players:data->players,final:data->final,shots:data->shots').eq('id', id).single();
				if (error || !data) { state = 'error'; return; }
				const r = data as unknown as { ended_at: string; players: unknown; final: unknown; shots: unknown };
				t = timingOf({ ended_at: r.ended_at, data: { players: r.players, final: r.final, shots: r.shots } });
				state = t ? 'ready' : 'none';
			} catch { state = 'error'; }
		})();
	});
	async function copy() {
		if (!t) return;
		try { await navigator.clipboard.writeText(timingText(t, sub)); copied = 'Copied'; } catch { copied = 'Couldn’t copy'; }
		setTimeout(() => (copied = ''), 2000);
	}
	$: maxP = Math.max(1, ...(t?.players ?? []).map((p) => p.ms));
	$: maxR = Math.max(1, ...(t?.rounds ?? []).map((r) => r.ms));
	$: picks = !!t?.players.some((p) => p.pick != null);
</script>

<svelte:window on:keydown={(e) => e.key === 'Escape' && onClose()} />

<div class="tbscrim" role="presentation" on:click|self={onClose}>
	<div class="card tb" role="dialog" aria-modal="true" aria-label="Time breakdown">
		<header class="ch">Time breakdown <small>{sub}</small>
			<span class="r">{#if t}<button class="btn2" on:click={copy}>{copied || 'Copy'}</button>{/if}<button class="btn2" bind:this={closeBtn} on:click={onClose} aria-label="Close">✕</button></span>
		</header>
		{#if state === 'load'}<p class="muted msg">Loading the game…</p>
		{:else if state === 'error'}<p class="muted msg">Couldn’t load this game. Close this and try again.</p>
		{:else if state === 'none' || !t}<p class="muted msg">This game was recorded before turn times were kept.</p>
		{:else}
			<div class="kp">
				<div><b class="num">{span(t.total)}</b><small>first turn to the win</small></div>
				<div><b class="num">{span(t.perTurn)}</b><small>a turn, over {t.turns} turns</small></div>
			</div>
			<div class="stack big">
				{#each t.phases.filter((p) => p.ms) as p (p.id)}<span class="sg" role="img" aria-label="{phaseLabel(p.id)} {span(p.ms)}" style="flex-grow:{p.ms}; background:{COL[p.id]}" use:tapTip={{ title: phaseLabel(p.id), text: `${span(p.ms)} · ${pct(p.ms)}% of the game` }}></span>{/each}
			</div>
			<div class="two">
				<section>
					<table class="tbl">
						<thead><tr><th>Phase</th><th class="rt">Time</th><th class="rt">Share</th><th class="rt">Each time</th></tr></thead>
						<tbody>
							{#each t.phases as p (p.id)}
								<tr><td title={PHASES.find((x) => x.id === p.id)?.note}><span class="key" style="background:{COL[p.id]}"></span>{phaseLabel(p.id)}</td><td class="rt"><b>{p.n ? span(p.ms) : '–'}</b></td><td class="rt">{p.n ? `${pct(p.ms)}%` : '–'}</td><td class="rt">{p.n ? span(p.avg) : '–'}</td></tr>
							{/each}
						</tbody>
					</table>
				</section>
				<section>
					<p class="sub">Longest stretches</p>
					<ol class="lg">
						{#each t.longest as s, i (i)}<li><b class="num">{span(s.ms)}</b><span>{stretchLabel(t, s)}</span><small>R{s.r}·T{s.t}</small></li>{/each}
					</ol>
				</section>
				<section>
					<table class="tbl">
						<thead><tr><th>Playing cards</th><th class="rt">Total</th><th class="rt">Per card</th><th class="rt" class:opt={picks}>Longest</th>{#if picks}<th class="rt" title="Average time to put a card down">Pick</th><th class="rt" title="Turns where theirs was the last card down">Last</th>{/if}</tr></thead>
						<tbody>
							{#each t.players as p (p.pid)}
								<tr>
									<td><span class="who"><span class="face" style="--fs:28px; {portraitCss(p.hero)}"></span><span class="wn"><b>{p.name}</b><small class="muted">{heroById(p.hero)?.name ?? p.hero}</small><span class="bar thin"><i style="--v:{p.ms / maxP}; background:{COL.act}"></i></span></span></span></td>
									<td class="rt"><b>{span(p.ms)}</b></td><td class="rt">{span(p.avg)}</td><td class="rt" class:opt={picks}>{span(p.longest)}</td>
									{#if picks}<td class="rt">{p.pick != null ? span(p.pick) : '–'}</td><td class="rt">{p.last ?? '–'}</td>{/if}
								</tr>
							{/each}
						</tbody>
					</table>
				</section>
				<section>
					<p class="sub">Round by round</p>
					{#each t.rounds as r (r.r)}
						<div class="rr"><span class="rn">R{r.r}</span>
							<div class="rt0"><div class="stack" style="width:{(r.ms / maxR) * 100}%">
								{#each PHASES.filter((p) => r.by[p.id]) as p (p.id)}<span class="sg" role="img" aria-label="Round {r.r}, {p.label} {span(r.by[p.id])}" style="flex-grow:{r.by[p.id]}; background:{COL[p.id]}" use:tapTip={{ title: `Round ${r.r} · ${p.label}`, text: span(r.by[p.id]) }}></span>{/each}
							</div></div>
							<b class="num">{span(r.ms)}</b>
						</div>
					{/each}
				</section>
			</div>
			<p class="fine">Undone moves and breaks count towards whatever was going on at the time. Round 1 starts with placing the heroes.{#if !t.exact} In this older recording, part of the first player’s go each turn may show under Picking cards.{/if}</p>
		{/if}
	</div>
</div>

<style>
	.tbscrim { position: fixed; inset: 0; z-index: 60; display: grid; place-items: center; padding: 12px; background: rgba(0, 0, 0, 0.7); }
	.tb { width: min(1080px, 100%); max-height: 96dvh; overflow-y: auto; }
	.tb .ch { align-items: center; margin-bottom: 10px; }
	.ch .r { display: flex; gap: 8px; }
	.msg { padding: 40px 0; text-align: center; }
	.kp { display: flex; gap: 32px; margin-bottom: 10px; }
	.kp div { display: flex; align-items: baseline; gap: 8px; }
	.kp b { font-size: 26px; font-weight: 800; }
	.kp small { color: var(--mu); font-size: 13px; }
	.stack { display: flex; gap: 2px; height: 14px; border-radius: 4px; overflow: hidden; }
	.stack.big { height: 24px; margin-bottom: 14px; }
	.sg { flex: 1 1 0; min-width: 2px; cursor: default; }
	.sg:focus-visible { outline: 2px solid #fff; outline-offset: -2px; }
	.two { display: grid; grid-template-columns: minmax(0, 1.25fr) minmax(0, 1fr); gap: 14px 32px; }
	.two :global(td) { padding-top: 5px; padding-bottom: 5px; }
	.two tr { cursor: default; }
	.key { display: inline-block; width: 10px; height: 10px; margin-right: 8px; border-radius: 3px; }
	.who { display: flex; align-items: center; gap: 9px; }
	.wn { display: grid; grid-template-columns: auto minmax(0, 1fr); align-items: baseline; gap: 2px 6px; flex: 1; min-width: 0; }
	.wn b, .wn small { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
	.wn .bar { grid-column: 1 / -1; }
	.lg { list-style: none; margin: 0; padding: 0; display: grid; gap: 6px; font-size: 14px; }
	.lg li { display: grid; grid-template-columns: 66px minmax(0, 1fr) auto; gap: 8px; align-items: baseline; }
	.lg span { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
	.lg small { color: var(--mu); }
	.rr { display: grid; grid-template-columns: 26px minmax(0, 1fr) 66px; align-items: center; gap: 8px; padding: 4px 0; font-size: 13.5px; }
	.rn { color: var(--mu); }
	.rr > b { text-align: right; font-weight: 600; }
	@media (max-width: 760px) {
		.opt, .tb .ch small { display: none; }
		.wn { grid-template-columns: minmax(0, 1fr); gap: 1px; }
		.two { grid-template-columns: minmax(0, 1fr); }
		.kp { gap: 6px 20px; flex-wrap: wrap; }
		.kp b { font-size: 21px; }
		.tb :global(.tbl) { font-size: 12.5px; }
		.tb :global(.tbl :is(td, th)) { padding-left: 3px; padding-right: 3px; letter-spacing: 0; }
	}
</style>
