<script lang="ts">
	// Where one game's time went, opened from the back of its Matches card: three looks to choose from (work in progress). Numbers: src/lib/timing.ts. The window
	// never changes size: a round fills the same slots as the whole game.
	import { onMount } from 'svelte'
	import { fade } from 'svelte/transition'
	import { supabase } from '$lib/supabase'
	import { timingOf } from '$lib/timing'
	import Slices from './time/Slices.svelte'
	import Comb from './time/Comb.svelte'
	import Dial from './time/Dial.svelte'

	export let id: string
	export let title = ''
	export let onClose: () => void
	/** games handed in (the local preview page); otherwise this one is read from goa2_games */
	export let rows: { id: string; ended_at?: string; data?: Record<string, unknown> }[] | null = null

	type Row = Parameters<typeof timingOf>[0]
	let row: Row | null = null
	let state: 'load' | 'ready' | 'none' | 'error' = 'load'
	let round: number | null = null
	let closeBtn: HTMLButtonElement

	const LOOKS = [{ id: 'a', name: 'Heroes' }, { id: 'b', name: 'Hexes' }, { id: 'c', name: 'Clock' }]
	let look = 'a'
	try { look = sessionStorage.getItem('goa2-time-look') ?? 'a' } catch { /* none kept */ }
	function setLook(v: string) { look = v; round = null; try { sessionStorage.setItem('goa2-time-look', v) } catch { /* fine */ } }

	onMount(() => {
		closeBtn?.focus()
		void (async () => {
			try {
				if (rows) row = rows.find((r) => r.id === id) ?? null
				else {
					const { data, error } = await supabase.from('goa2_games').select('ended_at,players:data->players,final:data->final,shots:data->shots').eq('id', id).single()
					if (error || !data) { state = 'error'; return }
					const r = data as unknown as { ended_at: string; players: unknown; final: unknown; shots: unknown }
					row = { ended_at: r.ended_at, data: { players: r.players, final: r.final, shots: r.shots } }
				}
				state = row && timingOf(row) ? 'ready' : 'none'
			} catch { state = 'error' }
		})()
	})

	$: whole = row ? timingOf(row) : null
	$: t = row ? timingOf(row, round) : null
	$: rounds = (whole?.rounds ?? []).filter((r) => r.ms >= 1000)
	function onKey(e: KeyboardEvent) {
		if (e.key === 'Escape') onClose()
		else if ((e.key === 'ArrowRight' || e.key === 'ArrowLeft') && rounds.length) {
			// whole game → round 1 → … → the last → whole game
			const list = [null, ...rounds.map((r) => r.r)], k = list.indexOf(round) + (e.key === 'ArrowRight' ? 1 : -1)
			round = list[(k + list.length) % list.length]
		}
	}
</script>

<svelte:window on:keydown={onKey} />

<div class="scrim" role="presentation" transition:fade={{ duration: 140 }} on:click|self={onClose}>
	<div class="tw" role="dialog" aria-modal="true" aria-label="Time breakdown, {title}">
		<header>
			<div class="lk">{#each LOOKS as l (l.id)}<button class:on={look === l.id} on:click={() => setLook(l.id)}>{l.name}</button>{/each}</div>
			<small>{title}</small>
			<button class="x" bind:this={closeBtn} aria-label="Close" on:click={onClose}>✕</button>
		</header>
		<div class="body">
			{#if state !== 'ready' || !t || !whole}
				<p class="msg">{state === 'load' ? 'Loading the game…' : state === 'none' ? 'This game was recorded before turn times were kept.' : 'Couldn’t load this game. Close this and try again.'}</p>
			{:else if look === 'a'}<Slices {whole} {t} {rounds} bind:round />
			{:else if look === 'b'}<Comb {whole} {rounds} />
			{:else}<Dial {whole} {t} {rounds} bind:round />{/if}
		</div>
	</div>
</div>

<style>
	.scrim { --hair: rgba(216, 179, 106, 0.22); --line: rgba(216, 179, 106, 0.6); --hi: #f4dfa8; --ink: #f7f2e6; --ink2: #c3cbd6; --orl: #ff9a45; --bll: #6fb0ff;
		position: fixed; inset: 0; z-index: 60; display: grid; grid-template-columns: minmax(0, 1fr); grid-template-rows: minmax(0, 1fr); place-items: center; padding: 14px; background: rgba(2, 7, 14, 0.82); color: var(--ink); }
	.tw { width: min(940px, 100%); height: min(660px, 100%); display: grid; grid-template-columns: minmax(0, 1fr); grid-template-rows: auto minmax(0, 1fr); border: 1px solid var(--line); border-radius: 18px; background: radial-gradient(110% 80% at 50% 30%, #12304f, #0a1829 60%, #060f1c); box-shadow: 0 24px 60px rgba(0, 0, 0, 0.7); overflow: hidden; }
	header { display: flex; align-items: center; gap: 14px; padding: 9px 12px; }
	header small { flex: 1; min-width: 0; font-size: 14px; color: var(--ink2); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
	.lk { display: flex; border: 1px solid var(--hair); border-radius: 999px; overflow: hidden; flex: none; }
	.lk button { border: 0; background: none; color: var(--ink2); font: inherit; font-size: 14px; padding: 6px 13px; min-height: 34px; cursor: pointer; }
	.lk button.on { background: linear-gradient(180deg, #f4dfa8, #c9a052); color: #1b1407; }
	.x { flex: none; width: 38px; height: 38px; border-radius: 50%; border: 1px solid var(--hair); background: rgba(4, 13, 24, 0.6); color: var(--ink2); font-size: 16px; cursor: pointer; }
	.body { min-height: 0; min-width: 0; container: tbody / size; }
	.msg { padding: 60px 10px; margin: 0; text-align: center; color: var(--ink2); }
	@media (max-width: 760px), (orientation: landscape) and (max-height: 520px) {
		.scrim { padding: 0; }
		.tw { width: 100%; height: 100%; border: 0; border-radius: 0; padding: env(safe-area-inset-top, 0px) env(safe-area-inset-right, 0px) env(safe-area-inset-bottom, 0px) env(safe-area-inset-left, 0px); }
		header { padding: 7px 10px; gap: 9px; } header small { font-size: 12px; } .lk button { padding: 5px 10px; font-size: 13px; }
	}
	@media (orientation: landscape) and (max-height: 520px) { header { padding: 3px 10px; } .x { width: 32px; height: 32px; } .lk button { min-height: 28px; padding: 2px 12px; } }
</style>
