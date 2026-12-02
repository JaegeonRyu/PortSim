# Equipment mesh optimization — 2026-11-25

Measured from imported UE render data, not Blender's editable vertex count.
Totals cover the authored exterior only, including four tires and four hubs per
AGV. Cargo, existing collision placeholders, ropes, telescopic spreader parts,
sensors and dynamic ID text are excluded consistently before and after.

| Vehicle | Previous LOD0 triangles | New LOD0 triangles | Reduction | Previous UE vertices | New UE vertices |
|---|---:|---:|---:|---:|---:|
| AGV | 174,976 | 2,552 | 98.54% | 332,708 | 3,968 |
| RMG | 46,936 | 4,448 | 90.52% | 86,597 | 8,240 |

| LOD | Screen-size threshold | AGV triangles | RMG triangles |
|---|---:|---:|---:|
| 0 | 1.0 | 2,552 | 4,448 |
| 1 | 0.22 | 1,508 | 2,224 |
| 2 | 0.09 | 950 | 978 |
| 3 | 0.035 | 672 | 380 |

LOD selection uses projected screen size, so it responds to viewing distance,
field of view and mesh bounds rather than a fixed metre distance. Tiny 64-triangle
hubs reach UE's reducer floor and remain unchanged across the four levels.

The geometry sum for 60 AGVs + 46 RMGs falls from 12,657,616 to 357,728 triangles
at LOD0 (97.17% reduction). This is a fleet geometry budget, not the number of
triangles visible in any particular frame, nor a measured FPS improvement.

## Changes

- 20-sided AGV tire (76 triangles), 16-sided hub with a printed ring/bolt face
  (64 triangles); no geometric tread blocks, nuts or cooling-hole cylinders.
- One 1024×512 opaque atlas per equipment family for lettering and small details.
  AGV manufacturer/operator names, cabinet seams/latches and wheel-face details
  use atlas quads. RMG signs use the same approach. Textures receive normal mipmaps.
- Remove repeated box bevels, reduce RMG cylinder tessellation and guardrail posts.
- Preserve material/color regions, overall silhouette, four wheel pivots, RMG
  moving references, all original collision/control and cargo handover interfaces.
- Four automatically selected LODs generated during import, with explicit screen
  sizes and audited non-increasing triangle counts.

`PortSim/Scripts/equipment_atlas.py` supplies the atlas and quad UV helpers.
`equipment_lods.py` configures UE materials and LODs; both import scripts use it.
`audit_equipment_meshes.py` verifies actual imported geometry budgets, four LODs
and screen sizes, and writes `Saved/Reports/EquipmentOptimization.json`.

Regenerate with the existing `create_rotem_agv.py` / `create_dgt_rmg.py` Blender
scripts, then their respective UE import scripts. The reusable helper files must
remain beside those scripts. `preview_rotem_agv.py` and `preview_dgt_rmg.py` accept
`-EquipmentFarLOD` to force LOD3 for visual review; normal preview uses automatic
LOD selection.

Validation: imported geometry/LOD audit, native AGV physics/emergency cases,
RMG profile/handover/exterior attachment cases, fleet layout, RMG alignment/trial
lift/final placement, rendered loaded AGV motion, and near/far exterior review.
