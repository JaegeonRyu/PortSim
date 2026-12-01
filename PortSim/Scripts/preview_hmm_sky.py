"""UE studio of the actual ship actor, current berth scale and sample deck cargo."""
import unreal
from pathlib import Path
unreal.EditorLevelLibrary.new_level('/Temp/HMMSkyReview')
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ship=actors.spawn_actor_from_class(unreal.load_class(None,'/Script/PortSim.PortShipActor'),unreal.Vector(1400,0,250))
ship.set_actor_scale3d(unreal.Vector(1,332/285,1))
parts=ship.get_components_by_class(unreal.StaticMeshComponent)
exterior=next(p for p in parts if p.get_name()=='HMMSkyExterior')
assert exterior.static_mesh and exterior.is_visible() and exterior.get_collision_enabled()==unreal.CollisionEnabled.NO_COLLISION
assert all(not p.is_visible() for p in parts if p.get_name().startswith('Ship'))
cube=unreal.load_asset('/Engine/BasicShapes/Cube')
def box(pos,scale,material):
    a=actors.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(*pos));a.static_mesh_component.set_static_mesh(cube);a.set_actor_scale3d(unreal.Vector(*scale));a.static_mesh_component.set_material(0,material);return a
palette=[unreal.load_asset('/Game/PortSim/Assets/Materials/M_'+name) for name in ('SiteRed','SiteBlue','SiteOrange','SiteBuilding','Target')]
# Sample containers are separate editor props at the project's world-space
# grid pitches. They are intentionally not baked into the vessel asset.
for bay in range(22):
    for row in range(17):
        for tier in range(2+(bay+row)%2):
            box(((row-8)*250,(bay-10.5)*1400,579.5+tier*259.1),(2.438,12.192,2.591),palette[(bay*7+row*3+tier)%len(palette)])
box((0,0,-25),(600,600,.2),unreal.load_asset('/Game/PortSim/Assets/Materials/M_SiteWater'))
for rotation,intensity in ((unreal.Rotator(-35,-45,0),6),(unreal.Rotator(-25,135,0),3)):
    light=actors.spawn_actor_from_class(unreal.DirectionalLight,unreal.Vector(0,0,9000),rotation);light.light_component.set_intensity(intensity)
    if intensity==3:light.light_component.set_cast_shadows(False)
camera=actors.spawn_actor_from_class(unreal.CameraActor,unreal.Vector(60000,-9000,22000))
camera.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(camera.get_actor_location(),unreal.Vector(0,0,1200)),False)
camera.camera_component.set_field_of_view(42)
unreal.EditorLevelLibrary.set_level_viewport_camera_info(camera.get_actor_location(),camera.get_actor_rotation())
out=Path(unreal.Paths.project_saved_dir())/'Screenshots/HMMSky_Studio.png'
if '-ShipBowReview' in unreal.SystemLibrary.get_command_line():
    camera.set_actor_location(unreal.Vector(9000,-21000,4000),False,False)
    camera.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(camera.get_actor_location(),unreal.Vector(0,-15500,350)),False)
    unreal.EditorLevelLibrary.set_level_viewport_camera_info(camera.get_actor_location(),camera.get_actor_rotation())
    out=out.with_name('HMMSky_Bow.png')
if '-EquipmentFarLOD' in unreal.SystemLibrary.get_command_line():exterior.set_forced_lod_model(4);out=out.with_name('HMMSky_LOD3.png')
if '-ShipSternReview' in unreal.SystemLibrary.get_command_line():
    camera.set_actor_location(unreal.Vector(11000,23500,6500),False,False)
    camera.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(camera.get_actor_location(),unreal.Vector(0,16000,1600)),False)
    unreal.EditorLevelLibrary.set_level_viewport_camera_info(camera.get_actor_location(),camera.get_actor_rotation())
    out=out.with_name('HMMSky_Stern.png')
if any(flag in unreal.SystemLibrary.get_command_line() for flag in ('-ShipLetteringReview','-ShipPortReview')):
    port='-ShipPortReview' in unreal.SystemLibrary.get_command_line()
    camera.set_actor_location(unreal.Vector(-12000 if port else 12000,1600,1800),False,False)
    camera.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(camera.get_actor_location(),unreal.Vector(0,1600,350)),False)
    unreal.EditorLevelLibrary.set_level_viewport_camera_info(camera.get_actor_location(),camera.get_actor_rotation())
    out=out.with_name('HMMSky_Lettering_'+('Port' if port else 'Starboard')+'.png')
elapsed=0;shot=False
def tick(dt):
    global elapsed,shot
    elapsed+=dt
    if elapsed>20 and not shot:
        unreal.AutomationLibrary.take_high_res_screenshot(1600,1000,str(out),camera=camera);shot=True
    if elapsed>27:unreal.unregister_slate_post_tick_callback(handle);unreal.SystemLibrary.quit_editor()
handle=unreal.register_slate_post_tick_callback(tick)
