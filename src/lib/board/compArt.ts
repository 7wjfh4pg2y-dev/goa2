// The painted companions (Widget's Pyro, Trinkets' Turret), by the letter their piece carries. A square picture whose
// middle hex is the token's face: COMP_HALF = half its side, in face corner radii. A companion
// without a picture yet falls back to its drawn crest (PieceDefs).
import poison from '../images/companions/poison.webp'
import bounty from '../images/companions/bounty.webp'
import runeAxe from '../images/companions/rune_axe.webp'
import runeBird from '../images/companions/rune_bird.webp'
import runeAnvil from '../images/companions/rune_anvil.webp'
import runeHorn from '../images/companions/rune_horn.webp'
import pyro from '../images/companions/pyro.webp'
import barrier from '../images/companions/barrier.webp'
import blast from '../images/companions/blast.webp'
import dud from '../images/companions/dud.webp'
import familiar from '../images/companions/familiar.webp'
import grenade from '../images/companions/grenade.webp'
import smoke from '../images/companions/smoke_bomb.webp'
import ice from '../images/companions/ice.webp'
import illusion from '../images/companions/illusion.webp'
import glitch from '../images/companions/glitch.webp'
import magma from '../images/companions/magma.webp'
import zombie from '../images/companions/zombie.webp'
import rock from '../images/companions/rock.webp'
import totem from '../images/companions/totem.webp'
import tree from '../images/companions/tree.webp'
import mine from '../images/companions/mine.webp'
import turret from '../images/companions/turret.webp'

export const COMP_ART: Record<string, string | undefined> = { P: pyro, T: turret }
/** tokens redrawn in the same style, by the token's name (the others keep their painted art, tokenArt) */
export const TOKEN_ART: Record<string, string | undefined> = { token_barrier: barrier, token_blast: blast, token_dud: dud, token_grenade: grenade, token_smoke_bomb: smoke, token_tree: tree, token_rock: rock, token_ice: ice, token_totem: totem, token_familiar: familiar, token_magma: magma, token_zombie: zombie, token_illusion: illusion, token_glitch: glitch }
/** the ROUND markers redrawn the same way: the whole picture is the face (no frame of its own). The printed cards keep
 *  their painted symbols (tokenArt). Snorri's runes are split agates, one colour each */
export const MARKER_ART: Record<string, string | undefined> = { marker_poison: poison, marker_bounty: bounty, rune_axe_marker: runeAxe, rune_bird_marker: runeBird, rune_anvil_marker: runeAnvil, rune_horn_marker: runeHorn }
/** the back of Min's mines: the same picture for a Blast and a Dud */
export const MINE_BACK = mine
export const COMP_HALF = 70 / 68
