# HMM SKY-inspired exterior — 2026-12-01

The active vessel uses the user's HMM SKY reference photographs for its blue
hull, red underwater plating, green deck, cream accommodation and white HMM
markings. The user's first diagram determines the arrangement: **one stern
superstructure cluster, with no midship accommodation wall or separate machinery
island among the cargo bays**. This is an adaptation to PortSim's berth and cargo
grid, rather than a full-scale replica of HMM SKY's actual internal arrangement.

The supplied aft-quarter HMM SKY photo is the main color/name reference.
[Supplementary HMM SKY photograph and identification](https://www.shipspotting.com/photos/3828750)
identifies the vessel as IMO 9976599. The other supplied HMM photos are general
shape references; they are not all treated as photographs of this vessel.

## Layout and direction

- Bow now points **local −Y**, opposite the previous CMA model's +Y.
- The complete exterior rotates 180° around its centreline at X=−1400 cm in the
  authored mesh. The actor root and cargo coordinate frame do not rotate.
- Accommodation, bridge wings, funnel, lifeboats and antennas form one aft
  cluster at local Y=+14002.47 cm. No tall structure intersects a cargo bay.
- Its closest edge, the bridge roof at local Y=+13499 cm, leaves **339.35 cm**
  from the nearest 45 ft container after the inherited 332/285 berth scale.
- The working deck stays at local Z=200 cm. Existing collision components,
  cargo slots, crane targets, root pivot, sea motion and playback behavior remain.

## Closed curved bow

The continuous hull joins bilge, side plating, deck and both end caps with shared
vertices across 32 longitudinal stations, with clamped cubic samples at the
curved ends. The raised green forecastle is closed,
with a handrail following its sheer. Its flat deck normals are kept separate from
the smooth-looking side surfaces, avoiding the previous curled deck shading.
A closed bulb overlaps the underwater forefoot.

Main hull QA, before decorative text/window planes: **0 boundary edges,
0 non-manifold edges, 0 zero-area faces**, with outward normals and positive
enclosed volume. Decorative quads are intentionally single-sided surface details.

## Geometry budget

One exterior mesh, seven material slots, one 1024×512 text/window atlas. Containers
are separate actors. UE render vertex counts include normal/UV/material splits.

| LOD | Screen-size threshold | UE vertices | Triangles |
|---|---:|---:|---:|
| 0 | 1.0 | 4,080 | 2,888 |
| 1 | 0.22 | 3,282 | 1,878 |
| 2 | 0.09 | 1,910 | 1,156 |
| 3 | 0.035 | 1,062 | 636 |

The 100/65/40/22% triangle targets preserve the bow curve. LOD3 reduces triangles
by approximately **78%** from LOD0. Lettering and windows use the atlas rather
than modeled glyphs or recesses.

The latest detail pass uses the user's **3,000-triangle maximum for the ship
exterior**, increasing LOD0 from 1,548 to 2,888 triangles. It adds curved-end
sampling, a rounder bulb, chamfered accommodation and bridge edges, bridge
glazing mullions, enclosed rounded lifeboats, ventilation louvers, bridge and
stern rails, deck-edge coamings, anchor drums and aft mooring capstans.

The FBX reflection previously reversed the surface lettering. All 14 atlas
quads now compensate their U direction **inside their own tile**, preserving
material assignment. The two stern name/port quads also correct their winding
to face outwards. Both ship sides are reviewed separately
with the asymmetric `H M M` and `LNG POWERED` markings visible.

## Reproduction and validation

- `PortSim/Scripts/create_hmm_sky.py`: generates Blender/FBX/atlas and hull QA.
- `PortSim/Scripts/import_hmm_sky.py`: imports materials and LODs, validates fit,
  direction, closed-hull report and geometry budget.
- Source files: `PortSim/Content/PortSim/Assets/SourceFiles/HMMSky/`.
- Active UE asset: `/Game/PortSim/Assets/Models/HMMSky/SM_HMMSky`.
- `PortSim/Scripts/preview_hmm_sky.py`: actual actor at current berth scale with
  separate cargo props; `-ShipBowReview`, `-ShipSternReview`, `-ShipLetteringReview`,
  `-ShipPortReview` and `-EquipmentFarLOD` review modes.
- Import report: `PortSim/Saved/Reports/HMMSky_Import.json`.
- Source hull QA: `Document/ModelValidation/HMMSky.json`, outside UE's Content
  auto-import directory so it is not mistaken for a DataTable source.

Passed: UE 5.6 Editor build, 13 native tests covering the active HMM mesh and
direction/centreline, deck/cargo transforms, stowage/input, sea state and checkpoint
restoration, plus wave-driven STS pickup. Full-model, bow close-up and forced
LOD3 renders were inspected at the current berth scale; the closed bow and stern
cluster remain intact at the 636-triangle distant LOD.

Earlier CMA and Erasmus source assets remain as archived iterations. They are
not referenced by the active ship constructor.

Latest team integration (be32b6f): the 332m vessel has 22 bays, 17 rows and
12 tiers. The aft cluster is compressed longitudinally outside the last 45ft
box, and full hull beam continues beyond that cargo edge before the bow tapers.
The hidden legacy bridge collision bounds adopt the team update.
