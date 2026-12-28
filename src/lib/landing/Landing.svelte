<script lang="ts">
	// The first screen (the user's design, 2026-12: "Cinema doors"). START: one whole picture — the island with the
	// crest over it. A tap: the crest gathers light, then the picture splits into slanted DOORS that slide apart
	// (up / down in turn) onto CINEMA: the games on now, a game filling up, the latest finished games, each with
	// its heroes' paintings as slanted strips behind its card. The doors are cut exactly where Cinema cuts the
	// first item's strips (feed.ts panelCount: a room's SET-UP seats, a replay's players).
	// Motion: transform / opacity only (the glow is a pre-glowed copy fading in); nothing runs once it has settled
	// but the strips' slow drift and the rail's timer bar.
	import { onDestroy, onMount } from 'svelte'
	import { fade } from 'svelte/transition'
	import Icon from '../ui/Icon.svelte'
	import { base } from '$app/paths'
	import { softwareGpu } from '$lib/softGpu'
	import { heroAvatar, heroById, heroSplash, splashFace, HEROES } from '$lib/heroes'
	import { warmSplashes } from '$lib/warmArt'
	import { teamName } from '$lib/teams'
	import { panelCount, stripBox, TEAM_HEX, type FeedItem, type FeedSeat } from './feed'

	export let items: FeedItem[] = []
	export let logo: string
	/** paints the island into a canvas (SeaBackdrop.paintPicture) — the doors carry it */
	export let paint: ((cv: HTMLCanvasElement, w: number, h: number) => Promise<boolean>) | null = null
	/** show the doors first (false = straight onto Cinema, e.g. coming back from the menus) */
	export let gate = true
	export let mobile = false
	export let gm = false
	export let rejoining = ''
	export let onJoin: (code?: string) => void = () => {}
	/** an open game: join it and flip a coin for a team */
	export let onFlip: (code: string) => void = () => {}
	export let onLearn: () => void = () => {}
	export let onMatches: () => void = () => {}
	/** something covers the landing (the Matches window): its moving parts rest */
	export let covered = false
	// no hardware GPU (softGpu.ts): the slow pans of the paintings and the halo's breathing rest — each step of them
	// redraws most of the screen, ~40–70 ms a step painted by the CPU
	const lite = typeof document !== 'undefined' && softwareGpu()
	export let onPlay: () => void = () => {}
	export let onGM: () => void = () => {}
	export let onReplay: (id: string) => void = () => {}
	export let onOpened: () => void = () => {}
	/** the crest in the corner: back at the title screen */
	export let onTitle: () => void = () => {}
	/** false while the games are still loading: no strips or card yet (a refresh used to flash six random heroes first) */
	export let ready = true

	const ROT = 7000
	const GLOW = 1100, OPEN = 1800, STAG = 120
	const TURN = ['I', 'II', 'III', 'IV']
	const SIDES: ('orange' | 'blue')[] = ['orange', 'blue']
	const ZONE = ['the Atlantean beach', 'the centre', 'the Titan beach']
	const reduce = typeof matchMedia !== 'undefined' && matchMedia('(prefers-reduced-motion: reduce)').matches

	let W = 0, H = 0
	let phase: 'closed' | 'glow' | 'open' | 'done' = gate ? 'closed' : 'done'
	let frozenN = 0
	let isle = ''
	let painted = ''
	let timers: ReturnType<typeof setTimeout>[] = []

	// when there's nothing on: six heroes, chosen once
	const quiet: FeedItem = (() => {
		const ids = HEROES.map((h) => h.id).sort(() => Math.random() - 0.5).slice(0, 6)
		return { kind: 'replay', key: 'quiet', code: '', seats: ids.map((h, i) => ({ name: null, hero: h, color: TEAM_HEX[i < 3 ? 'orange' : 'blue'], team: i < 3 ? 'orange' : 'blue' })) }
	})()
	$: list = items.length ? items : [quiet]
	$: isQuiet = !items.length
	$: rooms = items.filter((it) => it.kind !== 'replay').length // games that are on: their own row of bubbles on phones

	// ---- the doors -----------------------------------------------------------------------------------
	$: n = phase === 'closed' ? panelCount(list) : frozenN || panelCount(list)
	$: ang = (mobile ? 3 : 10) * Math.PI / 180
	// the outer strips reach past the screen edges by their slant, so no corner is ever left empty
	$: ext = H ? Math.ceil((H / 2) * Math.tan(ang)) + 6 : 40
	// The doors OPEN on one canvas (2026-12-22, two Android testers' videos): as DOM layers — clip-path strips, then
	// skewed boxes — the phone's GPU drew each sliding door in tiles that lagged, so strips broke into blocks and
	// lost their slant. The canvas is painted by the page, frame by frame: what it shows is what we drew.
	let doorCv: HTMLCanvasElement | null = null
	let doorRaf = 0
	/** the face as it looks when the glow peaks (isle, shade, the gathered light, the lit crest) */
	async function faceShot(w: number, h: number, dpr: number): Promise<HTMLCanvasElement> {
		const cv = document.createElement('canvas')
		cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr)
		const g = cv.getContext('2d')!
		g.scale(dpr, dpr)
		const load = (src: string) => new Promise<HTMLImageElement | null>((res) => {
			if (!src) return res(null)
			const im = new Image(); im.onload = () => res(im); im.onerror = () => res(null); im.src = src
		})
		const [isl, lg] = await Promise.all([load(isle), load(logo)])
		const cx = w / 2, cy = h * 0.46
		// an elliptical radial gradient = a circular one under a scale
		const ell = (rx: number, ry: number, stops: [number, string][]) => {
			g.save(); g.translate(cx, cy); g.scale(1, ry / rx)
			const gr = g.createRadialGradient(0, 0, 0, 0, 0, rx)
			for (const [o, c] of stops) gr.addColorStop(o, c)
			g.fillStyle = gr; g.fillRect(-w * 2, -h * 2 * (rx / ry), w * 4, h * 4 * (rx / ry)); g.restore()
		}
		ell(0.6 * w, 0.6 * h, [[0, '#123456'], [0.55, '#061526'], [1, '#02070e']])
		if (isl) g.drawImage(isl, 0, 0, w, h)
		ell(0.7 * w, 0.7 * h, [[0, 'rgba(2,7,14,0.12)'], [0.7, 'rgba(2,7,14,0.5)'], [1, 'rgba(2,7,14,0.82)']])
		const gw = Math.min(620, w) * 1.15 / 2
		const gl = g.createRadialGradient(cx, cy, 0, cx, cy, gw)
		gl.addColorStop(0, 'rgba(255,236,190,0.75)'); gl.addColorStop(0.35, 'rgba(244,200,110,0.35)'); gl.addColorStop(0.66, 'rgba(244,200,110,0)')
		g.fillStyle = gl; g.fillRect(0, 0, w, h)
		if (lg) {
			const cw = Math.min(380, w * 0.62) * 1.07, ch = cw * (lg.naturalHeight / lg.naturalWidth)
			const x = cx - cw / 2, y = cy - ch / 2
			g.save(); g.shadowColor = 'rgba(0,0,0,0.7)'; g.shadowBlur = 30 * dpr; g.shadowOffsetY = 18 * dpr
			g.drawImage(lg, x, y, cw, ch); g.restore()
			g.save()
			if (typeof (g as { filter?: unknown }).filter === 'string') { g.filter = 'brightness(1.45) drop-shadow(0 0 30px rgba(255,220,150,0.95))'; g.drawImage(lg, x, y, cw, ch) }
			else { g.globalCompositeOperation = 'lighter'; g.globalAlpha = 0.35; g.drawImage(lg, x, y, cw, ch) }
			g.restore()
		}
		return cv
	}
	// cubic-bezier(0.65, 0, 0.3, 1), as the CSS doors had
	function ease(t: number) {
		const x1 = 0.65, x2 = 0.3
		const bx = (u: number) => 3 * x1 * u * (1 - u) ** 2 + 3 * x2 * u * u * (1 - u) + u ** 3
		let lo = 0, hi = 1, u = t
		for (let i = 0; i < 20; i++) { u = (lo + hi) / 2; if (bx(u) < t) lo = u; else hi = u }
		return 3 * u * u * (1 - u) + u ** 3 // y1 = 0, y2 = 1
	}
	let shot: HTMLCanvasElement | null = null
	/** paint the doors at ms since they began to part (0 = shut) */
	function drawDoors(ms: number) {
		const cv = doorCv
		if (!cv || !shot) return
		const dpr = shot.width / W
		if (cv.width !== shot.width || cv.height !== shot.height) { cv.width = shot.width; cv.height = shot.height }
		const g = cv.getContext('2d')!
		g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, cv.width, cv.height)
		g.setTransform(dpr, 0, 0, dpr, 0, 0)
		const off = (H / 2) * Math.tan(ang), w = (W - 4 * (n - 1)) / n
		// the glint across the face for the first 0.52 s
		const sh = ms < 520 ? ms / 520 : -1
		for (let k = 0; k < n; k++) {
			const t = Math.min(1, Math.max(0, (ms - doorDelay(k)) / OPEN))
			// each door slides ALONG its own cut (2026-12-22, the user): the edges run from x + off at the top to x − off at the
			// foot, so going down by dy also shifts it left by dy · tan(ang)
			const dy = (k % 2 ? -1 : 1) * 1.04 * H * ease(t), dx = -dy * Math.tan(ang)
			if (Math.abs(dy) >= H * 1.04 - 0.5) continue
			let x0 = k * (w + 4), x1 = x0 + w
			if (k === 0) x0 = -off - 4; else x0 -= 2.5
			if (k === n - 1) x1 = W + off + 4; else x1 += 2.5
			g.save()
			g.translate(dx, dy)
			g.beginPath(); g.moveTo(x0 + off, 0); g.lineTo(x1 + off, 0); g.lineTo(x1 - off, H); g.lineTo(x0 - off, H); g.closePath(); g.clip()
			// only this door's own strip of the picture (not the whole shot n times: 2026-12-22 speed pass)
			const bx = Math.max(0, x0 - off), bx1 = Math.min(W, x1 + off)
			if (bx1 > bx) g.drawImage(shot, bx * dpr, 0, (bx1 - bx) * dpr, shot.height, bx, 0, bx1 - bx, H)
			if (sh >= 0) {
				const a = sh < 0.3 ? sh / 0.3 : 1 - (sh - 0.3) / 0.7
				const tx = W * (-0.6 + 1.2 * sh)
				const lin = g.createLinearGradient(tx + W * 0.4, H / 2 - W * 0.02, tx + W * 0.6, H / 2 + W * 0.02)
				lin.addColorStop(0, 'rgba(255,236,190,0)'); lin.addColorStop(0.5, `rgba(255,236,190,${0.35 * a})`); lin.addColorStop(1, 'rgba(255,236,190,0)')
				g.fillStyle = lin; g.fillRect(bx, 0, bx1 - bx, H)
			}
			g.restore()
		}
	}
	function runDoors() {
		const t0 = performance.now()
		const step = () => {
			const ms = performance.now() - t0
			drawDoors(ms)
			if (ms < OPEN + STAG * n + 200) doorRaf = requestAnimationFrame(step)
		}
		drawDoors(0)
		doorRaf = requestAnimationFrame(step)
	}
	// the island picture the doors carry: painted at the stage size (repainted when the size settles)
	let paintT: ReturnType<typeof setTimeout> | null = null
	$: if (phase === 'closed' && W && H && paint) schedulePaint(W, H)
	function schedulePaint(w: number, h: number) {
		const k = `${w}x${h}`
		if (k === painted) return
		if (paintT) clearTimeout(paintT)
		paintT = setTimeout(() => void paintIsle(w, h), isle ? 250 : 0)
	}
	async function paintIsle(w: number, h: number) {
		const cv = document.createElement('canvas')
		try {
			if (paint && (await paint(cv, w, h))) { isle = cv.toDataURL('image/jpeg', 0.86); painted = `${w}x${h}` }
		} catch { /* the doors stay plain navy */ }
	}
	/** the corner crest: shut the doors again (the title screen; 2026-12-28, the user). The island is painted first when
	 *  this tab came in with the doors already open, so the title never shows without it. */
	let closing = false
	async function toTitle() {
		if (phase !== 'done' || closing) return
		closing = true
		if (paint && painted !== `${W}x${H}`) await Promise.race([paintIsle(W, H), new Promise((r) => setTimeout(r, 900))])
		closing = false
		timers.forEach(clearTimeout); timers = []
		if (doorRaf) cancelAnimationFrame(doorRaf)
		if (rot) { clearInterval(rot); rot = null }
		shot = null; frozenN = 0; still = true
		phase = 'closed'
		onTitle()
		setTimeout(() => { if (phase === 'closed') cardIn = false }, 300) // under the title once it has faded in
	}

	function open() {
		if (phase !== 'closed') return
		frozenN = panelCount(list)
		c = 0
		if (reduce) { finish(); return }
		phase = 'glow'
		const dpr = Math.min(2, window.devicePixelRatio || 1)
		const shotP = faceShot(W, H, dpr).then((c) => (shot = c)).catch(() => null)
		timers.push(setTimeout(async () => {
			await shotP
			runDoors() // the canvas shows the shut doors before the whole face goes
			phase = 'open'
		}, GLOW))
		timers.push(setTimeout(() => (cardIn = true), GLOW + 1500))
		timers.push(setTimeout(finish, GLOW + OPEN + STAG * n))
	}
	function finish() { phase = 'done'; cardIn = true; restart(); onOpened() }
	const doorDelay = (k: number) => 120 + Math.abs(k - (n - 1) / 2) * STAG

	// ---- cinema --------------------------------------------------------------------------------------
	let c = 0
	let cardIn = !gate
	let rot: ReturnType<typeof setInterval> | null = null
	let still = true // the first set of strips shows without sweeping in (the doors reveal it)
	$: if (c >= list.length) c = 0
	$: shown = list[c] ?? quiet
	function show(i: number) { c = (i + list.length) % list.length; still = false; restart() }
	function restart() {
		if (rot) clearInterval(rot)
		rot = setInterval(() => { if (list.length > 1) { c = (c + 1) % list.length; still = false } }, ROT)
	}
	$: warm(list)
	function warm(l: FeedItem[]) { const ids = [...new Set(l.flatMap((it) => it.seats.map((s) => s.hero).filter(Boolean)))] as string[]; if (ids.length) warmSplashes(ids) }

	function stripIn(_: Element, { k, skip }: { k: number; skip: boolean }) {
		if (skip || reduce) return { duration: 0 }
		const dy = k % 2 ? -100 : 100
		return { duration: 900, delay: k * 90, css: (t: number) => { const e = 1 - Math.pow(1 - t, 3); return `transform: skewX(calc(-1 * var(--sk))) translateY(${(1 - e) * dy}%); opacity: ${Math.min(1, t * 2)}` } }
	}
	function setOut(_n: Element) { return reduce ? { duration: 0 } : { duration: 700, css: (t: number) => `opacity: ${t}` } }

	const names = (it: FeedItem, team: 'orange' | 'blue') => it.seats.filter((s) => s.team === team && s.name).map((s) => s.name).join(' & ')
	const seated = (it: FeedItem) => it.seats.filter((s) => s.name).length
	// a painting is slid (and only if it must, enlarged) so it always fills its slanted panel, with the
	// hero's face as near the panel's middle as the painting allows
	const SPLASH_AR = 1456 / 720 // every splash painting is 1456 × 720
	// the face sits no lower than this share of the height, clear of the game card in the bottom band
	// keep a line on one row: shrink it (CSS zoom, layout and all) until it fits the width its box has
	function fit(node: HTMLElement, _dep?: unknown) {
		const run = () => {
			node.style.zoom = ''
			const box = node.parentElement
			if (!box) return
			const cs = getComputedStyle(box)
			let avail = box.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight)
			// beside others on a row (a phone's slim bubble): what they leave
			if (cs.display.endsWith('flex') && cs.flexDirection === 'row')
				for (const o of box.children) if (o !== node && getComputedStyle(o).display !== 'none' && getComputedStyle(o).position !== 'absolute') avail -= o.getBoundingClientRect().width + (parseFloat(cs.columnGap) || 0)
			const need = Math.max(node.scrollWidth, node.getBoundingClientRect().width)
			if (box.closest('.rail')) avail -= 1.5 // widths are rounded: without a hair to spare the last letter turns into …
			if (avail > 0 && need > avail + 0.5) node.style.zoom = String(Math.max(node.classList.contains('vn') ? Math.min(1, 9 / parseFloat(getComputedStyle(node).fontSize)) : 0.4, Math.floor((avail / need) * 1000) / 1000)) // seat names: 9 px at least, then …
		}
		const ro = typeof ResizeObserver !== 'undefined' ? new ResizeObserver(run) : null
		if (node.parentElement) ro?.observe(node.parentElement)
		queueMicrotask(run)
		document.fonts?.ready.then(run)
		return { update: () => queueMicrotask(run), destroy: () => ro?.disconnect() }
	}
	const faceAt = (fy: number, W: number, H: number) => Math.min(fy, W > H && H <= 520 ? 0.26 : W <= 760 ? 0.32 : 0.42)
	// the painting as the BACKGROUND of a box only as wide as its panel (+ the slant): a full-size <img> per panel made
	// every panel a layer as wide as the painting — on phones six of them, ×2 while panels changed, at 3× pixels
	function artBox(h: string, k: number, count: number, W: number, H: number, ext: number, ang: number) {
		if (!W || !H) return null
		const [fx, fy] = splashFace(h), a = SPLASH_AR
		const w = (W - 4 * (count - 1)) / count, pl = k === 0 ? ext : 0, pr = k === count - 1 ? ext : 0
		const ty = faceAt(fy, W, H) * H
		const slack = Math.max(ty / H, 1 - ty / H) * H * Math.tan(ang) + 8
		const need = w + pl + pr + 2 * slack
		const ih = Math.max(H, need / a, (H - ty) / (1 - fy)), iw = ih * a
		const left = Math.min(-(pl + slack), Math.max(w + pr + slack - iw, w / 2 - fx * iw))
		const sl = Math.ceil(slack), pad = pl + sl
		return { l: -pad, r: -(pr + sl), bx: left + pad, by: ty - fy * ih, h: ih, ox: pad + w / 2, oy: ty }
	}
		function sub(it: FeedItem): string {
		if (it.kind === 'replay') return [it.rounds ? `${it.rounds} rounds` : '', it.stats?.minutes ? `${it.stats.minutes} min` : '', `${it.seats.length / 2} v ${it.seats.length / 2}`, when(it.endedAt)].filter(Boolean).join(' · ')
		if (it.phase === 'lobby') return `${seated(it)} of ${it.seats.length} seated · ${it.seats.length / 2} v ${it.seats.length / 2}`
		if (it.phase === 'draft') return 'Hero select'
		return `Round ${it.round ?? 1}${it.turn ? ' · Turn ' + TURN[it.turn - 1] : ''}${it.lane != null ? ' · battle at ' + ZONE[it.lane] : ''}`
	}
	// a game's day and time, never just a weekday: "Today" / "Yesterday" / "Fri 12 Dec" (+ the year when it isn't this one), and "9:41 pm"
	function day(t?: string | number | null): string {
		if (t == null || t === '') return ''
		const d = new Date(t), now = new Date()
		if (isNaN(d.getTime())) return ''
		const days = Math.floor((new Date(now.toDateString()).getTime() - new Date(d.toDateString()).getTime()) / 86400000)
		if (days === 0) return 'Today'
		if (days === 1) return 'Yesterday'
		return d.toLocaleDateString(undefined, { weekday: 'short', day: 'numeric', month: 'short', ...(d.getFullYear() !== now.getFullYear() ? { year: 'numeric' } : {}) })
	}
	function clock(t?: string | number | null): string {
		if (t == null || t === '') return ''
		const d = new Date(t)
		return isNaN(d.getTime()) ? '' : d.toLocaleTimeString(undefined, { hour: 'numeric', minute: '2-digit' })
	}
	const when = (t?: string | number | null) => [day(t), clock(t)].filter(Boolean).join(', ')
	const DRAFT_NAME: Record<string, string> = { 'all-pick': 'All Pick', 'all-random': 'All Random', 'single-draft': 'Single Draft', 'pick-ban': 'Pick & Ban' }
	// the game as set up, in a few words: map · waves · Life · hero draft · hero complexity
	function ruleBits(r: NonNullable<FeedItem['rules']>): string[] {
		const st = (r.stars ?? []).slice().sort()
		const stars = st.length ? (st.length > 1 && st[st.length - 1] - st[0] === st.length - 1 ? `${st[0]}–${st[st.length - 1]}★ heroes` : `${st.join(' ')}★ heroes`) : ''
		return [r.map ?? '', r.waves ? `${r.waves} waves` : '', r.life ? `${r.life} Life` : '', r.draft ? DRAFT_NAME[r.draft] ?? '' : '', stars].filter(Boolean)
	}
	const tab = (it: FeedItem) => (it.kind === 'mine' ? 'Yours' : it.kind === 'live' ? 'Live' : it.kind === 'open' ? 'Open' : 'Replay')
	// the bubbles' short day: "Today" / "Yesterday" / "Fri 12 Dec", and "12 Dec 2025" (no weekday) for another year
	function shortDay(t?: string | number | null): string {
		if (t == null || t === '') return ''
		const d = new Date(t)
		return !isNaN(d.getTime()) && d.getFullYear() !== new Date().getFullYear() && !/day/.test(day(t)) ? d.toLocaleDateString(undefined, { day: 'numeric', month: 'short', year: 'numeric' }) : day(t)
	}
	const tabName = (it: FeedItem) => (it.kind === 'replay' ? shortDay(it.endedAt) || it.code : it.code)
	// the bubble's second line: when a replay ended / a game began
	function began(t: number) {
		const d = day(t)
		return d === 'Today' ? 'Began ' + clock(t) : (d === 'Yesterday' ? d : new Date(t).toLocaleDateString(undefined, { day: 'numeric', month: 'short' })) + ', ' + clock(t)
	}
	$: tabTime = (it: FeedItem) => (it.kind === 'replay' ? (it.endedAt ? (W <= 760 || H <= 520 ? '' : 'Ended ') + clock(it.endedAt) : '') : it.since ? began(it.since) : it.phase === 'lobby' ? 'Filling up' : '')
	const heroTitle = (s: FeedSeat) => (s.hero ? `${s.name ? s.name + ' · ' : ''}${heroById(s.hero)?.name ?? ''}` : s.name ?? 'Open seat')
	const pipsOf = (n: number, max: number) => Array.from({ length: max }, (_, i) => i < n)

	function onKey(e: KeyboardEvent) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); open() } }
	onMount(() => { if (!gate) restart() })
	onDestroy(() => { timers.forEach(clearTimeout); if (doorRaf) cancelAnimationFrame(doorRaf); if (rot) clearInterval(rot); if (paintT) clearTimeout(paintT) })
</script>

<div class="landing" class:two={rooms > 0 && list.length > rooms} class:mobile class:covered class:lite bind:clientWidth={W} bind:clientHeight={H}>
	<!-- CINEMA: the strips -->
	<div class="strips" class:dim={phase !== 'done' && !cardIn}>
		{#if ready}<div class="fz">{#key shown.key}
			<div class="set" out:setOut>
				{#each shown.seats as s, k (k)}
					{@const b = stripBox(k, shown.seats.length)}
					{@const pl = k === 0 ? ext : 0}
					{@const pr = k === shown.seats.length - 1 ? ext : 0}
					<div class="s" class:empty={!s.hero} class:last={k === shown.seats.length - 1} style:left="calc({b.left} - {pl}px)" style:width="calc({b.width} + {pl + pr}px)" style:--pl="{pl}px" style:--pr="{pr}px" style:--pw="{(W - 4 * (shown.seats.length - 1)) / shown.seats.length}px" style:--c={s.color} style:--tc={TEAM_HEX[s.team]} in:stripIn|global={{ k, skip: still }}>
						{#if s.hero}
							{@const ab = artBox(s.hero, k, shown.seats.length, W, H, ext, ang)}
							{#if ab}<span class="kb"><span class="kz" style:left="{ab.l}px" style:right="{ab.r}px" style:transform-origin="{ab.ox}px {ab.oy}px" style:background-image="url({heroSplash(s.hero)})" style:background-size="auto {ab.h}px" style:background-position="{ab.bx}px {ab.by}px"></span></span>{/if}
							{#if shown.kind === 'replay' && s.name}
								<span class="pcap">
									<b style:color={s.color} use:fit={W}>{s.name}</b>{#if s.also?.length}<small class="also" use:fit={W}>with {s.also.join(' & ')}</small>{/if}<small use:fit={W}>{heroById(s.hero)?.name ?? ''}</small>
								</span>
							{/if}
						{:else}
							<span class="vac" class:many={mobile && shown.seats.length > 6} class:taken={!!s.name} style:--t={TEAM_HEX[s.team]}>
								{#if s.name}
									<span class="vin"><i class="vdot" style:--c={s.color}>{s.name.slice(0, 1)}</i><span class="vn" use:fit={W}>{s.name}</span><span class="vs" use:fit={W}>Seated</span></span>
								{:else}
									<button class="vin sit" on:click={() => onJoin(shown.code)} title="Take a seat on the {teamName(s.team)}"><i class="vplus">+</i><span class="vn" use:fit={W}>{mobile || W / shown.seats.length < 150 ? 'Sit' : 'Take a seat'}</span><span class="vs" use:fit={W}>{teamName(s.team)}</span></button>
								{/if}
							</span>
						{/if}
					</div>
				{/each}
			</div>
		{/key}</div>{/if}
	</div>
	<div class="vig"></div>

	<button class="corner" aria-label="Back to the title screen" on:click={toTitle}><img src={logo} alt="" /></button>
	<button class="gmlink" class:in={cardIn} on:click={onGM}>{gm ? 'GM tools' : 'GM'}</button>

	<!-- the game's card -->
	<div class="cardw" class:in={cardIn && ready}>
		{#key shown.key}
			<div class="cc" class:opn={shown.phase === 'lobby'}>
				{#if isQuiet}
					<span class="k">All quiet</span>
					<div class="ttl small">No games on right now</div>
					<div class="sub" use:fit={W}>Start one and it shows up here for everyone.</div>
				{:else}
					<span class="k {shown.kind}" use:fit={W}><span class="glow"></span>{shown.kind === 'mine' ? (shown.phase === 'lobby' ? 'Your game · filling up' : 'Your game · live') : shown.kind === 'live' ? 'Live' : shown.kind === 'open' ? `${shown.seats.length - seated(shown)} seat${shown.seats.length - seated(shown) === 1 ? '' : 's'} open` : 'Finished'}</span>
					<div class="th" use:fit={W}>
						{#if shown.kind === 'replay'}
							<div class="ttl small">{#if shown.winner}<span class={shown.winner === 'orange' ? 'or' : 'bl'}>{teamName(shown.winner)}</span> won{:else}Game over{/if}</div>
						{:else}
							<div class="ttl">{shown.code}</div>
						{/if}
						{#if shown.kind === 'mine'}<button class="go fill" on:click={() => onJoin(shown.code)}>Rejoin</button>
						{:else if shown.kind === 'live'}<button class="go" on:click={() => onJoin(shown.code)}>Watch</button>
						{:else if shown.kind === 'open' && seated(shown) < shown.seats.length}<button class="go fill flip" on:click={() => onFlip(shown.code)} title="Join this game and let a coin pick your team"><Icon name="coin" /> Flip for a team</button>
						{:else if shown.kind === 'replay' && shown.gameId && shown.replayable}<button class="go" on:click={() => onReplay(shown.gameId ?? '')}>▶ Replay</button>{/if}
					</div>
					{#if shown.kind === 'replay' && shown.reason}<div class="sub" use:fit={W}>{shown.reason}</div>{/if}
					<div class="sub" use:fit={W}>{sub(shown)}</div>
					<div class="teams">
						{#each SIDES as t, i}
							{#if i}<span class="v">v</span>{/if}
							<div>
								<div class="fcs">
									{#each shown.seats.filter((s) => s.team === t) as s}
										{#if s.hero}<i class="fc" title={heroTitle(s)} style:--c={s.color} style:background-image="url({heroAvatar(s.hero)})"></i>
										{:else if s.name}<i class="fc nh" title={s.name} style:--c={s.color}>{s.name.slice(0, 1)}</i>
										{:else}<i class="fc vacf" title="Open seat"></i>{/if}
									{/each}
								</div>
								<div class="tn {t === 'orange' ? 'or' : 'bl'}">{names(shown, t) || teamName(t)}</div>
							</div>
						{/each}
					</div>
					{#if shown.life && shown.lifeMax}
						<div class="life" use:fit={W}>Life
							<span class="pips">{#each pipsOf(shown.life[0], shown.lifeMax) as on}<i class:off={!on} style:--c="var(--or)"></i>{/each}</span>
							<span class="pips">{#each pipsOf(shown.life[1], shown.lifeMax) as on}<i class:off={!on} style:--c="var(--bl)"></i>{/each}</span>
						</div>
					{/if}
					{#if shown.kind === 'replay' && shown.stats}
						{#if shown.stats.totals?.length}
							<div class="totals" use:fit={W}>{#each shown.stats.totals as t}<span class="tt"><small>{t.label}</small><b class="or">{t.v[0]}</b><i>–</i><b class="bl">{t.v[1]}</b></span>{/each}</div>
						{/if}
					{/if}
					{#if shown.rules && shown.kind !== 'replay'}
						<div class="rules" use:fit={W}>{#each ruleBits(shown.rules) as r}<span>{r}</span>{/each}</div>
					{/if}
				{/if}
			</div>
		{/key}
	</div>

	{#if !isQuiet && list.length > 1}
		<div class="rail" class:one={rooms === 1} class:in={cardIn && ready}>
			{#each list as it, i (it.key)}
				<button class:on={i === c} class:room={it.kind !== 'replay'} on:click={() => show(i)}>
					<span class="k {it.kind}">{tab(it)}</span><b use:fit={W + tabName(it)}>{tabName(it)}</b><small class="tt" use:fit={W + tabTime(it)}>{tabTime(it) || '\u00a0'}</small>
					{#if i === c && phase === 'done'}{#key c + ':' + shown.key}<i style:--rot="{ROT}ms"></i>{/key}{/if}
				</button>
			{/each}
		</div>
	{/if}

	<nav class="nav" class:in={cardIn}>
		<button class="main lava" on:click={onPlay}>Play</button>
		<button on:click={onMatches}>Matches</button>
		<button on:click={onLearn}>Learn</button>
		<a href={base + '/heroes'}>Heroes</a>
	</nav>

	{#if rejoining}<div class="rejoin">Rejoining room {rejoining}…</div>{/if}

	<!-- START: the doors -->
	{#if phase !== 'done'}
		<div class="gate" in:fade|global={{ duration: reduce || !cardIn ? 0 : 280 }} class:glowing={phase !== 'closed'} class:opening={phase === 'open'} role="button" tabindex="0" aria-label="Enter Guards of Atlantis II" on:click={open} on:keydown={onKey}>
			<canvas class="doorcv" bind:this={doorCv}></canvas>
			{#if phase === 'closed' || phase === 'glow'}<div class="door whole"><div class="face">{@render face()}</div></div>{/if}
			<div class="hint" class:gone={phase !== 'closed'}><span class="dk">Click</span><span class="ph">Tap</span> the crest</div>
		</div>
	{/if}
</div>

{#snippet face()}
	{#if isle}<img class="isle" src={isle} alt="" />{/if}
	<div class="shade"></div>
	<div class="halo"></div>
	<div class="glw"></div>
	<div class="gc"><img src={logo} alt="" /><img class="lit" src={logo} alt="" /></div>
	<div class="shine"></div>
{/snippet}

<style>
	.landing {
		--or: #ef7d22; --bl: #2f7fe6; --brass: #d8b36a; --brass-hi: #f4dfa8; --ink: #eef2f7; --ink2: #f1e4c4; --ink3: #e2c07a; /* parchment + gold, not grey (2026-12-21, the user: grey blended into the paintings) */
		--live: #f4c96a; --open: #5fd3b0; --hair: rgba(255, 255, 255, 0.1); --line: rgba(216, 179, 106, 0.45);
		--sk: 10deg;
		position: fixed; inset: 0; z-index: 3; overflow: hidden; background: #02070e; color: var(--ink);
		font-family: inherit; text-shadow: 0 1px 2px rgba(0, 0, 0, 0.9), 0 0 8px rgba(0, 0, 0, 0.55);
	}
	.landing.mobile { --sk: 3deg; }
	button { font: inherit; color: inherit; }

	/* strips */
	.strips { position: absolute; inset: 0; }
	.set { position: absolute; inset: 0; }
	.s { position: absolute; top: 0; bottom: 0; overflow: hidden; transform: skewX(calc(-1 * var(--sk))); }
	/* each panel's edges: the TEAM colour outside, the player's own colour as a thin second line inside it */
	.s::after { content: ''; position: absolute; inset: 0; border-left: 4px solid var(--tc); border-right: 4px solid var(--tc); box-shadow: inset 2px 0 0 var(--c), inset -2px 0 0 var(--c); pointer-events: none; }
	/* phones: the panels are narrow, so the edges are hairlines (the art shows) */
	.mobile .s::after { border-left-width: 1.5px; border-right-width: 1.5px; box-shadow: inset 1px 0 0 var(--c), inset -1px 0 0 var(--c); }
	/* the slow push-in: the slant stays on .kb, the zoom runs on .kz — no var() inside the keyframes (iPhone Safari froze
	   the animation when --sk changed after it started, i.e. on portrait phones, where .mobile sets it) */
	.kb { position: absolute; top: 0; bottom: 0; left: var(--pl, 0px); right: var(--pr, 0px); transform: skewX(var(--sk)); }
	.kz { position: absolute; top: 0; bottom: 0; background-repeat: no-repeat; transform: scale(1.12); animation: kb 14s var(--amb-lin, steps(168)) forwards; } /* 12 steps a second: 6 painting-wide layers */
	/* the paintings a little darker (an overlay: a filter on the painting cost a fresh raster every time panels changed) */
	.kb::after { content: ''; position: absolute; top: 0; bottom: 0; left: -50vw; right: -50vw; background: rgba(0, 0, 0, 0.18); pointer-events: none; }
	.fz { position: absolute; inset: 0; animation: fzin 0.6s ease-out; }
	@keyframes fzin { from { opacity: 0; } }
	@keyframes kb { from { transform: scale(1.12); } to { transform: scale(1.02); } }
	/* portrait phones: the strips are narrow, so the same push-in hardly showed — a deeper zoom with a slow rise (1.18 at most:
	   the paintings are only 720 px tall, and 1.4 was soft / pixelly on a phone) */
	.mobile .kz { transform: scale(1.18) translateY(3%); animation: kbm 12s var(--amb-io, steps(144)) forwards; }
	@keyframes kbm { from { transform: scale(1.18) translateY(3%); } to { transform: scale(1.02) translateY(-1%); } }
		.vac { position: absolute; top: 0; bottom: 0; left: calc(-25% - 10vh); right: calc(-25% - 10vh); transform: skewX(var(--sk)); background: radial-gradient(90% 55% at 50% 38%, color-mix(in srgb, var(--t) 30%, transparent), transparent 70%), linear-gradient(180deg, color-mix(in srgb, var(--t) 26%, #061526), #03101e 75%); display: flex; align-items: center; justify-content: center; --pb: 16vh; padding-bottom: var(--pb); padding-left: var(--pl, 0px); padding-right: var(--pr, 0px); }
	.vac.taken { background: radial-gradient(90% 55% at 50% 38%, color-mix(in srgb, var(--t) 42%, transparent), transparent 70%), linear-gradient(180deg, color-mix(in srgb, var(--t) 34%, #061526), #03101e 75%); }
	.vin { display: flex; flex-direction: column; align-items: center; gap: 10px; text-align: center; padding: 0 8px; max-width: calc(var(--pw) - 10px); --sh: calc(var(--pb) / 2 * tan(var(--sk))); transform: translateX(var(--sh)); } /* never wider than its own panel, and moved along its slant so it stays in the middle of it */
	.s.last .vin { max-width: calc(var(--pw) - 10px - var(--sh)); transform: translateX(calc(var(--sh) / 2)); }
	.vdot, .vplus { width: min(clamp(48px, 7vw, 84px), var(--pw) - 16px); aspect-ratio: 1; border-radius: 50%; display: grid; place-items: center; font-style: normal; font-size: clamp(22px, 3vw, 38px); }
	.vdot { background: rgba(4, 13, 24, 0.6); box-shadow: 0 0 0 3px var(--c), 0 0 24px color-mix(in srgb, var(--c) 45%, transparent); color: var(--ink); }
	.vplus { border: 2px dashed rgba(255, 255, 255, 0.3); color: rgba(255, 255, 255, 0.5); animation: pulse 2.4s ease-in-out infinite; }
	.vn { font-size: clamp(14px, 1.6vw, 22px); letter-spacing: 0.08em; color: var(--ink); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; max-width: 100%; }
	.vac:not(.taken) .vn { color: var(--ink2); }
	.vs { font-size: 12px; letter-spacing: 0.14em; text-transform: uppercase; color: var(--ink3); }
	.mobile .vs, .many .vn { display: none; } /* more than 6 seats on a phone: only the discs */
	.many .vdot, .many .vplus { width: 30px; font-size: 15px; } .mobile .vin { padding: 0; }
	.mobile .vac { --pb: 38vh; }
	.mobile .vn { font-size: 12px; letter-spacing: 0.04em; }
	/* the game card sits in the bottom band, under the heroes' faces (they are all in the top half of their paintings) */
	.vig { position: absolute; inset: 0; pointer-events: none; background: linear-gradient(0deg, rgba(2, 7, 14, 0.94), rgba(2, 7, 14, 0.72) 26%, rgba(2, 7, 14, 0.25) 46%, transparent 58%); }

	.corner { position: absolute; left: 34px; top: 26px; width: 110px; z-index: 5; background: none; border: 0; padding: 0; cursor: pointer; border-radius: 14px; }
	.corner:focus-visible { outline: 2px solid #f4dfa8; outline-offset: 4px; }
	@media (hover: hover) { .corner img { transition: transform 0.18s; } .corner:hover img { transform: scale(1.05); } }
	.corner img { width: 100%; display: block; filter: drop-shadow(0 8px 18px rgba(0, 0, 0, 0.6)); }
	.gmlink { position: absolute; right: 30px; top: 26px; z-index: 6; background: none; border: 1px solid var(--hair); border-radius: 999px; padding: 6px 14px; font-size: 13px; color: var(--ink3); cursor: pointer; opacity: 0; transition: opacity 0.6s; }
	@media (hover: hover) { .gmlink:hover { color: var(--brass-hi); border-color: var(--line); } }

	.in { opacity: 1 !important; }
	.cardw, .rail, .nav { opacity: 0; transition: opacity 0.7s; }
	.cardw { position: absolute; left: 34px; bottom: 104px; width: min(520px, calc(100% - 68px)); z-index: 5; }
	.cc { animation: cin 0.8s cubic-bezier(0.2, 0.8, 0.2, 1); }
	@keyframes cin { from { opacity: 0; transform: translateX(-30px); } }
	.k { font-size: 12px; letter-spacing: 0.16em; text-transform: uppercase; color: var(--ink3); display: inline-flex; align-items: center; gap: 8px; }
	.k.mine, .k.live { color: var(--live); }
	.k.open { color: var(--open); }
	.k .glow { width: 8px; height: 8px; border-radius: 50%; background: currentColor; box-shadow: 0 0 10px currentColor; animation: pulse 2s ease-in-out infinite; }
	.k.replay .glow { display: none; }
	@keyframes pulse { 50% { opacity: 0.35; } }
	.ttl { font-size: clamp(46px, 6vw, 76px); line-height: 0.95; margin: 8px 0 6px; letter-spacing: 0.04em; }
	.ttl.small { font-size: clamp(32px, 4vw, 50px); line-height: 1.05; }
	.sub { font-size: 15px; color: var(--ink2); }
	/* every line of the game info stays one row: `fit` shrinks it (zoom) to the width it has */
	.sub, .th, .teams, .totals, .rules, .k, .tn, .life, .vs, .go, .gmlink, .nav, .rail button, .pcap b, .pcap small { white-space: nowrap; }
	.th, .rules, .totals { flex-wrap: nowrap !important; }
	.th > *, .rules > *, .totals > * { flex-shrink: 0; }
	/* the teams row keeps its faces whole; only a team's names shorten (…) when there's no room */
	.teams > div { min-width: 0; flex: 0 1 auto; } .teams .v { flex-shrink: 0; } .fcs { flex-wrap: nowrap; }
	.tn { overflow: hidden; text-overflow: ellipsis; }
	/* past the smallest size `fit` allows, a line ends in … rather than spilling over */
	.sub, .pcap b, .pcap small { max-width: 100%; overflow: hidden; text-overflow: ellipsis; }
	.or { color: var(--or); } .bl { color: var(--bl); }
	.teams { display: flex; align-items: center; gap: 14px; margin-top: 18px; flex-wrap: nowrap; }
	.fcs { display: flex; gap: 6px; }
	.fc { width: 38px; height: 38px; border-radius: 50%; display: inline-grid; place-items: center; background: #0b1a2c center / cover; box-shadow: 0 0 0 2px var(--c); font-style: normal; font-size: 16px; color: var(--ink2); }
	.fc.vacf { box-shadow: none; border: 1.5px dashed rgba(255, 255, 255, 0.28); background: none; }
	.v { color: var(--ink3); }
	.tn { font-size: 14px; margin-top: 6px; }
	.life { margin-top: 12px; font-size: 15px; color: var(--ink2); display: flex; gap: 10px; align-items: center; }
	.pips { display: inline-flex; gap: 3px; }
	.pips i { width: 7px; height: 9px; border-radius: 2px; background: var(--c); }
	.pips i.off { background: rgba(255, 255, 255, 0.14); }
	.th { display: flex; align-items: center; gap: 10px 18px; flex-wrap: wrap; margin: 8px 0 6px; }
	.th .ttl { margin: 0; }
	.rules { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 12px; }
	.rules span { font-size: 12px; letter-spacing: 0.05em; color: var(--ink2); border: 1px solid var(--hair); background: rgba(4, 13, 24, 0.55); border-radius: 999px; padding: 4px 10px; }
	.pcap { position: absolute; top: 17vh; left: var(--pl, 0px); right: var(--pr, 0px); transform: skewX(var(--sk)); display: flex; flex-direction: column; align-items: center; gap: 4px; text-align: center; pointer-events: none; text-shadow: 0 2px 6px #000, 0 0 2px #000; }
	.pcap b { font-weight: 400; font-size: clamp(15px, 1.6vw, 22px); letter-spacing: 0.06em; }
	.pcap small { font-size: 11px; letter-spacing: 0.16em; text-transform: uppercase; color: var(--ink2); }
	.pcap small.also { font-size: 12px; letter-spacing: 0.02em; text-transform: none; font-style: italic; opacity: 0.85; }
	.totals { display: flex; flex-wrap: wrap; gap: 6px 18px; margin-top: 10px; }
	.tt { display: inline-flex; align-items: baseline; gap: 6px; font-size: 20px; }
	.tt small { font-size: 11px; letter-spacing: 0.14em; text-transform: uppercase; color: var(--ink3); margin-right: 2px; }
	.tt b { font-weight: 400; } .tt i { font-style: normal; color: var(--ink3); }
	/* the last panel slants off the right edge: its label ends at the screen edge (the slant moves it right by (50vh − top) × tan) */
	.s.last .pcap { right: calc(var(--pr, 0px) + 33vh * tan(var(--sk))); }
	.mobile .s.last .pcap { right: calc(var(--pr, 0px) + 37vh * tan(var(--sk))); }
	.mobile .pcap { top: 13vh; } .mobile .pcap small { display: none; } .mobile .pcap small.also { display: block; font-size: 10px; } .mobile .pcap b { font-size: 12px; }
	.mobile .tt { font-size: 17px; }
	button.vin { background: none; border: 0; color: inherit; font: inherit; cursor: pointer; }
	button.vin:focus-visible .vplus { border-color: var(--brass-hi); color: var(--brass-hi); }
	@media (hover: hover) { button.vin:hover .vplus { border-color: var(--brass-hi); color: var(--brass-hi); } button.vin:hover .vn { color: var(--brass-hi); } }
	.go { border: 1px solid var(--line); background: rgba(4, 13, 24, 0.6); color: var(--brass-hi); border-radius: 999px; padding: 10px 20px; font-size: 16px; cursor: pointer; }
	.go.flip { display: inline-flex; align-items: center; gap: 8px; }
	.go.flip :global(svg) { width: 18px; height: 18px; fill: none; stroke: currentColor; stroke-width: 2; }
	.go.fill { background: var(--brass-hi); color: #1a1408; border-color: var(--brass-hi); }
	@media (hover: hover) { .go:hover { filter: brightness(1.08); } }

	.rail { position: absolute; left: 430px; right: 34px; bottom: 30px; z-index: 6; display: flex; justify-content: flex-end; gap: 10px; pointer-events: none; }
	.rail button { pointer-events: auto; position: relative; flex: 0 1 130px; min-width: 0; padding: 10px 12px 12px; text-align: left; border: 1px solid var(--hair); border-radius: 12px; background: rgba(4, 13, 24, 0.82); cursor: pointer; overflow: hidden; }
	.rail button .k { display: block; flex-shrink: 0; font-size: 10px; }
	.rail button b { font-weight: 400; font-size: 17px; letter-spacing: 0.06em; display: block; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
	.rail button .tt { display: block; font-size: 11px; letter-spacing: 0.04em; color: var(--ink2); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; margin-top: 2px; }
	.rail button.on { border-color: var(--line); }
	.rail button i { position: absolute; left: 0; bottom: 0; height: 2px; width: 100%; background: var(--brass-hi); transform-origin: left; transform: scaleX(0); animation: bar var(--rot) linear forwards; }
	@keyframes bar { to { transform: scaleX(1); } }
	.nav { position: absolute; left: 34px; bottom: 30px; z-index: 6; display: flex; gap: 22px; align-items: center; }
	.nav button, .nav a { background: none; border: 0; padding: 4px 0; font-size: 17px; color: var(--ink2); cursor: pointer; text-decoration: none; }
	.nav .main { padding: 11px 38px; border-radius: 999px; font-size: 21px; color: #fff; box-shadow: 0 6px 22px rgba(0, 0, 0, 0.45); text-shadow: 0 1px 3px rgba(0, 0, 0, 0.55); margin-right: 8px; }
	@media (hover: hover) { .nav .main:hover { color: #fff; } .nav button:hover, .nav a:hover { color: var(--ink); } }
	.rejoin { position: absolute; left: 50%; top: 22px; transform: translateX(-50%); z-index: 40; padding: 8px 16px; border-radius: 999px; background: rgba(4, 13, 24, 0.92); border: 1px solid var(--line); color: var(--brass-hi); font-size: 14px; }

	/* the doors */
	.gate { position: absolute; inset: 0; z-index: 30; cursor: pointer; outline: none; touch-action: manipulation; -webkit-tap-highlight-color: transparent; }
	.door { position: absolute; inset: 0; }
	.doorcv { position: absolute; inset: 0; width: 100%; height: 100%; pointer-events: none; }
	.face { position: absolute; inset: 0; overflow: hidden; background: radial-gradient(60% 60% at 50% 46%, #123456 0%, #061526 55%, #02070e 100%); }
	.isle { position: absolute; inset: 0; width: 100%; height: 100%; max-width: none; object-fit: cover; }
	.shade { position: absolute; inset: 0; background: radial-gradient(70% 70% at 50% 46%, rgba(2, 7, 14, 0.12), rgba(2, 7, 14, 0.5) 70%, rgba(2, 7, 14, 0.82)); }
	.halo, .glw, .gc { position: absolute; left: 50%; top: 46%; transform: translate(-50%, -50%); }
	.halo { width: min(560px, 90vw); aspect-ratio: 1; border-radius: 50%; background: radial-gradient(circle, rgba(244, 223, 168, 0.22), transparent 62%); animation: breathe 4s var(--amb-io, steps(48, jump-none)) infinite; }
	@keyframes breathe { 50% { opacity: 0.45; } }
	.glw { width: min(620px, 100vw); aspect-ratio: 1; border-radius: 50%; background: radial-gradient(circle, rgba(255, 236, 190, 0.75), rgba(244, 200, 110, 0.35) 35%, transparent 66%); opacity: 0; }
	.gc { width: min(380px, 62vw); }
	.gc img { display: block; width: 100%; filter: drop-shadow(0 18px 30px rgba(0, 0, 0, 0.7)); }
	.gc .lit { position: absolute; inset: 0; opacity: 0; filter: brightness(1.45) drop-shadow(0 0 30px rgba(255, 220, 150, 0.95)); }
	.shine { position: absolute; inset: 0; background: linear-gradient(100deg, transparent 40%, rgba(255, 236, 190, 0.35) 50%, transparent 60%); opacity: 0; transform: translateX(-60%); }
	.hint { position: absolute; left: 0; right: 0; top: calc(46% + min(190px, 31vw) + 10px); text-align: center; font-size: 15px; letter-spacing: 0.3em; text-transform: uppercase; color: var(--brass-hi); text-shadow: 0 2px 8px #000; animation: blink 2.2s ease-in-out infinite; transition: opacity 0.25s; pointer-events: none; }
	.hint.gone { opacity: 0; animation: none; }
	.hint .ph { display: none; }
	@keyframes blink { 50% { opacity: 0.3; } }
	@media (hover: hover) { .gate:hover .gc .lit { opacity: 0.25; transition: opacity 0.3s; } }

	/* 1 · the crest gathers light (every copy at once, so the doors carry the same glow) */
	.glowing .halo { animation: none; opacity: 0; transition: opacity 0.4s; }
	.glowing .glw { animation: gather 1.1s ease-in forwards; }
	.glowing .gc { animation: swell 1.1s ease-in forwards; }
	.glowing .gc .lit { animation: lit 1.1s ease-in forwards; }
	@keyframes gather { from { opacity: 0; transform: translate(-50%, -50%) scale(0.6); } 55% { opacity: 0.7; } to { opacity: 1; transform: translate(-50%, -50%) scale(1.15); } }
	@keyframes swell { to { transform: translate(-50%, -50%) scale(1.07); } }
	@keyframes lit { to { opacity: 1; } }
	/* 2 · a glint runs across, the doors part (the middle ones first) */
	/* (the doors part on the canvas, .doorcv — drawDoors) */

	/* tablets: the bubbles get their own line between the card and the menu */
	@media (min-width: 761px) and (max-width: 1299px) and (min-height: 521px) {
		.vac { --pb: 30vh; }
		.rail { left: 34px; bottom: 96px; justify-content: flex-start; }
		.rail button { flex-basis: 150px; }
		.cardw { bottom: 190px; }
		.opn .teams { display: none; } /* the seats above say who is in */
	}
	@media (max-width: 760px), (max-height: 520px) and (orientation: landscape) {
		.corner { left: 16px; top: 14px; width: 84px; }
		.gmlink { right: 14px; top: 16px; }
		.cardw { left: 18px; right: 18px; width: auto; top: auto; bottom: calc(196px + env(safe-area-inset-bottom, 0px)); transform: none; }
		.ttl { font-size: 46px; }
		.fc { width: 32px; height: 32px; }
		.teams { gap: 10px; }
		.rail { left: 12px; right: 12px; bottom: calc(114px + env(safe-area-inset-bottom, 0px)); display: grid; grid-template-columns: repeat(6, minmax(0, 1fr)); gap: 6px; }
		/* phones: the last three games share one row; the games that are on are slim, on a row above it */
		.rail button { grid-column: span 2; padding: 7px 9px 9px; }
		.rail button b { font-size: 15px; letter-spacing: 0.03em; }
		.rail button.room { grid-column: span 3; display: flex; align-items: baseline; gap: 7px; padding: 7px 10px 8px; }
		.rail.one button.room { grid-column: span 6; }
		.rail button.room .tt { display: none; } /* its card says it */
		.opn .teams { display: none; } /* the seats above say who is in */
		.two .cardw { bottom: calc(238px + env(safe-area-inset-bottom, 0px)); }
		.nav { left: 16px; right: 16px; bottom: calc(16px + env(safe-area-inset-bottom, 0px)); flex-wrap: wrap; justify-content: center; gap: 10px 34px; }
		.nav .main { flex-basis: 100%; margin-right: 0; padding: 11px 0; font-size: 19px; }
		.nav button, .nav a { font-size: 15px; }
		.hint .dk { display: none; }
		.hint .ph { display: inline; }
	}
	@media (max-width: 760px) and (max-height: 600px) and (orientation: portrait) { .mobile .vac { --pb: 50vh; } }
	@media (max-height: 520px) and (orientation: landscape) {
		/* a phone on its side: a short card in the bottom band (no team names or Life), the faces sit higher (artBox) */
		.cardw { left: 24px; right: auto; width: min(400px, 46vw); top: auto; bottom: calc(68px + env(safe-area-inset-bottom, 0px)); transform: none; }
		.cardw .tn, .cardw .life, .cardw .rules, .cardw .sub + .sub { display: none; }
		.cardw .teams { margin: 6px 0; }
		.ttl { font-size: 38px; }
		.vs { display: none; }
		.vac, .mobile .vac { --pb: 34vh; }
		.rail button b { font-size: 13px; }
		.rail { left: auto; right: 16px; bottom: 54px; width: min(350px, calc(54vw - 48px)); }
		.two .cardw { bottom: calc(68px + env(safe-area-inset-bottom, 0px)); }
		.nav { justify-content: flex-start; gap: 22px; }
		.nav .main { flex-basis: auto; padding: 8px 28px; font-size: 17px; }
	}
	.covered .kz, .covered .halo, .covered .k .glow, .covered .vplus { animation-play-state: paused; }
	.lite .kz, .lite .halo { animation: none; }
	@media (prefers-reduced-motion: reduce) {
		.kz, .halo, .hint, .k .glow { animation: none; }
	}
</style>
