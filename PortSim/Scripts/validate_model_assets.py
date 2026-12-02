"""Validate source assets without relying on the author's derived-data cache."""
import json
import unreal

registry=unreal.AssetRegistryHelpers.get_asset_registry()
registry.scan_paths_synchronous(['/Game/PortSim/Assets/Models'],True)
rows=[]
for data in registry.get_assets_by_path('/Game/PortSim/Assets/Models',True):
    if str(data.asset_class_path.asset_name)!='StaticMesh':continue
    path=str(data.package_name)
    unreal.log('PORTSIM_ASSET_BEGIN '+path)
    mesh=unreal.load_asset(path)
    levels=[dict(vertices=mesh.get_num_vertices(i),triangles=mesh.get_num_triangles(i))
            for i in range(mesh.get_num_lods())]
    if not levels or any(x['vertices']<=0 or x['triangles']<=0 for x in levels):
        raise RuntimeError('Empty mesh/LOD: '+path+' '+str(levels))
    if '/Container_Quaternius/' not in path and len(levels)!=4:
        raise RuntimeError('Expected four LODs: '+path)
    if any(s.material_interface is None for s in mesh.static_materials):
        raise RuntimeError('Unassigned material: '+path)
    rows.append(dict(path=path,lods=levels))
    unreal.log('PORTSIM_ASSET_OK '+json.dumps(rows[-1]))
if len(rows)!=13:raise RuntimeError('Expected 13 tracked model meshes, found '+str(len(rows)))
unreal.log('PORTSIM_ASSET_CHECK_PASS 13')
