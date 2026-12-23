<script lang="ts">
	import '../app.postcss';
	import '$lib/ui/tide.css';
	import { onMount } from 'svelte';
	import { browser } from '$app/environment';
	import { updated } from '$app/stores';
	import { trackNav } from '$lib/nav';
	import { inPlay } from '$lib/busy';
	import { startAmbientClock } from '$lib/ambient';
	import { softwareGpu } from '$lib/softGpu';

	trackNav();

	// When SvelteKit detects a new deploy (via version polling), reload so players
	// always run the latest build — no manual hard refresh / cache clearing. Never in the middle of a lobby, hero
	// select or game (a fix pushed during a live game used to reload every table at once): those tabs wait until
	// the player is back on the menus, or press Update · Reload in the ☰ Game lobby.
	if (browser && softwareGpu()) document.documentElement.classList.add('softgpu');
	$: if (browser && $updated && !$inPlay) location.reload();

	// Also check the moment the tab regains focus, so returning picks up a deploy fast.
	onMount(() => {
		const check = () => { if (document.visibilityState === 'visible') updated.check(); };
		document.addEventListener('visibilitychange', check);
		window.addEventListener('focus', check);
		// no graphics card: the ambient loops step together, 12 frames a second (lib/ambient.ts); otherwise they run smooth
		const stopClock = softwareGpu() ? startAmbientClock() : () => {};
		return () => {
			stopClock();
			document.removeEventListener('visibilitychange', check);
			window.removeEventListener('focus', check);
		};
	});
</script>

<!-- Global backdrop, fixed behind every page -->
<div class="app-bg" aria-hidden="true"></div>

<slot />

<style>
	.app-bg {
		position: fixed;
		inset: 0;
		z-index: -1;
		/* Deep water (the Tide theme): the pre-game screens put the live island and sea on top of this;
		   the editor and the lab pages just get the calm navy. */
		background: radial-gradient(120% 90% at 50% 40%, #0e4f80 0%, #08304f 45%, #06182a 100%);
		background-color: #06182a;
	}
</style>
