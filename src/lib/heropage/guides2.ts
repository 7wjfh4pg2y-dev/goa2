// New hero guides (2026-12-22, the user's ask — a DRAFT shown beside the current overview on /heroes-beta behind a
// Current | New switch, so the two can be compared before anything replaces the old text). Written from each hero's
// own cards (new_heroes.json) and printed stat ratings, in the rulebook's terms (initiative, primary action, defend
// by discarding, minions, battle zone, push, resolve, retrieve, place / swap vs move). A fan site's machine-translated
// per-hero guides were read for ideas; nothing is copied from them.

export type Guide2 = {
	/** two or three sentences: what the hero is for and how they win */
	overview: string
	/** three concrete tips, each naming the cards they're about */
	tips: [string, string, string]
	/** what the ultimate (level 8) changes */
	ult: string
	/** the one thing that goes wrong most */
	watch: string
}

export const HERO_GUIDE2: Record<string, Guide2> = {
	arien: {
		overview: 'A sturdy front-liner with a top attack rating who controls the space around a fight. His red attacks reach past their target: an enemy hero standing in line behind it must discard or be defeated.',
		tips: [
			'Dangerous Current and its upgrades also hit the enemy hero in line behind the target.',
			'Spell Break (initiative 13) stops enemy skills in radius this turn, except on gold cards.',
			'His greens place or swap him: movement limits can\'t stop them.'
		],
		ult: 'Living Tsunami: once a turn, move 1 space before an attack.',
		watch: 'Middling initiative. His slows stop movement actions, not pushes or placements.'
	},
	bain: {
		overview: 'A bounty hunter who marks one enemy hero and makes the whole table hunt them. A hero with his Bounty marker loses an extra Life counter when defeated, and many of his cards get stronger while a Bounty is in play.',
		tips: [
			'Give the Bounty early with Dead or Alive, to the hero most likely to fall.',
			'Get over here! drags a unit or token in a straight line until it\'s next to you.',
			'His greens block an attack outright while any hero has the Bounty.'
		],
		ult: 'A Complicated Profession: giving the Bounty also makes that hero discard.',
		watch: 'Crossbows need a clear straight line; units and terrain block them.'
	},
	brogan: {
		overview: 'One of the slowest heroes and one of the toughest. He holds the battle zone, protects his minions and punishes anyone who attacks next to him. Low initiative is a plan, not a problem: he acts last and hits wherever the enemy ended up.',
		tips: [
			'Bulwark: retrieve a card, and enemies can\'t move you or your units in radius.',
			'Shield and Bolster save a defeated minion for a silver card (Fortify: any basic).',
			'Shield Bash and Counterattack punish an adjacent hero who played an attack.'
		],
		ult: 'One Man Army: he counts as a heavy minion in the minion battle.',
		watch: 'Slow and short-legged; ranged heroes can pick at him from afar.'
	},
	brynn: {
		overview: 'A trapper who wins by cornering. Many of Brynn\'s cards get stronger against an enemy hero adjacent to 3 or more obstacles, so fight near rocks, tokens and the map edge, and push enemies into tight spots.',
		tips: [
			'Count obstacles: terrain, tokens and units all count toward the 3.',
			'High Ground and its upgrades get +2 attack against a cornered hero.',
			'Bear Trap and its upgrades reach a cornered hero anywhere in radius.'
		],
		ult: 'Over the Top: while Brynn acts, every enemy counts as cornered.',
		watch: 'In open ground the cards lose their extras; fight near rocks and tokens.'
	},
	cutter: {
		overview: 'A sky pirate who strikes from unexpected angles. He crosses the board on straight lines that ignore obstacles, lands next to an enemy hero and makes them discard, and he can win the game outright with coins.',
		tips: [
			'Grappling Bolt zips you in a straight line up to an obstacle in range.',
			'Brace for Impact and its upgrades jump in and make the hero you land by discard.',
			'Walk the Plank: a hero pushed into another zone discards or is defeated.'
		],
		ult: 'Legend of the Skies: also perform the action of your previous turn\'s card.',
		watch: 'Every jump needs a straight line. 13 coins with A Fistful of Coins wins.'
	},
	dodger: {
		overview: 'A fast warlock who feeds on empty spawn points in the battle zone. Clear the minions, stand next to the empty spawn points, and his cards turn into discards, coins and extra defence.',
		tips: [
			'Kill minions first: empty spawn points power almost every card.',
			'Death Trap makes a hero next to an empty spawn point discard.',
			'Dark Ritual and its upgrades pay coins with 2 empty spawn points in radius.'
		],
		ult: 'Tide of Darkness: while he acts, every space is a battle-zone spawn point.',
		watch: 'Low attack; with no empty spawn points nearby, half his cards do nothing.'
	},
	emmitt: {
		overview: 'A time-bending fighter who punishes heroes who stand still or act early. He reverses the turn order, rewinds positions and swaps cards between turns. Very slow himself, he turns going late into an advantage.',
		tips: [
			'Reverse Time makes next turn run from the lowest initiative up.',
			'Time Snare and its upgrades hit heroes who already resolved a card this turn.',
			'Temporal Punch makes the defender use their card\'s initiative, not its defence.'
		],
		ult: 'Alternative Timelines: play two cards, then take one back after the reveal.',
		watch: 'Very slow: plan where you\'ll be, not where you are.'
	},
	garrus: {
		overview: 'A gladiator who gets angrier as his cards run out. He hits hard, holds enemies in place and grows stronger with every card in his discard.',
		tips: [
			'Angry Strike gets +1 attack for every card in your discard.',
			'Chilling Howl (initiative 13) stops enemies in radius moving more than 2 all round.',
			'Hold Ground and its upgrades retrieve cards next to 2 or more enemy heroes.'
		],
		ult: 'Battle Fury: when a resolved card is discarded, perform its action again.',
		watch: 'Slow initiative; use Chilling Howl and Menace to keep targets close.'
	},
	gydion: {
		overview: 'The archwizard: every card casts a spell from his spellbook, and each spell can be cast only once until he prepares again. He can answer almost anything, but he has to plan his spells across the round.',
		tips: [
			'Prepare Spells fills the empty spellbook, so play it early.',
			'Each card casts a spell it names; a cast spell is gone until the next Prepare.',
			'Sunburst and Dimension Door grow for every other spell already cast.'
		],
		ult: 'The Archwizard: cast Wish instead of preparing. Three Wishes win.',
		watch: 'Slow, fragile and complex: learn a few spells first.'
	},
	hanu: {
		overview: 'A trickster with top initiative and movement who rewrites the turn order for everyone. He moves heroes around rather than fighting head-on.',
		tips: [
			'Hurry up! sets a card to initiative 11: speed up a teammate or rush an enemy.',
			'Unexpected Journey swaps you with an enemy hero for the turn.',
			'His attacks reach a hero standing next to your friendly hero.'
		],
		ult: 'The Ultimate Trick: you choose the action of the hero you Hurry up!',
		watch: 'The lowest defence rating: one solid hit can defeat him.'
	},
	ignatia: {
		overview: 'A chaos mage whose cards change with the tie-breaker coin: one effect while it shows blue, another while it shows orange. She plays well into the coin, or ignores it for a round with Equilibrium.',
		tips: [
			'Read the coin: only the half of each card it shows applies.',
			'Equilibrium lets you pick either half of every action this round.',
			'Path of Ashes leaves Magma tokens for Abrupt Combustion to use.'
		],
		ult: 'Chaos Incarnate: flip the coin and repeat the action on new targets.',
		watch: 'Low initiative: the shared coin may flip before her turn.'
	},
	min: {
		overview: 'A monk with top initiative who fights from behind smoke. The Smoke Bomb blocks line of sight, mines punish anyone who walks through them, and the stance attacks push enemies away.',
		tips: [
			'Smoke Bomb: no enemy can target through it in a straight line.',
			'Poof! and its upgrades block an attack by swapping with the Smoke Bomb.',
			'Trip Mine and its upgrades make a hero who walks over a blast discard.'
		],
		ult: 'Flurry of Blows: repeat every attack once on a different target.',
		watch: 'Fragile until the smoke and mines are in place.'
	},
	misa: {
		overview: 'A samurai who barely walks but flies everywhere: she places herself instead of moving. Swoop In drops her next to 2 or more enemy units and gives her a card back.',
		tips: [
			'Swoop In lands next to 2 or more enemies and retrieves a card.',
			'Sudden Breeze and its upgrades fly through enemies, ignoring obstacles.',
			'Her reds add defence this turn: attack first, then dare them back.'
		],
		ult: 'Power Overwhelming: choose two options, and each landing forces a discard.',
		watch: 'Her plain movement is minimal; keep a flight card in hand.'
	},
	mortimer: {
		overview: 'A necromancer who floods the board with Zombie tokens. Zombies block paths, push units and power his attacks, and they stay on the board from round to round.',
		tips: [
			'Awaken! places up to 4 Zombie tokens; they stay between rounds.',
			'Knife of the Living Dead removes zombies next to the target for +1 attack each.',
			'Gathering Horde replaces a minion surrounded by 2 zombies with a zombie.'
		],
		ult: 'Master of Puppets: every up to three times becomes up to five.',
		watch: 'Very slow, with few ways to move.'
	},
	mrak: {
		overview: 'A rock giant who reshapes the board. He walls enemies in with Rock tokens, then punishes any hero standing next to terrain or rock.',
		tips: [
			'Stone Grip boxes an enemy hero in with 3 Rock tokens.',
			'Seismic Slam and its upgrades hit a hero next to terrain or rock.',
			'Rocks block everyone, so don\'t wall in your own melee teammates.'
		],
		ult: 'Rock and a Hard Place: rocks placed next to enemy heroes make them discard.',
		watch: 'Slow and short-legged; Rolling Stone is his quick way around.'
	},
	nebkher: {
		overview: 'A mind-bender who works through Illusion tokens and the enemy\'s own cards. He swaps their played cards, makes them discard a named colour and steals their last action, rarely attacking directly.',
		tips: [
			'Diabolical Laughter swaps Illusions, places more, or swaps an enemy\'s cards.',
			'Imbue Doubt names a colour; next turn enemies in radius discard that colour.',
			'Mind Grip performs the action of an enemy\'s previous turn card.'
		],
		ult: 'What the Hell Are You?: each laugh makes enemies in radius discard or die.',
		watch: 'Slow with a weak attack: set up Illusions ahead of time.'
	},
	razzle: {
		overview: 'A ringmaster who fights as up to four copies of herself. Her doubles confuse the enemy, guard each other and let her strike from several places at once.',
		tips: [
			'Stunt Doubles spawns up to 3 more of you after its attack.',
			'Crowd Control as a defence: +2 for each other one of you in radius.',
			'Each action is done by one of you, so pick the best-placed body.'
		],
		ult: 'Twin Strike: after a basic attack, another of you repeats it.',
		watch: 'If she is defeated, every double goes too.'
	},
	rowenna: {
		overview: 'A knight with a top attack rating and high defence who leads from the front. She challenges enemy heroes to come to her, shares coins and cards with her team, and finishes heroes who have run out of cards.',
		tips: [
			'Throw the Gauntlet lands next to a hero; if they step away, gain 2 coins.',
			'Her reds give coins or a discarded card to a teammate in radius.',
			'Accept Surrender defeats an adjacent hero with no cards in hand.'
		],
		ult: 'Fabled Lance: every attack becomes ranged, range 2.',
		watch: 'Short movement: heroes who keep their distance wear her down.'
	},
	sabina: {
		overview: 'A commander who fights alongside her minions. Alone she is weak, but swapping with and moving her own minions makes her a strong pusher.',
		tips: [
			'Back to Back swaps you with a friendly minion, in or out of trouble.',
			'Quickdraw and its upgrades get +3 attack against a hero who played an attack.',
			'Close Support hits an enemy hero standing next to your minion.'
		],
		ult: 'Big Sodding Gun: +2 range and attack; pushed heroes discard or die.',
		watch: 'Weak away from her minions, so stay with the wave.'
	},
	silverarrow: {
		overview: 'A fast archer with very low attack and defence ratings, but superb reach. She snipes from far away, slows enemies and helps her team move and heal.',
		tips: [
			'Shoot and Scoot hits at maximum range, then may fast travel to an adjacent zone.',
			'Trailblazer: fast travel, and your team ignores obstacles this round.',
			'Grasping Roots and its upgrades stop enemies in radius moving more than 1.'
		],
		ult: 'Wild Hunt: before every action, move 2 spaces in a straight line.',
		watch: 'Any hero who reaches her can defeat her: never end within reach.'
	},
	snorri: {
		overview: 'A rune-carver who plans a whole round ahead. He places four runes under his turn slots; each turn the rune under that slot is active and changes what his cards do.',
		tips: [
			'Inscribe the Runes sets one rune under each turn; it stays through defeats.',
			'Order them around your hand: Axe adds attack, Anvil coins, Horn a second target.',
			'His Oath defences block different attacks under each rune.'
		],
		ult: 'Rune Mastery: each action, one inactive rune also counts as active.',
		watch: 'Slow, and a bad rune order wastes the round.'
	},
	swift: {
		overview: 'A sharpshooter who bounces over the battlefield, sniping down straight lines from long range, ignoring obstacles on the move and earning coins from minions.',
		tips: [
			'Bounce jumps 2 spaces over obstacles, twice if the card is already resolved.',
			'Snipe and its upgrades need a target in a straight line, not next to you.',
			'Reload! repeats the action of your rightmost resolved card.'
		],
		ult: 'Bullet Time: after a basic card resolves, perform its action again.',
		watch: 'A very low defence rating: land somewhere safe after every jump.'
	},
	takahide: {
		overview: 'A warlord with three gold cards who changes stance mid-fight. He swaps gold cards to fit the moment, and his reds and greens let teammates swap or discard their own cards.',
		tips: [
			'Each gold card swaps itself for another gold card after use.',
			'Bushido swaps your gold wherever it lies; a used one comes back face down.',
			'Set an Example lets a teammate swap their unresolved card after you hit.'
		],
		ult: 'Ready for War: return the silver and take the other two golds.',
		watch: 'His plain movement is minimal: plan the spot before the gold.'
	},
	tali: {
		overview: 'A spirit-caller who works with the team: teammates name a colour for the silver card, Ice slows enemies and a Totem protects minions.',
		tips: [
			'Commune with Spirits: a teammate names a colour; use that colour from your discard.',
			'Glacial Barrier and its upgrades place Ice: −1 initiative per Ice next to a hero.',
			'Ancestral Totem saves a friendly melee minion next to it.'
		],
		ult: 'Reign of Winter: minions she defeats make an enemy discard a colour she picks.',
		watch: 'Strongest when the team talks about colours.'
	},
	tigerclaw: {
		overview: 'A cutpurse with top initiative and movement but almost no defence. He darts in, strikes or steals coins, and slips away before anyone can answer.',
		tips: [
			'Blend Into Shadows (next to terrain) places you and makes you immune next turn.',
			'Light-Fingered and its upgrades steal coins and slip away.',
			'Parry blocks melee and makes the attacker discard; Dodge blocks ranged.'
		],
		ult: 'Cloak and Daggers: repeat each basic action once.',
		watch: 'Any solid hit can defeat him; end every turn out of reach.'
	},
	trinkets: {
		overview: 'An inventor who fights around a Turret: an obstacle Trinkets places and moves, which many of the cards reach or fire from.',
		tips: [
			'Salvage Parts places the Turret, or removes it to move or retrieve a card.',
			'His reds gain +2 attack when you and the Turret both line up on the target.',
			'Disruptor Jolt: the first enemy near the Turret to act discards first.'
		],
		ult: 'Unlimited Firepower: +1 range and +1 radius on everything.',
		watch: 'Low defence; place the Turret where enemies have to go.'
	},
	ursafar: {
		overview: 'A savage bear who grows stronger while enraged. Most of his cards enrage him for the round, and enraged they do more: extra moves, extra minion kills, discards and coins.',
		tips: [
			'Enrage early in the round so the rest of your hand hits harder.',
			'Angry Roar, while enraged, repeats the action of an active card.',
			'Prey Drive and its upgrades remove an extra minion while enraged.'
		],
		ult: 'Unbound Fury: always enraged, and resolved cards count as active.',
		watch: 'His plain movement is minimal; the blue cards move him.'
	},
	wasp: {
		overview: 'A warmaiden who controls space with magnetism. She moves units around without touching them, blocks ranged attacks, and shocks enemy heroes standing away from her.',
		tips: [
			'Static Barrier: enemies outside her radius can\'t enter it, inside can\'t leave.',
			'Shock and its upgrades make a hero in radius but not next to her discard.',
			'Telekinesis places a unit or token next to her, to set up or rescue.'
		],
		ult: 'High Voltage: after a basic skill, defeat a minion; a hero next to it discards.',
		watch: 'Middling stats: she wins by positioning, not by trading hits.'
	},
	whisper: {
		overview: 'An executioner who punishes heroes who have already discarded: fast and hard-hitting, chasing down heroes with cards in their discard and moving through empty spawn points.',
		tips: [
			'Death Seeker: if an enemy has discarded, be immune or retrieve a card.',
			'Shadow Step and its upgrades place you on an empty minion spawn point.',
			'Blood Fury repeats if an enemy hero in radius has discarded.'
		],
		ult: 'Grim Reaper: basic actions take both choices.',
		watch: 'Without enemies who have discarded, the cards fall flat.'
	},
	widget: {
		overview: 'An inventor and a dragon, Pyro, fighting as a pair. Pyro is a token that stays from round to round; many of the cards act from it or swap with it.',
		tips: [
			'Dragon Bond places Pyro, or moves Widget and Pyro together.',
			'Fiery Breath and its upgrades hit a hero in a straight line from Pyro.',
			'All Aboard swaps Pyro with Widget or a teammate, a handy rescue.'
		],
		ult: 'Dragon Knight: after a movement action, use a face-up skill card again.',
		watch: 'Nibble and Gnaw remove Pyro; only spend it when you can re-place it.'
	},
	wuk: {
		overview: 'A grove keeper who plants a forest. His Tree tokens stay from round to round, block the board, power his attacks and are spent to retrieve cards.',
		tips: [
			'Mystic Saplings plants 3 trees that stay; plant where enemies want to walk.',
			'Nature\'s Protector and its upgrades reach any unit next to a tree.',
			'Claim Dominance stops adjacent enemy minions counting in the battle.'
		],
		ult: 'March of Nature: after every card, plant a tree.',
		watch: 'Slow: he wins over several rounds, not in one.'
	},
	xargatha: {
		overview: 'A gorgon who wants to be surrounded. Many of her cards get stronger for every enemy unit next to her, and she pulls enemies close.',
		tips: [
			'Siren\'s Call pulls an enemy unit up to 3 spaces to your side.',
			'Threatening Slash and its upgrades grow with every enemy next to you.',
			'Stone Gaze: next turn, enemy heroes in radius can\'t move.'
		],
		ult: 'Metamorphosis: +1 movement and initiative per adjacent enemy.',
		watch: 'Slow initiative: expect enemies to move before you act.'
	}
}
