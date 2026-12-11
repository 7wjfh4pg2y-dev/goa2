# GoA2 — Guards of Atlantis II (digital, for friends)

A digital multiplayer Guards of Atlantis II (lobby → teams → hero draft → board). Personal use.
Live at **https://goa2digital.pages.dev/** (Cloudflare Pages). The old github.io address only redirects there.

## Notes are split (2026-12-11, the user: keep context small)
- This file = the core rules only. **Keep it under ~8 KB.** Put new feature notes in **`NOTES.md`** (same branch), never here.
- `NOTES.md` = the full history and every feature's details (≈320 KB). **Never read it whole** — `grep -n` it for the feature / file / component you are touching and read just those lines. Its sections: Git / deploy history · Layout rules · Architecture (+page modes, match.ts sync, host role, draft, maps) · Reconnection · Team names · Game recorder + Hall of Records + awards + reports + legacy + aliases · Map editor · Aesthetic · Gotchas · 2.0 overhaul (island board, layers, pieces, labs) · Performance rules · Pre-game UI · In-game UI 2.0 (desktop Helm, phone) · Segment 8/9 HUD 2.0 (wheel, ring, deck, compact HUD, ties) · Status (tokens, defeats, active turns, 4★ heroes: Ignatia, Snorri, Takahide, Emmitt, NebKher, Razzle, Gydion; autocards; heroes page + openings; learn/tutorial; rethemes ink / doodle; replay; forfeit; sprites).
- **Parked:** sprite work (`tools/sprites/`, /studio, Brogan's style) — don't pick it up unless asked. 1–3★ card automation (`autocards.ts`) is on hold.

## Working agreement
- **Cost matters.** Sonnet for routine work; Opus only for gnarly logic.
- Don't screenshot-verify unless asked: build + `npm run check` + tests, then the user eyeballs the live site. Playwright only for tricky layout work or on request.
- Batch changes; keep replies tight; commit + push each logical change. Don't open PRs.

## Privacy (the repo is PUBLIC)
- Never put a real name, email, nickname or password in the repo (code, tests, comments, notes, commits). Made-up names only (Zara, Priya, Mo, Sam, Avery, Harper, Quinn).
- Commits authored `Claude <noreply@anthropic.com>` (check `git config user.email`). Real players' names live only in Supabase.
- The admin password is never written anywhere (`src/lib/role.ts` holds only a SHA-256).

## Stack
- SvelteKit 2 (**Svelte 5, legacy `$:` syntax — not runes**) + Vite, TypeScript. No Tailwind utilities (only `@tailwind base`); scoped Svelte CSS.
- `adapter-static`, `prerender = true` — every route must be prerenderable. Use `base` from `$app/paths`.
- Realtime + presence: Supabase (anon key public). The sandbox can't reach Supabase or pages.dev — the user tests live.
- Tests: vitest (`*.test.ts`, node env). Mock `./supabase` with an in-memory channel bus (see `match.lobby.test.ts`).

## Commands / git / deploy
- App code lives on **`release`**; this branch (`claude/stats-of-atlantis-replica-hg5nv2`, the default) holds only notes + workflows (deploy redirect, Supabase keep-alive). Work on release in a worktree / checkout.
- `npm run build` (= vitest + vite build) must pass before commit; `npm run check` — ignore the one pre-existing `vite.config.ts` error, add no new ones.
- **Deploy = push `release`** (Cloudflare Pages rebuilds in ~1–2 min). Push with `git push -u origin <branch>`, retry with backoff.
- Commit trailer = the Co-Authored-By + Claude-Session lines from the system reminder. (Never put a model id anywhere else in the repo.)
- Open tabs reload onto a new deploy except during a lobby / draft / game (`src/lib/busy.ts`), so fixes can ship mid-game.

## Layout rules (every screen, desktop / tablet / phone)
- Nothing grows or shrinks because something appeared: transient messages are toasts; errors / hints get fixed slots.
- When content doesn't fit, MAKE ROOM (resize, keep proportions) — never a scrollbar by default.
- Phones fit on one page from 360×640 up (`clamp(min, N dvh, max)`). Desktop = one UI scale from a 1440×900 design (`layout.ts` `uiScale`, `zoom: var(--uis)`). Sideways phones (h ≤ 520) get the landscape layout. Anything pinned to a phone's bottom adds `env(safe-area-inset-bottom)`.

## Map of the code
- `src/routes/+page.svelte` — the whole pre-game flow (landing → menu → create/join → lobby → draft → game).
- `src/lib/match.ts` — shared state over one Supabase channel: full-snapshot LWW by `rev`, throttled broadcasts / presence, sticky host (`hostEpoch`), host hand-over, card requests (`CardReq`, host-applied, reliable outbox). Engine rules: `cardstate.ts`, `battle.ts`, `tokens.ts`, `effects.ts`, `heropower.ts` (4★), `gydion.ts`.
- `src/lib/GameView.svelte` + `CardLayer.svelte` — the game; HUD 2.0 parts in `src/lib/hud2/`; board in `src/lib/board/` (`BoardCanvas`, `hexgeo.ts`).
- `HeroDraft.svelte`, `heroes.ts`, `maps.ts`, `recorder.ts`, `league.ts` (Hall), `/stats`, `/heroes`, `/editor`, `/learn`, `/replay`, `/rooms`, `/names`, `/cards`.
- Players see orange = **Atlanteans**, blue = **Titans**; code stays `'orange' | 'blue'`. All wording via `src/lib/teams.ts`.

## Look
- "The Tide": navy glass, brass hairlines / primary buttons, copper Atlanteans `#ef7d22` vs ice Titans `#2f7fe6`. Selected = brass (never blue). Ready = green, danger = red. Theme in `src/lib/ui/tide.css` (scoped `.tide`; never put `.tide` on `.gamewrap` / `.helm`).
- One font: Modesto Poster (exceptions: Bangers for Razzle's comic bursts; the Hall's Alegreya Sans / Cinzel).
- Every new visual effect gets its own switch in the wheel's Effects bubble (`boardPrefs`, per player, default on).

## Hard-won rules (details in NOTES.md → Gotchas / Performance)
- Svelte legacy `$:` only tracks vars referenced directly. Object props re-trigger on every parent render — gate heavy work by content.
- Animate only `transform` / `opacity` on HTML-level elements. No `backdrop-filter`, no animated filter / box-shadow / size / stroke-dashoffset, no rAF loops for ambient motion, never two animations of one property on one element.
- Card faces are painted once and shared (`cards/render.ts`); no `{#key}` around a Card.
- Don't lazy-load GameView with a plain dynamic `import()` (chunk order crash).
- `tide.css` / `hall.css` own generic class names (`.team`, `.seat`, `.chip`, `.tag`, `.card` …) — pick distinct names in components that live under them.
- No card is ever lost: `repairCards` runs on every card action.
