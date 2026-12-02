"""HMM SKY-inspired, stern-house exterior with closed bow facing local -Y.

The user's single aft-house diagram determines the layout, rather than copying
the separated islands of larger HMM ships. Existing cargo/deck datums stay fixed.
"""
import bpy,bmesh,sys,json
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from equipment_atlas import atlas,decal,prepare_uvs
OUT=Path(__file__).resolve().parents[1]/'Content/PortSim/Assets/SourceFiles/HMMSky'
OUT.mkdir(parents=True,exist_ok=True);bpy.context.preferences.filepaths.save_version=0
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
BLUE=(.008,.035,.16);GREEN=(.025,.19,.085)
surface=atlas(OUT,'HMM',BLUE,['H M M','HMM SKY','IMO 9976599','MONROVIA','LNG POWERED','HMM'],detail='Windows')

def material(name,c,metal=.15):
    m=bpy.data.materials.new('HMM_'+name);m.diffuse_color=(*c,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=.6;return m
blue=material('Blue',BLUE);red=material('Antifouling',(.36,.045,.028));deck=material('Deck',GREEN)
white=material('House',(.79,.81,.74));dark=material('Windows',(.008,.018,.025));orange=material('Lifeboat',(.95,.16,.015))

def box(name,p,s,m=blue):
    bpy.ops.mesh.primitive_cube_add(size=1,location=Vector(p)/100);o=bpy.context.object;o.name=name;o.dimensions=Vector(s)/100
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m);return o

def beam(name,a,b,w,d,m=white):
    a,b=Vector(a),Vector(b);o=box(name,(a+b)/2,(w,d,(b-a).length),m);o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();return o

def bevel_box(name,p,s,m,amount=18):
    o=box(name,p,s,m);mod=o.modifiers.new('Fabricated edge chamfers','BEVEL')
    mod.width=amount/100;mod.segments=1
    bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier=mod.name)
    return o

def cylinder(name,p,r,depth,m,segments=8):
    bpy.ops.mesh.primitive_cylinder_add(vertices=segments,radius=r/100,depth=depth/100,location=Vector(p)/100)
    o=bpy.context.object;o.name=name;o.data.materials.append(m);return o

# Author bow +Y, then rotate the complete exterior 180 degrees around its
# centreline, including lettering. Rotation (not mirroring) keeps text readable.
stations=[(-14680,1350,200),(-14500,1750,200),(-14200,2070,200),(-13700,2200,200),(-13000,2250,200),
 (-11000,2250,200),(-8000,2250,200),(-4000,2250,200),(0,2250,200),(4000,2250,200),(8000,2250,200),
 (10000,2235,200),(11000,2200,200),(12000,2110,200),(12600,2000,200),(13000,1880,280),
 (13400,1680,440),(13800,1430,550),(14200,1120,620),(14500,840,645),(14700,600,660),
 (14850,410,670),(14950,240,678),(15020,80,680)]
# Keep full beam past the last 45ft box in the team's 22 x 17 cargo grid.
# Narrowing begins beyond local Y=13250 (154.35m after berth scaling).
stations=[(13250+(y-10000)*1770/5020 if y>=10000 else y,w,z) for y,w,z in stations]
# Add curved-end sampling only; the straight cargo sides need no extra edges.
def curve_midpoint(i):
    a,b=stations[i:i+2];prev=stations[max(0,i-1)];nxt=stations[min(len(stations)-1,i+2)]
    result=[(a[0]+b[0])/2]
    for axis in (1,2):
        ma=(b[axis]-prev[axis])/(b[0]-prev[0]);mb=(nxt[axis]-a[axis])/(nxt[0]-a[0])
        value=(a[axis]+b[axis])/2+(b[0]-a[0])*(ma-mb)/8
        result.append(max(min(a[axis],b[axis]),min(max(a[axis],b[axis]),value)))
    return tuple(result)
stations=[v for i,a in enumerate(stations[:-1]) for v in
          ([a,curve_midpoint(i)] if i in (0,1,2,14,16,18,20,22) else [a])]+[stations[-1]]
vertices=[]
for y,w,top in stations:
    cross=[(-1,top),(-1,top-70),(-.99,-70),(-.98,-120),(-.88,-240),(-.67,-370),(-.3,-430),
           (.3,-430),(.67,-370),(.88,-240),(.98,-120),(.99,-70),(1,top-70),(1,top)]
    vertices.extend([((-1400+u*w)/100,y/100,z/100) for u,z in cross])
n=14;faces=[];slots=[];smooth=[]
for s in range(len(stations)-1):
    for k in range(n):
        faces.append((s*n+k,s*n+(k+1)%n,(s+1)*n+(k+1)%n,(s+1)*n+k))
        slots.append(2 if k==n-1 else 1 if 3<=k<=9 else 0)
        # A flat-shaded deck prevents side normals curling the deck into a ridge.
        smooth.append(k!=n-1)
faces.extend([tuple(reversed(range(n))),tuple((len(stations)-1)*n+i for i in range(n))]);slots.extend([0,0]);smooth.extend([False,True])
data=bpy.data.meshes.new('Continuous closed hull');data.from_pydata(vertices,[],faces)
for m in (blue,red,deck):data.materials.append(m)
for p,i,s in zip(data.polygons,slots,smooth):p.material_index=i;p.use_smooth=s
hull=bpy.data.objects.new('HMM closed hull',data);bpy.context.collection.objects.link(hull)
bm=bmesh.new();bm.from_mesh(data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
boundary=sum(e.is_boundary for e in bm.edges);nonmanifold=sum(not e.is_manifold for e in bm.edges)
degenerate=sum(f.calc_area()<1e-8 for f in bm.faces);volume=bm.calc_volume(signed=True)
assert boundary==0 and nonmanifold==0 and degenerate==0 and volume>0
bm.to_mesh(data);bm.free()
validation=dict(boundary_edges=boundary,nonmanifold_edges=nonmanifold,degenerate_faces=degenerate,
 closed_hull_volume_m3=volume,bow_top_cm=680,working_deck_cm=200,stations=len(stations),bow_direction_local_y=-1)
bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=1,location=(-14,146,-2.2))
bulb=bpy.context.object;bulb.name='Closed bulbous bow';bulb.scale=(2.3,3.8,1.9);bulb.data.materials.append(red)
for p in bulb.data.polygons:p.use_smooth=True

for side in (-1,1):
    for i in range(next(i for i,s in enumerate(stations) if s[0]>=11000),len(stations)-1):
        ya,wa,za=stations[i];yb,wb,zb=stations[i+1]
        beam('Forecastle handrail',(-1400+side*wa,ya,za+95),(-1400+side*wb,yb,zb+95),7,7)
        if i%2==0:beam('Rail stanchion',(-1400+side*wa,ya,za),(-1400+side*wa,ya,za+95),7,7)
    decal('HMM hull lettering',(-1400+side*2254,0,50),5600,190,(0,side,0),(side,0,0),surface,0)
    decal('Vessel name',(-1400+side*2254,-10600,70),1900,65,(0,side,0),(side,0,0),surface,1)
    decal('LNG powered',(-1400+side*2254,-5000,70),2100,65,(0,side,0),(side,0,0),surface,4)

# One aft cluster OUTSIDE every cargo bay, not a thin wall in a midship gap.
# 45ft worst-case cargo edge is 8785.8cm in world Y; the closest edge is the
# bridge roof at 12250 * 210/285, leaving 240.52cm clearance.
scale_y=210/285;house_y=-13200;house_front=-12250
clearance=abs(house_front)*scale_y-(8100+1371.6/2)
assert clearance>200
validation.update(superstructure_layout='single_stern_cluster',house_center_local_y_cm=-house_y,
 house_front_local_y_cm=-house_front,island_cargo_clearance_cm=clearance,
 superstructure_bounds_cm=dict(x=[-3460,660],y=[12250,13952],z=[200,3440]))
bevel_box('Stern accommodation',(-1400,house_y,1300),(3300,1500,2200),white)
bevel_box('Upper bridge',(-1400,-13000,2420),(4000,1400,220),white)
box('Bridge glazing',(-1400,-13000,2490),(4010,1410,110),dark)
bevel_box('Bridge roof',(-1400,-13000,2580),(4120,1500,60),white,12)
for side in (-1,1):
    decal('House side windows',(-1400+side*1652,house_y,1300),1400,1950,(0,side,0),(side,0,0),surface,6)
for end in (-1,1):decal('House windows',(-1400,house_y+end*752,1300),3100,1950,(-end,0,0),(0,end,0),surface,6)
box('Integrated stern funnel',(-1750,-13500,2930),(750,650,650),blue)
box('Funnel rim',(-1750,-13500,3265),(790,690,40),dark)
for side in (-1,1):
    decal('Funnel HMM',(-1750+side*377,-13500,2940),590,230,(0,side,0),(side,0,0),surface,5)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=6,radius=1,location=Vector((-1400+side*1900,-12950,900))/100)
    boat=bpy.context.object;boat.name='Enclosed rescue lifeboat';boat.scale=(.95,3.1,.95);boat.data.materials.append(orange)
    for p in boat.data.polygons:p.use_smooth=True
    for y in (-13180,-12720):beam('Davit',(-1400+side*1680,y,650),(-1400+side*1980,y,1230),20,20)
    # Recess-looking funnel louvers and a bridge-wing safety rail.
    for z in (2730,2800,2870):box('Funnel ventilation',(-1750+side*377,-13500,z),(8,490,22),dark)
    for y in (-13650,-12350):
        beam('Bridge wing rail',(-1400+side*2000,y,2600),(-1400+side*2000,y,2700),8,8)
    beam('Bridge wing rail',(-1400+side*2000,-13650,2700),(-1400+side*2000,-12350,2700),8,8)
    # Deck-edge coamings stay outboard of the container envelope.
    box('Deck edge coaming',(-1400+side*2140,0,230),(28,23200,60),deck)
    for y in (-14000,-13600):
        beam('Stern rail stanchion',(-1400+side*1980,y,200),(-1400+side*1980,y,310),8,8)
    beam('Stern side rail',(-1400+side*1980,-14000,310),(-1400+side*1980,-13600,310),8,8)
for x in (-3000,-2600,-2200,-1800,-1400,-1000,-600,-200,200):
    box('Bridge glazing mullion',(x,-12294,2490),(15,12,110),white)
for x in (-1980,-1740,-1500):box('Exhaust', (x,-13500,3360),(110,140,160),dark)
for x in (-2400,-400):
    beam('Bridge antenna',(x,-12700,2610),(x,-12700,3200),18,18)
    beam('Radar spar',(x-180,-12700,3000),(x+180,-12700,3000),10,10)
decal('Stern vessel name',(-1400,-14682,40),1800,65,(1,0,0),(0,-1,0),surface,1)
decal('Stern port',(-1400,-14682,-35),1200,35,(1,0,0),(0,-1,0),surface,3)
def deck_height(y):
    for a,b in zip(stations,stations[1:]):
        if a[0]<=y<=b[0]:return a[2]+(b[2]-a[2])*(y-a[0])/(b[0]-a[0])
    raise ValueError('Deck sample outside hull')
beam('Foremast',(-1400,13900,deck_height(13900)),(-1400,13900,1500),20,20)
for x in (-1850,-950):beam('Foremast brace',(x,13600,deck_height(13600)),(-1400,13900,1300),8,8)
beam('Foremast crossarm',(-1700,13900,1150),(-1100,13900,1150),10,10)
for x in (-1900,-900):
    box('Anchor windlass',(x,13450,deck_height(13450)+55),(170,240,120),deck)
    box('Bow mooring bollard',(x,14050,deck_height(14050)+65),(65,65,140),dark)
    cylinder('Anchor windlass drum',(x,13450,deck_height(13450)+170),85,110,dark)
    box('Bollard cross head',(x,14050,deck_height(14050)+135),(150,65,25),dark)
    cylinder('Aft mooring capstan',(x,-14200,280),65,160,deck)

# Latest team layout: 332m vessel, 22 bays at 14m pitch. Compact the aft
# cluster onto the stern deck beyond the last 45ft cargo edge (15385.8cm).
names=('Stern accommodation','Upper bridge','Bridge glazing','Bridge roof','House side windows','House windows','Integrated stern funnel','Funnel rim','Funnel HMM','Enclosed rescue lifeboat','Davit','Funnel ventilation','Bridge wing rail','Exhaust','Bridge antenna','Radar spar')
for part in bpy.context.scene.objects:
    if part.type=='MESH' and part.name.startswith(names):
        for v in part.data.vertices:
            world=part.matrix_world @ v.co
            world.y=-139.5+(world.y+131.01)*.53
            v.co=part.matrix_world.inverted() @ world
validation['island_cargo_clearance_cm']=13499*332/285-(14700+1371.6/2)
validation['house_center_local_y_cm']=14002.47
validation['house_front_local_y_cm']=13499
validation['superstructure_bounds_cm']['y']=[13499,14402]

prepare_uvs();bpy.ops.object.select_all(action='SELECT');bpy.context.view_layer.objects.active=hull
# The FBX Y reflection reverses the outside-view reading direction of surface
# quads. Compensate U within each atlas tile, without moving geometry or normals.
# Apply to all labels/windows so both sides and the stern retain the same rule.
atlas_faces=0
for part in bpy.context.scene.objects:
    if part.type=='MESH' and part.get('surface_atlas'):
        uv=part.data.uv_layers.active.data;lo=min(v.uv.x for v in uv);hi=max(v.uv.x for v in uv)
        for v in uv:v.uv.x=lo+hi-v.uv.x
        atlas_faces+=1
validation['atlas_u_compensated_faces']=atlas_faces
bpy.ops.object.convert(target='MESH');bpy.ops.object.join();obj=bpy.context.object;obj.name='SM_HMMSky'
bpy.context.scene.cursor.location=(0,0,0);bpy.ops.object.origin_set(type='ORIGIN_CURSOR');bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
# Rotate about the EXISTING centreline, never the actor/cargo root at X=0.
for v in obj.data.vertices:v.co.x=-28-v.co.x;v.co.y=-v.co.y
bm=bmesh.new();bm.from_mesh(obj.data);bm.normal_update();bm.to_mesh(obj.data);bm.free()
obj.data.calc_loop_triangles();validation['triangles']=len(obj.data.loop_triangles);validation['vertices']=len(obj.data.vertices)
assert validation['triangles']<3000
validation_path=Path(__file__).resolve().parents[2]/'Document/ModelValidation/HMMSky.json'
validation_path.parent.mkdir(parents=True,exist_ok=True)
validation_path.write_text(json.dumps(validation,indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'SM_HMMSky.blend'))
# Compensate Blender -> UE FBX Y conversion; retain our new bow -Y in UE.
for v in obj.data.vertices:v.co.y*=-1
bm=bmesh.new();bm.from_mesh(obj.data);bmesh.ops.reverse_faces(bm,faces=list(bm.faces));bm.normal_update();bm.to_mesh(obj.data);bm.free()
bpy.ops.export_scene.fbx(filepath=str(OUT/'SM_HMMSky.fbx'),use_selection=True,object_types={'MESH'},bake_anim=False,axis_forward='-Y',axis_up='Z',mesh_smooth_type='FACE')
print('PORTSIM_HMM_SOURCE_PASS',json.dumps(validation))
