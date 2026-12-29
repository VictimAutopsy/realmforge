# Skin: how games do it, and how it is made here

Everybody whole has it since version 30 (the owner: "Yes, go ahead"), together with the new eyes (docs/eyes.md). The old skin is kept (`js/view/skin.js`, `art/heroes/<name>/skin_*`) and can be chosen in Settings › Skin and eyes; ask the owner before throwing it away.

## What was wrong with the old one
- The face had 430 × 780 dots of a picture 2048 wide: the picture is laid out for the whole body. No pore fits into that; what looked rough was a photograph's noise turned into bumps.
- Nothing knew about folds: nostrils, the corners of the eyes and lips were as light as the cheek.
- Light was softened the same everywhere, on a flat forehead as on the wing of a nose.

## What others do
| Who | What we took |
|---|---|
| [Ghost of Tsushima, Patry 2020](https://blog.selfshadow.com/publications/s2020-shading-course/patry/s2020_pbs_patry_slides.pdf) | light in skin looked up by angle and roundness; hollows count as flat; one small tile for the finest lines over a broad picture |
| [Epic's digital humans](https://dev.epicgames.com/documentation/en-us/unreal-engine/digital-humans?application_version=4.27) and [their skin guide](https://dev.epicgames.com/documentation/en-us/unreal-engine/creating-human-skin-in-unreal-engine) | two shines, a dull and an oily one; mirror strength .028; pores fade seen from the side; pores swallow shine; shine painted by region: nose and forehead oily, cheeks dull |
| [NVIDIA, GPU Gems 3 ch. 14](https://developer.nvidia.com/gpugems/gpugems3/part-iii-rendering/chapter-14-advanced-techniques-realistic-real-time-skin) | how far red, green and blue travel in skin (six bell curves), and through an ear |
| [FaceWorks](https://github.com/feixiaku/FaceWorks) (ideas, no code) | each colour sees the pores as clearly as it is scattered: blue sharp, red hardly; edges of shadow are red |
| [Jimenez and others 2010](https://www.iryoku.com/skincolor/) | colour is pigment and blood, not paint |

## How it is made here
`tools/characters/skins.py <name>` builds the body once more without clothes and writes `art/heroes/<name>/new/`: for each piece `_c` colour, `_h` heights (pores, lines, creases of the lips, scars; white is 50 µm up, black 130 µm down), `_f` how much sky it sees, how rough, how round, `_t` how thin; `_w` the whole head roughly, for what lies outside the fine picture. The face has 7 dots a millimetre. `SIZE=1024` is quicker for trying.
`js/view/skin2.js` does the light. It changes three.js' own lines, and says so loudly if a new three.js has other ones.

## What cost time
- No light from above in the shade and a face looks like clay. three.js gives skin no shine from the sky; `skin2.js` adds it. Not where hair grows: dark skin under hair turned grey.
- A new person needs `CHEEK` (the colour a cheek ends up with), `LINES`, `MOLES` and `EYE` (`Person` in `person.py`); `places` stretches the face so that oily, red and lined places lie right on anybody. The photographs are of other people: without `CHEEK` Idris came out pale and yellow. Judge the colour in the game's light, not in the picture.
- Scars and freckles are given by each person's own `features()`, made for the old skin: taken over at .8 of their strength, their bumps at .16.
