# Eyes: how games do it, and how they are made here

"The eyes look kinda lifeless" (the owner). They were a photograph on a ball that never moved: no depth, nothing mirrored in the shade, no blink, always straight ahead.

## What others do
| Who | What we took |
|---|---|
| [Jimenez, Next-Generation Character Rendering 2013](https://www.iryoku.com/downloads/Next-Generation-Character-Rendering-v6.pptx) (Activision) | the iris 3.23 mm behind a clear dome, seen bent through it (without that: a "cow-like stare"); light bent as well, worked out beforehand with rays onto an iris that is not flat; the ball casts no shadow; iris to white as a soft S; soft light in the white; the lids in the mirror image; waves in the water over the white, none over the iris; a line of water along the lid |
| [Epic](https://dev.epicgames.com/documentation/en-us/unreal-engine/digital-humans?application_version=4.27) | one ball, everything else in the shader; dark corners; the ring round the iris fades from the side |
| [Unity](https://docs.unity3d.com/Packages/com.unity.render-pipelines.high-definition@17.0/manual/understand-eyes.html) | two layers: water and dome over white and iris |
| [The Callisto Protocol, Jimenez and Petersen 2023](https://advances.realtimerendering.com/s2023/SIGGRAPH2023-Advances-The-Rendering-of-The-Callisto-Protocol-JimenezPetersen.pdf) | an eye mirrors 2.5 to 5.5 %, more when moved; the 2 % of the book are too little |
| [Trutoiu and others 2011](https://la.disneyresearch.com/wp-content/uploads/Modeling-and-Animating-Eye-Blinks-Paper.pdf) (Disney, Carnegie Mellon) | a blink: a third of a second, quick down, slow up, really shut. The same speed both ways, as in books on animation, looks wrong |
| [Eyes Alive, Lee, Badler and Badler 2002](https://www.cis.upenn.edu/~badler/papers/EyesAlive.pdf), numbers from [SmartBody](https://smartbody.ict.usc.edu/HTML/documentation/SB/Configuring-Eye-Saccades_20709915.html) | eyes jump and rest: on one's face for about eight seconds, away for less than half of one, ten degrees at most |

(The paper itself could not be opened; its numbers are second hand.)

**Lids** ("If you need to, do research on eyelid animations", the owner). These pages could not be opened from here, only what a search says of them, so take the numbers as a starting point: the lower lid hardly rises in a blink, it slides 3 to 5 mm towards the nose (Doane 1980, as told in [a review of blinking](https://rua.ua.es/dspace/bitstream/10045/16281/3/RevisadoJMO2.pdf) or one like it); "soft eyes": the upper lid stays with the eye as it looks up and down, the lower one drops a little when it looks down ([SmartBody](https://smartbody.ict.usc.edu/HTML/documentation/SB/Configuring-Soft-Eyes_9306333.html), [Softimage](https://download.autodesk.com/global/docs/softimage2014/en_us/files/face_tune_eyes_TuningtheEyelids.htm)); the skin of the lid folds under when the eye opens ([Bermano and others 2015](https://studios.disneyresearch.com/wp-content/uploads/2019/03/EyeLidCapture_1.pdf)).

## How it is made here
- `tools/characters/eyeballs.py <name>` measures the balls under the lids and writes `art/heroes/<name>/new/`: `eyes.json`, `eye_c.webp` (iris and white, painted by sums: `EYE` in each person's script holds the colours; darker than one thinks, or they glow), `eye_o.webp` (what each spot of the ball sees between the lids), `lids.bin` (how the points of face and lashes go when she blinks, and which belong to the lower lid: seven numbers a point).
- `LIDS=1 node tools/characters/game.mjs <name>` then packs `new/body.gz`: the same body, but round the eyes no point is left out. In the ordinary one too few are left, and a closing lid falls into pieces. After every change of the figure run `skins.py`, `eyeballs.py` and this again.
- A closed lid is no fold any more: `skin2.js` takes the shadow of the fold off it as it closes (`vLi`).
- `js/view/eyeball.js`: the ball and its light. `js/view/gaze.js`: how eyes move, sums only, `tests/gaze.mjs`.
- A scanned face has narrower lids, and they are not always in the middle of the ball: `tilt` in `eyes.json` turns the ball so that straight ahead is where the iris stands right.
- What of a person is written into a shader has to be in its `customProgramCacheKey`, or the second hero blinks with the first one's lids.
- `whole.js` hangs the balls on the head, hides the old ones, and tells `Gaze` what she turns to: eyes first, then the head, and while it turns they stay on it.
