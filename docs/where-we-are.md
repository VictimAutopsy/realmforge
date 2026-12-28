# Where we are

For whoever goes on with this next. The rules of working on it are in `CLAUDE.md`; this page says what the state is, what the owner has decided, and what is open.
Bring it up to date whenever one of those changes. Last: 28 December 2026, version 17.

## The state
- **Version 17 is out** (`update/latest.json`), and a check fetched it the way an installed game does. The owner plays on a Steam Deck.
- **In 3D** there is one short adventure through Whisperwood: three heroes, companions, gear, mastery, a guardian in three stages, settings, saves. The owner has played it and beaten the guardian:
  the difficulty feels good, the freezes are gone. Gear, mastery and Lyra came after that, and nothing has been heard about them yet.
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
2. **The festival in 3D**, the first real chapter. The owner decided on 28 December to build one chapter at a time, and that whatever is not in 3D yet goes on as text, in the same story and the same save. The plan is written and waits for a yes:
   a private document in the owner's Claude account, "Realmforge: the festival in 3D", with four questions at its top. Nothing of it is built. Ask for it before starting.
3. Bram, the fourth hero, playable in 3D. With him a party can be four.
4. The visual phase, with warnings that come from the world (`docs/attack-warnings.md`).
5. Asked and not answered: painted pictures or portraits for the text story. They would cost money, so name the price first.
6. On hold: playing together over the internet (`server/README.md`), and a Windows program.

## Where things are
- The Game Bible v0.4 ("Realmforge Game Bible v0.4: the campaign") is a private document in the owner's Claude account, and the two PDFs of v0.3 are with the owner. **None of it goes in here**; ask the owner for them if they cannot be opened.
- The program on the Deck is made by `bash desktop/build.sh <folder>`. What that makes today is SHELL 2 (it can play with friends in the same house); the Deck probably still has the older one, which is why `SHELL` in `js/version.js` stays 1. `tools/send.sh` needs one for its last checks (`RF_APP`): build it again in a new place, it fetches Electron.
- `tools/send.sh` takes several minutes: run it in the background. It pushes to `main` and then sees whether a game can fetch the version. Lines for the end of its commit go in `SIGN`.
- Work goes straight to `main`; no pull requests unless asked. GitHub releases cannot be made from the cloud sessions.
