"""UE commandlet with PythonScriptPlugin,EditorScriptingUtilities enabled."""
import unreal, json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from equipment_lods import surface_material,lods
root=Path(unreal.Paths.project_dir());folder='/Game/PortSim/Assets/Models/DGTARMG'
tools=unreal.AssetToolsHelpers.get_asset_tools();materials={}
palette={'Orange':((.95,.205,.025),.25),'Steel':((.07,.09,.11),.65),
    'Silver':((.48,.53,.57),.75),'Safety':((.95,.65,.015),.25),
    'Sign':((.92,.94,.95),0),'Letter':((.005,.045,.22),0)}
for name,(color,metal) in palette.items():
    key='RMG_'+name;path=folder+'/M_'+key
    if unreal.EditorAssetLibrary.does_asset_exist(path):materials[key]=unreal.load_asset(path);continue
    mat=tools.create_asset('M_'+key,folder,unreal.Material,unreal.MaterialFactoryNew())
    node=unreal.MaterialEditingLibrary.create_material_expression(mat,unreal.MaterialExpressionConstant3Vector)
    node.set_editor_property('constant',unreal.LinearColor(*color,1))
    unreal.MaterialEditingLibrary.connect_material_property(node,'',unreal.MaterialProperty.MP_BASE_COLOR)
    for v,prop in ((metal,unreal.MaterialProperty.MP_METALLIC),(.45,unreal.MaterialProperty.MP_ROUGHNESS)):
        n=unreal.MaterialEditingLibrary.create_material_expression(mat,unreal.MaterialExpressionConstant);n.set_editor_property('r',v)
        unreal.MaterialEditingLibrary.connect_material_property(n,'',prop)
    unreal.MaterialEditingLibrary.recompile_material(mat);unreal.EditorAssetLibrary.save_loaded_asset(mat);materials[key]=mat
materials['RMG_Atlas']=surface_material(root/'Content/PortSim/Assets/SourceFiles/DGTARMG',folder,'RMG')
report=[]
for part in ('Frame','Trolley'):
    name='SM_DGT_RMG_'+part
    opt=unreal.FbxImportUI();opt.import_mesh=True;opt.import_as_skeletal=False
    opt.import_materials=False;opt.import_textures=False;opt.automated_import_should_detect_type=False
    opt.mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH
    opt.static_mesh_import_data.combine_meshes=True;opt.static_mesh_import_data.auto_generate_collision=False
    opt.static_mesh_import_data.generate_lightmap_u_vs=False
    task=unreal.AssetImportTask();task.filename=str(root/'Content/PortSim/Assets/SourceFiles/DGTARMG'/(name+'.fbx'))
    task.destination_path=folder;task.destination_name=name;task.automated=True;task.replace_existing=True;task.save=True
    task.options=opt;task.factory=unreal.FbxFactory();tools.import_asset_tasks([task])
    mesh=unreal.load_asset(folder+'/'+name)
    if not isinstance(mesh,unreal.StaticMesh):raise RuntimeError('Missing '+name)
    for i,slot in enumerate(mesh.static_materials):mesh.set_material(i,materials[str(slot.material_slot_name)])
    unreal.EditorAssetLibrary.save_loaded_asset(mesh)
    b=mesh.get_bounds();e=b.box_extent
    if part=='Frame' and not (1700<e.x<2100 and 900<e.y<1200 and 1300<e.z<1500):raise RuntimeError('Unexpected frame bounds '+str(e))
    report.append(dict(part=part,origin=[b.origin.x,b.origin.y,b.origin.z],extent=[e.x,e.y,e.z],lods=lods(mesh)))
out=root/'Saved/Reports/DGTRMG_Import.json';out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(report,indent=2))
unreal.log('PORTSIM_DGT_RMG_IMPORT_PASS '+json.dumps(report))
