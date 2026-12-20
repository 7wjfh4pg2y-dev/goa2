// The end-of-replay summary's shapes (Summary.svelte).
import type { Tree } from './build'
export type Team = 'orange' | 'blue'
export type SumPlayer = { pid: string; name: string; hero: string; team: Team; color: string; lv: number; k: number; d: number; a: number; m: number; gold: number; tree: Tree | null }
export type SumMoment = { step: number; label: string; text: string; kind: 'kill' | 'push' | 'turn' | 'end' }
