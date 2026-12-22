// Hero classes (2026-12-22, the user's ask): a community player's take on what JOB each hero does on a team — "Hero
// Classes" by Mad_Mike. Seven classes; every hero gets two. The class names and the hero assignments are his (credited
// on screen); the one-line descriptions are written here in our own words. Shown on /heroes-beta only (GMs) for now.

export type HeroClass = 'zoner' | 'initiator' | 'finisher' | 'support' | 'pusher' | 'disruptor' | 'wildcard';

export const CLASS_CREDIT = 'Hero classes by Mad_Mike';

export const CLASSES: Record<HeroClass, { name: string; blurb: string; color: string; icon: string }> = {
	zoner: {
		name: 'Zoner', color: '#3fb6a8',
		blurb: 'Holds an area. Hard to kill one-on-one, with threatening attacks and traps that keep enemies away from your minions and wounded allies.',
		icon: 'M12 2.5l8 3v6.2c0 4.6-3.3 8.4-8 9.8-4.7-1.4-8-5.2-8-9.8V5.5z'
	},
	initiator: {
		name: 'Initiator', color: '#e06a4a',
		blurb: 'Starts the fights. Balanced stats and hard-to-dodge discards that put an enemy in a bad spot for the team to punish — while still taking minions.',
		icon: 'M4 4l7 7M4 4h4M4 4v4M20 4l-7 7M20 4h-4M20 4v4M9.5 13.5L4 19l1 1 5.5-5.5M14.5 13.5L20 19l-1 1-5.5-5.5'
	},
	finisher: {
		name: 'Finisher', color: '#b07ce8',
		blurb: 'Closes out kills. Fast and mobile but fragile: stays safe on minions, then pounces on a weakened hero, usually late in the round.',
		icon: 'M19 3l-9.5 9.5M19 3l-1 4.5L13 12M19 3l-4.5 1L10 8.5M9.5 12.5l-2 2M7.5 14.5L4 21l6.5-3.5M8 13l3 3'
	},
	support: {
		name: 'Support', color: '#4cbf6e',
		blurb: 'Gives allies the edge in fights: heals, stat boosts, extra coins, or moving teammates in and out of danger at the right moment.',
		icon: 'M12 20s-7.5-4.4-7.5-10A4.2 4.2 0 0112 7.6 4.2 4.2 0 0119.5 10c0 5.6-7.5 10-7.5 10z'
	},
	pusher: {
		name: 'Pusher', color: '#e0b040',
		blurb: 'Wins the wave. Extra ways to take minions and keep its own minions alive, so the minion count — and the push — goes your way.',
		icon: 'M4 6l6 6-6 6M11 6l6 6-6 6M18 6v12'
	},
	disruptor: {
		name: 'Disruptor', color: '#e05aa8',
		blurb: 'Wastes enemy turns. Blocks movement, shuts down skills and nudges enemies out of position, mostly from a safe distance.',
		icon: 'M13 2L5 13.5h6L10 22l9-12h-6z'
	},
	wildcard: {
		name: 'Wildcard', color: '#c2ccd8',
		blurb: 'Refuses a fixed role. Can be played very differently from game to game — pick it for flexibility, or a little chaos.',
		icon: 'M12 2.5l2.6 6.2 6.7.6-5.1 4.4 1.6 6.6L12 16.8l-5.8 3.5 1.6-6.6-5.1-4.4 6.7-.6z'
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
