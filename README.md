# 3dmr-landmarks

The scripts behind 56 landmark models published on [3dmr.eu](https://3dmr.eu), the 3D Model Repository of OpenStreetMap, and tagged on their OSM elements with `3dmr=<id>`.

- **34 world landmarks**: 3dmr ids 105 to 138 (Golden Gate Bridge, Empire State Building, Colosseum, Sagrada Família…).
- **22 French monuments**: 3dmr ids 80 to 101 (Arc de Triomphe, Notre-Dame, Mont-Saint-Michel, Millau Viaduct…).

The scripts are released under **CC0**, like the models, so anyone can fix or extend a model.

They come from the discussion [45 landmark models added to 3dmr.eu](https://community.openstreetmap.org/t/45-landmark-models-added-to-3dmr-eu-and-tagged-in-osm-how-i-made-them-and-how-you-can-too/151081) on the OSM community forum. The full write-up is [56 landmarks modelled in 3D by Claude in SolidCraft, and given to OpenStreetMap](https://yannicksimon.fr/en/claude-solidcraft-3dmr-landmarks/) ([in French](https://yannicksimon.fr/monuments-de-france-en-3d-vue-3d-ign/)).

## How the models were made

An AI agent did the modelling: Claude, in Claude Code, drove the parametric CAD application [SolidCraft](https://solidcraft.io). It worked in one of two ways:

- **Directly, through SolidCraft's MCP server.** Most French monuments were built this way, step by step, without a standalone script.
- **Through Python scripts.** For the large models (Versailles, Millau, Chambord) and for the whole world series, Claude wrote Python scripts. Each script writes a list of SolidCraft commands (extrusions, revolutions, lofts, cuts) to a JSON file, which `solidcraft-cli run` executes headless. Those scripts are what this repository contains.

To connect Claude to SolidCraft over MCP yourself, see this four-step tutorial: [Claude + SolidCraft over MCP](https://yannicksimon.fr/en/claude-solidcraft-mcp-cad/). Without open LiDAR, the same method works from photos: [a clock tower modelled from four photos](https://yannicksimon.fr/en/clock-tower-from-photos-claude-solidcraft/).

Each model was then compared with airborne LiDAR, corrected, and checked in place in [vue-3d-ign](https://github.com/ysimonx/vue-3d-ign) before publication. Yannick Simon chose the monuments, reviewed every model, and did the publishing and the OSM tagging.

The code comments are in French, because the project is French. The numbers in them are the measurements (LiDAR slices, published dimensions) that each dimension comes from.

## Coordinate frame

The scripts work in metres, with X east, Y north and Z up. The origin is the area centroid of the OSM outline of the tagged element, at ground level.

SolidCraft writes millimetres. The exported `.glb` has a root node that turns this into glTF's frame: +X east, −Z north, Y up, in metres.

The lat/lon stored on 3dmr.eu is the same centroid, unrounded. A renderer can use either one: the model lands in the same place, facing true north, with no rotation needed.

## Contents

| Folder | What is in it |
|---|---|
| [`world/`](world/) | One `*_modele.py` per world landmark, plus the shared helpers: `sclib.py` (SolidCraft command generator), `ept.py` (USGS 3DEP point clouds on AWS), `kit_monde.py` (LiDAR comparison kit), `local.py`, `glb.py`, `comparer_*.py` (model vs LiDAR deviation), `textures_ajouter.py` (box-projected ambientCG PBR textures) and `rendu/` (headless three.js renders) |
| [`france/`](france/) | The generators written for the French monuments, and the generic roof pipeline: `prep_toit.py`, `pans_auto.py`, `pans_mns.py`, `gen_modele.py`, `masses.py`, `saillies.py` |

### World landmarks

| 3dmr | Landmark | OSM element | Script |
|---:|---|---|---|
| [105](https://3dmr.eu/model/105) | Golden Gate Bridge | [relation/21407754](https://www.openstreetmap.org/relation/21407754) | `gg_modele.py` |
| [106](https://3dmr.eu/model/106) | Empire State Building | [way/34633854](https://www.openstreetmap.org/way/34633854) | `esb_modele.py` |
| [107](https://3dmr.eu/model/107) | Great Pyramid of Giza | [way/4420397](https://www.openstreetmap.org/way/4420397) | `kh_modele.py` |
| [108](https://3dmr.eu/model/108) | Willis Tower | [way/380868216](https://www.openstreetmap.org/way/380868216) | `willis_modele.py` |
| [109](https://3dmr.eu/model/109) | One World Trade Center | [way/713565776](https://www.openstreetmap.org/way/713565776) | `wtc_modele.py` |
| [110](https://3dmr.eu/model/110) | The Pentagon | [relation/89605](https://www.openstreetmap.org/relation/89605) | `pent_modele.py` |
| [111](https://3dmr.eu/model/111) | Taj Mahal | [way/375257537](https://www.openstreetmap.org/way/375257537) | `taj_modele.py` |
| [112](https://3dmr.eu/model/112) | Leaning Tower of Pisa | [relation/12982355](https://www.openstreetmap.org/relation/12982355) | `pise_modele.py` |
| [113](https://3dmr.eu/model/113) | Washington Monument | [way/766761337](https://www.openstreetmap.org/way/766761337) | `wm_modele.py` |
| [114](https://3dmr.eu/model/114) | Space Needle | [way/12903132](https://www.openstreetmap.org/way/12903132) | `sn_modele.py` |
| [115](https://3dmr.eu/model/115) | Gateway Arch | [relation/12813920](https://www.openstreetmap.org/relation/12813920) | `ga_modele.py` |
| [116](https://3dmr.eu/model/116) | Chrysler Building | [way/42500770](https://www.openstreetmap.org/way/42500770) | `chr_modele.py` |
| [117](https://3dmr.eu/model/117) | Elizabeth Tower (Big Ben) | [way/123557148](https://www.openstreetmap.org/way/123557148) | `bb_modele.py` |
| [118](https://3dmr.eu/model/118) | Brooklyn Bridge | [way/375157262](https://www.openstreetmap.org/way/375157262) | `bk_modele.py` |
| [119](https://3dmr.eu/model/119) | Burj Khalifa | [way/446646206](https://www.openstreetmap.org/way/446646206) | `burj_modele.py` |
| [120](https://3dmr.eu/model/120) | CN Tower | [way/32742038](https://www.openstreetmap.org/way/32742038) | `cn_modele.py` |
| [121](https://3dmr.eu/model/121) | Taipei 101 | [way/1159328965](https://www.openstreetmap.org/way/1159328965) | `t101_modele.py` |
| [122](https://3dmr.eu/model/122) | Tower Bridge | [way/378541210](https://www.openstreetmap.org/way/378541210) | `tbr_modele.py` |
| [123](https://3dmr.eu/model/123) | Brandenburg Gate | [way/518071791](https://www.openstreetmap.org/way/518071791) | `bg_modele.py` |
| [124](https://3dmr.eu/model/124) | Sydney Opera House | [relation/9596872](https://www.openstreetmap.org/relation/9596872) | `op_modele.py`, `op_sphere.py` |
| [125](https://3dmr.eu/model/125) | Colosseum | [relation/1834818](https://www.openstreetmap.org/relation/1834818) | `col_modele.py` |
| [126](https://3dmr.eu/model/126) | Parthenon | [way/910010406](https://www.openstreetmap.org/way/910010406) | `parth_modele.py` |
| [127](https://3dmr.eu/model/127) | Lincoln Memorial | [way/398769543](https://www.openstreetmap.org/way/398769543) | `linc_modele.py` |
| [128](https://3dmr.eu/model/128) | United States Capitol | [way/66418809](https://www.openstreetmap.org/way/66418809) | `capi_modele2.py` (v1: `capi_modele.py`) |
| [129](https://3dmr.eu/model/129) | Marina Bay Sands | [node/4302905987](https://www.openstreetmap.org/node/4302905987) | `mbs_modele.py` |
| [130](https://3dmr.eu/model/130) | Stonehenge | [way/37118074](https://www.openstreetmap.org/way/37118074) | `stonehenge_modele.py` |
| [131](https://3dmr.eu/model/131) | Sagrada Família | [relation/9194723](https://www.openstreetmap.org/relation/9194723) | `sf_modele.py` |
| [132](https://3dmr.eu/model/132) | Saint Basil's Cathedral | [relation/3030568](https://www.openstreetmap.org/relation/3030568) | `basil_modele.py` |
| [133](https://3dmr.eu/model/133) | Flatiron Building | [way/264768896](https://www.openstreetmap.org/way/264768896) | `flat_modele.py` |
| [134](https://3dmr.eu/model/134) | Oriental Pearl Tower | [way/40778038](https://www.openstreetmap.org/way/40778038) | `opt_modele.py` |
| [135](https://3dmr.eu/model/135) | Hagia Sophia | [way/109862851](https://www.openstreetmap.org/way/109862851) | `hs_modele.py` |
| [136](https://3dmr.eu/model/136) | Transamerica Pyramid | [way/24222973](https://www.openstreetmap.org/way/24222973) | `tam_modele.py` |
| [137](https://3dmr.eu/model/137) | St. Peter's Basilica | [way/244159210](https://www.openstreetmap.org/way/244159210) | `stp_modele.py` |
| [138](https://3dmr.eu/model/138) | Tokyo Skytree | [way/288269147](https://www.openstreetmap.org/way/288269147) | `sky_modele.py` |

### French monuments

Most of these were modelled directly over MCP, with scripts for the repetitive parts. "Roof pipeline" means the roof planes were detected in the LiDAR and extruded automatically: `prep_toit.py` (LiDAR grid in the building's frame), `pans_auto.py` (plane detection), `gen_modele.py` (SolidCraft commands). "—" means the model was built entirely over MCP.

| 3dmr | Monument | OSM element | Scripts |
|---:|---|---|---|
| [80](https://3dmr.eu/model/80) | Arc de Triomphe | [way/226413508](https://www.openstreetmap.org/way/226413508) | — |
| [81](https://3dmr.eu/model/81) | Petit Palais | [relation/2778854](https://www.openstreetmap.org/relation/2778854) | `petit_palais*.py`, `pp_modele4.py`, roof pipeline |
| [82](https://3dmr.eu/model/82) | Luxor Obelisk | [way/72937686](https://www.openstreetmap.org/way/72937686) | — |
| [83](https://3dmr.eu/model/83) | Grand Palais | [way/56185523](https://www.openstreetmap.org/way/56185523) | `grand_palais*.py`, `gp_*.py` |
| [84](https://3dmr.eu/model/84) | Gare Saint-Lazare | [way/727994377](https://www.openstreetmap.org/way/727994377) | roof pipeline |
| [85](https://3dmr.eu/model/85) | Notre-Dame de Paris | [way/201611261](https://www.openstreetmap.org/way/201611261) | `nd_modele.py`, `nd_modele2.py`, `nd_toits.py` |
| [86](https://3dmr.eu/model/86) | Sacré-Cœur | [way/23762981](https://www.openstreetmap.org/way/23762981) | `sc_modele.py`, roof pipeline |
| [87](https://3dmr.eu/model/87) | Pont du Gard | [way/143771287](https://www.openstreetmap.org/way/143771287) | `pdg_modele.py` |
| [88](https://3dmr.eu/model/88) | July Column | [way/227757683](https://www.openstreetmap.org/way/227757683) | `cj_modele.py` |
| [89](https://3dmr.eu/model/89) | Mont-Saint-Michel | [relation/4491640](https://www.openstreetmap.org/relation/4491640) | `msm_prep.py`, `msm_gen.py`, `msm_eglise.py` |
| [90](https://3dmr.eu/model/90) | Château de Gordes | [relation/14122138](https://www.openstreetmap.org/relation/14122138) | `gordes_extras.py`, roof pipeline |
| [91](https://3dmr.eu/model/91) | Palace of Versailles | [relation/1149002](https://www.openstreetmap.org/relation/1149002) | roof pipeline, `saillies.py` (chimneys) |
| [92](https://3dmr.eu/model/92) | Royal Chapel of Versailles | [relation/9087585](https://www.openstreetmap.org/relation/9087585) | `chapelle_modele.py` |
| [93](https://3dmr.eu/model/93) | Saint-Malo Cathedral | [way/351261994](https://www.openstreetmap.org/way/351261994) | `stmalo_tour.py`, `stmalo_transept.py`, roof pipeline |
| [94](https://3dmr.eu/model/94) | Église Saint-Firmin, Gordes | [way/86489151](https://www.openstreetmap.org/way/86489151) | `firmin_clocher.py`, roof pipeline |
| [95](https://3dmr.eu/model/95) | Louvre Pyramid | [way/375076234](https://www.openstreetmap.org/way/375076234) | — |
| [96](https://3dmr.eu/model/96) | Sainte-Chapelle | [relation/3344870](https://www.openstreetmap.org/relation/3344870) | `sainte_chapelle.py` |
| [97](https://3dmr.eu/model/97) | Panthéon | [way/16407465](https://www.openstreetmap.org/way/16407465) | `pantheon_dome.py`, roof pipeline |
| [98](https://3dmr.eu/model/98) | Notre-Dame de la Garde | [way/69137913](https://www.openstreetmap.org/way/69137913) | `ndg_extras.py`, `ndg_extras2.py`, roof pipeline |
| [99](https://3dmr.eu/model/99) | Fontaine de la Rotonde, Aix-en-Provence | [relation/21815593](https://www.openstreetmap.org/relation/21815593) | `rotonde.py` |
| [100](https://3dmr.eu/model/100) | Millau Viaduct | [way/440836275](https://www.openstreetmap.org/way/440836275) | `millau.py` |
| [101](https://3dmr.eu/model/101) | Château de Chambord | [way/240990589](https://www.openstreetmap.org/way/240990589) | `chb_modele.py`, `chb_pav.py`, `chb_tours.py` |

## Running a script

These are working scripts, kept as they were used. They are not a packaged tool.

Requirements:

- Python 3.12 with `numpy`, `shapely`, `pillow`, `requests`, and `laspy` for some point clouds.
- A checkout of [vue-3d-ign](https://github.com/ysimonx/vue-3d-ign). Several scripts import its modules: `vue3d.modeles3d` for OSM outlines, `outils/kit_monument.py` for the French LiDAR kits.
- SolidCraft and its command-line tool, to build the model from the generated commands.

Paths are set by environment variables:

| Variable | Default | Meaning |
|---|---|---|
| `VUE3D_IGN` | `vue-3d-ign` next to this repository | the vue-3d-ign checkout (`chemins.py` resolves the default from the script's own location) |
| `WORK` | `work` | working folder with each landmark's inputs (OSM element JSON, LiDAR extracts) |
| `KITS` | `kits` | LiDAR kits made by `kit_monument.py` (French monuments) |
| `AMBIENTCG` | `textures/ambientcg` | ambientCG textures, for `textures_ajouter.py` |

A typical world landmark:

```sh
cd world
python esb_modele.py esb.json      # writes the SolidCraft commands
solidcraft-cli run esb.json        # builds the model, then export it as .glb
python textures_ajouter.py esb.glb esb-textures.glb   # optional textures
```

Each script expects its inputs in `$WORK/<name>/`. Those inputs are the OSM element (`el.json`, from the OSM API or Overpass) and, where the landmark has open LiDAR, a point-cloud extract made with `ept.py` and `kit_monde.py`. The docstring at the top of each script says which inputs it reads.

## Data sources

The input data is not in this repository; it remains under the licence of its source.

- **OpenStreetMap**: outlines and `building:part`s. © OpenStreetMap contributors, ODbL.
- **IGN LiDAR HD and RGE ALTI**: France. Licence Ouverte 2.0.
- **USGS 3D Elevation Program**: United States. Public domain.
- **ambientCG**: textures. CC0.
- **Published dimensions, Wikimedia Commons photos and public-domain historical elevations**: used as references, never as textures. The 1833 elevation of the Arc de Triomphe is one example.

Where no open LiDAR exists (Giza, Pisa, Singapore, Stonehenge, Istanbul…), a model rests on published dimensions and the OSM outline. Its 3dmr description says so.

## Licence

[CC0 1.0 Universal](LICENSE): no rights reserved. The models on 3dmr.eu are CC0 as well.

## Author

[Yannick Simon](https://yannicksimon.fr/en/), French engineer (Arts et Métiers), former CTO of Rue du Commerce. He builds industrial and open-data software with Claude, in the Aix-Marseille region and remotely. Feedback on a model is welcome in an issue, or on the [OSM forum thread](https://community.openstreetmap.org/t/45-landmark-models-added-to-3dmr-eu-and-tagged-in-osm-how-i-made-them-and-how-you-can-too/151081).
