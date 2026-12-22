// Hero classes (2026-12-22, the user's ask): a community player's take on what JOB each hero does on a team — "Hero
// Classes" by Mad_Mike. Seven classes; every hero gets two. The class names and the hero assignments are his (credited
// on screen); each class has a painted medal (src/lib/images/classes/<id>.webp, the user's art); the one-line descriptions are written here in our own words. Shown on /heroes-beta only (GMs) for now.

export type HeroClass = 'zoner' | 'initiator' | 'finisher' | 'support' | 'pusher' | 'disruptor' | 'wildcard';

export const CLASS_CREDIT = 'Hero classes by Mad_Mike';

export const CLASSES: Record<HeroClass, { name: string; blurb: string; color: string }> = {
	zoner: {
		name: 'Zoner', color: '#3cc3e0',
		blurb: 'Holds an area. Hard to kill one-on-one, with threatening attacks and traps that keep enemies away from your minions and wounded allies.'
	},
	initiator: {
		name: 'Initiator', color: '#f28a2e',
		blurb: 'Starts the fights. Balanced stats and hard-to-dodge discards that put an enemy in a bad spot for the team to punish — while still taking minions.'
	},
	finisher: {
		name: 'Finisher', color: '#e5463c',
		blurb: 'Closes out kills. Fast and mobile but fragile: stays safe on minions, then pounces on a weakened hero, usually late in the round.'
	},
	support: {
		name: 'Support', color: '#6cc84a',
		blurb: 'Gives allies the edge in fights: heals, stat boosts, extra coins, or moving teammates in and out of danger at the right moment.'
	},
	pusher: {
		name: 'Pusher', color: '#3d8ce8',
		blurb: 'Wins the wave. Extra ways to take minions and keep its own minions alive, so the minion count — and the push — goes your way.'
	},
	disruptor: {
		name: 'Disruptor', color: '#a05ce8',
		blurb: 'Wastes enemy turns. Blocks movement, shuts down skills and nudges enemies out of position, mostly from a safe distance.'
	},
	wildcard: {
		name: 'Wildcard', color: '#e8b240',
		blurb: 'Refuses a fixed role. Can be played very differently from game to game — pick it for flexibility, or a little chaos.'
	}
};

/** each hero's two classes, in the order Mad_Mike listed them */
export const HERO_CLASSES: Record<string, [HeroClass, HeroClass]> = {
	arien: ['initiator', 'disruptor'],
	brogan: ['zoner', 'pusher'],
	xargatha: ['zoner', 'initiator'],
	wasp: ['support', 'finisher'],
	sabina: ['pusher', 'finisher'],
	tigerclaw: ['finisher', 'initiator'],
	dodger: ['finisher', 'pusher'],
	whisper: ['initiator', 'finisher'],
	misa: ['pusher', 'zoner'],
	ursafar: ['zoner', 'finisher'],
	silverarrow: ['finisher', 'pusher'],
	tali: ['pusher', 'disruptor'],
	garrus: ['zoner', 'disruptor'],
	bain: ['support', 'initiator'],
	cutter: ['initiator', 'pusher'],
	trinkets: ['disruptor', 'pusher'],
	nebkher: ['disruptor', 'wildcard'],
	min: ['finisher', 'disruptor'],
	hanu: ['support', 'disruptor'],
	wuk: ['zoner', 'pusher'],
	swift: ['finisher', 'disruptor'],
	ignatia: ['wildcard', 'finisher'],
	mortimer: ['zoner', 'support'],
	takahide: ['support', 'finisher'],
	widget: ['pusher', 'support'],
	emmitt: ['disruptor', 'support'],
	brynn: ['finisher', 'support'],
	gydion: ['pusher', 'wildcard'],
	snorri: ['zoner', 'wildcard'],
	razzle: ['disruptor', 'support'],
	rowenna: ['initiator', 'support'],
	mrak: ['zoner', 'disruptor']
};

export const classesOf = (heroId: string): HeroClass[] => HERO_CLASSES[heroId] ?? [];
