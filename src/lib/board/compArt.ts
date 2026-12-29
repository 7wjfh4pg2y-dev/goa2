// The painted companions (Widget's Pyro, Trinkets' Turret), by the letter their piece carries. A square picture whose
// middle hex is the token's face: COMP_HALF = half its side, in face corner radii. A companion
// without a picture yet falls back to its drawn crest (PieceDefs).
import pyro from '../images/companions/pyro.webp'
import turret from '../images/companions/turret.webp'

export const COMP_ART: Record<string, string | undefined> = { P: pyro, T: turret }
export const COMP_HALF = 70 / 68
