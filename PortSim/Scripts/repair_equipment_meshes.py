"""Rebuild imported equipment render data before saving UE 5.6 assets."""
from pathlib import Path
import json
import unreal
root = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
subsystem = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem) or unreal.new_object(unreal.StaticMeshEditorSubsystem)
report = []
paths = []
for folder in ('CMAAntoine', 'DGTARMG', 'DGTSTS', 'ErasmusNinja', 'RotemAGV'):
    paths.extend(path for path in unreal.EditorAssetLibrary.list_assets('/Game/PortSim/Assets/Models/' + folder)
                 if path.rsplit('/', 1)[-1].startswith('SM_'))
for path in sorted(paths):
    unreal.log('REPAIR_BEGIN ' + path)
    mesh = unreal.load_asset(path)
    unreal.SystemLibrary.execute_console_command(world, 'set ' + mesh.get_path_name() + ' bDoFastBuild False')
    settings = subsystem.get_lod_build_settings(mesh, 0)
    settings.use_full_precision_u_vs = True
    subsystem.set_lod_build_settings(mesh, 0, settings)
    options = unreal.StaticMeshReductionOptions()
    options.auto_compute_lod_screen_size = False
    ratios = (1., .8, .6, .4) if mesh.get_name() == 'SM_CMAAntoine' else (1., .5, .22, .08)
    levels = []
    for ratio, size in zip(ratios, (1., .22, .09, .035)):
        entry = unreal.StaticMeshReductionSettings()
        entry.percent_triangles = ratio
        entry.screen_size = size
        levels.append(entry)
    options.reduction_settings = levels
    subsystem.set_lods(mesh, options)
    counts = [mesh.get_num_triangles(i) for i in range(mesh.get_num_lods())]
    if len(counts) != 4 or min(counts) <= 0:
        raise RuntimeError(f'{path} invalid LOD triangles {counts}')
    if not unreal.EditorAssetLibrary.save_loaded_asset(mesh, only_if_is_dirty=False):
        raise RuntimeError('Save failed ' + path)
    report.append(dict(path=path, triangles=counts))
    unreal.log('REPAIR_SAVED ' + path + ' ' + str(counts))
output = root/'Saved/AssetCompileRepair/repaired.json'
output.parent.mkdir(parents=True, exist_ok=True)
output.write_text(json.dumps(report, indent=2))
unreal.log('EQUIPMENT_REPAIR_PASS')
