<script lang="ts">
	// A team's forfeit vote, seen only by that team. A teammate who hasn't answered gets the big prompt (Forfeit /
	// Keep fighting); whoever has said yes gets a small bar under the top bar with the tally and a way to call it off.
	// Every member must agree; one 'Keep fighting' ends the vote. The other team never sees any of it.
	export let asker = '';
	export let members: { id: string; name: string; color: string; yes: boolean }[] = [];
	export let voted = false;
	export let mobile = false;
	export let onVote: (yes: boolean) => void = () => {};
	$: agreed = members.filter((m) => m.yes).length;
</script>

{#if !voted}
	<div class="ffs" class:mob={mobile} role="dialog" aria-modal="true" aria-label="Forfeit vote">
		<div class="ffc">
			<div class="kick">Forfeit vote</div>
			<h3><b>{asker}</b> wants to forfeit</h3>
			<p>Everyone on your team must agree. Then the other team wins.</p>
			<div class="who">
				{#each members as m (m.id)}<span class="m" class:yes={m.yes} style="--pc:{m.color}"><i></i>{m.name}{#if m.yes}<em>✓</em>{/if}</span>{/each}
			</div>
			<div class="btns">
				<button class="keep" on:click={() => onVote(false)}>Keep fighting</button>
				<button class="ff" on:click={() => onVote(true)}>Forfeit</button>
			</div>
		</div>
	</div>
{:else}
	<div class="ffbar" class:mob={mobile}>
		<span>Forfeit vote · <b>{agreed} / {members.length}</b> agreed</span>
		<button on:click={() => onVote(false)}>Call off</button>
	</div>
{/if}

<style>
	.ffs { position: fixed; inset: 0; z-index: 66; display: grid; place-items: center; background: rgba(5, 8, 14, .62); padding: 16px; box-sizing: border-box; }
	.ffc { width: min(420px, 100%); box-sizing: border-box; padding: 18px 20px 16px; border-radius: 16px; text-align: center; color: #f3e8d2;
		background: linear-gradient(180deg, rgba(70, 20, 20, .97), rgba(14, 18, 28, .98) 60%); border: 2px solid #b4493c; box-shadow: 0 16px 40px rgba(0, 0, 0, .6); }
	.kick { font-size: 11px; letter-spacing: .22em; text-transform: uppercase; color: #e6a59a; }
	h3 { margin: 6px 0 4px; font-size: 22px; font-weight: normal; line-height: 1.2; }
	h3 b { font-weight: normal; color: #fff; }
	p { margin: 0 0 12px; font-size: 13px; color: #c9cfd8; }
	.who { display: flex; flex-wrap: wrap; justify-content: center; gap: 6px; margin-bottom: 14px; }
	.m { display: inline-flex; align-items: center; gap: 6px; padding: 4px 10px; border-radius: 999px; font-size: 13px; background: rgba(255, 255, 255, .06); border: 1px solid rgba(255, 255, 255, .12); color: #aab3c0; }
	.m i { width: 9px; height: 9px; border-radius: 50%; background: var(--pc); }
	.m.yes { color: #fff; border-color: #c45a4c; background: rgba(196, 90, 76, .22); }
	.m em { font-style: normal; color: #ff9d8e; }
	.btns { display: flex; gap: 10px; }
	.btns button { flex: 1; height: 42px; border-radius: 12px; font: inherit; font-size: 15px; cursor: pointer; }
	.keep { color: #2a1c06; border: 1px solid #f9ebc6; background: linear-gradient(180deg, #f6e2ad, #d8b36a 50%, #b98e42); }
	.ff { color: #fff; border: 1px solid #ffb4a8; background: linear-gradient(180deg, #e5484d, #8f1d1d); }
	.ffbar { position: fixed; top: calc(72px * var(--uis, 1)); left: 50%; transform: translateX(-50%); z-index: 66; display: flex; align-items: center; gap: 10px;
		padding: 6px 8px 6px 14px; border-radius: 999px; font-size: 14px; color: #f3e8d2; white-space: nowrap; background: rgba(40, 14, 14, .94); border: 1px solid #b4493c; box-shadow: 0 6px 18px rgba(0, 0, 0, .5); }
	.ffbar.mob { top: calc(62px + env(safe-area-inset-top, 0px)); font-size: 13px; }
	.ffbar b { font-weight: normal; color: #ff9d8e; }
	.ffbar button { font: inherit; font-size: 12px; padding: 4px 12px; border-radius: 999px; cursor: pointer; color: #2a1c06; border: 1px solid #f9ebc6; background: linear-gradient(180deg, #f6e2ad, #b98e42); }
</style>
