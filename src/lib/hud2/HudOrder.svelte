<script lang="ts" module>
	export type OrderEntry = { pid: string; hero: string; heroName: string; player: string; team: 'orange' | 'blue'; idx: number; ini: number; tied: boolean; tieImg?: string; portrait: string; color: string };
</script>

<script lang="ts">
	// The row under the top bar. While players choose: "Planning", a dot per player (filled once they're in), "N of M
	// ready" — or the countdown. After the reveal: the cards as banners, highest initiative first (a tie goes to the
	// team holding the tie-breaker coin, marked by the coin between them). The lit banner is whose card acts now —
	// shared (match.ts active turns). A click LOADS a move onto the action ring (it confirms): another player's banner or
	// planning dot = Nudge them (hurry up; nudge.ts limits); the host: the acting banner = Nudge, any other = Skip to it.
	// Your own banner reads your card.
	import { heroCards, backgroundSlug } from '$lib/cards/deck';
	import RuneMark from './RuneMark.svelte';
	import type { Rune } from '$lib/heropower';

	export let planning = true;
	/** the status row's word: Planning, or Levelling during the level-up step (dots = done levelling) */
	export let title = 'Planning';
	export let doneWord = 'ready';
	export let countdown = '';
	export let dots: { pid?: string; team: string; color?: string; ok: boolean; portrait?: string; hero?: string }[] = [];
	export let order: OrderEntry[] = [];
	export let bonus: (pid: string, act: string) => number = () => 0;
	export let tieArt = '';
	export let small = false;
	/** one narrow line (the compact HUD): planning = a face per player with a tick once they're in; after the reveal =
	 *  the order as step · face · hero · initiative, a TIE tag between tied cards, "you" on yours */
	export let compact = false;
	export let me = '';
	export let acting = 0; // whose card acts (shared: match.ts actingIdx)
	export let canPoint = false; // the host may say who is acting
	export let onPoint: (k: number) => void = () => {};
	export let onRead: (pid: string, hero: string, idx: number) => void = () => {};
	export let onNudge: (pid: string) => void = () => {};
	/** Snorri's active rune this turn, per player (shown on his banner) */
	export let runeAt: Record<string, Rune | null> = {};
	/** Emmitt reversed this turn: lower initiative acts first */
	export let reversed = false;

	const ui = import.meta.glob('$lib/cards/images/*.png', { eager: true, import: 'default' }) as Record<string, string>;
	const ic = (n: string) => Object.entries(ui).find(([k]) => k.endsWith(`/${n}.png`))?.[1] ?? '';
	const cardArt = import.meta.glob('$lib/cards/images/cards/*/*.webp', { eager: true, import: 'default' }) as Record<string, string>;
	const artOf = (hero: string, i: number) => { const c = heroCards(hero)[i]; return c ? Object.entries(cardArt).find(([k]) => k.endsWith(`/cards/${hero}/${backgroundSlug(c)}.webp`))?.[1] ?? '' : ''; };
	const COL: Record<string, string> = { GOLD: '#c9982f', SILVER: '#8d99a8', RED: '#b8322f', BLUE: '#2a64c4', GREEN: '#2b8a43', PURPLE: '#7a46bd' };
	$: ready = dots.filter((d) => d.ok).length;
	function act(e: OrderEntry) {
		const c = heroCards(e.hero)[e.idx] as { primaryAction?: string; primaryValue?: number; color?: string } | undefined;
		const a = (c?.primaryAction ?? '').toLowerCase();
		return { icon: a ? ic(`${a}_${(c?.color ?? '').toLowerCase()}`) : '', value: c?.primaryValue, bonus: a ? bonus(e.pid, a) : 0, label: a };
	}
	function click(k: number, e: OrderEntry) {
		if (canPoint && k !== acting) onPoint(k);
		else if (e.pid === me) e.idx >= 0 && onRead(e.pid, e.hero, e.idx);
		else onNudge(e.pid);
	}
	// a reversed turn (the user, 2026-10-20): the banners keep their usual places — highest initiative on the LEFT — and
	// the tracker runs from the RIGHT instead (the order acts lowest first). `view` = what is drawn, with each card's
	// place in the acting order (`k`) and whether a tie mark sits before it (the pair it joins is the same either way)
	$: view = reversed ? order.map((e, k) => ({ e, k })).reverse().map((v, j, a) => ({ ...v, sep: j > 0, tied: j > 0 && !!a[j - 1].e.tied, tieImg: j > 0 ? a[j - 1].e.tieImg : undefined }))
		: order.map((e, k) => ({ e, k, sep: k > 0, tied: !!e.tied, tieImg: e.tieImg }));
	const tip = (k: number, e: OrderEntry) => (canPoint && k !== acting ? 'Skip to this card' : e.pid === me ? 'Read your card' : 'Nudge — hurry them up');
	const dotTip = (d: { pid?: string; hero?: string }) => (d.pid && d.pid !== me ? `${d.hero ?? ''} — nudge them` : d.hero ?? '');
</script>

{#if compact}
<div class="crow">
	{#if planning}
		{#if countdown}<b class="ct">Revealing</b>
		{:else}
			<b class="ct">{title}</b><span class="csub">{title === 'Planning' ? 'Choose a card' : 'Take your cards'}</span>
			<span class="cfaces">{#each dots as d, i (i)}<button class="cf t-{d.team}" class:ok={d.ok} style="--pc:{d.color ?? '#888'}; {d.portrait ?? ''}" title={dotTip(d)} disabled={!d.pid || d.pid === me} on:click={() => d.pid && onNudge(d.pid)}><i>{d.ok ? '✓' : '…'}</i></button>{/each}</span>
			<em class="ccount">{ready} of {dots.length} {doneWord === 'ready' ? 'in' : doneWord}</em>
		{/if}
	{:else}
		<b class="ct" class:rv={reversed}>{reversed ? '⟲ Reversed' : 'Initiative'}</b>
		{#each view as { e, k, sep, tied, tieImg } (e.pid)}
			{#if sep}{#if tied && (tieImg || tieArt)}<img class="ctie" src={tieImg ?? tieArt} alt="Tie" title="A tie: the coin's holders went first, then it flipped" />{:else}<i class="cchev">{reversed ? '‹' : '›'}</i>{/if}{/if}
			<button class="ce is-{e.team}" class:done={k < acting} class:now={k === acting} on:click={() => click(k, e)} title={tip(k, e)}>
				<span class="cfc" style="--pc:{e.color}; {e.portrait}"></span>
				<span class="ch">{e.heroName}</span>{#if runeAt[e.pid]}<RuneMark rune={runeAt[e.pid]} size={14} on fx={false} />{/if}<b class="ci">{e.idx >= 0 ? e.ini : '–'}</b>{#if e.pid === me}<em class="cyou">you</em>{/if}
			</button>
		{/each}
	{/if}
</div>
{:else}
<div class="orow" class:small>
	{#if planning}
		<div class="status">
			{#if countdown}<b>Revealing</b>
			{:else}<b>{title}</b><span class="sdots">{#each dots as d, i (i)}<button class="sd" title={dotTip(d)} disabled={!d.pid || d.pid === me} on:click={() => d.pid && onNudge(d.pid)}><i class="t-{d.team}" class:ok={d.ok} style={d.color ? `--tc:${d.color}` : ''}></i></button>{/each}</span><em>{ready} of {dots.length} {doneWord}</em>{/if}
		</div>
	{:else}
		{#if reversed}<span class="revtag" title="Time reversed: lower initiative acts first this turn">⟲ Reversed</span>{/if}
		{#each view as { e, k, sep, tied, tieImg } (e.pid)}
			{@const c = heroCards(e.hero)[e.idx]}
			{@const a = act(e)}
			{#if sep}{#if tied}<img class="tiemark" src={tieImg ?? tieArt} alt="Tie" title="A tie: the coin's holders went first, then it flipped" />{:else}<i class="chev" class:rv={reversed}>{reversed ? '‹' : '›'}</i>{/if}{/if}
			<button class="ban is-{e.team}" class:done={k < acting} class:now={k === acting} style="--c:{COL[c?.color ?? ''] ?? '#666'}; --art:url({artOf(e.hero, e.idx)})" on:click={() => click(k, e)} title={tip(k, e)}>
				<span class="bini">{c ? e.ini : '–'}</span>
				{#if runeAt[e.pid]}<span class="brune"><RuneMark rune={runeAt[e.pid]} size={20} on fx={false} /></span>{/if}
				<span class="bbody">
					<span class="bname">{c?.name ?? 'No card'}</span>
					<span class="bline">
						<span class="bwho">{e.heroName}{#if !small}<em class="bpl">{e.player}</em>{/if}</span>
						{#if a.icon}<span class="bact"><img src={a.icon} alt={a.label} />{#if a.value != null}<b>{a.value}</b>{/if}</span>{#if a.bonus}<span class="bplus">+{a.bonus}</span>{/if}{/if}
					</span>
				</span>
				{#if !small}<span class="face" style="--pc:{e.color}; {e.portrait}"></span>{/if}
				{#if k === acting}<span class="btag">Acting</span>{:else if k < acting}<span class="bdone">✓</span>{/if}
			</button>
		{/each}
	{/if}
</div>
{/if}

<style>
	.sd { padding: 3px; margin: -3px; border: 0; background: none; cursor: pointer; display: inline-flex; }
	.sd:disabled, .cf:disabled { cursor: default; }
	button.cf { padding: 0; font: inherit; color: inherit; cursor: pointer; }
	.orow { --brass: #d8b36a; --brass-hi: #f4dfa8; --line: rgba(216, 179, 106, 0.4); display: flex; align-items: center; justify-content: center; gap: 12px; height: 60px; color: #f5f1e8; }
	.orow.small { gap: 8px; }
	.revtag { flex: none; padding: 4px 10px; border-radius: 999px; font-size: 13px; letter-spacing: 0.06em; color: #ffd8f4; background: rgba(58, 12, 50, 0.95); border: 1px solid rgba(224, 64, 192, 0.8); box-shadow: 0 0 10px rgba(224, 64, 192, 0.45); white-space: nowrap; }
	.ct.rv { color: #ffa0e6; }
	.status { display: flex; align-items: center; gap: 16px; height: 40px; padding: 0 24px; border-radius: 999px; pointer-events: auto;
		background: linear-gradient(180deg, rgba(16, 44, 72, 0.97), rgba(6, 21, 38, 0.97)); border: 1px solid var(--line); box-shadow: 0 6px 16px rgba(0, 0, 0, 0.45); font-size: 15px; }
	.status b { font-weight: 400; font-size: 13px; letter-spacing: 0.18em; text-transform: uppercase; color: var(--brass-hi); }
	.status em { font-style: normal; color: #bccbd9; }
	.sdots { display: flex; gap: 6px; }
	.sdots i { width: 12px; height: 12px; border-radius: 50%; border: 1.5px solid var(--tc); box-sizing: border-box; opacity: 0.6; }
	.sdots i:nth-child(n) { box-shadow: 0 0 0 1px rgba(0, 0, 0, 0.45); }
	.sdots i.ok { background: var(--tc); opacity: 1; }
	.t-orange, .is-orange { --tc: #ef7d22; --th: #ffb878; } .t-blue, .is-blue { --tc: #2f7fe6; --th: #9ccbff; }
	.ban { position: relative; display: flex; align-items: center; gap: 12px; height: 60px; width: 240px; padding: 0 10px 0 0; border-radius: 10px; box-sizing: border-box; font: inherit; color: inherit; text-align: left; cursor: pointer; pointer-events: auto;
		background: linear-gradient(90deg, rgba(8, 20, 34, 0.96) 35%, rgba(8, 20, 34, 0.72) 70%, rgba(8, 20, 34, 0.5)), var(--art) center / cover, #081420; border: 1px solid rgba(255, 255, 255, 0.14); border-bottom: 3px solid var(--tc); box-shadow: 0 8px 18px rgba(0, 0, 0, 0.5); }
	.small .ban { width: 184px; gap: 10px; }
	.ban.done { opacity: 0.6; }
	.brune { position: absolute; left: -6px; bottom: -6px; z-index: 2; display: grid; pointer-events: none; }
	.ban.now { box-shadow: 0 0 0 2px var(--brass-hi), 0 8px 20px rgba(0, 0, 0, 0.55); }
	.bini { align-self: stretch; width: 48px; flex: none; display: grid; place-items: center; font-size: 28px; color: #fff; border-radius: 9px 0 0 7px; text-shadow: 0 1px 3px rgba(0, 0, 0, 0.6);
		background: linear-gradient(180deg, color-mix(in srgb, var(--c) 80%, #fff 20%), var(--c) 60%, color-mix(in srgb, var(--c) 70%, #000)); }
	.small .bini { width: 42px; font-size: 24px; }
	.bbody { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 6px; }
	.bname { font-size: 16px; line-height: 1; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
	.small .bname { font-size: 14px; }
	.bline { display: flex; align-items: center; gap: 8px; font-size: 12px; color: #bccbd9; }
	.bwho { color: #fff; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
	.bpl { margin-left: 5px; font-style: normal; font-size: 10px; color: var(--th); }
	.bact { position: relative; flex: none; width: 24px; height: 24px; display: grid; place-items: center; }
	.bact img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: contain; }
	.bact b { position: relative; font-weight: 400; font-size: 13px; color: #fff; text-shadow: 0 0 3px #000, 0 0 3px #000; }
	.bplus { font-size: 13px; color: #fff; }
	.face { flex: none; width: 34px; height: 34px; border-radius: 50%; background-repeat: no-repeat; background-color: #0b101a; box-shadow: 0 0 0 2px var(--tc), 0 0 0 3.5px var(--pc); }
	.btag { position: absolute; left: 50%; bottom: -11px; transform: translateX(-50%); padding: 2px 10px; border-radius: 999px; font-size: 10px; letter-spacing: 0.12em; text-transform: uppercase; color: #1b1204; background: linear-gradient(180deg, var(--brass-hi), var(--brass)); white-space: nowrap; }
	.bdone { position: absolute; right: -6px; top: -7px; width: 20px; height: 20px; border-radius: 50%; display: grid; place-items: center; font-size: 11px; color: #fff; background: #16a34a; }
	.chev { font-style: normal; color: var(--brass-hi); font-size: 20px; }
	.chev.rv { color: #ffa0e6; }
	.tiemark { width: 30px; height: 30px; border-radius: 50%; box-shadow: 0 0 0 2px #0a1a2c, 0 0 0 3px var(--brass); }
	/* the compact line */
	.crow { --brass: #d8b36a; --brass-hi: #f4dfa8; --line: rgba(216, 179, 106, 0.4); width: max-content; max-width: 100%; margin: 0 auto; display: flex; align-items: center; gap: 8px; height: 30px; padding: 0 14px; box-sizing: border-box;
		border-radius: 0 0 14px 14px; color: #f5f1e8; pointer-events: auto; background: linear-gradient(180deg, rgba(16, 44, 72, 0.97), rgba(6, 21, 38, 0.97)); border: 1px solid var(--line); border-top: 0; box-shadow: 0 6px 14px rgba(0, 0, 0, 0.45); white-space: nowrap; }
	.ct { font-weight: 400; font-size: 11px; letter-spacing: 0.2em; text-transform: uppercase; color: var(--brass-hi); }
	.csub { font-size: 11px; color: #bccbd9; }
	.cfaces { display: flex; gap: 6px; }
	.cf { position: relative; width: 20px; height: 20px; border-radius: 50%; background-repeat: no-repeat; background-color: #0b101a; box-shadow: 0 0 0 1.5px var(--tc), 0 0 0 2.5px var(--pc); opacity: 0.6; }
	.cf.ok { opacity: 1; }
	.cf i { position: absolute; right: -5px; bottom: -4px; min-width: 11px; height: 11px; border-radius: 6px; display: grid; place-items: center; font-style: normal; font-size: 7px; line-height: 1; color: #fff; background: #3b4656; box-shadow: 0 0 0 1px #0a1a2c; }
	.cf.ok i { background: #16a34a; }
	.ccount { font-style: normal; font-size: 11px; letter-spacing: 0.06em; text-transform: uppercase; color: #bccbd9; }
	.ce { display: inline-flex; align-items: center; gap: 5px; height: 24px; padding: 0 8px 0 4px; border-radius: 999px; border: 1px solid transparent; background: none; font: inherit; color: inherit; cursor: pointer; }
	.ce.done { opacity: 0.55; }
	.ce.now { border-color: var(--brass-hi); background: rgba(244, 223, 168, 0.12); box-shadow: 0 0 8px rgba(244, 223, 168, 0.35); }
	.cfc { width: 18px; height: 18px; border-radius: 50%; background-repeat: no-repeat; background-color: #0b101a; box-shadow: 0 0 0 1.5px var(--tc), 0 0 0 2.5px var(--pc); }
	.ch { font-size: 12px; color: #fff; }
	.ci { font-weight: 400; font-size: 13px; color: var(--th); }
	.cyou { font-style: normal; font-size: 9px; letter-spacing: 0.1em; text-transform: uppercase; color: var(--brass-hi); }
	.cchev { font-style: normal; color: var(--brass); font-size: 15px; }
	.ctie { width: 18px; height: 18px; border-radius: 50%; box-shadow: 0 0 0 1.5px var(--brass), 0 0 6px rgba(244, 223, 168, 0.5); }
</style>
