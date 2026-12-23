// One clock for the ambient loops (2026-12-22 speed pass) — ONLY on browsers without a graphics card (html.softgpu);
// everywhere else the loops run smooth and this is never started (2026-12-23: at 12 a second they looked choppy).
//
// The browser's compositor only redraws when an animated value changes. A smooth looping animation changes every
// frame (60 a second), and on a PC without GPU compositing each redraw of the game screen costs milliseconds — the
// battle zone's pulse alone kept a whole core busy. So the ambient loops (zone pulse, minion rims, beam, clouds, lava
// buttons, the landing's slow pans) are written as `steps()` with exactly 1/12 s per step. Each loop alone then
// changes 12 times a second; but loops that started at different moments would still change in DIFFERENT frames, so
// here every stepped CSS animation has its start snapped onto one shared 1/12 s grid as it begins. Together they then
// change in the same 12 frames a second. Smooth (non-stepped) animations are left alone.

export const AMBIENT_TICK = 1000 / 12;

function stepped(a: Animation): boolean {
	const eff = a.effect as KeyframeEffect | null;
	if (!eff || typeof eff.getKeyframes !== 'function') return false;
	try {
		return eff.getKeyframes().some((k) => typeof k.easing === 'string' && k.easing.startsWith('steps'));
	} catch {
		return false;
	}
}

/** snap one animation's start onto the shared grid (no-op for smooth ones, or ones not started yet) */
export function snapAnimation(a: Animation) {
	const st = a.startTime;
	if (st === null || st === undefined || !stepped(a)) return;
	const n = Number(st);
	const snapped = Math.round(n / AMBIENT_TICK) * AMBIENT_TICK;
	if (Math.abs(snapped - n) > 0.5) a.startTime = snapped;
}

/** start snapping every stepped CSS animation in the page as it begins; returns a stop function */
export function startAmbientClock(): () => void {
	if (typeof document === 'undefined' || typeof document.getAnimations !== 'function') return () => {};
	const seen = new WeakSet<Animation>();
	const onStart = (e: Event) => {
		const ev = e as AnimationEvent;
		const el = ev.target as Element | null;
		if (!el || typeof el.getAnimations !== 'function') return;
		// a pseudo-element's animation (::before / ::after) is listed with its element's subtree
		for (const a of el.getAnimations({ subtree: !!ev.pseudoElement })) {
			if (seen.has(a)) continue;
			const name = (a as CSSAnimation).animationName;
			if (name !== undefined && name !== ev.animationName) continue;
			seen.add(a);
			snapAnimation(a);
		}
	};
	document.addEventListener('animationstart', onStart, true);
	// whatever is already running when the clock starts
	for (const a of document.getAnimations()) snapAnimation(a);
	return () => document.removeEventListener('animationstart', onStart, true);
}
