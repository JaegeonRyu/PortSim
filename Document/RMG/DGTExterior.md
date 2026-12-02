# DGT ARMG exterior

Reference: [DGT equipment introduction](https://www.dgtbusan.com/DGT/terminal/equipment),
ARMG photographs `img_armg_01.jpg` through `img_armg_03.jpg` under
`/DGT/resources/images/home/terminal/armg/` (viewed 2026-11-25).

The orange twin box girders, four portal legs, side bracing, multiwheel rail
bogies, switchback stairs, top service walkways, cable reel, electrical room and
BPA / Dongwon / HJSC sign panels are reconstructed as simplified shared meshes.
The visible trolley has a frame, hoist drums, motors and guardrails. The existing
telescopic spreader keeps its working geometry and gains orange/yellow paint.
Small fasteners, exact internal machinery, OEM CAD and outer-block cantilever
variants are outside this exterior change.

The active `APortWorkingCrane` RMG receives two collision-free components:
`DGT_RMG_Frame` follows the gantry root, and `DGT_RMG_Trolley` follows the existing
trolley's position/rotation without inheriting its legacy cube scale. The frame
is fitted to the configured rail gauge and beam height (currently 32 m / 26 m).
These are existing simulation dimensions, not a new claim about the photographed
crane's measured dimensions. Travel range, sensors, collision legs, pickup
controller, rope endpoints, spreader telescoping and locks remain unchanged.
STS cranes do not receive this exterior. The unused legacy `APortRMGActor` is
not the active terminal crane and is not changed.

## Editable assets

- `PortSim/Content/PortSim/Assets/SourceFiles/DGTARMG/`: Blender and FBX sources.
- `/Game/PortSim/Assets/Models/DGTARMG/`: two imported meshes and six materials.
- `PortSim/Scripts/create_dgt_rmg.py`: Blender background generation.
- `PortSim/Scripts/import_dgt_rmg.py`: UE Python commandlet import; enable
  `PythonScriptPlugin,EditorScriptingUtilities` for the commandlet.
- `PortSim/Scripts/preview_dgt_rmg.py`: temporary editor asset studio with a
  suspended example container; output `Saved/Screenshots/DGT_RMG_Studio.png`.
  The studio arranges the assets for review; live attachment behavior is checked
  separately by the native tests.

## Validation

UE 5.6 Editor build, `TestRMG.ps1` (profile, AGV handover, exterior attachment
invariants, normal and fault pickup/placement cases), and `TestEquipment.ps1`.
The exterior test checks loaded assets, collision isolation, independent trolley
travel, gantry travel, correct scale and preserved spreader/rope/collision parts.
