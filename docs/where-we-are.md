# Where we are

For whoever goes on with this next. The rules of working on it are in `CLAUDE.md`; this page says what the state is, what the owner has decided, and what is open.
Bring it up to date whenever one of those changes. Last: 28 December 2026, version 22.

## The state
- **Version 22 is out** (`update/latest.json`), and a check fetched it the way an installed game does. The owner plays on a Steam Deck.
- **In 3D** there is one short adventure through Whisperwood: three heroes, companions, gear, mastery, a guardian in three stages, settings, saves. The owner has played it and beaten the guardian:
  the difficulty feels good, the freezes are gone. Gear, mastery and Lyra came after that, and nothing has been heard about them yet.
- **The owner's word now**: the whole opening area is made over before any mission goes on: every asset one by one, as detailed as can be, in the painted style of the Bible, with realistic sound. In order: sound (version 21), surfaces, light, houses and gate and castle, things, people.
- **Version 22**: seventeen painted surfaces on everything in the town, leaded windows, glow, shade and haze. Not seen on the Deck yet: if it runs slower there, `lens.js` is the first place to look. 
- **Characters** (28 December): the owner finds them nowhere near good enough and wants no AI generators. Decided: a pipeline in Blender without a window, always looked at before it is exported (`CLAUDE.md`, "Making characters"). It is set up, and three bodies went through it: `base_female`, `base_male`, `mpfb_man`. They are a sound start, not a finished character, and the game does not load them yet. Next: Rhea alone, until the owner likes her. Open with the owner: bought models or an artist as a base for hair, armour and faces (this repository would then have to be private).
- **Rhea is the first whole character** made that way (`people/rhea.py`, `public/models/rhea.glb`), after the painting on the cover. **The owner has to say whether she is good enough before anybody else is made and before she goes into the game.** Second round, 29 December. The owner's words on the first: the face is not bad, leave it; the hair "looks like it's floating on their head"; the clothes "look baggy and thrown together. Not like it's a uniform. Something she found in the lost and found." So the hair now grows out of the skin and is swept from a parting (since the owner asked for "a system for realistic hair and models in general": painted strips first, which still looked off to the owner, then after a look at how Unreal, Frostbite, Unity and TressFX do it some 37,000 single strands with their own light, then a long ponytail because the owner wanted "longer hair like lara croft", which swings since 29 December, see `CLAUDE.md`; her skin was "rough and bumpy" and got real pores and its own light the same day; the next step proposed is scanned materials, for which the owner has to allow Poly Haven and ambientCG in the environment, then sculpted detail baked down, a skin shader, a library of parts), and she wears one kit that matches left and right: the same clay, bronze, dark leather edge and woven border everywhere, cut close. Keep to that for everybody. Not done: her Sundering Blade, a lighter version for the game (she has some 300,000 triangles, her hair comes on top: up to 32,000 strands of 38 triangles, `q` draws fewer; `js/view/strands.js` has never run on the Deck or in the game), cloth that swings, whether she can really bend and fight without anything tearing. MetaHuman cannot be made on the computer this is built on (no graphics chip).
- **Which engine** (29 December): the Bible names Unreal Engine 5. The game was begun on three.js so that it could be tried at once, and nobody asked the owner again until the owner brought it up. The owner's answer: "Just stay where we are for now". So three.js it is; Unreal stays possible later and would need the owner's computer (a graphics card). Don't start moving, and don't treat it as settled for good: raise it again if the Deck or the look comes up against a wall.
- **Rhea is in the game** (version 25, 29 December: "I want you to push her to the game first"). Seen in pictures of the real game only, forest and town, every state (`tests/hero.mjs`); nobody has played her yet. Ask how she runs on the Deck. Rough: skirt and tabard do not swing, no gestures while she talks at the festival, feet do not follow a slope, Idris, Lyra and Bram look like toys beside her. Next: Idris.
- **Idris is held back** (29 December). The owner on the first whole one: "His face and mouth look weird, did we ever generate a concept for him based on the description from the Bible?" and "He doesn't look of the same quality as Rhea". There was no concept; three pictures were made and shown (two faces, one full figure; not in the repository). **From now on: a concept picture the owner has picked comes before anybody is built.** Built so far: `people/idris.py`, his bow (`js/view/bow.js`) and how he holds it (`js/view/archer.js`), switched off: he is not in the list of `heroes()` in `whole.js`, so the game shows the old figure. `node tests/bow.mjs` still fails: the string arm twists too far and passes through him on the way to the quiver, and the string hand jumps. His coat tore over the thighs in a roll (`bend.mjs`).
- **How people move** (29 December, asked for by the owner: free recordings, and what other engines do): done for Rhea, seen only in a film so far. The owner on the first film: "The swinging of the sword looks awkward and stiff", so all blows were made anew the same day from recordings of a real swordsman and a wood chopper; the owner then: "There's still issues with the animations and the limbs going out of whack", and "make sure the hands are in natural places on the swords handle during each swing". What was wrong, each found by measuring: the toe caps of her boots hung on her shins (the skeleton), the wood chopper's knees are bent backwards (the recording), and most of all what this code did after the recordings: shins turning round in the knee, wrists and ankles without a limit, elbows swung round for a single picture. All of it has limits and tests now, and her fingers close round the handle. The owner has not said yet whether that is it. 30 motions from Carnegie Mellon's recordings and Mesh2Motion, both free for any use; how it works is in `CLAUDE.md`, "Motion". **Next: put her with these motions into the game**, then the other heroes, the enemies and the crowd. Mesh2Motion also has a dragon, a horse, birds and a fox, free, for creatures.
  The owner on the third film: "good enough for now. Take everything you learned and make sure when we start designing the remainder of the characters and NPC's you apply it", and then: "push her to the game first".
  **The motions fit everybody** (29 December, after version 25): man, giant, thin man, old man, woman, stout woman, old woman and child all pass `node tests/motion.mjs "<who>"` (in `tests/all.mjs`; their bones are in `art/motion/bodies.json`, made by `tools/characters/bodies.py`). What follows the body is in `Bones`: `size` (legs beside Rhea's), `skull`, `clear`, `next`. What `rhea.py` has and everybody needs (skin, boots that bend, cloth weights) belongs in `figure.py`, and `bend.mjs` into `char export`.
  Not done: her Sundering Blade; lighter versions for further away (she has 253,000 triangles in 64 pieces, too heavy for a crowd or perhaps for a fight on the Steam Deck); the cloth does not swing; no faces for talking. Before the game: join the pieces, 53 bones instead of 163.
- **Version 23**: depth. Houses, gate, wall, castle, fountain, cottages, tents, stalls and everything on them are real shapes now (`parts.js`, `goods.js`), about 1 to 2 million triangles in a picture. Next: people with real bodies, faces, clothes and movement; they are the weakest thing in the picture by far.
- **Version 21**: recordings instead of a crowd worked out by the computer, which the owner found awful twice. The band has three tunes of its own on sampled instruments. Before the game is ever sold, what came from ElevenLabs' free plan has to be made again on a paid one or replaced.
- **Version 20** put right what the owner found in version 19: wires overhead that were tied to nothing, and a town that sounded "like a constant heart beat coming from a machine". Ropes ended short of the walls since those had been moved; stall goods and lanterns hung below their cloth. The crowd was hiss that swelled 2.9 times a second, and all one heard of the band from afar was its drum. Now the crowd is made of voices (`js/ui/folk.js`), worked out in a worker, and the drum is only heard near the band. Measured, not listened to: whether it sounds right on the Deck is still to be heard from the owner.
- **Version 19** put right what the owner found on the Deck in version 18: people floating, walls in the walkway, houses seen from behind, people stuttering and walking through walls. Causes: two rows of houses built the wrong way round in the yard, the market's corner standing in the street, people placed in the air, and those with a name drawn between where they had started and where they were. The owner says it seems to be fixed.
- **The festival in 3D, step 1 of 9** (version 18, 19): the road before the east gate, the gate, Shutter Row, and the market square before the castle at dusk, some 1,200 people. All four heroes, up to the supper; then the same story goes on as text.
  The owner has not seen it yet. **No step after this one without the owner's word.**
- **As text** there is the whole campaign: a prologue, three acts and an ending, about 45,000 words and 210 choices from beginning to end, five endings.
- Playing together works in the same house in the tests. No two real people have tried it.

## What is being worked on: the text story
The owner is reading it, and it has to be right before its chapters are built in 3D. What was said, in order:
1. "It feels like the story is just progressing and I don't know who any of the characters are." → rewritten around its people (version 13).
2. "I make a decision and the next prompt it feels like I'm somewhere else." → a book where one chooses: every page says how one got there and what is at stake (14).
3. "You haven't read through the entire thing?" → every scene, choice and result read (15).
4. After the ring game with the princess, the very next page was Mira on the way to the roof. "Go through with another agent to comb out the story." → whole campaigns read from beginning to end by readers who did not know the story, twice, as all four heroes (16), then the small slips they had noted (17).

**The owner has not said anything about 16 and 17 yet.** Nobody has read a whole campaign since the changes of 17: the tests passed, and only some of the changed pages were looked at in place.
The cause was nearly always the same: a scene written for one path, shown on another. That is where to look first when a page is reported.

Known, and left as it is (ideas or matters of taste, not slips; ask before building):
- Idris comes from the village that Caelan helped to take out of the world, and they live under one roof. There is no scene in which that comes out between them. Two readers waited for it.
- What becomes of Hob and Anneke is told, but there is no way to free them later.
- The seasons are hardly mentioned, so that the length of the year is hard to feel.

## How to comb the story again
    node tools/story/print.mjs 811 lyra > lyra.txt       # one whole campaign as it is read, some 3,000 lines; another number is another campaign
    bash tools/story/scene.sh fair.roof fair.elowen2     # all there is about a scene, with its page
    node tests/tale.mjs 200                              # 40 s. Fewer than about 200 fail only because some endings did not turn up
    node tools/story/old.mjs                             # do stories begun in the version sent last still go on? (or: old.mjs <commit>)
    node tools/story/tall.mjs 31 35                      # 90 s. Pages that do not fit a Steam Deck
Give a print to a reader who gets nothing else, and ask for every place where they are lost, or where a page contradicts what they did, with the words quoted. Then look every quote up: half of them have a second version already.
Agents may be used for this reading; the owner said so. Otherwise only when asked.

Things that cost time: a text with two spaces in a row, `undefined` or a bit of code in it fails "every word in place". `${…}` needs a text in backquotes, and `t` needs the text to be a function: `text: t => …`.
The hints under the choices (third place of a page) are plain words only, never functions. The order of the choices of a scene must stay, because kept stories know them by number.

## Decided by the owner
- Both story ideas are kept, the text version first. The game master (the Weaver) is a main point of the game: what players do changes how the story goes and where. It is an intelligence of the game's own.
- Only real people vote, a tie is rock, paper, scissors; alone with companions one decides by oneself.
- No hero twice in a party. Losing never makes anything easier, and a lost fight starts over completely.
- A full campaign is long and planned. The Game Bible is the frame: always look there first, add ideas, and bring it up to date when something changes.
- Chapters are proposed before they are built. Bug fixes, just do.
- Installed games update by themselves.

## Open, in this order
1. What the owner says about the text story (16, 17).
2. **The festival in 3D**, the first real chapter, built one chapter at a time; whatever is not in 3D yet goes on as text, in the same story and the same save. The plan is a private document in the owner's Claude account, "Realmforge: the festival in 3D".
   The owner said yes to all four questions in it: no clock on the evening (six places, a horn after the third, the ceremony waits until one walks up to the castle); Bram is built in this chapter; the three ways to the rescue come out one at a time, Marrow's first; nobody has a recorded voice.
   And about the place: "It needs to look large in scale. It's a festival in front of a castle, it's going to be grand." The square is 124 by 92 m, after Edinburgh's esplanade, Wrocław and Kraków, the houses after Landshut, the narrow street that hides it until the last bend.
   Steps: **1 gate, street, square (built)** · 2 supper, the six places, Elowen · 3 the ceremony, the quiet · 4 how Bram fights · 5 the break · 6 Marrow's way, the refuge · 7 Varek's · 8 Caelan's · 9 the owner plays it all.
   To ask first: does it run smoothly in the square on the Deck? If not, fewer walk and more stand far off (`Crowd` in `js/view/crowd.js`). Known: people are plain, nobody sits down with the player yet, and the four heroes hold no weapon in their hands here.
3. Bram, the fourth hero, playable in 3D. With him a party can be four.
4. The visual phase, with warnings that come from the world (`docs/attack-warnings.md`).
5. Asked and not answered: painted pictures or portraits for the text story. They would cost money, so name the price first.
6. On hold: playing together over the internet (`server/README.md`), and a Windows program.

## Where things are
- The Game Bible v0.4 ("Realmforge Game Bible v0.4: the campaign") is a private document in the owner's Claude account, and the two PDFs of v0.3 are with the owner. **None of it goes in here**; ask the owner for them if they cannot be opened.
- The program on the Deck is made by `bash desktop/build.sh <folder>`. What that makes today is SHELL 2 (it can play with friends in the same house); the Deck probably still has the older one, which is why `SHELL` in `js/version.js` stays 1. `tools/send.sh` needs one for its last checks (`RF_APP`): build it again in a new place, it fetches Electron.
- `tools/send.sh` takes several minutes: run it in the background. It pushes to `main` and then sees whether a game can fetch the version. Lines for the end of its commit go in `SIGN`.
- Work goes straight to `main`; no pull requests unless asked. GitHub releases cannot be made from the cloud sessions.
