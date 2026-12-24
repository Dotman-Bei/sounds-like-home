# Frontend reference: Sounds Like Home

- **Date:** 2026-12-24 (Step 1.5). Corrected the same day against the live site and its style file: label font, bar, underlines, font loading.
- **The product in one line:** a case tool for a caseworker with a page of notes; it must feel like a carefully kept file, calm and exact, that you can trust with a serious matter.
- **Categories read on seesaw.website:** design, productivity, portfolios, ai, social, hardware, agency. Eleven live sites were looked at before the shortlist was made; a twelfth did not load.

## Chosen

**Frank Chimero**, because its book serif, typewriter labels and "coloured plate with a caption beside it" read like a well-kept file, and one plate can hold the whole field of station dots.

- seesaw entry: https://www.seesaw.website/websites/frank-chimero-v2
- Live site: https://frankchimero.com/
- Pictures: `ref/frank-chimero-v2-desktop.png`, `ref/frank-chimero-v2-mobile.png`

## Shortlist

| Entry | Why it lost |
|---|---|
| [Datalands](https://www.seesaw.website/websites/datalands) | Strong on data pictures, but black pages and a loud display face feel like a show. Wrong for a caseworker, and little guidance for long lists and forms. |
| [Public Work](https://www.seesaw.website/websites/public-work) | Panels floating over a full-screen canvas would suit the dots, but the site is one screen. It gives nothing for the Results and About pages. |

None of the three appears in the last three rows of the kit's history (operate, superstate, superstate), and neither does the archetype below.

## Layout archetype

**Editorial catalogue: solid colour plates with captions, and ruled index lists.**

## Page anatomy of the reference

Measured in the browser at 1440 × 900.

| Order | Part | Structure |
|---|---|---|
| 1 | Bar | 74 px high, white, stays on top. Name on the left, three words on the right. |
| 2 | Intro | Centred: a small round mark, one sentence of about 520 px, three underlined words. 150 px of air above and below. |
| 3 | Hero plate | 1280 × 650, solid red, 8 px corners, one square picture in the middle. |
| 4 | Section "Writing" | Hairline on top, 32 px heading 20 px below it. Then a feature row: an 840 px plate and a 400 px caption, 40 px apart. |
| 5 | Tile grid | Three columns of 400 × 267 plates, each in its own flat colour with one object in the middle. Below each: a grey typewriter label and an 18 px title. |
| 6 | Section "Info" | Two halves of 620 px, 40 px apart. Left: one square plate. Right: groups, each with a grey typewriter label and a ruled list. |
| 7 | Foot | Hairline, two grey typewriter notes, left and right. |

**The long "Info" half is the pattern for the app itself:** a plate on the left, and on the right ruled rows with the thing on the left and a typewriter note on the right.

## Navigation

One line at the top, on every page. Typewriter capitals, no menu button, also at 390 px. The current page has a thin grey line under it.

The bar has the same limits as the page below it. On Find, Results and About its two ends line up with the 1280 px column at every width, as on the reference. On Story, which uses the full width, they line up with the red plate on the left and the caption on the right.

## Typography

| Role | Reference | Here | Size / line |
|---|---|---|---|
| Text and headings | Martina Plantijn (paid) | **Newsreader**, variable with optical sizes, the closest free Google font | see below |
| Labels and actions | Courier Prime Sans, a variable file at weight 450 | **Courier Prime Sans** 400, the official release, which has no weight 450 | 14 / 18.2, capitals, 0.04 em apart |

Only one weight, 400. Hierarchy comes from size and grey, never from bold: section heading 32 / 35, feature title 24 / 30, text 18 / 27, small text 15 / 22.5. The Story line grows to 40 px at 1920 px, because it is recorded. Both fonts are OFL and are served by the app itself. The page asks early for the two files that every first view needs, and text waits up to three seconds for them, so that a system font does not show first.

## Colour roles

| Role | Value | Notes |
|---|---|---|
| Background | `#ffffff` | |
| Text | `#000000` | |
| Muted text | `#6b6b6b` | The reference uses 50% black (`#808080`), which is too pale for small text. Darkened to pass 4.5 : 1. |
| Hairline | black at 9% | |
| Line under links and actions | black at 50% | As on the reference: 1 px thick, 0.12 em below the words, 1 px lower under labels. |
| Main plate | `#ee0000` | Always and only the field of station dots. White on it is 4.5 : 1. |
| Notes plate | `#ebefe2` | |
| Question plate, "too little to go on" | `#ffda8f` | |
| Our ranking / fuzzy search / AI alone | `#beff00` / `#ff99bb` / `#c3adf5` | Each method keeps its colour. |
| About plate | `#a8d8fa` | |
| Problem | `#c40000` | Added: the reference has no error state. |

There is no green for success. For, weak, against and unknown are written out with a sign (●, ◐, ○, –), so nothing depends on colour.

## Spacing, corners, borders, shadows

- Page 1280 px wide with 80 px at the sides (40 px below 1100, 20 px below 700). The Story uses the full width, so that it fills a 1920 × 1080 recording.
- 40 px between columns, 80 px below each section, 64 px between groups. Rows have 8 to 10 px above and below.
- 8 px corners on plates and on the one black button. Nothing else is rounded, except the numbered marks.
- Hairlines on top of rows, never boxes around things. No shadows and no gradients.

## Motion

- Links and actions fade to half on hover, 0.18 s ease-out.
- Station dots blend from one ranking to the next in 0.7 s. The Story line fades in and rises 8 px in 0.6 s.
- Nothing moves on scroll. With "reduce motion", everything changes at once.

## Signature details to reproduce

1. **The red plate.** Full, flat, 8 px corners. Here it holds 8,697 white dots that draw the country by themselves.
2. **Grey line, then black line** at the same size: "Clue 2 of 3" above what was remembered.
3. **Typewriter words with a thin grey line under them** as links and actions.
4. **Ruled index rows** with a typewriter note at the far right.
5. **Flat colour tiles with one thing in the middle.** Here the thing is a large number.

## Mapping

| Page | Borrows | How |
|---|---|---|
| Story | hero plate and feature row (3, 4) | The red plate takes two thirds and the caption one third, filling one screen. Ranks after each clue are index rows. |
| Results | intro, tile grid, index rows (2, 5, 6) | The claim is the centred sentence. Three tiles hold the first-ten counts. Each case is one ruled row of three columns. |
| Find | intro, feature row, halves (2, 4, 6) | The notes box is a pale plate with the privacy warning as its caption. Clues are ruled rows. The shortlist is the "Info" half, beside the red plate and the question. |
| About | halves (6) | Blue plate on the left, ruled groups on the right. |

## What was added, because the reference has no such part

- One black block for the main action of a page part ("Next", "Read the notes", "Add this clue"). All other actions are underlined words.
- Text fields: a line below, no box.
- Black rings with a name on the dots, and numbered white marks for the shortlist.

Only structure and style are taken. No logo, name, picture, illustration or text of the reference is used.
