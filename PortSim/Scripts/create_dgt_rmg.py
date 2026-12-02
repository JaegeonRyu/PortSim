"""Blender background authoring. Reference: dgtbusan.com/DGT/terminal/equipment.
Simplified 32 m span / 26 m beam PortSim fit, not manufacturer CAD.
"""
import bpy, bmesh, math
from pathlib import Path
from mathutils import Vector, Matrix
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from equipment_atlas import atlas, decal, prepare_uvs
OUT=Path(__file__).resolve().parents[1]/'Content/PortSim/Assets/SourceFiles/DGTARMG'
OUT.mkdir(parents=True,exist_ok=True)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
surface=atlas(OUT,'RMG',(.95,.205,.025),['BPA','Dongwon','HJSC','SWL 40 TON','',''])
def mat(name,color,metal=0,rough=.45):
    m=bpy.data.materials.new('RMG_'+name);m.diffuse_color=(*color,1);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1)
    p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
    return m
orange=mat('Orange',(.95,.205,.025),.25)
steel=mat('Steel',(.07,.09,.11),.65)
silver=mat('Silver',(.48,.53,.57),.75)
yellow=mat('Safety',(.95,.65,.015),.25)
white=mat('Sign',(.92,.94,.95))
blue=mat('Letter',(.005,.045,.22))
def finish(o,m,bevel=0):
    o.data.materials.append(m)
    # Thin rails and structural boxes keep their un-bevelled silhouettes.
    return o
def box(name,p,s,m=orange,bevel=2):
    bpy.ops.mesh.primitive_cube_add(size=1,location=Vector(p)/100);o=bpy.context.object;o.name=name
    o.dimensions=Vector(s)/100;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return finish(o,m,bevel)
def beam(name,a,b,width,depth,m=orange):
    a,b=Vector(a),Vector(b);o=box(name,(a+b)/2,(width,depth,(b-a).length),m)
    o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();return o
def cylinder(name,p,r,d,m=silver,axis='X'):
    bpy.ops.mesh.primitive_cylinder_add(vertices=12,radius=r/100,depth=d/100,location=Vector(p)/100)
    o=bpy.context.object;o.name=name
    o.rotation_euler[1 if axis=='X' else 0]=math.pi/2
    return finish(o,m,1)
def label(value,p,size,right,normal,m=blue):
    return decal('Printed sign',p,size*max(2,len(value)*.65),size*1.5,right,normal,surface,['BPA','Dongwon','HJSC','SWL 40 TON'].index(value))
def rail(a,b,z):
    # Sparse real silhouette, without every bolt and stair tread.
    a,b=Vector(a),Vector(b);steps=max(1,math.ceil((b-a).length/400))
    for i in range(steps+1):
        p=a.lerp(b,i/steps);beam('Guardrail post',p+Vector((0,0,z)),p+Vector((0,0,z+105)),5,5,silver)
    for h in (50,105):beam('Guardrail',a+Vector((0,0,z+h)),b+Vector((0,0,z+h)),4,4,silver)
def export(name):
    prepare_uvs()
    bpy.ops.object.select_all(action='SELECT');bpy.context.view_layer.objects.active=bpy.context.selected_objects[0]
    bpy.ops.object.convert(target='MESH');bpy.ops.object.join();o=bpy.context.object;o.name=name
    bpy.context.scene.cursor.location=(0,0,0);bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free()
    # Preserve atlas UVs when joining the primitive meshes.
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/(name+'.blend')))
    bpy.ops.export_scene.fbx(filepath=str(OUT/(name+'.fbx')),use_selection=True,object_types={'MESH'},bake_anim=False,axis_forward='-Y',axis_up='Z',mesh_smooth_type='FACE')
    bpy.ops.object.delete(use_global=False)

for x in (-1600,1600):
    box('Longitudinal sill',(x,0,160),(190,2050,150))
    for end in (-1,1):
        y=end*820
        box('Equalizer bogie',(x,y,85),(220,460,110),steel)
        box('Drive gearbox',(x+110,y,135),(100,160,100))
        for offset in (-155,-55,55,155):
            for side in (-1,1):cylinder('Rail wheel',(x+side*90,y+offset,65),55,25,steel)
        beam('Tapered portal leg',(x,y,230),(x,end*650,2570),120,150)
        box('Leg foot',(x,y,240),(180,220,70))
        box('Collision bumper',(x,y+end*270,85),(150,70,80),yellow)
    beam('End tie',(x,-650,2490),(x,650,2490),100,140)
    beam('Side diagonal',(x,-760,520),(x,630,2230),38,38)
    # Top longitudinal service platform beside the leg pair.
    box('End walkway',(x,0,2600),(220,1580,18),silver)
    rail((x+125,-790,0),(x+125,790,0),2610)
for side in (-1,1):
    y=side*650
    box('Main box girder',(0,y,2590),(3440,130,220),orange,4)
    box('Trolley rail',(0,y,2710),(3360,12,15),steel,1)
    box('Maintenance walkway',(0,y+side*115,2710),(3500,100,12),silver)
    rail((-1750,y+side*165,0),(1750,y+side*165,0),2720)
    for x,value,w in ((-1100,'BPA',360),(0,'Dongwon',400),(930,'HJSC',320)):
        box('White sign',(x,y+side*68,2590),(w,4,110),white,1)
        label(value,(x,y+side*72,2590),65,(-side,0,0),(0,side,0))
    label('SWL 40 TON',(1430,y+side*72,2590),34,(-side,0,0),(0,side,0))

# A recognisable switchback access stair and landings on one outside leg plane.
for i in range(5):
    z=260+i*480;start=-650 if i%2==0 else 650;end=-start
    a=(1810,start,z);b=(1810,end,z+480)
    for x in (1740,1880):beam('Stair stringer',(x,start,z),(x,end,z+480),12,16)
    for step in range(13):
        t=(step+1)/13;box('Stair tread',(1810,start+(end-start)*t,z+480*t),(140,75,10),silver,0)
    box('Stair landing',(1810,end,z+480),(210,200,15),silver)
    for x in (1735,1885):beam('Stair handrail',(x,start,z+100),(x,end,z+580),5,5,silver)
box('Electrical room',(-1600,0,410),(280,680,330))
for y in range(-240,241,120):box('Cabinet door',(-1743,y,415),(5,105,270),orange,1)
cylinder('Cable drum',(-1830,0,400),245,100,steel)
for side in (-1,1):
    cylinder('Cable reel flange',(-1830+side*60,0,400),265,12,orange)
    for i in range(12):
        a=i*math.pi/6;beam('Reel spoke',(-1830+side*70,0,400),(-1830+side*70,250*math.cos(a),400+250*math.sin(a)),7,7,silver)
beam('Power cable guide',(-1830,0,150),(-1830,1000,65),14,14,steel)
export('SM_DGT_RMG_Frame')

box('Trolley chassis',(0,0,45),(430,1530,100),orange,3)
for y in (-650,650):
    for x in (-145,145):cylinder('Trolley runner',(x,y,0),45,35,steel,'Y')
for x in (-110,110):
    cylinder('Hoist drum',(x,0,140),65,550,steel,'Y')
    box('Motor',(x,360,130),(100,160,110),orange)
box('Control housing',(0,-410,160),(330,220,180),orange)
for side in (-1,1):
    box('Trolley walkway',(side*255,0,85),(65,1460,12),silver)
    rail((side*285,-730,0),(side*285,730,0),90)
export('SM_DGT_RMG_Trolley')
print('PORTSIM_DGT_RMG_SOURCE_PASS')
