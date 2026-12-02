"""UE Python commandlet import + validated fleet-scale geometry/LOD budget."""
import unreal,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from equipment_lods import surface_material,lods
root=Path(unreal.Paths.project_dir());folder='/Game/PortSim/Assets/Models/DGTSTS'
source=root/'Content/PortSim/Assets/SourceFiles/DGTSTS'
tools=unreal.AssetToolsHelpers.get_asset_tools();materials={}
for name,color,metal in [('Blue',(.012,.12,.38),.25),('Steel',(.045,.065,.085),.65),('Silver',(.42,.48,.53),.6),('Safety',(.96,.65,.015),.25)]:
    path=folder+'/M_STS_'+name
    if unreal.EditorAssetLibrary.does_asset_exist(path):materials['STS_'+name]=unreal.load_asset(path);continue
    mat=tools.create_asset('M_STS_'+name,folder,unreal.Material,unreal.MaterialFactoryNew())
    node=unreal.MaterialEditingLibrary.create_material_expression(mat,unreal.MaterialExpressionConstant3Vector);node.set_editor_property('constant',unreal.LinearColor(*color,1))
    unreal.MaterialEditingLibrary.connect_material_property(node,'',unreal.MaterialProperty.MP_BASE_COLOR)
    for value,prop in ((metal,unreal.MaterialProperty.MP_METALLIC),(.48,unreal.MaterialProperty.MP_ROUGHNESS)):
        n=unreal.MaterialEditingLibrary.create_material_expression(mat,unreal.MaterialExpressionConstant);n.set_editor_property('r',value);unreal.MaterialEditingLibrary.connect_material_property(n,'',prop)
    unreal.MaterialEditingLibrary.recompile_material(mat);unreal.EditorAssetLibrary.save_loaded_asset(mat);materials['STS_'+name]=mat
materials['STS_Atlas']=(unreal.load_asset(folder+'/M_STS_Atlas') if '-STSPortalOnly' in unreal.SystemLibrary.get_command_line() else surface_material(source,folder,'STS'));report=[]
for part in ('Portal','WaterBoom','LandBoom','Trolley'):
    if '-STSPortalOnly' in unreal.SystemLibrary.get_command_line() and part!='Portal':
        mesh=unreal.load_asset(folder+'/SM_DGT_STS_'+part)
        levels=[dict(lod=i,vertices=mesh.get_num_vertices(i),triangles=mesh.get_num_triangles(i)) for i in range(mesh.get_num_lods())]
        report.append(dict(part=part,lods=levels,material_slots=len(mesh.static_materials)))
        continue
    name='SM_DGT_STS_'+part;options=unreal.FbxImportUI()
    options.import_mesh=True;options.import_as_skeletal=False;options.import_materials=False;options.import_textures=False
    options.automated_import_should_detect_type=False;options.mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH
    options.static_mesh_import_data.combine_meshes=True;options.static_mesh_import_data.auto_generate_collision=False;options.static_mesh_import_data.generate_lightmap_u_vs=False
    task=unreal.AssetImportTask();task.filename=str(source/(name+'.fbx'));task.destination_path=folder;task.destination_name=name
    task.automated=True;task.replace_existing=True;task.save=True;task.options=options;task.factory=unreal.FbxFactory();tools.import_asset_tasks([task])
    mesh=unreal.load_asset(folder+'/'+name)
    if not isinstance(mesh,unreal.StaticMesh):raise RuntimeError('Missing '+name)
    for i,slot in enumerate(mesh.static_materials):mesh.set_material(i,materials[str(slot.material_slot_name)])
    levels=lods(mesh);report.append(dict(part=part,lods=levels,material_slots=len(mesh.static_materials)))
totals=[dict(lod=i,vertices=sum(r['lods'][i]['vertices'] for r in report),triangles=sum(r['lods'][i]['triangles'] for r in report)) for i in range(4)]
assert totals[0]['triangles']<8000 and totals[3]['triangles']<1500
out=root/'Saved/Reports/DGTSTS_Import.json';out.write_text(json.dumps(dict(meshes=report,per_crane=totals),indent=2))
unreal.log('PORTSIM_DGT_STS_IMPORT_PASS '+json.dumps(totals))
