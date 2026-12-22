import { describe, expect, it } from 'vitest';
import { combRows } from './draftComb';

describe('All Pick honeycomb shapes', () => {
	for (const phone of [false, true])
		it(`every pool size 1–32 is symmetric and fits the honeycomb (${phone ? 'phone' : 'desktop'})`, () => {
			for (let n = 1; n <= 32; n++) {
				const rows = combRows(n, phone);
				expect(rows.reduce((a, b) => a + b, 0)).toBe(n);
				expect([...rows].reverse()).toEqual(rows);
				rows.forEach((v, i) => { if (i) expect(Math.abs(v - rows[i - 1]) % 2).toBe(1); });
			}
		});
	it('the usual pools use their picked shapes', () => {
		expect(combRows(7)).toEqual([2, 3, 2]);
		expect(combRows(15)).toEqual([1, 4, 5, 4, 1]);
		expect(combRows(25)).toEqual([1, 2, 3, 4, 5, 4, 3, 2, 1]);
		expect(combRows(25, true)).toEqual([1, 2, 3, 4, 5, 4, 3, 2, 1]);
		expect(combRows(32)).toEqual([1, 4, 7, 8, 7, 4, 1]);
	});
});
