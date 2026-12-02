"""Import fitted ship exterior, assign PBR/atlas materials and four LODs."""
import unreal,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from equipment_lods import surface_material,lods
root=Path(unreal.Paths.project_dir());source=root/'Content/PortSim/Assets/SourceFiles/HMMSky';folder='/Game/PortSim/Assets/Models/HMMSky'
tools=unreal.AssetToolsHelpers.get_asset_tools();materials={}
palette={'Blue':((.008,.035,.16),.15),'Antifouling':((.36,.045,.028),.15),'Deck':((.025,.19,.085),.15),
 'House':((.79,.81,.74),.15),'Windows':((.008,.018,.025),.15),'Lifeboat':((.95,.16,.015),.15),'Hook':((.9,.6,.02),.2)}
for name,(color,metal) in palette.items():
    key='HMM_'+name;path=folder+'/M_'+key
    if unreal.EditorAssetLibrary.does_asset_exist(path):materials[key]=unreal.load_asset(path);continue
    m=tools.create_asset('M_'+key,folder,unreal.Material,unreal.MaterialFactoryNew())
    n=unreal.MaterialEditingLibrary.create_material_expression(m,unreal.MaterialExpressionConstant3Vector);n.set_editor_property('constant',unreal.LinearColor(*color,1));unreal.MaterialEditingLibrary.connect_material_property(n,'',unreal.MaterialProperty.MP_BASE_COLOR)
    for value,prop in ((metal,unreal.MaterialProperty.MP_METALLIC),(.64,unreal.MaterialProperty.MP_ROUGHNESS)):
        n=unreal.MaterialEditingLibrary.create_material_expression(m,unreal.MaterialExpressionConstant);n.set_editor_property('r',value);unreal.MaterialEditingLibrary.connect_material_property(n,'',prop)
    unreal.MaterialEditingLibrary.recompile_material(m);unreal.EditorAssetLibrary.save_loaded_asset(m);materials[key]=m
materials['HMM_Atlas']=surface_material(source,folder,'HMM')
opt=unreal.FbxImportUI();opt.import_mesh=True;opt.import_as_skeletal=False;opt.import_materials=False;opt.import_textures=False
opt.automated_import_should_detect_type=False;opt.mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH
opt.static_mesh_import_data.combine_meshes=True;opt.static_mesh_import_data.auto_generate_collision=False;opt.static_mesh_import_data.generate_lightmap_u_vs=False
task=unreal.AssetImportTask();task.filename=str(source/'SM_HMMSky.fbx');task.destination_path=folder;task.destination_name='SM_HMMSky'
task.automated=True;task.replace_existing=True;task.save=True;task.options=opt;task.factory=unreal.FbxFactory();tools.import_asset_tasks([task])
mesh=unreal.load_asset(folder+'/SM_HMMSky')
if not isinstance(mesh,unreal.StaticMesh):raise RuntimeError('Missing ship mesh')
for i,slot in enumerate(mesh.static_materials):mesh.set_material(i,materials[str(slot.material_slot_name)])
# Preserve the rounded, closed forecastle silhouette even in far views. The
# entire hull is already inexpensive, so aggressive 8% reduction is unnecessary.
levels=lods(mesh,(1.,.65,.4,.22));b=mesh.get_bounds();e=b.box_extent
geometry=json.loads((root.parent/'Document/ModelValidation/HMMSky.json').read_text())
assert geometry['boundary_edges']==0 and geometry['nonmanifold_edges']==0 and geometry['degenerate_faces']==0
assert geometry['island_cargo_clearance_cm']>200
assert geometry['bow_direction_local_y']==-1 and geometry['superstructure_layout']=='single_stern_cluster'
assert levels[0]['triangles']<=3000 and levels[3]['triangles']<800
assert geometry['atlas_u_compensated_faces']==14
assert 2200<e.x<2300 and 14800<e.y<15000 and abs(b.origin.x+1400)<2
assert -200<b.origin.y<-160, 'Bow must face -Y after FBX import'
report=dict(lods=levels,geometry_validation=geometry,origin=[b.origin.x,b.origin.y,b.origin.z],extent=[e.x,e.y,e.z],material_slots=len(mesh.static_materials))
(root/'Saved/Reports/HMMSky_Import.json').write_text(json.dumps(report,indent=2))
unreal.log('PORTSIM_HMM_IMPORT_PASS '+json.dumps(report))
