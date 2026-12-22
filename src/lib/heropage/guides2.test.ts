import { describe, expect, it } from 'vitest';
import { HEROES } from '$lib/heroes';
import { heroCards } from '$lib/cards/deck';
import { HERO_GUIDE2 } from './guides2';

describe('new hero guides (draft)', () => {
	it('every hero has an overview, three tips, an ultimate line and a watch-out', () => {
		for (const h of HEROES) {
			const g = HERO_GUIDE2[h.id];
			expect(g, h.id).toBeTruthy();
			expect(g.overview.length, h.id).toBeGreaterThan(60);
			expect(g.tips, h.id).toHaveLength(3);
			for (const t of g.tips) { expect(t.length, h.id).toBeGreaterThan(30); expect(t.length, `${h.id}: ${t}`).toBeLessThanOrEqual(90); }
			expect(g.ult.length, h.id).toBeGreaterThan(20);
			expect(g.watch.length, h.id).toBeGreaterThan(20);
		}
	});
	it('names the hero\'s real ultimate', () => {
		for (const h of HEROES) {
			const ult = heroCards(h.id).find((c) => c.color === 'PURPLE')?.name ?? '';
			expect(HERO_GUIDE2[h.id].ult.toLowerCase(), h.id).toContain(ult.toLowerCase());
		}
	});
	it('uses the rulebook\'s words, not the old fan-translation slips', () => {
		const bad = /first attack|soldiers|troops|health|\bhp\b|exchang\w* blood|settled card|abandon/i;
		for (const [id, g] of Object.entries(HERO_GUIDE2)) {
			for (const t of [g.overview, ...g.tips, g.ult, g.watch]) expect(bad.test(t), `${id}: ${t}`).toBe(false);
		}
	});
});
