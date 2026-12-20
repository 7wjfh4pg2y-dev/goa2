<script lang="ts">
	// A hero's upgrade path, tiny: one fork per colour (red, blue, green). Tier I sits at the foot of the LEFT lane (it is
	// where the main path starts); Tier II and Tier III light the LEFT lane on the main path (the 1-of-2 card: it upgrades the colour's starting ability)
	// or the RIGHT lane on the alt path (2-of-2: a different ability). A violet star once the ultimate is on.
	import type { Tree } from './build';
	export let tree: Tree | null = null;
	/** the height in px (the width follows) */
	export let h = 18;
	const COLS = ['RED', 'BLUE', 'GREEN'] as const;
	$: tip = tree
		? COLS.map((c) => `${c[0] + c.slice(1).toLowerCase()}: Tier ${'I'.repeat(tree![c])}${tree!.path[c][0] ? ` (${tree!.path[c].filter(Boolean).join(' → ')} path)` : ''}`).join(' · ') + (tree.ult ? ' · Ultimate' : '')
		: '';
</script>

{#if tree}
	<span class="mt" class:ult={tree.ult} style:--h="{h}px" title={tip} aria-label={tip}>
		{#each COLS as c (c)}
			<span class="fork {c}">
				{#each [1, 0] as k (k)}
					{@const lit = tree.path[c][k]}
					<i class:on={lit === 'main'}></i><i class:on={lit === 'alt'}></i>
				{/each}
				<i class="on t1"></i><i class="gap"></i>
			</span>
		{/each}
	</span>
{/if}

<style>
	.mt { display: inline-flex; gap: calc(var(--h) * 0.14); height: var(--h); position: relative; vertical-align: middle; }
	.fork { display: grid; grid-template-columns: 1fr 1fr; grid-template-rows: 1fr 1fr 1fr; gap: 1px; width: calc(var(--h) * 0.5); }
	.fork i { border-radius: 1px; background: rgba(255, 255, 255, 0.1); }
	.RED i.on { background: #ff6a5c; } .BLUE i.on { background: #5c9dff; } .GREEN i.on { background: #56d175; }
	.fork .gap { background: none; }
	.ult::after { content: '★'; position: absolute; top: calc(var(--h) * -0.4); right: calc(var(--h) * -0.35); font-size: calc(var(--h) * 0.5); color: #c58cff; text-shadow: 0 0 4px #000; }
</style>
