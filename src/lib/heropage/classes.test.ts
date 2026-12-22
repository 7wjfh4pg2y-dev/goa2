import { describe, expect, it } from 'vitest';
import { HEROES } from '$lib/heroes';
import { CLASSES, HERO_CLASSES, classesOf } from './classes';

describe('hero classes', () => {
	it('every hero has two different, known classes', () => {
		for (const h of HEROES) {
			const c = classesOf(h.id);
			expect(c, h.id).toHaveLength(2);
			expect(c[0]).not.toBe(c[1]);
			for (const k of c) expect(CLASSES[k], `${h.id}: ${k}`).toBeTruthy();
		}
	});
	it('lists no hero that is not in the game', () => {
		const ids = new Set(HEROES.map((h) => h.id));
		for (const id of Object.keys(HERO_CLASSES)) expect(ids.has(id), id).toBe(true);
	});
	it('every class is used and has a short blurb', () => {
		const used = new Set(Object.values(HERO_CLASSES).flat());
		for (const [k, c] of Object.entries(CLASSES)) {
			expect(used.has(k as keyof typeof CLASSES), k).toBe(true);
			expect(c.blurb.length).toBeLessThan(170);
		}
	});
});
