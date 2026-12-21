// The two teams' marks, shared by the Matches card backs (MatchStory) and the replay's timeline (WaveHex).
// the two teams' symbols (the tie-breaker coin's faces), in a 20-unit box round 0,0
export const GEAR = (() => {
	const p: string[] = []
	for (let i = 0; i < 48; i++) { const a = (i / 48) * 2 * Math.PI, r = i % 4 < 2 ? 8.2 : 6.4; p.push(`${(r * Math.sin(a)).toFixed(2)} ${(-r * Math.cos(a)).toFixed(2)}`) }
	return `M${p.join(' L')}Z M0 -3.2A3.2 3.2 0 1 0 0 3.2A3.2 3.2 0 1 0 0 -3.2Z`
})()
export const STAR = `M${[0, 1, 2, 3, 4].map((i) => `${(6.6 * Math.sin((i * 4 * Math.PI) / 5)).toFixed(2)} ${(-6.6 * Math.cos((i * 4 * Math.PI) / 5)).toFixed(2)}`).join(' L')}Z`
export const HEX = 'M0 -15 13 -7.5 13 7.5 0 15 -13 7.5 -13 -7.5Z'
