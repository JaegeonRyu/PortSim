# ERASMUS NINJA exterior — 2026-12-01

Superseded by [CMA CGM ANTOINE DE SAINT EXUPERY](CMAAntoineExterior.md).
The original source assets remain archived; the runtime actor uses CMAAntoine.

Reference identity: ERASMUS NINJA, IMO 9339583. The grey hull, red lower coating,
white aft accommodation with red roof trim, forecastle/mast and three grey deck
cranes follow photographs of this vessel. Sources viewed on 2026-12-01:

- [Port of Hamburg vessel page](https://www.hafen-hamburg.de/en/vessels/pomerenia-sky-25929/)
  and [named-vessel photograph](https://www.hafen-hamburg.de/site/assets/files/694365/9339583-2.1920x0.png).
- [VesselFinder IMO page](https://www.vesselfinder.com/vessels/details/9339583):
  photograph under the former HAMMONIA POMERENIA name, used for hull/bow form.
- [MyShipTracking identity and dimensions](https://www.myshiptracking.com/vessels/erasmus-ninja-mmsi-538012356-imo-9339583).

Photos are references, not textures copied into the model. Textures are generated
from original text and simple window patterns. This is a simplified adaptation,
not manufacturer CAD, an approved loading plan or a new vessel hydrodynamic model.

## Existing project dimensions and functions

The new visual component shares the existing ship actor root at identity. Its
centreline is local X=-1400 cm, bow is +Y, and working deck is Z=200 cm. The
original nine hidden physical meshes retain their transforms and collisions,
including `ShipHull` (4500×28200×550 cm) and `ShipDeck` (4400×28000×20 cm).
No container positions, deck grid, vessel input data or shore-crane targets change.

The active three-vessel layout still applies its existing Y scale of 210/285 and
actor Z offset of 250 cm. The visible silhouette is fitted to the existing authored
envelope, rather than imposing the real vessel's roughly 209×30 m dimensions on
the wider simulator deck. The ship pose/pivot, wave motion, velocities and cargo
ownership/attachment paths remain authoritative and unchanged.

The three deck cranes are static visual fittings, parked longitudinally in the
outboard strip to preserve the existing cargo grid and shore-crane working path.
They are not independently operable cargo-handling actors. The vessel asset has
no baked container stacks; the preview uses separate sample containers.

`PortSim.AuthoredExterior` protects the new material slots from the generic
terminal palette. The exterior has no collision; the existing hull/deck provide
the simulation collision surfaces.

## Geometry budget

UE render data for the new exterior only (cargo and legacy functional parts excluded):

| LOD | Screen-size threshold | Vertices | Triangles |
|---|---:|---:|---:|
| 0 | 1.0 | 2,268 | 1,176 |
| 1 | 0.22 | 1,128 | 588 |
| 2 | 0.09 | 546 | 258 |
| 3 | 0.035 | 190 | 94 |

One shared mesh, eight opaque material slots, one 1024×512 lettering/window atlas.
Three simultaneously present hull exteriors total 3,528 LOD0 triangles. Screen
size drives LOD automatically; this is not a measured FPS result.

## Regeneration and validation

- Source `.blend`, `.fbx`, atlas PNG: `PortSim/Content/PortSim/Assets/SourceFiles/ErasmusNinja/`.
- UE mesh/materials/texture: `/Game/PortSim/Assets/Models/ErasmusNinja/`.
- `create_erasmus_ninja.py`: Blender authoring. Editable source uses simulator
  coordinates; FBX export pre-reflects Y and reverses winding to compensate the
  export/import handedness conversion, including open atlas quads.
- `import_erasmus_ninja.py`: UE Python commandlet with
  `PythonScriptPlugin,EditorScriptingUtilities`; validates budget, four LODs,
  centreline, envelope and bow/stern direction. Report:
  `Saved/Reports/ErasmusNinja_Import.json`.
- `preview_erasmus_ninja.py`: actual ship actor at berth scale, with separate
  studio cargo. Optional `-EquipmentFarLOD` forces LOD3 for visual review.

Passed: UE 5.6 Editor build; 13 native tests covering exterior/collision datums,
four LODs, actor scaling, attached cargo/wave pose, arrival placement/access,
stowage safety, sea state, input validation and checkpoint restoration; fleet
layout test; wave-driven STS pickup test. No unrelated yard-planning or operating
specification changes are included.
