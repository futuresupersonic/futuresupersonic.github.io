# _build — sources for the how-i-work page

GitHub Pages runs Jekyll on this repo, so this `_build/` folder is not published. It holds the sources and scripts that produce `how-i-work/`.

## What is where

| Path | What it is |
|---|---|
| `how-i-work-src/index.html` | Source of the how-i-work page (the "rock map" artifact, claude.ai artifact `c8f558eb-3831-494d-9ab7-f1e9aa342763`). Uses `/_blob/<id>` asset URLs, which only work inside the artifact. |
| `how-i-work-src/meadow-built.html` | The meadow page as it sits inside the artifact (`meadow/index.html`), with artifact blob URLs. |
| `meadow-src/index.html`, `data.js` | Working source of the meadow ("How a project grows"). `scripts/regen.py` turns it into `meadow-built.html`. |
| `scripts/build_site.py` | Turns the artifact sources into the live `how-i-work/index.html` and `how-i-work/meadow/index.html`: swaps blob URLs for local files and adds the site nav from `site_nav_css.txt` / `site_nav_html.txt`. |
| `scripts/regen.py` | Meadow source → artifact meadow page (maps blob ids, adds `../meshopt.js`). |
| `scripts/merge.py` | One-off Blender/glTF merge used for the moss on the opening rock (`flowerrockE.glb`). |
| `scripts/swap_moss.py` | Swaps the moss meshes (`W_Moss`, `W_MossCap`) in `how-i-work/flowerrockE.glb` for a fixed export from Blender, keeping everything else. The fixed moss (holes filled, edges sealed onto the rock) lives in `~/Documents/Ebb_Benjamin/flowerrock_D.blend` on Ben's Mac; export it as `moss_fixed_D.glb`, then run `python3 swap_moss.py <current glb> moss_fixed_D.glb <out glb>`. |
| `scripts/crypt.mjs` | StatiCrypt helper for the protected case-study pages. The password is not stored here: run it with `SITE_PW=... node crypt.mjs d <enc> <plain>` to decrypt, or `SITE_PW=... node crypt.mjs e <srcEnc> <plain> <dest>` to re-encrypt. |

## Paths

The scripts were written for a workspace laid out like this:

- `/home/claude/rockmap/` = artifact files (`index.html`, `meadow/`, `three.min.js`, `gltfloader.js`, `meshopt.js`, glb and webp assets)
- `/home/claude/gtest/` = meadow source
- `/home/claude/rockfix/` = `build_site.py` and the two nav snippets
- `/home/claude/futuresupersonic.github.io/` = this repo

To rebuild in a new workspace:

1. Clone this repo.
2. Copy `_build/how-i-work-src/index.html` to `rockmap/index.html`.
3. Copy `_build/how-i-work-src/meadow-built.html` to `rockmap/meadow/index.html`.
4. Copy `_build/scripts/` to `rockfix/`.
5. Change the paths at the top of the scripts if your folders differ.

The binary assets (glb, webp, jpg) already live in `how-i-work/` and `how-i-work/meadow/`.

## Workflow

1. Edit `rockmap/index.html`, the artifact source.
2. Run `python3 build_site.py`.
3. Commit `how-i-work/index.html`.
4. Optionally republish the artifact.
5. Push only when Ben says to go live.
