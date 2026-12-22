// "Back" = one page back (the user's rule, 2026-10-16): the ← buttons on the GM / learn pages step back through this
// tab's history when it came from inside the app; opened cold (a link, a bookmark) they go to the home screen they
// belong to — `/?at=adminhub | menu` reopens that screen; 'landing' = the landing page.
import { goto, afterNavigate, onNavigate } from '$app/navigation'
import { base } from '$app/paths'
import { gmActive } from './role'

let inApp = false
let moved = false
/** call once in the root layout: after the first in-app navigation, Back can use the browser's history */
export const trackNav = () => {
	afterNavigate(({ from }) => { if (from) inApp = true })
	onNavigate(() => { moved = true })
}
/** True when the home page was reached by moving inside the app (or by the browser's Back / Forward), false on a
 *  fresh load or a reload — then a screen kept in the history entry (the menu, the GM tools) is NOT reopened: a reload
 *  (the auto-reload after a deploy too) always starts on the landing (2026-12-22, the user). */
export function cameBack(): boolean {
	if (moved) return true
	try { return (performance.getEntriesByType('navigation')[0] as PerformanceNavigationTiming | undefined)?.type === 'back_forward' } catch { return false }
}

export type HomeAt = 'adminhub' | 'menu' | 'landing'
export function goBack(home?: HomeAt) {
	if (inApp && history.length > 1) { history.back(); return }
	const at = home ?? (gmActive() ? 'adminhub' : 'landing')
	void goto(at === 'landing' ? `${base}/` : `${base}/?at=${at}`)
}
