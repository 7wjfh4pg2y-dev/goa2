// A tap (or click) on a small symbol shows what it means in a floating tip, instead of passing the tap on (on the
// Matches cards a tap anywhere else flips the card). Phones have no hover, so a `title` alone never showed there.
// One tip at a time; it closes on the next tap anywhere, a scroll, Esc, or after a few seconds.
/** a piece of a line; `c` = its colour (e.g. a player's name in their team colour) */
export type Seg = { t: string; c?: string }
export type Tip = { title: string | Seg[]; text?: string | Seg[] }

function fill(el: HTMLElement, v: string | Seg[]) {
	if (typeof v === 'string') { el.textContent = v; return }
	for (const g of v) { const sp = document.createElement('i'); sp.textContent = g.t; if (g.c) sp.style.color = g.c; el.appendChild(sp) }
}

let box: HTMLDivElement | null = null
let owner: HTMLElement | null = null
let timer: ReturnType<typeof setTimeout> | null = null

function close() {
	box?.remove(); box = null; owner = null
	if (timer) { clearTimeout(timer); timer = null }
	removeEventListener('pointerdown', outside, true)
	removeEventListener('scroll', close, true)
	removeEventListener('keydown', esc, true)
	removeEventListener('resize', close)
}
function outside(e: Event) { if (owner && e.target instanceof Node && owner.contains(e.target)) return; close() }
function esc(e: KeyboardEvent) { if (e.key === 'Escape') { e.stopPropagation(); close() } }

function open(node: HTMLElement, tip: Tip) {
	close()
	const b = document.createElement('div')
	b.className = 'taptip'
	b.setAttribute('role', 'tooltip')
	const h = document.createElement('b'); fill(h, tip.title); b.appendChild(h)
	if (tip.text && tip.text.length) { const p = document.createElement('span'); fill(p, tip.text); b.appendChild(p) }
	document.body.appendChild(b)
	const r = node.getBoundingClientRect(), w = b.offsetWidth, ht = b.offsetHeight, m = 8
	const x = Math.max(m, Math.min(innerWidth - w - m, r.left + r.width / 2 - w / 2))
	const above = r.top - ht - 8 >= m
	b.style.left = `${x}px`
	b.style.top = `${above ? r.top - ht - 8 : Math.min(innerHeight - ht - m, r.bottom + 8)}px`
	b.classList.add(above ? 'up' : 'dn')
	box = b; owner = node
	timer = setTimeout(close, 5000)
	addEventListener('pointerdown', outside, true)
	addEventListener('scroll', close, true)
	addEventListener('keydown', esc, true)
	addEventListener('resize', close)
}

export function tapTip(node: HTMLElement, tip: Tip) {
	let cur = tip
	const click = (e: Event) => {
		e.stopPropagation(); e.preventDefault()
		if (owner === node && (e as PointerEvent).pointerType !== 'mouse') close(); else if (owner !== node) open(node, cur)
	}
	const key = (e: KeyboardEvent) => { if (e.key === 'Enter' || e.key === ' ') click(e) }
	// a mouse gets the same tip on hover (and loses it on leaving)
	const enter = (e: PointerEvent) => { if (e.pointerType === 'mouse' && owner !== node) open(node, cur) }
	const leave = (e: PointerEvent) => { if (e.pointerType === 'mouse' && owner === node) close() }
	node.addEventListener('click', click)
	node.addEventListener('keydown', key)
	node.addEventListener('pointerenter', enter)
	node.addEventListener('pointerleave', leave)
	node.tabIndex = 0
	return {
		update(t: Tip) { cur = t },
		destroy() { node.removeEventListener('click', click); node.removeEventListener('keydown', key); node.removeEventListener('pointerenter', enter); node.removeEventListener('pointerleave', leave); if (owner === node) close() }
	}
}
