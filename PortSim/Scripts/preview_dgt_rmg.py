"""Editor-only asset studio, -ExecCmds="py <this file>". No project map changes."""
import unreal
from pathlib import Path
unreal.EditorLevelLibrary.new_level('/Temp/DGTRMGReview')
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
def mesh(path,pos,scale=unreal.Vector(1,1,1)):
    a=actors.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(*pos))
    a.static_mesh_component.set_static_mesh(unreal.load_asset(path));a.set_actor_scale3d(scale);return a
folder='/Game/PortSim/Assets/Models/DGTARMG/'
mesh(folder+'SM_DGT_RMG_Frame',(0,0,0))
mesh(folder+'SM_DGT_RMG_Trolley',(-300,0,2600))
yellow=unreal.load_asset(folder+'M_RMG_Safety')
for x in (-400,-200):
    for y in (-550,550):mesh('/Engine/BasicShapes/Cylinder',(x,y,2050),unreal.Vector(.04,.04,11))
for y in (-560,560):
    a=mesh('/Engine/BasicShapes/Cube',(-300,y,1480),unreal.Vector(2.44,.4,.45));a.static_mesh_component.set_material(0,yellow)
a=mesh('/Engine/BasicShapes/Cube',(-300,0,1480),unreal.Vector(1,11.2,.3));a.static_mesh_component.set_material(0,yellow)
a=mesh('/Engine/BasicShapes/Cube',(-300,0,1328),unreal.Vector(2.438,12.192,2.591));a.static_mesh_component.set_material(0,unreal.load_asset('/Game/PortSim/Assets/Materials/M_SiteBlue'))
floor=mesh('/Engine/BasicShapes/Cube',(0,0,-10),unreal.Vector(250,250,.1))
floor.static_mesh_component.set_material(0,unreal.load_asset('/Game/PortSim/Assets/Materials/M_SiteBuilding'))
for x in (-1600,1600):
    a=mesh('/Engine/BasicShapes/Cube',(x,0,4),unreal.Vector(.18,100,.08));a.static_mesh_component.set_material(0,unreal.load_asset(folder+'M_RMG_Steel'))
for rotation,intensity in ((unreal.Rotator(-40,-30,0),6),(unreal.Rotator(-25,150,0),3)):
    light=actors.spawn_actor_from_class(unreal.DirectionalLight,unreal.Vector(0,0,4000),rotation);light.light_component.set_intensity(intensity)
camera=actors.spawn_actor_from_class(unreal.CameraActor,unreal.Vector(6200,-8000,4300))
camera.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(camera.get_actor_location(),unreal.Vector(0,0,1350)),False)
camera.camera_component.set_field_of_view(43)
unreal.EditorLevelLibrary.set_level_viewport_camera_info(camera.get_actor_location(),camera.get_actor_rotation())
out=Path(unreal.Paths.project_saved_dir())/'Screenshots/DGT_RMG_Studio.png'
if '-EquipmentFarLOD' in unreal.SystemLibrary.get_command_line():
    for a in actors.get_all_level_actors():
        for part in a.get_components_by_class(unreal.StaticMeshComponent):
            if part.static_mesh and '/DGTARMG/SM_' in part.static_mesh.get_path_name():part.set_forced_lod_model(4)
    out=out.with_name('DGT_RMG_LOD3.png')
elapsed=0;shot=False
def tick(dt):
    global elapsed,shot
    elapsed+=dt
    if elapsed>20 and not shot:
        unreal.AutomationLibrary.take_high_res_screenshot(1600,1000,str(out),camera=camera);shot=True
    if elapsed>27:
        unreal.unregister_slate_post_tick_callback(handle);unreal.SystemLibrary.quit_editor()
handle=unreal.register_slate_post_tick_callback(tick)
