"""Recreate four legacy FastBuild meshes from tracked FBX; keep paths/materials."""
import sys
from pathlib import Path
import unreal
sys.path.insert(0,str(Path(__file__).resolve().parent))
from equipment_lods import lods

root=Path(unreal.Paths.project_dir())
tools=unreal.AssetToolsHelpers.get_asset_tools()
for group,name in [('DGTSTS','SM_DGT_STS_WaterBoom'),('DGTSTS','SM_DGT_STS_LandBoom'),
                   ('DGTSTS','SM_DGT_STS_Trolley'),('ErasmusNinja','SM_ErasmusNinja')]:
    folder='/Game/PortSim/Assets/Models/'+group
    path=folder+'/'+name
    source=root/'Content/PortSim/Assets/SourceFiles'/group/(name+'.fbx')
    if not source.is_file():raise RuntimeError('Missing source: '+str(source))
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        raise RuntimeError('Back up and remove the legacy file before starting Unreal: '+path)
    opt=unreal.FbxImportUI()
    opt.import_mesh=True;opt.import_as_skeletal=False;opt.import_materials=False;opt.import_textures=False
    opt.automated_import_should_detect_type=False;opt.mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH
    opt.static_mesh_import_data.combine_meshes=True
    opt.static_mesh_import_data.auto_generate_collision=False
    opt.static_mesh_import_data.generate_lightmap_u_vs=False
    task=unreal.AssetImportTask();task.filename=str(source);task.destination_path=folder;task.destination_name=name
    task.automated=True;task.save=True;task.options=opt;task.factory=unreal.FbxFactory()
    tools.import_asset_tasks([task])
    mesh=unreal.load_asset(path)
    for i,slot in enumerate(mesh.static_materials):
        material=unreal.load_asset(folder+'/M_'+str(slot.material_slot_name))
        if material is None:raise RuntimeError('Missing material '+str(slot.material_slot_name))
        mesh.set_material(i,material)
    lods(mesh)
    unreal.log('PORTSIM_ASSET_REPAIRED '+path)
unreal.log('PORTSIM_ASSET_REPAIR_PASS')
