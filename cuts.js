// THE BARBER'S RULEBOOK. This is the file to change when the advice is wrong.
// Each cut has "effects" from 0 (none) to 2 (a lot). Each face shape, and each thing
// the barber ticks, says which effects help (+) or hurt (-). The app adds them up.

const EFFECTS = {
  height:  { good: 'height on top adds length',            bad: 'height on top' },
  tight:   { good: 'tight sides slim the face',            bad: 'tight sides' },
  weight:  { good: 'weight left on the sides adds width',  bad: 'bulk on the sides' },
  fringe:  { good: 'the fringe shortens and softens the forehead', bad: 'a forward fringe' },
  texture: { good: 'texture softens hard lines',           bad: 'loose texture' },
  part:    { good: 'a side part breaks up the symmetry',   bad: 'a hard part' },
  short:   { good: 'short all over keeps it clean',        bad: 'very short all over' },
  jaw:     { good: 'ends at the jaw add width lower down',  bad: 'width at the jaw' },
  long:    { good: 'length below the chin draws the face down', bad: 'long, straight length' },
  frame:   { good: 'layers around the face soften it',      bad: 'layers around the face' },
  back:    { good: 'weight at the back rounds out the head', bad: 'weight at the back' },
};

const SHAPES = {
  oval:     { name: 'Oval',     goal: 'Balanced already. Keep the proportions and let hair type decide.',
              wants: { jaw: .5, long: .5, frame: 1, tight: 1, part: 1, texture: 1, weight: .5, short: .5, fringe: -.5 } },
  round:    { name: 'Round',    goal: 'Add height, keep the sides tight, avoid width.',
              wants: { jaw: -2, long: 2, frame: 1.5, height: 3, tight: 2, part: 1, fringe: -2, weight: -2, short: -.5 } },
  square:   { name: 'Square',   goal: 'Strong jaw. Show it off, or soften it with texture.',
              wants: { jaw: -1.5, long: 1.5, frame: 2.5, texture: 2, tight: 1, part: 1, short: 1, height: .5 } },
  oblong:   { name: 'Oblong',   goal: 'Long face. Keep the top low and leave some width at the sides.',
              wants: { jaw: 1.5, long: -2, frame: 1, height: -3, tight: -1.5, weight: 2.5, fringe: 2.5, part: .5, short: .5 } },
  heart:    { name: 'Heart',    goal: 'Wide forehead, narrow chin. Soften the top, keep some side weight.',
              wants: { jaw: 2, long: .5, frame: 1, fringe: 1.5, weight: 1.5, texture: 1.5, part: 1, tight: -1.5, height: -1 } },
  diamond:  { name: 'Diamond',  goal: 'Wide cheekbones. Add width at the temples, avoid skin-tight sides.',
              wants: { jaw: 2, long: .5, frame: 1.5, weight: 2, fringe: 1.5, texture: 1, part: .5, tight: -2, height: -.5, short: -.5 } },
  triangle: { name: 'Triangle', goal: 'Jaw wider than forehead. Build volume up top and at the temples.',
              wants: { jaw: -2, long: 1, frame: 1, height: 1.5, texture: 1.5, weight: 1, part: .5, tight: -.5, short: -1.5 } },
};

// The same goals, worded for salon cuts.
const SALON_GOAL = {
  round: 'Add length below the chin, a side part, and avoid width at the cheeks.',
  square: 'Soften the jaw with layers, length and a side part.',
  oblong: 'A fringe and some width at the sides balance a longer face.',
  heart: 'Add width at the jaw and soften the forehead.',
  diamond: 'Add width at the jaw, and a fringe to soften the cheekbones.',
  triangle: 'Lift on top, and keep the ends away from the jaw.',
};

// Things a front-on photo cannot see. The barber ticks them.
// where: 'side' or 'back' is where the barber stands to check it.
const FLAGS = {
  flatback: { where: 'side', name: 'Flat back of head', wants: { back: 3, tight: -1 },    tip: 'Flat back: keep length through the crown and occipital, taper low.' },
  ears:     { where: 'back', name: 'Ears stick out',    wants: { weight: 2, tight: -2 },  tip: 'Ears: leave some length around them, avoid a high fade.' },
  recede:   { where: 'side', name: 'Receding',          wants: { short: 2, texture: 1.5, fringe: 1, height: -1.5, part: -1.5 }, tip: 'Receding: keep the sides shorter than the top corners.' },
  crown:    { where: 'back', name: 'Thin crown',        wants: { short: 3, texture: 1, height: -1, part: -1.5, back: -1 }, tip: 'Thin crown: shorter hides it better than longer.' },
  cowlick:  { where: 'back', name: 'Cowlick',           wants: { texture: 2, short: 1, part: -1 }, tip: 'Cowlick: cut with the growth, not against it.' },
  scars:    { where: 'back', name: 'Scars or bumps', wants: { tight: -3, short: -1.5, weight: 1 }, tip: 'Scars or bumps: feel first, stay above a #2 there.' },
  slope:    { where: 'side', name: 'Sloping forehead', wants: { fringe: 2, texture: 1, height: -.5 }, tip: 'Sloping forehead: bring some hair forward to square it up.' },
  chin:     { where: 'side', name: 'Short chin',       wants: { height: -1, weight: .5, texture: 1 }, tip: 'Short chin: avoid a tall top. Stubble or a short beard adds length.' },
  uneven:   { where: 'back', name: 'One side fuller', wants: { texture: 1, tight: -1 }, tip: 'Uneven sides: leave a touch more on the flatter side.' },
  neck:     { where: 'back', name: 'Rolls at the nape', wants: { back: 1.5, tight: -1.5 }, tip: 'Nape rolls: taper soft and low, no skin fade at the back.' },
};

const HAIR   = { straight: 'Straight', wavy: 'Wavy', curly: 'Curly', coily: 'Coily' };
const LENGTH = { 1: 'Short', 2: 'Medium (5 to 9 cm)', 3: 'Chin', 4: 'Shoulders', 5: 'Past shoulders' };
const KEEP   = { yes: 'Keep my length', no: 'Happy to go shorter' };
const WHO    = { f: 'Woman', m: 'Man' };                          // who is drawn, and which celebrities show first
const STYLE  = { salon: 'Salon cuts', barber: 'Barber cuts', both: 'Both' };
const UPKEEP = { any: 'Happy to come often', low: 'Low upkeep' };

const ALL = ['straight', 'wavy', 'curly', 'coily'];
// len = length needed on top (see LENGTH above). weeks = time between visits.
// style = 'barber' (clippers and tapers), 'salon', or 'both'. Left out means barber.
// who = 'f' or 'm' if the cut is only offered to women or men. Left out means either.
const CUTS = [
  { name: 'Textured crop', hair: ['straight', 'wavy', 'curly'], len: 1, weeks: 4,
    fx: { fringe: 2, texture: 2, short: 1, tight: 1 },
    sides: '#1.5 to #3 mid taper', top: '3 to 5 cm, point cut, pushed forward', finish: 'Matte clay' },
  { name: 'French crop', hair: ['straight', 'wavy', 'coily'], len: 1, weeks: 3,
    fx: { fringe: 2, short: 1.5, tight: 1.5 },
    sides: '#1 to #2 fade', top: '2 to 3 cm with a blunt fringe', finish: 'Little or nothing' },
  { name: 'Classic side part', hair: ['straight', 'wavy'], len: 2, weeks: 4,
    fx: { part: 2, weight: 1, height: .5, back: 1 },
    sides: '#3 to #4 taper, scissor blend', top: '6 to 8 cm, parted on the natural line', finish: 'Light pomade' },
  { name: 'Pompadour fade', hair: ['straight', 'wavy'], len: 3, weeks: 3,
    fx: { height: 2, tight: 1.5 },
    sides: '#1 to #2 mid fade', top: '8 to 12 cm at the front, shorter at the crown', finish: 'Blow-dry up, pomade' },
  { name: 'Short quiff', hair: ['straight', 'wavy', 'curly'], len: 2, weeks: 4,
    fx: { height: 1.5, texture: 1, tight: 1 },
    sides: '#2 to #3 taper', top: '5 to 7 cm at the front', finish: 'Blow-dry, matte paste' },
  { name: 'Crew cut', hair: ALL, len: 1, weeks: 4,
    fx: { short: 1.5, tight: 1, height: .5 },
    sides: '#2 taper', top: '1.5 to 3 cm, longest at the front', finish: 'None needed' },
  { name: 'Buzz cut', hair: ALL, len: 1, weeks: 3,
    fx: { short: 2, tight: 1 },
    sides: '#1 to #2', top: '#2 to #4 all over', finish: 'None needed' },
  { name: 'Ivy League', hair: ['straight', 'wavy'], len: 1, weeks: 4,
    fx: { part: 1.5, short: 1, weight: .5 },
    sides: '#3 taper', top: '3 to 4 cm, enough to part', finish: 'Light cream' },
  { name: 'Mid-length layers', hair: ['straight', 'wavy', 'curly'], len: 3, weeks: 8,
    fx: { weight: 2, texture: 1.5, back: 2, fringe: .5 },
    sides: 'Scissor only, over the ear', top: '10 cm or more, layered', finish: 'Sea salt spray' },
  { name: 'Curtain fringe', hair: ['straight', 'wavy'], len: 3, weeks: 7,
    fx: { fringe: 1.5, weight: 1.5, back: 1.5, part: 1 },
    sides: 'Scissor taper, soft', top: '10 to 14 cm, parted in the middle', finish: 'Light cream, air dry' },
  { name: 'Textured fringe, low taper', hair: ['straight', 'wavy', 'curly'], len: 2, weeks: 5,
    fx: { fringe: 1.5, texture: 2, weight: 1, back: 1.5 },
    sides: 'Low taper, #3 at the edges', top: '6 to 9 cm, falls forward', finish: 'Salt spray, clay' },
  { name: 'Curly top, mid fade', hair: ['curly', 'coily'], len: 2, weeks: 3,
    fx: { height: 1.5, texture: 1.5, tight: 1.5 },
    sides: '#1 to #2 mid fade', top: '5 to 8 cm, cut curl by curl', finish: 'Curl cream' },
  { name: 'Curly top, low taper', hair: ['curly', 'coily'], len: 2, weeks: 5,
    fx: { texture: 1.5, weight: 1.5, back: 1.5, fringe: 1 },
    sides: 'Low taper, natural bulk kept', top: '5 to 9 cm, shaped round', finish: 'Curl cream, diffuse' },
  { name: 'High top fade', hair: ['coily'], len: 2, weeks: 2,
    fx: { height: 2, tight: 2 },
    sides: 'Skin to #1 high fade', top: '5 cm or more, shaped flat or round', finish: 'Pick out, light oil' },
  { name: 'Waves, low taper', hair: ['coily', 'curly'], len: 1, weeks: 3,
    fx: { short: 1.5, weight: .5, back: .5 },
    sides: 'Low taper, crisp line-up', top: '#1.5 to #2 with the grain', finish: 'Brush, light pomade' },
  { name: 'Rounded afro, tapered', hair: ['coily'], len: 3, weeks: 5,
    fx: { weight: 2, back: 2, height: 1, texture: 1 },
    sides: 'Tapered edges, bulk kept', top: 'Even all round, scissor shaped', finish: 'Moisturiser, pick' },
  { name: 'Slick back undercut', hair: ['straight', 'wavy'], len: 3, weeks: 3,
    fx: { tight: 2, height: .5 },
    sides: '#1 to #2, disconnected', top: '10 cm or more, combed back', finish: 'Strong pomade' },
];

CUTS.push(
  { name: 'Faux hawk', hair: ['straight', 'wavy', 'curly'], len: 2, weeks: 3,
    fx: { height: 1.5, texture: 1.5, tight: 1.5 },
    sides: '#1.5 to #3 taper, no hard line', top: '4 to 6 cm, longest down the middle', finish: 'Matte clay, pushed to the centre' },
  { name: 'Long layers', hair: ALL, len: 4, weeks: 8,
    fx: { weight: 2, back: 2, texture: 1.5 },
    sides: 'Scissor only, tucked or loose', top: 'Shoulder length, long layers', finish: 'Leave-in conditioner' },
  // ---- Salon cuts ----
  { name: 'Pixie cut', style: 'salon', hair: ALL, len: 1, weeks: 5, fx: { short: 1, texture: 1.5, height: 1, fringe: .5 },
    sides: 'Scissor over comb, soft around the ears', top: '4 to 6 cm, swept to the side', finish: 'Light paste' },
  { name: 'Undercut pixie', style: 'both', who: 'f', hair: ALL, len: 1, weeks: 4, fx: { tight: 1.5, texture: 1.5, height: 1, part: 1 },
    sides: '#2 to #4 under a longer top', top: '6 to 9 cm, swept across', finish: 'Matte paste' },
  { name: 'Bixie', style: 'salon', hair: ALL, len: 2, weeks: 6, fx: { texture: 2, weight: 1, fringe: 1, back: 1 },
    sides: 'Over the tops of the ears, choppy', top: 'Between a pixie and a bob, layered', finish: 'Texture spray' },
  { name: 'Chin-length bob', style: 'salon', hair: ['straight', 'wavy', 'curly'], len: 3, weeks: 7, fx: { jaw: 2, weight: 1, part: 1, back: 1 },
    sides: 'Ends at the chin', top: 'Side part, few layers', finish: 'Smoothing cream' },
  { name: 'French bob with fringe', style: 'salon', hair: ['straight', 'wavy', 'curly'], len: 3, weeks: 6, fx: { jaw: 1.5, fringe: 2, weight: 1, back: 1 },
    sides: 'Ends between cheekbone and jaw', top: 'Soft full fringe at the brow', finish: 'Air dry, salt spray' },
  { name: 'Rounded curly bob', style: 'salon', hair: ['curly', 'coily'], len: 3, weeks: 8, fx: { weight: 2, texture: 1.5, jaw: 1, back: 1.5 },
    sides: 'Shaped dry, curl by curl', top: 'Round layers for lift', finish: 'Curl cream, diffuse' },
  { name: 'Lob', style: 'salon', hair: ['straight', 'wavy', 'curly'], len: 4, weeks: 8, fx: { long: 1, frame: 1, jaw: .5, part: 1 },
    sides: 'Ends at the collarbone', top: 'Slightly longer at the front', finish: 'Loose wave or straight' },
  { name: 'Shag', style: 'both', hair: ALL, len: 4, weeks: 8, fx: { texture: 2, fringe: 1.5, frame: 1, weight: 1.5, back: 1 },
    sides: 'Choppy layers from the cheekbone', top: 'Short layers on top, broken fringe', finish: 'Salt spray, scrunch' },
  { name: 'Butterfly layers', style: 'salon', hair: ['straight', 'wavy', 'curly'], len: 5, weeks: 10, fx: { frame: 2, long: 1.5, height: .5, weight: 1 },
    sides: 'Short face-framing layers from the chin', top: 'Long layers underneath, length kept', finish: 'Big round brush' },
  { name: 'Curtain bangs, long hair', style: 'salon', hair: ['straight', 'wavy', 'curly'], len: 5, weeks: 8, fx: { fringe: 1.5, frame: 2, long: 1 },
    sides: 'Length kept, ends tidied', top: 'Fringe split in the middle, cheekbone length', finish: 'Round brush the fringe back' },
  { name: 'Full fringe, long hair', style: 'salon', hair: ['straight', 'wavy'], len: 5, weeks: 5, fx: { fringe: 2, long: 1, weight: .5 },
    sides: 'Length kept, light layers', top: 'Full fringe at the brow', finish: 'Smooth blow-dry' },
  { name: 'Side-swept long waves', style: 'salon', hair: ['straight', 'wavy', 'curly'], len: 5, weeks: 10, fx: { part: 2, long: 1.5, frame: 1, height: .5 },
    sides: 'Soft layers from below the jaw', top: 'Deep side part, long sweep across', finish: 'Loose wave' },
  { name: 'Long, one length', style: 'salon', hair: ['straight', 'wavy'], len: 5, weeks: 10, fx: { long: 2, tight: .5, back: 1 },
    sides: 'One clean line at the ends', top: 'No layers, middle part', finish: 'Shine spray' },
  { name: 'Long layered curls', style: 'salon', hair: ['curly', 'coily'], len: 5, weeks: 10, fx: { frame: 1.5, long: 1, weight: 1.5, texture: 1.5, back: 1 },
    sides: 'Cut dry, following the curl', top: 'Long layers, lift at the roots', finish: 'Leave-in and gel, diffuse' },
  { name: 'Tapered natural', style: 'both', hair: ['coily', 'curly'], len: 1, weeks: 4, fx: { height: 1.5, texture: 1.5, short: 1 },
    sides: 'Soft taper at the ears and nape', top: '3 to 6 cm of coils, fuller at the front', finish: 'Twist-out, light oil' });
CUTS.push(                                                    // ---- More men's cuts ----
  { name: 'Modern mullet', who: 'm', hair: ['straight', 'wavy', 'curly'], len: 3, weeks: 6, fx: { texture: 2, back: 2, fringe: 1, weight: .5 },
    sides: '#3 to #4, or scissor, clear of the ear', top: '5 to 7 cm, choppy, pushed forward', finish: 'Salt spray, air dry' },
  { name: 'Burst fade mohawk', who: 'm', hair: ALL, len: 2, weeks: 3, fx: { height: 2, tight: 2, texture: 1 },
    sides: 'Burst fade, skin to #2 around the ear', top: '5 to 7 cm strip, down to the nape', finish: 'Matte clay, pushed to the centre' },
  { name: 'Comb over fade', who: 'm', hair: ['straight', 'wavy'], len: 2, weeks: 3, fx: { part: 2, tight: 1.5, height: .5 },
    sides: 'Skin to #2 mid fade', top: '7 to 9 cm, combed across from the part', finish: 'Pomade, light shine' },
  { name: 'Edgar', who: 'm', hair: ['straight', 'wavy'], len: 2, weeks: 3, fx: { fringe: 2, tight: 2, short: .5 },
    sides: 'Skin to #1 high fade', top: '4 to 6 cm, straight blunt fringe', finish: 'Matte paste, combed forward' },
  { name: 'Two block', who: 'm', hair: ['straight', 'wavy'], len: 3, weeks: 5, fx: { weight: 1.5, fringe: 1.5, part: .5, texture: .5 },
    sides: '#3 to #5 underneath, disconnected', top: '9 to 12 cm, falls loose over the sides', finish: 'Light cream, blow-dry' },
  { name: 'Flat top', who: 'm', hair: ['straight', 'wavy'], len: 2, weeks: 2, fx: { height: 2, tight: 1.5, short: .5 },
    sides: 'Skin to #2 fade', top: 'Levelled flat, 2 cm in the middle, longer at the edges', finish: 'Blow-dry up, firm wax' },
  { name: 'Swept-back flow', who: 'm', style: 'both', hair: ['straight', 'wavy', 'curly'], len: 3, weeks: 8, fx: { back: 2, weight: 1.5, texture: 1, height: 1 },
    sides: 'Scissor only, swept over the ear', top: '10 to 14 cm, pushed back off the face', finish: 'Light cream, air dry' },
  { name: 'Skin fade buzz', who: 'm', hair: ALL, len: 1, weeks: 2, fx: { short: 2, tight: 2 },
    sides: 'Skin fade', top: '#1 to #2 all over', finish: 'None needed' });
for (const c of CUTS) c.style = c.style || (['Mid-length layers', 'Curtain fringe', 'Long layers', 'Rounded afro, tapered', 'Curly top, low taper'].includes(c.name) ? 'both' : 'barber');

// ---- Celebrity examples ----
// Who has worn each cut, and how. Words only: no photos of them, and the sketches are not them.
// The third item is the face shape a published guide gave them. Guides disagree (Cillian Murphy is
// "square" in one and "diamond" in another), so it only gives a cut a small push.
// The fourth item, 'f', marks a woman. Women's sources: Who What Wear, AOL, Marie Claire, InStyle, The Zoe Report.
// Sources: Esquire's barber guide, Man of Many, Mr Porter, Gear Patrol, The Fashionisto, Luxe Digital, FashionBeans, Bespoke Unit.
const STARS = {
  'Textured crop':     [['Chris Hemsworth', 'choppy top, some weight left at the sides', 'triangle']],
  'French crop':       [['Paul Mescal', 'rounded, layered top with short sides', 'oval'], ['Tom Holland', 'the classic version'], ['Cillian Murphy', 'rougher, more textured', 'square']],
  'Classic side part': [['Park Seo-Joon', 'clippered sides, neat part', 'round'], ['Jason Sudeikis', 'longer top, relaxed']],
  'Pompadour fade':    [['David Beckham', 'modern, tapered sides', 'oval'], ['Bruno Mars', 'thick, combed and shiny']],
  'Short quiff':       [['Nick Jonas', 'taper fade, blow-dried up', 'diamond'], ['Henry Golding', 'finger-length and ruffled', 'heart'], ['Jon Bernthal', 'taller, tight sides', 'oblong']],
  'Crew cut':          [['Ryan Gosling', 'his go-to in the early 2000s', 'triangle']],
  'Buzz cut':          [['Michael B. Jordan', 'one even length all over', 'round'], ['Anthony Joshua', 'number one with a skin fade', 'oval'], ['Jason Statham', 'very short, with stubble']],
  'Ivy League':        [['Ryan Gosling', 'textured, around 2011', 'triangle'], ['John F. Kennedy', 'the traditional version']],
  'Mid-length layers': [['Brad Pitt', 'long layers, texture all round', 'square'], ['Cillian Murphy', 'scissor cut, layered', 'square'], ['Dev Patel', 'natural curls to the collar', 'oval']],
  'Curtain fringe':    [['Leonardo DiCaprio', 'the 1990s original', 'round'], ['Timothée Chalamet', 'wavier and messier', 'heart']],
  'Textured fringe, low taper': [['Timothée Chalamet', 'about 7 to 8 cm of soft layers', 'heart']],
  'Curly top, mid fade':  [['Loyle Carner', 'short natural curl with a fade']],
  'Curly top, low taper': [['Daniel Kaluuya', 'longer rounded top, low fade', 'oval']],
  'High top fade':     [['Will Smith', 'the Fresh Prince years'], ['Big Daddy Kane', 'taller, with shaved lines']],
  'Waves, low taper':  [['Pharrell Williams', 'very low and clean']],
  'Rounded afro, tapered': [['Donald Glover', 'medium-size afro'], ['John David Washington', 'shaped freehand, twisted curls', 'triangle']],
  'Slick back undercut': [['Brad Pitt', 'long top, short sides', 'square']],
  'Pixie cut':         [['Halle Berry', 'very short sides, textured top', 'diamond', 'f'], ['Emma Stone', 'volume on top', 'round', 'f'], ['Zoë Kravitz', 'close and sleek', 'square', 'f']],
  'Bixie':             [['Zoë Kravitz', 'a pixie grown out', 'square', 'f'], ['Florence Pugh', 'bold and choppy', '', 'f'], ['Teyana Taylor', 'her pixie, worn longer', '', 'f']],
  'Chin-length bob':   [['Ciara', 'to the chin, ends tucked', 'heart', 'f'], ['Kelly Rowland', 'shows off the jaw and cheekbones', 'oval', 'f']],
  'French bob with fringe': [['Zendaya', 'air-dried, wispy fringe', 'heart', 'f'], ['Kelly Rowland', 'with a full fringe', 'oval', 'f'], ['Halle Berry', 'short with soft curls', 'diamond', 'f']],
  'Rounded curly bob': [['Yara Shahidi', 'curly fringe, sharp shape', '', 'f'], ['Tia Mowry', 'full curly bob', '', 'f']],
  'Lob':               [['Selena Gomez', 'longer at the front', 'round', 'f'], ['Scarlett Johansson', 'wavy, fuller at the jaw', 'heart', 'f'], ['Rosie Huntington-Whiteley', 'layered, middle part', 'square', 'f']],
  'Shag':              [['Jennifer Lopez', 'retro, with curtain bangs', 'diamond', 'f'], ['Jenna Ortega', 'shoulder length, broken fringe', '', 'f']],
  'Butterfly layers':  [['Sabrina Carpenter', 'bouncy, with curtain bangs', 'heart', 'f'], ['Priyanka Chopra Jonas', 'very short to very long layers', '', 'f']],
  'Curtain bangs, long hair': [['Daisy Edgar-Jones', 'soft and subtle', '', 'f'], ['Dakota Johnson', 'grown out from a full fringe', '', 'f']],
  'Full fringe, long hair': [['Dakota Johnson', 'thick and blunt', '', 'f']],
  'Side-swept long waves': [['Zendaya', 'long side-swept fringe', 'heart', 'f'], ['Demi Moore', 'deep side flip', 'square', 'f']],
  'Long layered curls': [['Zendaya', 'extra-long natural curls', 'heart', 'f'], ['Tracee Ellis Ross', 'big and free-flowing', '', 'f']],
  'Tapered natural':   [["Lupita Nyong'o", 'short with tapered sides', '', 'f']],
  'Faux hawk':         [['David Beckham', 'short and textured', 'oval']],
  'Long layers':       [['Jason Momoa', 'long, trimmed regularly', 'oval'], ['Jessica Alba', 'layered around the face', 'oval', 'f'], ['Gabrielle Union', 'volume on top', 'round', 'f'], ['Olivia Wilde', 'soft layers from below the jaw', 'square', 'f']],
};

// every = true scores all the cuts for this client, and says in "miss" why one does not suit them.
function scoreCuts(s, every) {
  const flags = [...s.flags].map(k => FLAGS[k]);
  let pool = CUTS.filter(c => c.hair.includes(s.hair) && c.len <= s.len && (!c.who || c.who === s.who) && (s.style === 'both' || c.style === 'both' || c.style === s.style));
  if (every) pool = CUTS.filter(c => !c.who || c.who === s.who);
  else if (s.keep === 'yes' && s.style !== 'barber')               // keep the length: only step shorter if there are too few
    for (let min = s.len; min > 0; min--) { const p = pool.filter(c => c.len >= min); if (p.length >= 3) { pool = p; break; } }
  return pool.map(c => {
    const pull = {};
    for (const w of [SHAPES[s.shape].wants, ...flags.map(f => f.wants)])
      for (const k in w) pull[k] = (pull[k] || 0) + w[k] * (c.fx[k] || 0);
    let score = Object.values(pull).reduce((a, b) => a + b, 0);
    let stars = STARS[c.name] || [];
    const same = stars.filter(x => (x[3] || 'm') === s.who);
    if (same.length) stars = same;
    stars = [...stars].sort((a, b) => (b[2] === s.shape) - (a[2] === s.shape)).slice(0, 3);
    if (stars[0]?.[2] === s.shape) score += 1;                // someone with this face shape is known for it
    if (s.style === 'barber' && c.style === 'barber') score += 2;   // asked for barber cuts: clipper work first
    if (s.upkeep === 'low') score += (Math.min(c.weeks, 8) - 4) * 1.5;
    const by = Object.entries(pull).sort((a, b) => b[1] - a[1]);
    const miss = [c.hair.includes(s.hair) ? '' : `Best on ${c.hair.map(h => HAIR[h].toLowerCase()).join(' or ')} hair`, c.len > s.len ? 'Needs longer hair' : ''].filter(Boolean).join('. ');
    return { ...c, miss, score, stars, good: by.filter(e => e[1] >= 1).slice(0, 2).map(e => EFFECTS[e[0]].good),
      bad: by.filter(e => e[1] <= -1.5).slice(-1).map(e => EFFECTS[e[0]].bad)[0] };
  }).sort((a, b) => b.score - a.score);
}
