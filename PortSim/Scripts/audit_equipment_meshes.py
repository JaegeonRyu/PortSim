"""Read-only UE audit; reports imported render geometry, not Blender polygons."""
import unreal,json
from pathlib import Path
specs=[('RotemAGV','SM_RotemAGV_Body',1,129316,72416),('RotemAGV','SM_RotemAGV_Tire',4,24448,12092),
 ('RotemAGV','SM_RotemAGV_Hub',4,26400,13548),('DGTARMG','SM_DGT_RMG_Frame',1,77109,42024),('DGTARMG','SM_DGT_RMG_Trolley',1,9488,4912)]
totals={};rows=[]
subsystem=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem) or unreal.new_object(unreal.StaticMeshEditorSubsystem)
for folder,name,copies,old_v,old_t in specs:
    mesh=unreal.load_asset('/Game/PortSim/Assets/Models/'+folder+'/'+name)
    levels=[dict(vertices=mesh.get_num_vertices(i),triangles=mesh.get_num_triangles(i)) for i in range(mesh.get_num_lods())]
    assert len(levels)==4 and all(l['triangles']>0 for l in levels)
    sizes=list(subsystem.get_lod_screen_sizes(mesh))
    assert all(abs(a-b)<.001 for a,b in zip(sizes,[1,.22,.09,.035])) and len(sizes)==4
    assert all(levels[i+1]['triangles']<=levels[i]['triangles'] for i in range(3))
    assert levels[0]['triangles']<old_t*.2
    row=dict(name=name,copies=copies,old_vertices=old_v,old_triangles=old_t,lods=levels,material_slots=len(mesh.static_materials));rows.append(row)
    t=totals.setdefault(folder,dict(old_vertices=0,old_triangles=0,lods=[dict(vertices=0,triangles=0) for i in range(4)]))
    t['old_vertices']+=copies*old_v;t['old_triangles']+=copies*old_t
    for i,l in enumerate(levels):
        for k in ('vertices','triangles'):t['lods'][i][k]+=copies*l[k]
for key,t in totals.items():
    t['triangle_reduction_percent']=100*(1-t['lods'][0]['triangles']/t['old_triangles'])
    assert t['lods'][0]['triangles'] < (5000 if key=='RotemAGV' else 8000)
report=dict(basis='UE render data; authored exterior only; excludes cargo/legacy functional components',screen_sizes=[1,.22,.09,.035],meshes=rows,per_vehicle=totals)
out=Path(unreal.Paths.project_saved_dir())/'Reports/EquipmentOptimization.json';out.write_text(json.dumps(report,indent=2))
unreal.log('EQUIPMENT_OPTIMIZATION_PASS '+json.dumps(totals))
