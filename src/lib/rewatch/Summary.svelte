<script lang="ts">
	// THE END OF A REPLAY (2026-12, the user's ask): who won and how, then each team's players with the numbers of the
	// whole game — level, kills / falls / minions (K/D/M), gold earned — and their upgrade tree; the MVP; and a few
	// moments to jump back to (first blood, the turning point, each push, the deciding play). It takes the place of the
	// game's own victory screen in a replay. Shown only once the replay reaches its end (no spoilers before).
	import { portraitCss, heroById } from '$lib/heroes';
	import MiniTree from './MiniTree.svelte';
	import { onMount } from 'svelte';

	import type { SumPlayer, SumMoment, Team } from './summary';

	export let winner: Team | null = null;
	export let reason = '';
	export let rounds = 0;
	export let players: SumPlayer[] = [];
	export let mvp: string | null = null;
	export let moments: SumMoment[] = [];
	export let phone = false;
	export let land = false;
	// never a scrollbar (the user's golden rule): the card shrinks as a whole until it fits the window
	let card: HTMLDivElement, k = 1;
	function fitIt() {
		if (!card) return;
		const prev = k; k = 1;
		card.style.zoom = '1';
		const room = window.innerHeight - 24, need = card.scrollHeight + 2;
		k = need > room ? Math.max(0.55, room / need) : 1;
		card.style.zoom = String(k);
		void prev;
	}
	onMount(() => { fitIt(); document.fonts?.ready.then(fitIt); });
	export let onJump: (step: number) => void = () => {};
	export let onAgain: () => void = () => {};
	export let onClose: () => void = () => {};

	const WORD: Record<Team, string> = { orange: 'Atlanteans', blue: 'Titans' };
	const HEX: Record<Team, string> = { orange: '#ef7d22', blue: '#2f7fe6' };
	$: teams = (winner ? [winner, winner === 'orange' ? 'blue' : 'orange'] : ['orange', 'blue']) as Team[];
	$: best = (k: 'k' | 'm' | 'gold') => Math.max(0, ...players.map((p) => p[k]));
	$: mvpP = players.find((p) => p.pid === mvp) ?? null;
	function key(e: KeyboardEvent) { if (e.key === 'Escape') onClose(); }
</script>

<svelte:window on:keydown={key} on:resize={fitIt} />

<!-- svelte-ignore a11y-click-events-have-key-events a11y-no-static-element-interactions -->
<div class="scrim" on:click|self={onClose}>
	<div class="sum" class:phone class:land bind:this={card} role="dialog" aria-label="Game summary" style:--wc={winner ? HEX[winner] : '#d8b36a'}>
		<button class="x" on:click={onClose} aria-label="Close">×</button>
		<div class="head">
			<span class="k">Round {rounds} · Game over</span>
			<h2>{#if winner}<span class="wt">{WORD[winner]}</span> win{:else}Game over{/if}</h2>
			{#if reason}<span class="why">{reason}</span>{/if}
		</div>

		{#if mvpP}
			<div class="mvp" style:--tc={HEX[mvpP.team]}>
				<span class="mvpb">MVP</span>
				<span class="fc big" style="{portraitCss(mvpP.hero)}; --pc:{mvpP.color}"></span>
				<span class="mvpt"><b>{mvpP.name}</b><em>{heroById(mvpP.hero)?.name ?? ''} · {mvpP.k} {mvpP.k === 1 ? 'defeat' : 'defeats'} · {mvpP.m} minions · {mvpP.gold} gold</em></span>
			</div>
		{/if}

		<div class="teams">
			{#each teams as tm, ti (tm)}
				<div class="team" style:--tc={HEX[tm]} class:won={tm === winner}>
					<div class="th"><b>{WORD[tm]}</b>{#if tm === winner}<span class="wtag">Winner</span>{/if}</div>
					<div class="row hdr" class:h2={ti > 0}><span></span><span></span><span>Lv</span><span title="Hero defeats / falls / minions defeated">K / D / M</span><span title="Gold earned over the game">Gold</span></div>
					{#each players.filter((p) => p.team === tm) as p (p.pid)}
						<div class="row" class:mv={p.pid === mvp}>
							<span class="fc" style="{portraitCss(p.hero)}; --pc:{p.color}"></span>
							<span class="nm"><b>{p.name}</b><em>{heroById(p.hero)?.name ?? ''}</em>
								{#if p.tree}<span class="tree"><MiniTree tree={p.tree} h={22} /></span>{/if}</span>
							<span class="v lv">{p.lv}</span>
							<span class="v"><b class:top={p.k > 0 && p.k === best('k')}>{p.k}</b><i class="dd"> / {p.d}</i><i class="sl"> / </i><b class:top={p.m > 0 && p.m === best('m')}>{p.m}</b></span>
							<span class="v gd" class:top={p.gold > 0 && p.gold === best('gold')}>{p.gold}</span>
						</div>
					{/each}
				</div>
			{/each}
		</div>

		{#if moments.length}
			<div class="moms">
				<span class="mh">Key moments</span>
				{#each phone || land ? moments.filter((m) => m.kind !== 'push').slice(0, 3) : moments as m (m.step + m.label)}
					<button class="mom {m.kind}" on:click={() => onJump(m.step)} title="Watch from here">
						<span class="ml">{phone || land ? m.label.replace(/ · .*/, '') : m.label}</span><span class="mt">{m.text}</span><span class="go">▶</span>
					</button>
				{/each}
			</div>
		{/if}

		<div class="foot">
			<button class="b2" on:click={onAgain}>↺ Watch again</button>
			<button class="b1" on:click={onClose}>View the board</button>
		</div>
	</div>
</div>

<style>
	.scrim { position: fixed; inset: 0; z-index: 60; background: rgba(5, 9, 18, 0.62); display: grid; place-items: center; padding: 16px; animation: fin 0.35s ease-out both; }
	@keyframes fin { from { opacity: 0; } }
	.sum { position: relative; width: min(760px, 100%); overflow: hidden; display: grid; gap: 14px; padding: 18px 20px 16px;
		background: linear-gradient(180deg, rgba(16, 26, 44, 0.98), rgba(9, 15, 28, 0.98)); border: 1px solid rgba(216, 179, 106, 0.45); border-top: 3px solid var(--wc);
		border-radius: 16px; box-shadow: 0 20px 60px rgba(0, 0, 0, 0.6); color: #eef2f8; animation: rise 0.4s cubic-bezier(0.2, 0.8, 0.2, 1) both; }
	@keyframes rise { from { transform: translateY(14px); opacity: 0; } }
	.x { position: absolute; top: 8px; right: 10px; font: inherit; font-size: 22px; width: 32px; height: 32px; border: 0; border-radius: 50%; background: none; color: #9fb0c8; cursor: pointer; }
	.x:hover { background: rgba(255, 255, 255, 0.08); color: #fff; }
	.head { display: grid; justify-items: center; gap: 2px; text-align: center; }
	.k { font-size: 12px; letter-spacing: 0.12em; text-transform: uppercase; color: #9fb0c8; }
	h2 { margin: 0; font-weight: 400; font-size: 34px; letter-spacing: 0.03em; color: #f4dfa8; }
	.wt { color: var(--wc); }
	.why { font-size: 14px; color: #cfd8e3; }
	.mvp { display: flex; align-items: center; gap: 12px; padding: 8px 14px; border-radius: 12px; background: linear-gradient(90deg, rgba(244, 223, 168, 0.18), rgba(244, 223, 168, 0.04)); border: 1px solid rgba(216, 179, 106, 0.55); }
	.mvpb { font-size: 12px; letter-spacing: 0.1em; padding: 3px 8px; border-radius: 6px; background: #d8b36a; color: #1b1408; }
	.mvpt { display: grid; min-width: 0; }
	.mvpt b { font-weight: 400; font-size: 18px; } .mvpt em { font-style: normal; font-size: 13px; color: #cfd8e3; }
	.fc { width: 30px; height: 30px; border-radius: 50%; background-color: #223; box-shadow: 0 0 0 2px var(--pc), 0 0 0 3.5px var(--tc, #d8b36a); flex: none; }
	.fc.big { width: 42px; height: 42px; }
	.teams { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
	.team { border-radius: 12px; border: 1px solid rgba(255, 255, 255, 0.1); border-left: 3px solid var(--tc); background: rgba(255, 255, 255, 0.03); padding: 8px 10px; }
	.team.won { background: linear-gradient(180deg, rgba(244, 223, 168, 0.08), rgba(255, 255, 255, 0.02)); }
	.th { display: flex; align-items: center; gap: 8px; margin-bottom: 4px; }
	.th b { font-weight: 400; font-size: 15px; color: var(--tc); letter-spacing: 0.06em; text-transform: uppercase; }
	.wtag { font-size: 11px; padding: 1px 7px; border-radius: 999px; background: rgba(244, 223, 168, 0.2); color: #f4dfa8; }
	.row { display: grid; grid-template-columns: 30px minmax(0, 1fr) 22px 74px 36px; gap: 6px; align-items: center; padding: 4px 2px; border-top: 1px solid rgba(255, 255, 255, 0.06); font-variant-numeric: tabular-nums; }
	.row.hdr { border-top: 0; font-size: 11px; color: #9fb0c8; padding-top: 0; }
	.row.hdr span:nth-child(n + 3), .v { text-align: right; }
	.row.mv { background: rgba(244, 223, 168, 0.1); border-radius: 8px; }
	.nm { min-width: 0; display: grid; grid-template-columns: minmax(0, 1fr) auto; column-gap: 6px; line-height: 1.15; }
	.nm b { font-weight: 400; font-size: 14px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
	.nm em { font-style: normal; font-size: 11px; color: #9fb0c8; grid-column: 1; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
	.nm .tree { grid-column: 2; grid-row: 1 / span 2; align-self: center; }
	.v { font-size: 14px; }
	.v.top { color: #f4dfa8; text-shadow: 0 0 8px rgba(244, 223, 168, 0.5); }
	.lv { color: #f4dfa8; } .gd { color: #f2c64d; }
	.dd { font-style: normal; color: #ff8a7a; } .sl { font-style: normal; color: #9fb0c8; }
	.v b { font-weight: 400; } .v b.top { color: #f4dfa8; text-shadow: 0 0 8px rgba(244, 223, 168, 0.5); }
	.tree { display: inline-flex; }
	.moms { display: grid; gap: 4px; }
	.mh { font-size: 12px; letter-spacing: 0.1em; text-transform: uppercase; color: #9fb0c8; }
	.mom { font: inherit; color: inherit; text-align: left; display: grid; grid-template-columns: 170px minmax(0, 1fr) 20px; gap: 10px; align-items: center; padding: 6px 10px;
		border: 1px solid rgba(255, 255, 255, 0.08); border-radius: 9px; background: rgba(255, 255, 255, 0.03); cursor: pointer; font-size: 14px; }
	.mom:hover { background: rgba(255, 255, 255, 0.08); border-color: rgba(216, 179, 106, 0.5); }
	.ml { font-size: 12px; color: #9fb0c8; letter-spacing: 0.04em; }
	.mom.kill .mt { color: #ffb0a4; } .mom.push .mt { color: #f4dfa8; } .mom.turn .mt { color: #8be0a4; }
	.mt { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
	.go { color: #d8b36a; font-size: 12px; }
	.foot { display: flex; justify-content: center; gap: 10px; flex-wrap: wrap; }
	.foot button { font: inherit; font-size: 15px; padding: 9px 20px; border-radius: 999px; cursor: pointer; }
	.b1 { background: linear-gradient(180deg, #f4dfa8, #d8b36a); color: #1b1408; border: 1px solid #f4dfa8; }
	.b2 { background: none; color: #f4dfa8; border: 1px solid rgba(216, 179, 106, 0.6); }
	.phone { padding: 14px 12px 12px; gap: 10px; }
	.phone h2 { font-size: 26px; }
	.phone .teams { grid-template-columns: 1fr; }
	.phone .mom { grid-template-columns: 78px minmax(0, 1fr) 14px; font-size: 13px; padding: 5px 8px; }
	.phone .row.hdr.h2 { display: none; }
	.phone .mvp { padding: 6px 10px; gap: 8px; } .phone .fc.big { width: 34px; height: 34px; } .phone .mvpt b { font-size: 16px; } .phone .mvpt em { font-size: 12px; }
	.phone .team { padding: 6px 8px; } .phone .row { padding: 3px 2px; } .phone .head { gap: 0; } .phone .foot button { padding: 8px 16px; font-size: 14px; }
	.land { width: min(820px, 100%); padding: 10px 14px; gap: 8px; }
	.land h2 { font-size: 24px; } .land .mvp { padding: 5px 10px; } .land .fc.big { width: 32px; height: 32px; }
	.land .row { padding: 2px; } .land .team { padding: 5px 8px; }
	.land .mom { padding: 4px 8px; grid-template-columns: 90px minmax(0, 1fr) 14px; }
	@media (prefers-reduced-motion: reduce) { .scrim, .sum { animation: none; } }
</style>
