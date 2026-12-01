# CMA CGM ANTOINE DE SAINT EXUPERY exterior — 2026-12-01

**Superseded:** the active exterior is now the [HMM SKY-inspired stern-house
model](HMMSkyExterior.md), with its bow reversed to −Y. This document records the
previous iteration.

The active ship exterior now represents CMA CGM ANTOINE DE SAINT EXUPERY (IMO
9776418), replacing ERASMUS NINJA. The navy hull, large white CMA CGM lettering,
forward accommodation/bridge, separate aft machinery casing and funnel, raised
closed forecastle and bulbous bow follow these photo references:

- [CMA CGM delivery announcement](https://www.cma-cgm.com/news/1906/cma-cgm-takes-delivery-of-its-new-flagship-cma-cgm-antoine-de-saint-exupery?cat=vessels).
- [Port of Hamburg vessel photograph](https://www.hafen-hamburg.de/site/assets/files/444174/9776418-10.800x533.jpg).
- [Port of Hamburg bow close-up](https://www.hafen-hamburg.de/site/assets/files/573521/cma-1920.png).

The model is fitted to the current simulator berth/deck envelope; the real
vessel's 400×59 m dimensions are not imposed on the existing 210 m operating
layout. There are no feeder-vessel deck cranes. Containers remain separate actors.

## Closed bow and curve construction

One continuous hull mesh joins keel, bilge, side plating, foredeck and stern/end
caps with shared vertices. Twenty-four longitudinal sections concentrate sampling
at the bow and stern. Smooth side normals describe the bilge/flare; the cargo
deck stays flat. The raised forecastle rises continuously from local Z=200 cm to
680 cm after the cargo deck ends, rather than placing disconnected strips around
an open-looking trough. Its handrail follows the actual sheer curve. A separate
closed bulb solid overlaps the underwater forefoot.

Blender construction checks the main hull (before decorative atlas planes):

- Boundary edges: **0**.
- Non-manifold edges: **0**.
- Zero-area faces: **0**.
- Consistent outward normals and positive signed enclosed volume.

The editable source uses bow +Y; FBX pre-reflects Y and reverses winding so UE
retains that direction, including the outward sides of open text/window quads.
These are geometric checks of the visual hull, not a new flood/hydrostatic solver.

## Functional fit

Existing `ShipHull`, `ShipDeck`, bow/stern and bridge collision components keep
their transforms and remain hidden. `CMAAntoineExterior` is a collision-free root
child protected from the generic palette. Deck top Z=200 cm, centreline X=-1400 cm,
the inherited 210/285 longitudinal scale, motion pivot, cargo coordinates and
shore-crane targets stay unchanged.

The forward bridge is adapted into the gap centred at vessel Y=+36 m, and the
aft machinery casing into the gap at Y=-72 m. With the current 18 m bay pitch,
their 480 cm authored depth leaves **37.36 cm** to the nearest 45 ft cargo edge
after berth scaling. Wider bridge wings/roof are above the eight-tier cargo
envelope. This is a visual adaptation to the current grid, not actual ship CAD.

## Imported geometry budget

One exterior mesh, seven material slots and one generated 1024×512 text/window
atlas; no modeled glyphs or window recesses. Cargo/legacy collision parts excluded:

| LOD | Screen-size threshold | UE vertices | Triangles |
|---|---:|---:|---:|
| 0 | 1.0 | 2,006 | 1,496 |
| 1 | 0.22 | 1,795 | 1,196 |
| 2 | 0.09 | 1,352 | 898 |
| 3 | 0.035 | 843 | 598 |

This ship uses 100/80/60/40% triangle targets instead of the more aggressive
fleet-equipment defaults, preserving its rounded forecastle in distant views.
The maximum exterior budget is still only 1,496 triangles per vessel.

## Sources and checks

- Blender/FBX/atlas and hull QA: `PortSim/Content/PortSim/Assets/SourceFiles/CMAAntoine/`.
- UE assets: `/Game/PortSim/Assets/Models/CMAAntoine/`.
- `create_cma_antoine.py`: generates and validates the closed hull.
- `import_cma_antoine.py`: imports, assigns materials and four screen-driven LODs,
  checks geometry budget/direction/clearance and writes `Saved/Reports/CMAAntoine_Import.json`.
- `preview_cma_antoine.py`: actual actor at berth scale with separate cargo props.
  `-ShipBowReview` captures the bow close-up; `-EquipmentFarLOD` forces LOD3.
- Passed: UE 5.6 Editor build; 13 native tests for the active CMA exterior,
  ship/cargo datums and transforms, stowage/input, sea motion and checkpoint
  restoration; equipment layout; wave-driven STS pickup. Reviewed full and bow
  close-up renders and forced LOD3 at the current berth scale.
