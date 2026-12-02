"""Import fitted ship exterior, assign PBR/atlas materials and four LODs."""
import unreal,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from equipment_lods import surface_material,lods
root=Path(unreal.Paths.project_dir());source=root/'Content/PortSim/Assets/SourceFiles/ErasmusNinja';folder='/Game/PortSim/Assets/Models/ErasmusNinja'
tools=unreal.AssetToolsHelpers.get_asset_tools();materials={}
palette={'Hull':((.13,.145,.15),.2),'Antifouling':((.27,.035,.018),.2),'Deck':((.16,.19,.17),.2),
 'House':((.8,.82,.77),.1),'Windows':((.012,.025,.035),.2),'Lifeboat':((.96,.18,.02),.2),'Hook':((.9,.6,.02),.2)}
for name,(color,metal) in palette.items():
    key='SHIP_'+name;path=folder+'/M_'+key
    if unreal.EditorAssetLibrary.does_asset_exist(path):materials[key]=unreal.load_asset(path);continue
    m=tools.create_asset('M_'+key,folder,unreal.Material,unreal.MaterialFactoryNew())
    n=unreal.MaterialEditingLibrary.create_material_expression(m,unreal.MaterialExpressionConstant3Vector);n.set_editor_property('constant',unreal.LinearColor(*color,1));unreal.MaterialEditingLibrary.connect_material_property(n,'',unreal.MaterialProperty.MP_BASE_COLOR)
    for value,prop in ((metal,unreal.MaterialProperty.MP_METALLIC),(.64,unreal.MaterialProperty.MP_ROUGHNESS)):
        n=unreal.MaterialEditingLibrary.create_material_expression(m,unreal.MaterialExpressionConstant);n.set_editor_property('r',value);unreal.MaterialEditingLibrary.connect_material_property(n,'',prop)
    unreal.MaterialEditingLibrary.recompile_material(m);unreal.EditorAssetLibrary.save_loaded_asset(m);materials[key]=m
materials['SHIP_Atlas']=surface_material(source,folder,'SHIP')
opt=unreal.FbxImportUI();opt.import_mesh=True;opt.import_as_skeletal=False;opt.import_materials=False;opt.import_textures=False
opt.automated_import_should_detect_type=False;opt.mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH
opt.static_mesh_import_data.combine_meshes=True;opt.static_mesh_import_data.auto_generate_collision=False;opt.static_mesh_import_data.generate_lightmap_u_vs=False
task=unreal.AssetImportTask();task.filename=str(source/'SM_ErasmusNinja.fbx');task.destination_path=folder;task.destination_name='SM_ErasmusNinja'
task.automated=True;task.replace_existing=True;task.save=True;task.options=opt;task.factory=unreal.FbxFactory();tools.import_asset_tasks([task])
mesh=unreal.load_asset(folder+'/SM_ErasmusNinja')
if not isinstance(mesh,unreal.StaticMesh):raise RuntimeError('Missing ship mesh')
for i,slot in enumerate(mesh.static_materials):mesh.set_material(i,materials[str(slot.material_slot_name)])
levels=lods(mesh);b=mesh.get_bounds();e=b.box_extent
assert levels[0]['triangles']<3000 and levels[3]['triangles']<500
assert 2200<e.x<2300 and 14800<e.y<15000 and abs(b.origin.x+1400)<2
assert 160<b.origin.y<200, 'Bow/stern axes reversed during import'
report=dict(lods=levels,origin=[b.origin.x,b.origin.y,b.origin.z],extent=[e.x,e.y,e.z],material_slots=len(mesh.static_materials))
(root/'Saved/Reports/ErasmusNinja_Import.json').write_text(json.dumps(report,indent=2))
unreal.log('PORTSIM_ERASMUS_IMPORT_PASS '+json.dumps(report))
