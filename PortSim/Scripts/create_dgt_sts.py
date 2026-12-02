"""Low-poly DGT photo-inspired STS; Blender background authoring.
Baseline: 30.48 m gauge, 63.5 m outreach, 25 m backreach, 44 m trolley height.
Separate portal, two boom reaches and trolley fit the existing simulation datums.
"""
import bpy,bmesh,math,sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from equipment_atlas import atlas,decal,prepare_uvs
OUT=Path(__file__).resolve().parents[1]/'Content/PortSim/Assets/SourceFiles/DGTSTS'
OUT.mkdir(parents=True,exist_ok=True);bpy.context.preferences.filepaths.save_version=0
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
surface=atlas(OUT,'STS',(.012,.12,.38),['BPA','HYUNDAI','Dongwon','STS','',''])
def material(name,c,metal=.25):
    m=bpy.data.materials.new('STS_'+name);m.diffuse_color=(*c,1);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=.48;return m
blue=material('Blue',(.012,.12,.38));steel=material('Steel',(.045,.065,.085),.65)
silver=material('Silver',(.42,.48,.53),.6);yellow=material('Safety',(.96,.65,.015))
def box(name,p,s,m=blue):
    bpy.ops.mesh.primitive_cube_add(size=1,location=Vector(p)/100);o=bpy.context.object;o.name=name;o.dimensions=Vector(s)/100
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m);return o
def beam(name,a,b,w,d,m=blue):
    a,b=Vector(a),Vector(b);o=box(name,(a+b)/2,(w,d,(b-a).length),m);o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();return o
def wheel(p):
    bpy.ops.mesh.primitive_cylinder_add(vertices=10,radius=.58,depth=.34,location=Vector(p)/100);o=bpy.context.object;o.name='Rail wheel';o.rotation_euler.y=math.pi/2;o.data.materials.append(steel)
def rail(a,b,z):
    a,b=Vector(a),Vector(b);count=max(1,math.ceil((b-a).length/500))
    for i in range(count+1):
        p=a.lerp(b,i/count);beam('Rail post',p+Vector((0,0,z)),p+Vector((0,0,z+100)),5,5,silver)
    beam('Handrail',a+Vector((0,0,z+100)),b+Vector((0,0,z+100)),5,5,silver)
def truss(start,end,y,z,depth=220):
    for h in (-depth/2,depth/2):beam('Truss chord',(start,y,z+h),(end,y,z+h),35,35)
    count=math.ceil(abs(end-start)/850)
    for i in range(count):
        x=start+(end-start)*i/count;nx=start+(end-start)*(i+1)/count
        beam('Truss diagonal',(x,y,z+(-1 if i%2 else 1)*depth/2),(nx,y,z+(1 if i%2 else -1)*depth/2),16,16)
def export(name):
    prepare_uvs();bpy.ops.object.select_all(action='SELECT');bpy.context.view_layer.objects.active=bpy.context.selected_objects[0]
    bpy.ops.object.convert(target='MESH');bpy.ops.object.join();o=bpy.context.object;o.name=name
    bpy.context.scene.cursor.location=(0,0,0);bpy.ops.object.origin_set(type='ORIGIN_CURSOR');bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free()
    o.data.calc_loop_triangles();print('STS_SOURCE_COUNT',name,len(o.data.vertices),len(o.data.loop_triangles))
    if name=='SM_DGT_STS_Portal':
        # The transfer-height opening must remain clear through BOTH rail planes.
        # These rays would hit the former transverse bars at X=0 / X=3048.
        bm=bmesh.new();bm.from_mesh(o.data);tree=BVHTree.FromBMesh(bm)
        count=0
        for z in (2050,2150,2250,2350,2450):
            for y in (-700,-685.8,-560,-300,0,300,560,685.8,700):
                hit=tree.ray_cast(Vector((-1.25,y/100,z/100)),Vector((1,0,0)),33.)
                assert hit[0] is None, f'Portal blocks transfer corridor at Y={y}, Z={z}: {hit[0]}'
                count+=1
        bm.free();print('PORTSIM_STS_TRANSFER_CLEARANCE_PASS',count,'rays')
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/(name+'.blend')))
    bpy.ops.export_scene.fbx(filepath=str(OUT/(name+'.fbx')),use_selection=True,object_types={'MESH'},bake_anim=False,axis_forward='-Y',axis_up='Z',mesh_smooth_type='FACE')
    bpy.ops.object.delete(use_global=False)

for x in (0,3048):
    box('Gantry sill',(x,0,160),(230,2600,190))
    for side in (-1,1):
        box('Bogie',(x,side*1000,90),(250,540,100),steel)
        box('Travel drive',(x+145,side*1000,150),(100,160,100))
        for off in (-180,-60,60,180):
            for edge in (-1,1):wheel((x+edge*105,side*1000+off,65))
        box('Safety bumper',(x,side*1330,90),(180,90,75),yellow)
        beam('Portal leg',(x,side*1000,250),(x,side*730,4350),220,210)
    beam('Upper cross tie',(x,-730,4310),(x,730,4310),180,210)
for side in (-1,1):
    y=side*730
    box('Main girder',(1524,y,4400),(3048,150,230))
    box('Girder walkway',(1524,y+side*130,4520),(3240,105,12),silver)
    rail((-100,y+side*180,0),(3148,y+side*180,0),4525)
    # Longitudinal side sill under the diagonal, rather than a transverse bar
    # across the hoist opening. Match the leg spread at the sill elevation.
    sill_y=side*(1000-(2250-250)*270/4100)
    beam('Side frame horizontal sill',(0,sill_y,2250),(3048,sill_y,2250),180,180)
    beam('Portal diagonal',(0,sill_y,2340),(3048,side*730,4310),55,55)
    # DGT's tall upper truss/tower silhouette, kept outside the moving load path.
    beam('Waterside tower',(0,y,4400),(0,y,7350),155,155)
    beam('Landward A frame',(3048,y,4400),(1900,y,7350),145,145)
    beam('Upper diagonal',(0,y,7350),(3048,y,4400),65,65)
    truss(-4700,3700,y,6710,320)
    beam('Tower tie',(0,y,7350),(1900,y,7350),90,90)
    beam('Upper stay',(-4700,y,6870),(0,y,7350),10,10,steel)
    beam('Lower stay',(0,y,7200),(-3000,y,4520),42,42)
    beam('Land stay',(1900,y,7350),(3700,y,4500),12,12,steel)
    for x,w,tile in ((650,420,0),(1450,500,1),(2350,560,2)):
        decal('Printed sign',(x,y+side*77,4400),w,115,(-side,0,0),(0,side,0),surface,tile)
box('Machinery house',(1650,0,6700),(1400,1150,430))
box('Machinery roof',(1650,0,6930),(1500,1250,35),silver)
beam('Tower cross tie',(0,-730,7330),(0,730,7330),100,100)
beam('Upper frame cross tie',(1900,-730,7330),(1900,730,7330),100,100)
# No access stairs, landings or service ladder in the travelling hoist area.
export('SM_DGT_STS_Portal')
if '--portal-only' in sys.argv:sys.exit(0)

for side in (-1,1):
    y=side*730
    box('Waterside boom',(-3175,y,4400),(6350,135,190))
    truss(-6350,0,y,4540,250)
    box('Boom service path',(-3175,y+side*110,4560),(6350,70,10),silver)
    rail((-6350,y+side*155,0),(0,y+side*155,0),4565)
    beam('Boom suspension',(0,y,7200),(-6350,y,4600),9,9,steel)
for x in (-6350,-4700,-2800):beam('Boom tie',(x,-730,4420),(x,730,4420),65,65)
export('SM_DGT_STS_WaterBoom')

# Landward reach is authored from zero so runtime can anchor it at the land rail.
for side in (-1,1):
    y=side*730
    box('Backreach',(1250,y,4400),(2500,135,190))
    box('Backreach path',(1250,y+side*110,4510),(2500,75,10),silver)
    rail((0,y+side*150,0),(2500,y+side*150,0),4520)
    truss(0,2500,y,4580,180)
beam('Backreach end tie',(2500,-730,4400),(2500,730,4400),100,100)
box('Cable equipment room',(1750,0,4600),(700,1100,250))
export('SM_DGT_STS_LandBoom')

box('Moving trolley',(0,0,65),(360,1450,110),yellow)
for x in (-115,115):
    box('Hoist drive',(x,0,150),(110,680,120),steel)
for y in (-650,650):
    for x in (-125,125):box('Trolley wheel housing',(x,y,0),(100,90,60),steel)
box('Operator cabin',(0,-920,-130),(230,330,250))
box('Cabin glazing',(0,-1090,-105),(190,8,135),steel)
export('SM_DGT_STS_Trolley')
print('PORTSIM_DGT_STS_SOURCE_PASS')
