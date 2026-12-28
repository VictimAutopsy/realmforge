// Who is who, for the column beside the page: everybody and every special word that is named in the text gets one line of what the players may know by now. Nothing here may give anything away.
import { PEOPLE, home, did } from './cast.js';
const D = {
  rhea: 'A stone cutter. Taller than most men, dark braid, a nose that’s been broken. Few words, and most of them dry. She counts you all every night.',
  idris: 'Draws maps, and shoots well. Thin, black curls, a gap in his teeth. The worse things get, the more he jokes.',
  lyra: 'Thrown out of the academy for measuring something impossible. Small and quick, with silver hair. Talks fast, and corrects herself.',
  bram: 'The biggest man you know. Shaved head, two grey plaits in his beard, usually an apron. He asks everyone their name, and he remembers it.',
  maerwyn: 'Queen of Havenreach. In her fifties, silver braids like a crown. She let nobody starve, and she won’t say how.',
  elowen: 'The Queen’s daughter, and heir. Chestnut curls, freckles. She asks people questions, and then she listens to the answers.',
  varek: 'He commands the Queen’s guard. Broad, grey at the temples, a scar across his nose. A decent man who follows orders, and it’s getting harder.',
  caelan: 'The scholar who dug up the Queen’s machine. Thin, unshaven, a brass hand. He jokes when he’s frightened, so he jokes a lot.',
  marrow: 'She keeps the refuge, where anybody gets soup. Small, about sixty, grey curls, and a voice like a gate.',
  mira: 'A smith from Havenreach. Stocky, soot in her freckles. Her neighbours’ shovels come first, and the Crown’s spears after that.',
  oren: 'The town crier of Havenreach. Thin, with a long nose. He has to call out what he’s given, and he’s ashamed of it.',
  lysa: 'She carries the post, everywhere, in any weather. Wiry and stubborn. Tovin’s big sister.',
  garran: 'He keeps an inn in Havenreach. A wide man with enormous eyebrows, and he’s very proud of his cellar.',
  ada: 'She works in the castle archive. Nineteen, very short hair, ink everywhere. She notices what’s been scratched out.',
  tovin: 'A boy of ten with curly hair and a gap in his teeth. He dreams about a tower with a green door. He’s got a broom, and he can block.',
  nyssa: 'An actress who smuggles people. Auburn hair, half a mask, and a joke for everything.',
  sergeant: 'A Crown sergeant from the north road. He’s never broken a rule, and he doesn’t sleep well.',
  fara: 'She belongs to the Verdant Circle, and she looks after the deep wood. Moss in her hair. She can’t stop talking.',
  nemea: 'The Rootmother, as old as Whisperwood. She looks like a tree that’s decided to have a face. Very polite, very slow, and not fond of axes.',
  erynd: 'He taught Fara everything. He lives in a tree, and he listens.',
  wick: 'A thin man who robs people and writes it all down, so that he can give it back one day.',
  edda: 'She guides people over the pass at Frostpeak. Sixty-three, a white plait, red cheeks. Never wastes a word.',
  kellan: 'He used to be the best climber at Frostpeak. Then he let go of a rope with somebody on it.',
  hessa: 'She runs the mine at Frostpeak. Strong, red-haired, blunt. She dug nine days for her dead with her own hands.',
  tessa: 'She keeps the village on its ropes, with wire and bad language. Hasn’t spoken to Maren in six years.',
  maren: 'Tessa’s old teacher. She oils Tessa’s ropes at night, and thinks that nobody knows.',
  ilyth: 'The Archon who leads the Remnant. Very old and tall, long white braids. The kindest person you’ve ever been afraid of.',
  tern: 'A young monk of the Remnant who writes everything down. Ilyth brought him up.',
  rook: 'A corsair captain in a magnificent coat. He talks like a play. He wants Blackwater to belong to nobody.',
  nara: 'A diver from Blackwater. She had a crew of five, and she’s the only one who remembers them.',
  ivo: 'He keeps the lighthouse at Blackwater. He’s been writing down the tides for forty years.',
  perrin: 'He sells to both sides at Blackwater, and he’s afraid of both. Round, with a waxed moustache.',
  sable: 'A singer at Blackwater who wakes up with songs about people nobody knows.',
  seren: 'She leads the Accord. Black hair shaved at the sides, a scar on her jaw. Quick, funny, furious. She used to be a soldier of the Crown.',
  dorian: 'Seren’s brother. He looks after the wounded and counts the soup. She carried him out of a fire when he was four.',
  jory: 'He used to pick things up on battlefields and sell them. He lives in a hole on the Ashen Fields, with a very good stove.',
  vela: 'She draws maps of the Hollow, which won’t hold still. She trusts her rope.',
  saint: 'Somebody very tall in a cracked porcelain mask, who remembers things in the wrong order. Always kind.',
  aster: 'There was an accident at a dig, and ever since then they’ve been fastened to the Loom.',
};
/** words one has to know. re: how they turn up in the text */
export const WORDS = {
  crown: { re: /\b(the )?Crown(’s)?\b/, n: 'The Crown', d: 'The Queen, her soldiers and her clerks in Havenreach. They keep order. Lately they keep a lot of it.' },
  accord: { re: /\bAccord\b/, n: 'The Ashen Accord', d: 'People who’ve had enough of the Crown. They fight it out east, on the Ashen Fields. Seren Ashfall leads them.' },
  remnant: { re: /\bRemnant\b|grey coats?\b/, n: 'The Firstborn Remnant', d: 'Monks and scholars in grey coats. They dig up what the Firstborn left, and try to make it work again.' },
  circle: { re: /\bCircle\b/, n: 'The Verdant Circle', d: 'The people who look after Whisperwood, and speak for it.' },
  fleet: { re: /\bFree Fleet\b|\bcorsairs?\b/, n: 'The Free Fleet', d: 'The corsairs of Blackwater. Captain Rook’s ships.' },
  firstborn: { re: /\bFirstborn(?! Remnant)\b/, n: 'The Firstborn', d: 'The people who were here a thousand years ago. They left ruins, machines and half sentences. Nobody knows where they went.' },
  fragment: { re: /\b[Ff]ragments?\b/, n: 'Fragment', d: t => did(t, 'calls.evening') || t.know.real ? 'A piece of the Loom, the Firstborn’s machine. It can change what’s real, and something somewhere else pays for it.' : 'A broken-off piece of a Firstborn machine. Caelan’s map has a cross for each. The Queen’s light seems to have been one.' },
  loom: { re: /\bLoom\b/, n: 'The Loom', d: 'The machine that the Firstborn built. It holds the threads of the world, and it can move them. It’s in pieces now.' },
  aldermere: { re: /\bAldermere\b/, n: 'Aldermere', d: 'A village in Whisperwood. Ninety-one people. It was taken out of the world a year ago, and nobody remembers it.' },
  mark: { re: /\b(the|a) mark\b|\bmarked\b|gold line/, n: 'The mark', d: t => did(t, 'cost.turn') || did(t, 'cost.turn2') ? 'Your threads were cut at the festival. The Loom can’t change you, and it can’t bring you back.' : 'A thin gold line on the back of your hand, since the festival. Only you four have one, and only you four remember.' },
  unwritten: { re: /\bUnwritten\b/, n: 'The Unwritten', d: 'What’s left of people who were taken out of the world. They’d like to be somebody again.' },
  sporeling: { re: /\bSporelings?\b/, n: 'Sporelings', d: 'Small walking mushrooms from the sick part of the wood. One’s funny. There’s never one.' },
  guardian: { re: /\bGuardians?\b/, n: 'Guardians', d: 'Stone giants the Firstborn left to look after their doors.' },
  weaver: { re: /\bthe Weaver\b|called it the Weaver/, n: 'The Weaver', d: 'It keeps the threads of the Loom, and counts them. It has never been allowed to stop.' },
};
const RE = Object.fromEntries(Object.entries(PEOPLE).map(([k, p]) => [k, new RegExp({ sable: '(?<!Lyra )\\bSable\\b', sergeant: '\\bHoll\\b', saint: '\\bHollow Saint\\b|\\bthe Saint\\b', maerwyn: '\\bMaerwyn\\b|\\bthe Queen\\b(?!’s (guard|seal|light|Column|soldiers|machine))', varek: '\\bVarek\\b|Commander Thorn|V\\. Thorn', ada: '\\bAda\\b', nemea: '\\bNemea\\b|\\bRootmother\\b' }[k] || `\\b${p.s}\\b`)]));
export const line = (t, id) => { const x = WORDS[id]?.d ?? D[id], s = typeof x === 'function' ? x(t) : x; return !PEOPLE[id] || WORDS[id] ? s : s + (t.p[id] === 'dead' ? ' Dead.' : PEOPLE[id].side !== 'party' && id !== 'marrow' && home(t, id) ? ' Lives at the refuge now.' : ''); };
export const title = id => WORDS[id]?.n || PEOPLE[id].n;
/** everybody and everything a piece of text names, in the order in which it does */
export function named(t, s) {
  const l = []; for (const k in RE) if (k !== t.hero) { const i = s.search(RE[k]); if (i >= 0) l.push([i, k]); }
  for (const k in WORDS) { if (k === 'aldermere' && !t.know.crown && !/Aldermere/.test(s)) continue; const i = s.search(WORDS[k].re); if (i >= 0) l.push([i, k]); }
  return l.sort((a, b) => a[0] - b[0]).map(x => x[1]);
}
/** what one is trying to do. By chapter, and for the time between two of them */
const AIM = {
  festival: t => !did(t, 'fair.asking') ? 'See the festival, and get some supper.' : !t.now?.id?.match(/quiet|break|choice|route|refuge/) ? 'Look round until the Queen comes out.' : did(t, 'refuge.first') ? 'Find out what happened. Caelan Voss, the scholar, knows.' : 'Get out of the city alive.',
  road: () => 'Marrow’s wagon is late, with Hob and Anneke on it. And Caelan went this way. Find them.',
  forest: () => 'The deep wood is dying from the middle. Find out why, and stop it.',
  city: () => 'Find out what the Crown knows, and get out again before anyone knows you.',
  calls: () => 'Three places need help. Hear what they’ve got to say.',
  peak: () => 'The mountain is giving back its dead. Find out who’s paying for it.',
  tide: () => 'The sea’s stopped keeping time, and Nara’s crew is gone. Find what’s under the wreck.',
  ash: () => 'The dead get up here every evening. Find out what they were told, and give them some peace.',
  column: () => 'You ride with Varek’s soldiers to fetch grain. See to it that nobody starves of it.',
  ashroad: () => 'Get nineteen wounded people through the lines. Three nights.',
  door: () => 'The Remnant has opened a door to a day when nothing happened. See what’s behind it.',
  pursuit: () => 'Somebody you trust has robbed you. Find them.',
  bargain: () => 'All five sides at one table. Decide with them what’s to become of the fragments.',
  cost: () => 'The world’s wearing through. Hold on to what you can.',
  siege: () => 'Somebody’s coming for the fragments, and you’re in the way. Get everybody through the night.',
  hollow: () => 'Go down to the Loom, where all of it began.',
  loom: () => 'Decide.',
};
export const aim = (t, at = '') => t.piece === 'between' || !AIM[t.piece] || /refuge|turns up/.test(at) && t.piece !== 'festival' ? 'You’re home for a bit. See how everyone is, and decide where to go next.' : AIM[t.piece](t);
/** where a page plays, when it is not simply the chapter's own land */
const SPOT = { calm: 'A quiet hour on the way', trouble: 'On the way', visit: 'Somebody turns up', walk: 'On the way', home: 'Back at the refuge', talk: 'Back at the refuge', stay: 'At the refuge', friend: 'At the refuge', late: 'At the refuge', refuge: 'The refuge', sum: 'The refuge', trust: 'The refuge', calls: 'The refuge', sign: 'Somebody you know' };
const HERE = { door: t => t.now?.id === 'door.arrive' ? 'A field in the rain' : /^door\.(after|home)/.test(t.now?.id) ? 'The field again' : 'Havenreach, on another evening', bargain: t => t.seen['bar.table2'] ? 'The big barn' : 'The Remnant’s archive' };
export const spot = (t, s) => SPOT[t.now?.spot || s?.slot] || HERE[t.piece]?.(t) || '';
