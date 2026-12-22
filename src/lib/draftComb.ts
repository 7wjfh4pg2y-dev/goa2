// All Pick splash: the SHAPE the pool's hero symbols land in (2026-12-22, the user: symmetrical for every pool size).
// A shape = row lengths, top to bottom, on a pointy-top honeycomb. It is a palindrome (mirror top / bottom), every row
// is centred (mirror left / right), and neighbouring rows differ in parity, so each row sits on the honeycomb
// exactly — no hex ends up straight under another. Favourite shapes for the usual pools; anything else is picked
// by score: rows that rise then fall (a gem), close to the screen's shape, no big steps between rows.

export type CombShape = number[];

/** the usual pools: 1★ (7), 1–2★ (15), 1–3★ (25), every hero (32) */
const PICKS: Record<number, { desk: CombShape; phone: CombShape }> = {
	7: { desk: [2, 3, 2], phone: [2, 3, 2] },                                     // the flower: a hexagon
	15: { desk: [1, 4, 5, 4, 1], phone: [1, 4, 5, 4, 1] },                       // the crystal
	25: { desk: [1, 2, 3, 4, 5, 4, 3, 2, 1], phone: [1, 2, 3, 4, 5, 4, 3, 2, 1] }, // the diamond (smooth 60° edges)
	32: { desk: [1, 4, 7, 8, 7, 4, 1], phone: [1, 4, 7, 8, 7, 4, 1] }            // the round shield
};

/** every symmetric shape of n hexes (rows ≤ maxRow long, ≤ maxRows rows) */
export function combShapes(n: number, maxRow = 10, maxRows = 11): CombShape[] {
	const out: CombShape[] = [];
	const rec = (half: number[], sum: number) => {
		const mid = n - 2 * sum;
		if (mid >= 1 && mid <= maxRow && half.length * 2 + 1 <= maxRows) {
			const rows = [...half, mid, ...[...half].reverse()];
			if (rows.every((v, i) => i === 0 || (v - rows[i - 1]) % 2 !== 0)) out.push(rows);
		}
		if (half.length * 2 + 3 > maxRows) return;
		for (let r = 1; r <= maxRow && 2 * (sum + r) < n; r++) rec([...half, r], sum + r);
	};
	rec([], 0);
	return out;
}

const PITCH = Math.sqrt(3) / 2; // row pitch ÷ hex width on a pointy-top honeycomb

function score(rows: CombShape, aspect: number): number {
	const top = Math.floor(rows.length / 2);
	const gem = rows.every((v, i) => i === 0 || (i <= top ? v >= rows[i - 1] : v <= rows[i - 1]));
	const w = Math.max(...rows), h = (rows.length - 1) * PITCH + 1.15;
	const steps = rows.slice(1).reduce((a, v, i) => a + Math.max(0, Math.abs(v - rows[i]) - 3), 0);
	return (gem ? 0 : 3) + Math.abs(Math.log(w / h / aspect)) * 1.5 + steps * 0.5;
}

/** the row lengths for a pool of n heroes (`phone` = a tall screen) */
export function combRows(n: number, phone = false): CombShape {
	if (n <= 0) return [];
	const pick = PICKS[n];
	if (pick) return phone ? pick.phone : pick.desk;
	const all = combShapes(n, phone ? 8 : 10);
	if (!all.length) return [n];
	const aspect = phone ? 0.9 : 1.5;
	return all.reduce((a, b) => (score(b, aspect) < score(a, aspect) ? b : a));
}
