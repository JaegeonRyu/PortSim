"""Shared UE import helpers: opaque atlases and four screen-size driven LODs."""
import unreal

def surface_material(root,folder,prefix):
    task=unreal.AssetImportTask();task.filename=str(root/('T_'+prefix+'_Surface.png'))
    task.destination_path=folder;task.automated=True;task.replace_existing=True;task.save=True
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    texture=unreal.load_asset(folder+'/T_'+prefix+'_Surface')
    path=folder+'/M_'+prefix+'_Atlas'
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        mat=unreal.load_asset(path)
        metal=unreal.MaterialEditingLibrary.get_material_property_input_node(mat,unreal.MaterialProperty.MP_METALLIC)
        if metal is None:metal=unreal.MaterialEditingLibrary.create_material_expression(mat,unreal.MaterialExpressionConstant)
        metal.set_editor_property('r',.35 if prefix=='AGV' else .25)
        unreal.MaterialEditingLibrary.connect_material_property(metal,'',unreal.MaterialProperty.MP_METALLIC)
        unreal.MaterialEditingLibrary.recompile_material(mat);unreal.EditorAssetLibrary.save_loaded_asset(mat);return mat
    mat=unreal.AssetToolsHelpers.get_asset_tools().create_asset('M_'+prefix+'_Atlas',folder,unreal.Material,unreal.MaterialFactoryNew())
    node=unreal.MaterialEditingLibrary.create_material_expression(mat,unreal.MaterialExpressionTextureSample)
    node.set_editor_property('texture',texture)
    unreal.MaterialEditingLibrary.connect_material_property(node,'RGB',unreal.MaterialProperty.MP_BASE_COLOR)
    rough=unreal.MaterialEditingLibrary.create_material_expression(mat,unreal.MaterialExpressionConstant);rough.set_editor_property('r',.6)
    unreal.MaterialEditingLibrary.connect_material_property(rough,'',unreal.MaterialProperty.MP_ROUGHNESS)
    unreal.MaterialEditingLibrary.recompile_material(mat);unreal.EditorAssetLibrary.save_loaded_asset(mat);return mat

def lods(mesh,ratios=(1.,.5,.22,.08)):
    # FastBuild requires an authored MeshDescription for EVERY LOD. Our lower
    # LODs are reduction recipes, so they must use the editor mesh builder.
    # A warm DDC can hide this until a teammate opens the asset on a new PC.
    # Recreate legacy FastBuild assets with repair_equipment_assets.py first;
    # bDoFastBuild is protected and cannot be changed through UE Python.
    subsystem=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    if subsystem is None:subsystem=unreal.new_object(unreal.StaticMeshEditorSubsystem)
    options=unreal.StaticMeshReductionOptions();options.auto_compute_lod_screen_size=False
    levels=[]
    if len(ratios)!=4:raise ValueError('Four LOD ratios required')
    for ratio,size in zip(ratios,(1.,.22,.09,.035)):
        setting=unreal.StaticMeshReductionSettings();setting.percent_triangles=ratio;setting.screen_size=size;levels.append(setting)
    options.reduction_settings=levels
    subsystem.set_lods(mesh,options)
    if not subsystem.set_lod_screen_sizes(mesh,[1.,.22,.09,.035]):raise RuntimeError('LOD screen sizes rejected')
    unreal.EditorAssetLibrary.save_loaded_asset(mesh)
    rows=[dict(lod=i,vertices=mesh.get_num_vertices(i),triangles=mesh.get_num_triangles(i)) for i in range(mesh.get_num_lods())]
    unreal.log('EQUIPMENT_LODS '+mesh.get_name()+' '+str(rows))
    if len(rows)!=4:raise RuntimeError('Expected four LODs: '+mesh.get_name())
    if any(r['vertices']<=0 or r['triangles']<=0 for r in rows):raise RuntimeError('Empty generated LOD: '+mesh.get_name())
    # UE's reducer has a small-mesh floor; 64-triangle hubs are already below
    # the useful reduction budget and may remain identical across LODs.
    if rows[0]['triangles']>128 and rows[3]['triangles']>=rows[0]['triangles']:raise RuntimeError('LOD reduction failed')
    return rows
