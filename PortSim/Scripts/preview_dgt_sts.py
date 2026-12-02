"""Temporary UE asset studio; optional -EquipmentFarLOD forces the far mesh."""
import unreal
from pathlib import Path
unreal.EditorLevelLibrary.new_level('/Temp/DGTSTSReview')
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
def mesh(path,pos,scale=unreal.Vector(1,1,1)):
    a=actors.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(*pos));a.static_mesh_component.set_static_mesh(unreal.load_asset(path));a.set_actor_scale3d(scale);return a
folder='/Game/PortSim/Assets/Models/DGTSTS/'
frame_review='-STSFrameReview' in unreal.SystemLibrary.get_command_line()
load_x=80 if frame_review else -2800
mesh(folder+'SM_DGT_STS_Portal',(0,0,0));mesh(folder+'SM_DGT_STS_WaterBoom',(0,0,0));mesh(folder+'SM_DGT_STS_LandBoom',(3048,0,0))
mesh(folder+'SM_DGT_STS_Trolley',(load_x,0,4400))
for x in (load_x-100,load_x+100):
    for y in (-550,550):
        a=mesh('/Engine/BasicShapes/Cylinder',(x,y,3300),unreal.Vector(.04,.04,22));a.static_mesh_component.set_material(0,unreal.load_asset(folder+'M_STS_Steel'))
for y in (-560,560):
    a=mesh('/Engine/BasicShapes/Cube',(load_x,y,2190),unreal.Vector(2.44,.4,.45));a.static_mesh_component.set_material(0,unreal.load_asset(folder+'M_STS_Safety'))
a=mesh('/Engine/BasicShapes/Cube',(load_x,0,2190),unreal.Vector(.9,11.2,.3));a.static_mesh_component.set_material(0,unreal.load_asset(folder+'M_STS_Safety'))
a=mesh('/Engine/BasicShapes/Cube',(load_x,0,2038),unreal.Vector(2.438,12.192,2.591));a.static_mesh_component.set_material(0,unreal.load_asset('/Game/PortSim/Assets/Materials/M_SiteRed'))
a=mesh('/Engine/BasicShapes/Cube',(0,0,-12),unreal.Vector(500,500,.1));a.static_mesh_component.set_material(0,unreal.load_asset('/Game/PortSim/Assets/Materials/M_SiteBuilding'))
for x in (0,3048):
    a=mesh('/Engine/BasicShapes/Cube',(x,0,3),unreal.Vector(.18,160,.08));a.static_mesh_component.set_material(0,unreal.load_asset(folder+'M_STS_Steel'))
for rotation,intensity in ((unreal.Rotator(-40,-50,0),6),(unreal.Rotator(-25,130,0),3)):
    light=actors.spawn_actor_from_class(unreal.DirectionalLight,unreal.Vector(0,0,9000),rotation);light.light_component.set_intensity(intensity)
camera=actors.spawn_actor_from_class(unreal.CameraActor,unreal.Vector(-13500,-17000,9600))
camera.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(camera.get_actor_location(),unreal.Vector(-700,0,3650)),False)
camera.camera_component.set_field_of_view(43);unreal.EditorLevelLibrary.set_level_viewport_camera_info(camera.get_actor_location(),camera.get_actor_rotation())
out=Path(unreal.Paths.project_saved_dir())/'Screenshots/DGT_STS_Studio.png'
if frame_review:
    camera.set_actor_location(unreal.Vector(7500,-9000,4500),False,False)
    camera.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(camera.get_actor_location(),unreal.Vector(1500,0,2200)),False)
    unreal.EditorLevelLibrary.set_level_viewport_camera_info(camera.get_actor_location(),camera.get_actor_rotation())
    out=out.with_name('DGT_STS_FrameClearance.png')
if '-EquipmentFarLOD' in unreal.SystemLibrary.get_command_line():
    for actor in actors.get_all_level_actors():
        for c in actor.get_components_by_class(unreal.StaticMeshComponent):
            if c.static_mesh and '/DGTSTS/SM_' in c.static_mesh.get_path_name():c.set_forced_lod_model(4)
    out=out.with_name('DGT_STS_LOD3.png')
elapsed=0;shot=False
def tick(dt):
    global elapsed,shot
    elapsed+=dt
    if elapsed>20 and not shot:
        unreal.AutomationLibrary.take_high_res_screenshot(1600,1000,str(out),camera=camera);shot=True
    if elapsed>27:unreal.unregister_slate_post_tick_callback(handle);unreal.SystemLibrary.quit_editor()
handle=unreal.register_slate_post_tick_callback(tick)
