# Attack warnings without red marks (for the visual design phase)

**The owner's note, 27 December 2026:** not every attack should be announced by a red indicator on the ground. It has to fit the theme of the game. Not to be built before the visual phase.

Pictures: made with Gemini as concepts. They show the idea, not the look of our enemies.

## The idea
The world gives the warning. Something real happens where the blow will land, and it has the exact shape of the blow.
Three things tell the same story each time: **the body** (when), **the ground or air** (where), **a sound of its own** (which one, also from behind).

## What takes the place of each mark
Only ten attacks use marks today; every other attack is already told by pose and sound alone.

| Attack | Now | Instead | Concept |
|---|---|---|---|
| Rootbound: snare, thicket (three lanes) | orange lanes | soil heaps up and splits along the lane, grass leans away, pale roots show | `3-roots-under-ground` |
| Rootbound: burst | orange circle | the same, as a ring closing in round its feet | `3` |
| Guardian: hammer, slam | orange circle | the shadow of the fists darkens and sharpens, pebbles hop, dust jumps from the joints | `1-guardian-overhead` |
| Guardian: stomp | orange circle | slabs round it sink and tremble, grit runs towards the foot | `1` |
| Guardian: drive (lane) | orange lane | a crack runs out along the lane, then stone breaks through | `2`, `3` |
| Guardian: wake (wave) | glowing ring | the slabs themselves lift and tilt as the wave passes | `2-stone-wave` |
| Guardian: sector | orange wedges | the slabs of those wedges rise a hand's width, light under the edges | `2` |
| Guardian: rain | orange circles | grit trickles down, a shadow under each stone sharpens | `6-falling-stones` |

For blows without marks, more body: the hound's seams brighten from tail to jaws and its claws dig in (`4-hound-pounce`); the glint sits on the arrowhead or the mace, and mist parts along the shot (`5-archer-and-shield`).

## Rules
- The shape on the ground stays exactly the shape that hits, and lasts exactly as long. Only its look changes: `js/sim` is not touched, only `zones` in `js/view/fx.js`. A bot and a person get the same warning.
- Never by colour alone: shape, movement and sound carry it. Look at each one in grey.
- **No gold.** Gold threads are kept for the supernatural and are never a warning. Concept 1 breaks this (glowing gold lines in the floor): take its dust and shadow, not its lines.
- Allies' effects never cover a warning. With four people, test all of them at once.
- A setting, **Ground marks: Off / Faint / Full**, for whoever needs them, and for low picture quality where grass and grit are thin.
- Everything new is made in `Show.warm`, from pools. Lifted slabs and heaped soil are instanced, so `tests/hitch.mjs` stays at nothing.

## Order, when the time comes
1. The Rootbound's lane: the clearest gain, and one shape is enough to judge the idea on a Deck.
2. The guardian's wave and falling stones. 3. The rest, then the setting.
Before and after: a person plays both ways. If they are hit more often without knowing why, the warning is not good enough yet.

## What the research says, and how far to trust it
Read as search summaries only: the articles themselves could not be opened from here. Open them before building.
- A warning is animation, sound, voice, effects and rumble together: https://gamedeveloper.com/design/enemy-attacks-and-telegraphing
- Players complain that marks teach them to watch the floor and not the enemy (one forum thread, about Last Epoch): https://forum.lastepoch.com/t/you-have-gone-overboard-with-the-telegraphing/26464
- What is drawn must match what hits, in shape and size: https://cobomakesgames.com/blog/telegraphing-attacks/ and the League of Legends effects guide, https://nexus.leagueoflegends.com/wp-content/uploads/2017/10/VFX_Styleguide_final_public_hidpjqwx7lqyx0pjj3ss.pdf
- Nothing important by a fixed colour alone: https://gameaccessibilityguidelines.com/ensure-no-essential-information-is-conveyed-by-a-fixed-colour-alone/ and https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/102
