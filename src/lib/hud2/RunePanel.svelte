<script lang="ts">
	// Snorri's rune panel: the four runes in a row under I–IV. While he may inscribe (his silver acting, or the host
	// fixing them) drag a rune onto another slot and the two trade places, or tap one and then the other — the action
	// ring then confirms "Inscribe". With his ultimate, on his own turn, a row of the three inactive runes picks Rune Mastery's second
	// rune for this turn (acts at once; tap it again to clear). variant: drawer = the
	// desktop's: inside the dash, in the item bubbles' place beside his rune button (2027-01-01, the user's pick of three;
	// a panel anywhere over the board covered cards or looked lost) — while he can't inscribe, a tap on an inactive rune
	// there IS Rune Mastery's pick; sheet = the phone's, above the raised hand, modal = the host's window from the lobby.
	import { RUNES, RUNE_NAME, type Rune } from '$lib/heropower'
	import RuneMark from './RuneMark.svelte'

	export let runes: Rune[] | null = null
	export let draft: Rune[] = [...RUNES]
	export let turnIdx = 0
	export let canEdit = false
	export let canSecond = false
	export let second: Rune | null = null
	export let fx = true
	export let title = 'Inscribe the Runes'
	export let variant: 'drawer' | 'sheet' | 'modal' = 'sheet'
	export let onSecond: (r: Rune | null) => void = () => {}
	export let onClose: () => void = () => {}
	/** out of the way for now (the phone, while a card is read large) */
	export let hidden = false
	export let handUp = 200
	export let land = false

	const ROMAN = ['I', 'II', 'III', 'IV']
	let pick: number | null = null
	$: shown = canEdit ? draft : runes
	$: if (!canEdit) pick = null
	$: if (!canEdit) drag = null
	function swap(a: number, b: number) { const d = [...draft]; [d[a], d[b]] = [d[b], d[a]]; draft = d }
	function tap(i: number) {
		if (pick2) { const r = runes![i]; if (r && r !== active) onSecond(second === r ? null : r); return }
		if (!canEdit || Date.now() < quiet) return
		if (pick == null) { pick = i; return }
		if (pick !== i) swap(pick, i)
		pick = null
	}
	// dragging: the rune follows the pointer, the slot under it lights, letting go swaps the two
	let drag: { i: number; id: number; x: number; y: number; dx: number; dy: number; on: boolean } | null = null
	let over: number | null = null, quiet = 0
	let box: HTMLElement
	/** the slot whose cell the pointer is in, else the nearest within a cell's reach */
	function slotAt(x: number, y: number) {
		let best: number | null = null, bd = Infinity
		box.querySelectorAll<HTMLElement>('.cell').forEach((c, i) => { const r = c.getBoundingClientRect(), d = Math.hypot(x - r.left - r.width / 2, y - r.top - r.height / 2); if (d < bd && d < Math.max(r.width, r.height)) { bd = d; best = i } })
		return best
	}
	function down(e: PointerEvent, i: number) {
		if (!canEdit || e.button > 0 || drag) return
		drag = { i, id: e.pointerId, x: e.clientX, y: e.clientY, dx: 0, dy: 0, on: false }
		try { (e.currentTarget as HTMLElement).setPointerCapture(e.pointerId) } catch { /* fine */ }
	}
	function move(e: PointerEvent) {
		if (!drag || e.pointerId !== drag.id) return
		const dx = e.clientX - drag.x, dy = e.clientY - drag.y
		if (!drag.on && Math.hypot(dx, dy) < 6) return
		if (!drag.on) pick = null
		const z = variant === 'sheet' ? 1 : parseFloat(getComputedStyle(box).getPropertyValue('--uis')) || 1
		drag = { ...drag, dx: dx / z, dy: dy / z, on: true }
		const t = slotAt(e.clientX, e.clientY); over = t === drag.i ? null : t
	}
	function up(e: PointerEvent) {
		if (!drag || e.pointerId !== drag.id) return
		if (drag.on) { quiet = Date.now() + 80; if (over != null) swap(drag.i, over) }
		drag = null; over = null
	}
	const drop = () => { drag = null; over = null }
	/** hang the panel where it lives: the drawer in the dash, the sheet on the game's root */
	function onRoot(node: HTMLElement) {
		const home = variant === 'modal' ? null : variant === 'drawer' ? node.closest('.mydash')?.querySelector('.dstat') : node.closest('.gamewrap')
		home?.appendChild(node)
		return { destroy() { if (home) node.remove() } }
	}
	$: active = runes?.[turnIdx] ?? null
	$: inactive = runes ? runes.filter((r) => r !== active) : []
	$: big = variant === 'drawer' ? 40 : 46
	/** the drawer, when the runes themselves are the second-rune buttons */
	$: pick2 = variant === 'drawer' && !canEdit && canSecond && !!runes
</script>

<div class="rp {variant}" class:edit={canEdit} class:vio={pick2} class:land class:away={hidden} style="--hu:{handUp}px;" bind:this={box} use:onRoot role="dialog" tabindex="-1" aria-label={title} on:click|stopPropagation on:keydown={(e) => { if (variant === 'modal') { e.stopPropagation(); if (e.key === 'Escape') onClose() } }}>
	{#if variant !== 'drawer'}<div class="rh"><b>{title}</b><button class="rx" on:click={onClose} aria-label="Close">✕</button></div>{/if}
	<div class="row">
		{#each [0, 1, 2, 3] as i (i)}
			{@const r = shown?.[i] ?? null}
			<button class="cell" class:now={i === turnIdx} class:pick={pick === i} class:edit={canEdit} class:over={over === i} class:held={drag?.on && drag.i === i} class:two={pick2 && r !== active} disabled={!canEdit && !(pick2 && r !== active)} title={r ? `${ROMAN[i]} · ${RUNE_NAME[r]}` : ROMAN[i]}
				on:click={() => tap(i)} on:pointerdown={(e) => down(e, i)} on:pointermove={move} on:pointerup={up} on:pointercancel={drop}>
				<small>{ROMAN[i]}</small>
				<span class="mk" style={drag?.on && drag.i === i ? `transform: translate(${drag.dx}px, ${drag.dy}px) scale(1.12)` : ''}><RuneMark rune={r} size={big} on={!canEdit && !!r && i === turnIdx} second={!canEdit && !!r && r === second} {fx} /></span>
				<em>{r ? RUNE_NAME[r] : '—'}</em>
			</button>
		{/each}
	</div>
	{#if canSecond && runes && variant !== 'drawer'}
		<div class="sec">
			<span class="sl">Second rune</span>
			{#each inactive as r (r)}
				<button class="chip" title={RUNE_NAME[r]} class:on={second === r} on:click={() => onSecond(second === r ? null : r)}><RuneMark rune={r} size={18} second={second === r} fx={false} /><span>{RUNE_NAME[r]}</span></button>
			{/each}
		</div>
	{/if}
</div>

<style>
	.rp { --brass: #d8b36a; --brass-hi: #f4dfa8; pointer-events: auto; z-index: 30; width: 300px; box-sizing: border-box; padding: 10px 12px 12px; border-radius: 14px; color: #f2ecdf; text-align: left;
		background: linear-gradient(180deg, rgba(16, 40, 66, 0.99), rgba(6, 19, 34, 0.99)); border: 1px solid rgba(216, 179, 106, 0.45); box-shadow: 0 14px 34px rgba(0, 0, 0, 0.6); }
	.rp.edit { user-select: none; -webkit-user-select: none; }
	.rp.away { display: none; }
	/* the drawer: a lit compartment of the dash — ice while he may inscribe, violet while he may pick a second rune */
	.rp.drawer { --dc: rgba(216, 179, 106, 0.4); position: absolute; left: 0; top: 50%; z-index: 4; width: 198px; height: 68px; margin-top: -34px; padding: 0 5px; display: flex; align-items: center; border: 0; border-radius: 12px;
		background: linear-gradient(180deg, rgba(127, 208, 255, 0.1), rgba(4, 14, 26, 0.35)); box-shadow: inset 0 0 0 1px var(--dc); animation: rpd 0.24s 0.08s ease-out both; }
	.rp.drawer.edit { --dc: rgba(127, 208, 255, 0.65); } .rp.drawer.vio { --dc: rgba(185, 138, 240, 0.7); }
	@keyframes rpd { from { opacity: 0; transform: translateX(-16px); } to { opacity: 1; transform: none; } }
	.drawer .row { flex: 1; gap: 2px; }
	.drawer .cell { gap: 4px; padding: 3px 0 4px; background: none; border-radius: 9px; }
	.drawer .cell.edit { border-color: transparent; }
	.drawer .cell.over { border-color: var(--brass-hi); background: rgba(216, 179, 106, 0.2); }
	.drawer .cell.held { border-color: rgba(244, 223, 168, 0.5); }
	.drawer .cell.pick { border: 1px dashed var(--brass-hi); }
	.drawer .cell small { font-size: 10px; }
	.drawer .cell em { display: none; }
	.drawer .cell.two { cursor: pointer; }
	.drawer .cell.two:hover { border-color: rgba(185, 138, 240, 0.7); }
	.rp.sheet { position: fixed; z-index: 32; left: 8px; right: 8px; width: auto; bottom: calc(var(--hu) + 8px + env(safe-area-inset-bottom, 0px)); }
	.rp.sheet.land { left: calc(var(--lw, 0px) + 6px); right: calc(var(--rw, 0px) + 6px); bottom: calc(var(--hu) + 6px); padding: 6px 10px 8px; }
	.sheet.land .rh { margin-bottom: 3px; }
	.sheet.land .cell { padding: 4px 0; gap: 2px; }
	.sheet.land .sec { grid-template-columns: auto repeat(3, minmax(0, 1fr)); margin-top: 5px; padding-top: 5px; }
	.sheet.land .sec .sl { grid-column: auto; }
	.rp.modal { width: 340px; max-width: calc(100vw - 16px); }
	.rh { display: flex; align-items: center; gap: 8px; margin-bottom: 8px; }
	.rh b { flex: 1; font-size: 15px; font-weight: normal; color: var(--brass-hi); letter-spacing: 0.02em; }
	.rx { width: 24px; height: 24px; border-radius: 50%; border: 1px solid rgba(255, 255, 255, 0.18); background: rgba(0, 0, 0, 0.25); color: #c9d4df; font-size: 11px; cursor: pointer; }
	.row { display: grid; grid-template-columns: repeat(4, 1fr); gap: 6px; }
	.cell { position: relative; display: flex; flex-direction: column; align-items: center; gap: 4px; padding: 6px 0 5px; border-radius: 10px; border: 1px solid transparent; background: rgba(0, 0, 0, 0.18); color: inherit; cursor: default; }
	.cell.edit { cursor: grab; touch-action: none; border-color: rgba(216, 179, 106, 0.2); }
	.cell.edit:hover { border-color: rgba(216, 179, 106, 0.5); }
	.cell.now small { color: var(--brass-hi); }
	.cell.pick { border: 1.5px dashed var(--brass-hi); background: rgba(216, 179, 106, 0.12); }
	.cell:disabled { opacity: 1; }
	.cell small { font-size: 11px; line-height: 1; color: #8a9fb3; letter-spacing: 0.08em; }
	.cell em { font-style: normal; font-size: 11px; line-height: 1; color: #c9d4df; }
	.cell.edit :global(.rm img) { opacity: 1; filter: none; }
	.cell.over { border-color: var(--brass-hi); background: rgba(216, 179, 106, 0.2); }
	.cell.held { cursor: grabbing; border-style: dashed; border-color: rgba(244, 223, 168, 0.5); }
	.mk { position: relative; display: grid; pointer-events: none; }
	.cell.held .mk { z-index: 2; }
	.sec { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); align-items: center; gap: 6px; margin-top: 10px; padding-top: 9px; border-top: 1px solid rgba(216, 179, 106, 0.22); }
	.sec .sl { grid-column: 1 / -1; }
	.sec .chip { min-width: 0; justify-content: center; white-space: nowrap; overflow: hidden; }
	.sl { font-size: 11px; color: #b98af0; letter-spacing: 0.04em; margin-right: 2px; }
	.chip { display: inline-flex; align-items: center; gap: 5px; height: 26px; padding: 0 9px 0 4px; border-radius: 13px; border: 1px solid rgba(185, 138, 240, 0.35); background: rgba(0, 0, 0, 0.25); color: #e6dcf5; font-size: 12px; cursor: pointer; }
	.chip.on { border-color: #b98af0; background: rgba(122, 70, 189, 0.35); color: #fff; }
</style>
