<script lang="ts">
	// GAME REPLAY (GMs; ?game=<goa2_games id>[&step=n]) — since 2026-12 the game's own screen plays the record back
	// (ReplayPlayer: GameView as a watcher + a playback bar). Games recorded before the board was kept (12 Oct 2026)
	// have nothing to show on the board: they get a short note pointing at their report.
	import { onMount } from 'svelte';
	import { base } from '$app/paths';
	import { goBack } from '$lib/nav';
	import { role } from '$lib/role';
	import { supabase } from '$lib/supabase';
	import ReplayPlayer from '$lib/ReplayPlayer.svelte';
	import { watchOf, type Watch } from '$lib/replayWatch';
	import { availableMaps, setPublished } from '$lib/maps';
	import { loadPublished } from '$lib/mapstore';

	let phase: 'loading' | 'locked' | 'missing' | 'old' | 'nomap' | 'error' | 'ready' = 'loading';
	let err = '';
	let w: Watch | null = null;
	let start = 0;

	onMount(async () => {
		if ($role !== 'admin') { phase = 'locked'; return; }
		const q = new URLSearchParams(location.search);
		const id = q.get('game');
		if (!id) { phase = 'missing'; return; }
		try {
			const [{ data, error }, pub] = await Promise.all([
				supabase.from('goa2_games').select('id,room,started_at,ended_at,winner,reason,rounds,data').eq('id', id).single(),
				loadPublished().catch(() => null)
			]);
			if (error || !data) { phase = 'missing'; err = error?.message ?? ''; return; }
			if (pub?.status === 'ready') setPublished(pub.maps);
			const mapId = String(data.data?.mapId ?? '');
			const map = availableMaps().find((m) => m.id === mapId)?.data ?? availableMaps().find((m) => m.label.toLowerCase() === 'forgotten island')?.data ?? null;
			if (!map) { phase = 'nomap'; err = mapId; return; }
			w = watchOf(data, map);
			if (!w) { phase = 'old'; return; }
			const k = Number(q.get('step'));
			start = Number.isFinite(k) && k > 0 ? Math.min(k - 1, w.rp.steps.length - 1) : 0;
			phase = 'ready';
		} catch (e) { phase = 'error'; err = String(e); }
	});
	const leave = () => goBack('adminhub');
</script>

<svelte:head><title>Replay · GoA2</title></svelte:head>

{#if phase === 'ready' && w}
	<ReplayPlayer {w} {start} onLeave={leave} />
{:else}
	<div class="rpmsg">
		<section class="panel">
			{#if phase === 'loading'}<h2>Loading the game…</h2>
			{:else if phase === 'locked'}<h2>GMs only</h2><p>Sign in as a GM to watch replays.</p>
			{:else if phase === 'missing'}<h2>Game not found</h2><p>Open a replay from the Hall of Records → Matches.{err ? ` (${err})` : ''}</p>
			{:else if phase === 'old'}<h2>No board for this game</h2><p>It was recorded before 12 October, when the board started being saved after every card. Its match report and play-by-play are in the Hall's Reports tab.</p>
			{:else if phase === 'nomap'}<h2>Map not found</h2><p>This game was played on a map that isn't bundled or published ({err}).</p>
			{:else}<h2>Couldn't load the game</h2><p>{err}</p>{/if}
			{#if phase !== 'loading'}<div class="row"><button class="btn" on:click={leave}>← Back</button><a class="btn" href={base + '/'}>Home</a></div>{/if}
		</section>
	</div>
{/if}

<style>
	.rpmsg { position: fixed; inset: 0; display: grid; place-items: center; padding: 16px; background: radial-gradient(120% 90% at 50% 40%, #0e2a46, #050d18); }
	.panel { width: min(480px, 100%); text-align: center; padding: 28px 26px; border-radius: 18px; border: 1px solid rgba(216, 179, 106, 0.38); background: linear-gradient(180deg, rgba(14, 40, 66, 0.95), rgba(6, 21, 38, 0.97)); color: #f5f1e8; box-shadow: 0 14px 40px rgba(0, 0, 0, 0.5); }
	h2 { margin: 0 0 10px; font-weight: 400; font-size: 26px; color: #f4dfa8; letter-spacing: 0.03em; }
	p { margin: 0; color: #aab6c6; font-size: 15px; line-height: 1.45; }
	.row { display: flex; gap: 10px; justify-content: center; margin-top: 20px; }
	.btn { font: inherit; font-size: 15px; padding: 9px 18px; border-radius: 999px; border: 1px solid rgba(216, 179, 106, 0.5); background: rgba(4, 13, 24, 0.6); color: #f4dfa8; cursor: pointer; text-decoration: none; }
</style>
