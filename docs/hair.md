# The book of hair

Asked for by the owner ("I think you need to build a book of hair references to help with this part of the design process"), after a hair line at the back of the head that nobody has.
**Read this before any hair is made, and hold the finished head against the list at the end.** What stands here was seen on photographs, measured by doctors, or learnt the hard way.

The photographs are not in this repository: they show real people and belong to those who took them. `python3 tools/characters/refs.py` fetches them (slowly: the server wants no hurry) into `assets_src/refs/hair`, with a sheet for each chapter and `credits.txt`. They are only looked at; nothing in the game is made out of them.

## 1. Where hair begins

**The forehead.** Never a line. The first centimetre is single fine hairs, uneven in two ways: each hair a little further in or out, and the whole line wavering. Men mostly have it straight or as an M with the corners drawn back; the outer corners stand about above the outer corners of the eyes.
**The temple and the sideburn.** The line comes down in front of the ear and goes over into the beard without a break. Long hair that is tied back leaves this part short: it is beard, not hair combed upwards. Strands rooted beside the ear and drawn back run across the ear, which looks like a wire in it.
**Behind the ear.** Hair keeps some millimetres off the ear, all the way round its back.
**The nape.** It reaches at least as far down as the ear lobe, mostly one to two centimetres further; the two corners are lower than the middle, or the middle comes to a point. The last two or three centimetres thin out into fine short hairs (the finest of the whole head), and some down goes on below. Nobody has published measurements: these are from photographs, with the ear as the ruler. In our numbers the lobe is 62 mm under the eyes and the line 80 to 90.

## 2. How thick and how many

| | on a square centimetre | each |
|---|---|---|
| forehead and crown | 155 to 165 | .087 mm on average |
| temples | 125 to 135, the fewest | |
| back of the head | 155 to 160 | |
| upper lip | 80 to 110 | .12 to .15 mm |
| chin | 70 to 120 | twice as thick as on the head |
| cheek | 20 to 80 | |

Down is under .03 mm and two or three millimetres long.

## 3. How it lies when it is tied

- Every hair goes the shortest way over the skull to the cord, from the nape **upwards**, from the temple straight back. Near the cord they are pulled straight; waves only show further off and in the tail.
- They run together in streaks a few millimetres wide, and between the streaks one sees deeper hair, not skin.
- Tied low, the cord is level with the middle of the ear or its lobe. The tail is as narrow as the cord there, is widest after a third of the way, and ends in several points, not in a cut.
- **Strays.** On every photograph dozens of single hairs stand off the outline by some millimetres up to some centimetres: round the nape, over the crown, along the tail. They are fine, and one sees through them. A clean outline is a helmet, thick strays are wire.
- Curly hair that is drawn back stands up over the forehead by a finger or two before it goes back, and small curls get away in front of the ears and at the nape.

## 4. Beards and stubble

- Single hairs, evenly scattered, each with its own lean: some twenty degrees to either side of the common way. Two that touch are rare, tufts come only with length.
- They come out of the skin at a flat angle, and where a dark one goes in there is a grey-blue shade round it. That shade, not brown paint, is what makes a shaved chin dark.
- **Never one colour**: most are the colour of the brows, some brown or red, a few nearly white, also on young men.
- From the ear downwards and forwards along the jaw; on the lip outwards from the middle; on the chin together. On the neck they go where they like.
- Thick on chin and moustache, thin on the cheek, often a bare spot beside the mouth or under the lip. The upper edge fades over a centimetre or two.
- It is never on the lip itself.

## 5. What went wrong here

| what one saw | what it was |
|---|---|
| a wig, a helmet | bands on a cap; an outline without strays |
| static | dots left out at random |
| a flat brown patch for a beard | hairs drawn solid in a paler colour: ten lay over each other and were no darker than one. Now they are see-through and add up |
| spots on the cheek | the beard painted on the skin as well |
| wires over the crown | curls that rise above their neighbours (`calm`) |
| dents in the crown | `calm` measured too close by |
| a shelf at the back, bare neck under it | the hair line ended level with the middle of the ear |
| a wire in the ear | hair rooted on or beside the ear and combed back |
| a fringe standing up over the ear, skin showing behind it | strands were shoved upwards within 26 mm of an ear, also those that only passed it. Now only what runs into the ear is turned aside (`slide`), and nothing has its root on the ear |
| dots along the edge of a beard | each lone hair got a dark spot of its own; and tufts where hair is sparse |

## 6. Before anybody sees it

Look from ahead, three-quarter, the side, **behind**, from above, against the light, and from as far as one plays (`see.mjs`: `face,front,side,back,sun,far`), then ask:

1. Is there a line anywhere that could have been drawn with a ruler? There should be none.
2. Does the nape reach the ear lobe, and fade?
3. Does the sideburn go over into the beard?
4. Is the ear clear, in front and behind?
5. Do all strands go where they are held?
6. Are there strays, and can one see through them?
7. Does the beard have more than one colour, and skin between the hairs?
8. Is it still the same head from nine metres?

## Where it comes from

- How many, on men: [trichoscopy of healthy people](https://pmc.ncbi.nlm.nih.gov/articles/PMC8032947/), [in Thailand](https://dx.doi.org/10.2147/CCID.S394045), [among Arabs](https://pmc.ncbi.nlm.nih.gov/articles/PMC7035527). Beards: [a maker's table](https://www.keratin.com/hair-biology/beard-hair-biology-structure-density-growth-rate) (rough), [their thickness](https://library.scconline.org/v034n07/30).
- Shapes of the forehead's line: [in Japan](https://pmc.ncbi.nlm.nih.gov/articles/PMC8367035), [in Turkey](https://link.springer.com/article/10.1007/s00276-016-1771-1). The uneven edge and the single hairs: [a surgeon](https://www.bustle.com/wellness/what-makes-a-hairline-look-natural-according-to-a-hair-surgeon), [the corners](https://www.imcas.com/en/blog/article/265/the-art-of-hairline-design). Hair of the nape is the thinnest: [128 men](https://www.researchgate.net/publication/282152372_Use_of_Nape_and_Peri-Auricular_Hair_by_Follicular_Unit_Extraction_to_Create_Soft_Hairlines_and_Temples_My_Experience_With_128_Patients).
- Photographs: Wikimedia Commons, by those named in `credits.txt`.
