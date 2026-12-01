# DGT STS exterior — 2026-11-27

Reference: [DGT equipment introduction](https://www.dgtbusan.com/DGT/terminal/equipment),
STS photographs `/DGT/resources/images/home/terminal/sts/img_sts01.jpg` through
`img_sts03.jpg`. The blue portal, long working boom, upper truss/towers, diagonal
stays, machinery house, bogies, access stairs, trolley and yellow spreader follow
their main visible forms. Small fasteners, internal machinery and exact OEM CAD
are omitted. Branding is printed on a shared 1024×512 atlas, not mesh letters.

The photos show DGT's double-trolley equipment. This exterior preserves PortSim's
existing single controlled trolley/hoist, sensors, drives and cargo ownership
state machine; it does not introduce a second independently working trolley or
claim to reproduce DGT's full mechanical/control arrangement. Upper machinery
and truss are fixed visual structure. Boom folding is not a new simulated action.

## Fit and motion

Four collision-free meshes are added only to active STS `APortWorkingCrane`
actors. Portal and booms follow gantry rail travel. The authored trolley follows
the existing moving trolley reference without inheriting its legacy cube scale.
The original leg collisions, sensor anchors, rope endpoints, telescopic spreader,
locks and container pickup/release coordinates remain intact.

The portal is authored from the waterside rail at local X=0, with a 30.48 m span.
The two reach meshes are independently scaled to configured outreach/backreach,
anchored at the waterside and landside rail respectively. All three structures
fit their working beam elevation to the configured trolley height. The source
baseline is a 63.5 m outreach, 25 m backreach and 44 m beam height. These are
PortSim's existing reference/configuration values, not measured DGT as-built
dimensions. DGT's advertised lift height does not overwrite simulation settings.

## Imported geometry budget

UE render data, per crane, four new exterior meshes only:

| LOD | Projected screen-size threshold | Vertices | Triangles |
|---|---:|---:|---:|
| 0 | 1.0 | 8,616 | 4,500 |
| 1 | 0.22 | 4,872 | 2,260 |
| 2 | 0.09 | 2,244 | 1,032 |
| 3 | 0.035 | 990 | 458 |

Cargo, original ropes, collision placeholders, sensor meshes, telescope/lock
parts and dynamic ID text are excluded. Nine STS exteriors total 40,500 triangles
at LOD0 before visibility/LOD selection. No FPS improvement is inferred from this.

## Rebuild and validation

- Blender source and FBX: `PortSim/Content/PortSim/Assets/SourceFiles/DGTSTS/`.
- Imported assets: `/Game/PortSim/Assets/Models/DGTSTS/`.
- `create_dgt_sts.py` generates source; `import_dgt_sts.py` imports and checks
  LOD counts/geometry budget. Keep `equipment_atlas.py` and `equipment_lods.py`
  alongside them. UE import uses PythonScriptPlugin,EditorScriptingUtilities.
- `preview_dgt_sts.py` arranges assets in a temporary UE studio, with optional
  `-EquipmentFarLOD` for LOD3. The example suspended container is a studio prop;
  live attachment behavior is checked independently by native/integration tests.
- `PortSim.STS.ExteriorAttachments` checks independent gauge/outreach/backreach
  adaptation, cart/gantry motion, scale isolation and preserved functional parts.
- Passed: UE 5.6 Editor build; 7 STS native tests (including exterior attachment,
  profile, suspension/drives, sensors and coordinated travel); 8 STS pickup cases
  (including eccentric load, injected pickup failures and wave motion); fleet
  layout and the existing RMG native tests. Near and forced-LOD3 studio renders
  were reviewed.
- Additional terminal-wide sensor/lock/overload injection runs could not reach
  the injected faults: setup stopped at `Could not create supported pre-discharge
  yard plan`, including a retry with environment seed 20261006. These integration
  scenarios are not claimed as passing. Logs: `Saved/Logs/DGTSTSFault_*.log`.
