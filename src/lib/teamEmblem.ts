// The teams' emblems = the two faces of the ORIGINAL tie-breaker coin (the Atlanteans' gear, the Titans' star). The ONE
// team icon off the board (the user, 2026-12-24; for three days before it was a redrawn copy of the map's hero spawn
// points). The board's hero spawn points keep their own drawings.
import orange from './images/hud/tiebreaker_orange.webp'
import blue from './images/hud/tiebreaker_blue.webp'
import type { Team } from './match'

/** the image of a team's coin face, for <img src>, svg <image href> or CSS backgrounds */
export const emblemUrl = (team: Team | string): string => (team === 'blue' ? blue : orange)
