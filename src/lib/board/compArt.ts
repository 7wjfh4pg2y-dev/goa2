// The painted companions (Widget's Pyro, Trinkets' Turret), by the letter their piece carries. A square picture whose
// middle hex is the token's face: COMP_HALF = half its side, in face corner radii. A companion
// without a picture yet falls back to its drawn crest (PieceDefs).
import pyro from '../images/companions/pyro.webp'
import mine from '../images/companions/mine.webp'
import turret from '../images/companions/turret.webp'

export const COMP_ART: Record<string, string | undefined> = { P: pyro, T: turret }
/** the back of Min's mines: the same picture for a Blast and a Dud */
export const MINE_BACK = mine
export const COMP_HALF = 70 / 68
