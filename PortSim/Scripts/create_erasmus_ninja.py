"""Photo-inspired ERASMUS NINJA, fitted to existing PortSim ship coordinates.
Local +Y is bow; hull centre X=-1400 cm; deck top Z=200 cm. No cargo baked in.
"""
import bpy,bmesh,math,sys
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from equipment_atlas import atlas,decal,prepare_uvs
OUT=Path(__file__).resolve().parents[1]/'Content/PortSim/Assets/SourceFiles/ErasmusNinja'
OUT.mkdir(parents=True,exist_ok=True);bpy.context.preferences.filepaths.save_version=0
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
surface=atlas(OUT,'SHIP',(.13,.145,.15),['ERASMUS NINJA','IMO 9339583','','','',''],detail='Windows')
def mat(name,c,metal=.2):
    m=bpy.data.materials.new('SHIP_'+name);m.diffuse_color=(*c,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=.64;return m
grey=mat('Hull',(.13,.145,.15));red=mat('Antifouling',(.27,.035,.018));deck=mat('Deck',(.16,.19,.17))
white=mat('House',(.8,.82,.77),.1);dark=mat('Windows',(.012,.025,.035));orange=mat('Lifeboat',(.96,.18,.02));yellow=mat('Hook',(.9,.6,.02))
def box(name,p,s,m=grey):
    bpy.ops.mesh.primitive_cube_add(size=1,location=Vector(p)/100);o=bpy.context.object;o.name=name;o.dimensions=Vector(s)/100
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m);return o
def beam(name,a,b,w,d,m=grey):
    a,b=Vector(a),Vector(b);o=box(name,(a+b)/2,(w,d,(b-a).length),m);o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();return o
def cylinder(name,p,r,h,m=grey):
    bpy.ops.mesh.primitive_cylinder_add(vertices=10,radius=r/100,depth=h/100,location=Vector(p)/100);o=bpy.context.object;o.name=name;o.data.materials.append(m);return o
def hull():
    # Four vertical rings and sparse longitudinal sections give a curved bow,
    # flat midbody, rounded stern shoulders and a narrow submerged forefoot.
    stations=[(-14680,.66),(-14100,.89),(-12800,1),(-10500,1),(8500,1),(11000,.94),(12800,.71),(14000,.40),(15020,.035)]
    rings=[(-370,.54),(-120,.86),(20,.98),(200,1)]
    vertices=[]
    for y,width in stations:
        for z,spread in rings:
            vertices.extend([((-1400-side*2250*width*spread)/100,y/100,z/100) for side in (1,-1)])
    faces=[];slots=[]
    for s in range(len(stations)-1):
        for layer in range(3):
            for side in (0,1):
                a=s*8+layer*2+side;faces.append((a,a+2,a+10,a+8));slots.append(1 if layer==0 else 0)
        faces.append((s*8+6,s*8+14,s*8+15,s*8+7));slots.append(2)
        faces.append((s*8,s*8+1,s*8+9,s*8+8));slots.append(1)
    faces.extend([(0,2,4,6,7,5,3,1),(64,65,67,69,71,70,68,66)]);slots.extend([0,0])
    mesh=bpy.data.meshes.new('Shaped hull');mesh.from_pydata(vertices,[],faces);mesh.materials.clear()
    for m in (grey,red,deck):mesh.materials.append(m)
    for p,i in zip(mesh.polygons,slots):p.material_index=i
    obj=bpy.data.objects.new('Hull plating',mesh);bpy.context.collection.objects.link(obj)
hull()
# Low forecastle sides follow the narrower bow; no wall across the working deck.
for side in (-1,1):
    for a,b,wa,wb in ((11000,12800,.94,.71),(12800,14000,.71,.40),(14000,15020,.40,.035)):
        beam('Forecastle sheer',(-1400+side*2250*wa,a,290),(-1400+side*2250*wb,b,360),35,180)
    beam('Deck edge rail',(-1400+side*2205,-11900,285),(-1400+side*2205,10300,285),7,7,white)
    for y in range(-11500,10500,1500):beam('Rail post',(-1400+side*2205,y,200),(-1400+side*2205,y,285),7,7,white)
    decal('Bow name',(-1400+side*2253,10100,85),1700,105,(0,side,0),(side,0,0),surface,0)
    # Ship name also appears near the stern on a flat section.
    decal('Stern name',(-1400+side*2208,-11300,80),1400,100,(0,side,0),(side,0,0),surface,0)
# Keep the existing aft accommodation envelope, including bridge-wing reach.
box('Accommodation',(-1400,-13250,1230),(3800,1600,2100),white)
for side in (-1,1):
    decal('Accommodation windows',(-1400+side*1902,-13250,1170),1480,1740,(0,side,0),(side,0,0),surface,6)
decal('Forward house windows',(-1400,-12448,1170),3520,1740,(-1,0,0),(0,1,0),surface,6)
decal('Aft house windows',(-1400,-14052,1170),3520,1740,(1,0,0),(0,-1,0),surface,6)
box('Navigation bridge',(-1400,-13250,2210),(3920,1750,170),white)
box('Bridge glazing',(-1400,-13250,2210),(3930,1760,95),dark)
box('Red bridge roof trim',(-1400,-13250,2320),(3980,1800,45),red)
box('Bridge roof',(-1400,-13250,2360),(4040,1860,30),white)
box('Funnel',(-1650,-13500,2580),(470,500,450),grey)
box('Funnel cap',(-1650,-13500,2810),(490,520,35),dark)
beam('Radar mast',(-900,-13300,2375),(-900,-13300,3280),35,35,white)
for z,width in ((2590,450),(2780,370),(2990,290),(3190,180)):beam('Radar crossarm',(-900-width/2,-13300,z),(-900+width/2,-13300,z),12,12,white)
beam('Foremast',(-1400,13500,380),(-1400,13500,1530),22,22,white)
for x in (-1950,-850):beam('Foremast stay',(x,13400,350),(-1400,13500,1300),10,10,white)
beam('Foremast spar',(-1800,13500,1000),(-1000,13500,1000),12,12,white)
for side in (-1,1):
    box('Lifeboat',(-1400+side*1960,-13300,520),(160,450,160),orange)
    beam('Lifeboat davit',(-1400+side*1870,-13600,350),(-1400+side*2050,-13600,770),25,25,white)
# Three photo-characteristic shipboard cranes, stowed along the outboard strip.
# They are visual fittings, not new cargo-handling actors. The container grid
# and the shore crane's active working corridor stay free.
for y in (-7800,0,7800):
    x=-3250
    cylinder('Cargo crane pedestal',(x,y,1060),130,1700)
    box('Cargo crane tower',(x,y,2030),(130,160,420))
    beam('Stowed cargo crane boom',(x,y,1660),(x,y+2600,2180),100,135)
    for off in (-45,45):beam('Crane stay',(x+off,y,2240),(x+off,y+2600,2220),7,7,dark)
    box('Parked hook',(x,y+2500,2100),(90,90,100),yellow)
    beam('Service ladder',(x-135,y-80,260),(x-135,y-80,1800),12,12,white)
prepare_uvs();bpy.ops.object.select_all(action='SELECT');bpy.context.view_layer.objects.active=bpy.context.selected_objects[0]
bpy.ops.object.convert(target='MESH');bpy.ops.object.join();obj=bpy.context.object;obj.name='SM_ErasmusNinja'
bpy.context.scene.cursor.location=(0,0,0);bpy.ops.object.origin_set(type='ORIGIN_CURSOR');bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
bm=bmesh.new();bm.from_mesh(obj.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(obj.data);bm.free()
obj.data.calc_loop_triangles();print('ERASMUS_SOURCE_COUNT',len(obj.data.vertices),len(obj.data.loop_triangles))
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'SM_ErasmusNinja.blend'))
# FBX -> UE's handedness conversion reverses Blender Y for this exporter setup.
# Keep editable source in simulator coordinates; pre-reflect exported geometry
# so the UE bow is +Y and aft house stays over the existing negative-Y collider.
for vertex in obj.data.vertices:vertex.co.y*=-1
bm=bmesh.new();bm.from_mesh(obj.data)
# Reflection changes handedness. Reverse winding as well, especially on open
# atlas quads where an outward-normal guess cannot infer the intended side.
bmesh.ops.reverse_faces(bm,faces=list(bm.faces));bm.normal_update();bm.to_mesh(obj.data);bm.free()
bpy.ops.export_scene.fbx(filepath=str(OUT/'SM_ErasmusNinja.fbx'),use_selection=True,object_types={'MESH'},bake_anim=False,axis_forward='-Y',axis_up='Z',mesh_smooth_type='FACE')
print('PORTSIM_ERASMUS_SOURCE_PASS')
