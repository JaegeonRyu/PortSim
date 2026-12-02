"""Closed curved CMA CGM Antoine de Saint Exupery exterior; PortSim cm datums."""
import bpy,bmesh,math,sys,json
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from equipment_atlas import atlas,decal,prepare_uvs
OUT=Path(__file__).resolve().parents[1]/'Content/PortSim/Assets/SourceFiles/CMAAntoine'
OUT.mkdir(parents=True,exist_ok=True);bpy.context.preferences.filepaths.save_version=0
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
surface=atlas(OUT,'CMA',(.006,.018,.07),['CMA CGM','ANTOINE DE SAINT EXUPERY','IMO 9776418','MARSEILLE','',''],detail='Windows')
def material(name,c,metal=.15):
    m=bpy.data.materials.new('CMA_'+name);m.diffuse_color=(*c,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=.55;return m
navy=material('Navy',(.006,.018,.07));red=material('Antifouling',(.32,.045,.025));deck=material('Deck',(.22,.25,.24))
white=material('House',(.83,.85,.82));dark=material('Windows',(.008,.018,.025));orange=material('Lifeboat',(.95,.16,.015))
def box(name,p,s,m=navy):
    bpy.ops.mesh.primitive_cube_add(size=1,location=Vector(p)/100);o=bpy.context.object;o.name=name;o.dimensions=Vector(s)/100
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m);return o
def beam(name,a,b,w,d,m=white):
    a,b=Vector(a),Vector(b);o=box(name,(a+b)/2,(w,d,(b-a).length),m);o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();return o

# Dense only where the bow/stern turns. Shared vertices connect plating, bilge,
# keel and deck: no disconnected forecastle strips and no open bow trough.
stations=[(-14680,1350,200),(-14500,1750,200),(-14200,2070,200),(-13700,2200,200),(-13000,2250,200),
 (-11000,2250,200),(-8000,2250,200),(-4000,2250,200),(0,2250,200),(4000,2250,200),(8000,2250,200),
 (10000,2235,200),(11000,2200,200),(12000,2110,200),(12600,2000,200),(13000,1880,280),
 (13400,1680,440),(13800,1430,550),(14200,1120,620),(14500,840,645),(14700,600,660),
 (14850,410,670),(14950,240,678),(15020,80,680)]
vertices=[]
for y,w,top in stations:
    # Ordered perimeter: port sheer -> bilge -> keel -> starboard sheer.
    cross=[(-1,top),(-1,top-70),(-.99,-70),(-.98,-120),(-.88,-240),(-.67,-370),(-.3,-430),
           (.3,-430),(.67,-370),(.88,-240),(.98,-120),(.99,-70),(1,top-70),(1,top)]
    vertices.extend([((-1400+u*w)/100,y/100,z/100) for u,z in cross])
n=14;faces=[];slots=[];smooth=[]
for s in range(len(stations)-1):
    for k in range(n):
        faces.append((s*n+k,s*n+(k+1)%n,(s+1)*n+(k+1)%n,(s+1)*n+k))
        slots.append(2 if k==n-1 else 1 if 3<=k<=9 else 0)
        smooth.append(k!=n-1 or stations[s][0]>=12600)
faces.extend([tuple(reversed(range(n))),tuple((len(stations)-1)*n+i for i in range(n))]);slots.extend([0,0]);smooth.extend([False,True])
data=bpy.data.meshes.new('Continuous closed hull');data.from_pydata(vertices,[],faces)
for m in (navy,red,deck):data.materials.append(m)
for p,i,s in zip(data.polygons,slots,smooth):p.material_index=i;p.use_smooth=s
hull=bpy.data.objects.new('CMA closed hull',data);bpy.context.collection.objects.link(hull)
bm=bmesh.new();bm.from_mesh(data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
boundary=sum(e.is_boundary for e in bm.edges);nonmanifold=sum(not e.is_manifold for e in bm.edges)
degenerate=sum(f.calc_area()<1e-8 for f in bm.faces);volume=bm.calc_volume(signed=True)
assert boundary==0 and nonmanifold==0 and degenerate==0 and volume>0
bm.to_mesh(data);bm.free()
validation=dict(boundary_edges=boundary,nonmanifold_edges=nonmanifold,degenerate_faces=degenerate,closed_hull_volume_m3=volume,
 bow_top_cm=680,working_deck_cm=200,stations=len(stations))
# Underwater bulb is a separate closed solid overlapping the forefoot.
bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=6,radius=1,location=(-14,146,-2.2))
bulb=bpy.context.object;bulb.name='Closed bulbous bow';bulb.scale=(2.3,3.8,1.9);bulb.data.materials.append(red)
for p in bulb.data.polygons:p.use_smooth=True

# Rail follows the actual sheer curve; the steel deck below is already capped.
for side in (-1,1):
    for i in range(12,len(stations)-1):
        ya,wa,za=stations[i];yb,wb,zb=stations[i+1]
        beam('Forecastle handrail',(-1400+side*wa,ya,za+95),(-1400+side*wb,yb,zb+95),7,7)
        if i%2==0:beam('Rail stanchion',(-1400+side*wa,ya,za),(-1400+side*wa,ya,za+95),7,7)
    # Flat midbody names stay on the plating, not floating beside the taper.
    decal('Carrier name',(-1400+side*2254,0,70),6800,155,(0,side,0),(side,0,0),surface,0)
    decal('Vessel name',(-1400+side*2254,9300,105),3100,60,(0,side,0),(side,0,0),surface,1)
    decal('IMO',(-1400+side*2254,-10900,50),1500,60,(0,side,0),(side,0,0),surface,2)

# At the existing berth Y scale, these two 480cm-deep islands sit in the gaps
# centred at +36m and -72m between 18m-pitch cargo bays. Even 45ft boxes clear.
scale_y=210/285;house_y=3600/scale_y;engine_y=-7200/scale_y
for centre in (3600,-7200):
    for bay in range(10):
        cargo_y=(bay-4.5)*1800
        assert abs(cargo_y-centre)>(1371.6/2+480*scale_y/2+20)
validation['island_cargo_clearance_cm']=900-1371.6/2-480*scale_y/2
box('Forward accommodation',(-1400,house_y,1660),(3800,480,2920),white)
for side in (-1,1):
    decal('House side windows',(-1400+side*1902,house_y,1670),450,2740,(0,side,0),(side,0,0),surface,6)
for end in (-1,1):decal('House windows',(-1400,house_y+end*242,1680),3600,2700,(-end,0,0),(0,end,0),surface,6)
box('Bridge wings',(-1400,house_y,3100),(4320,560,170),white)
box('Bridge glazing',(-1400,house_y,3120),(4330,570,90),dark)
box('Bridge roof',(-1400,house_y,3220),(4400,620,40),white)
for x in (-1950,-900):
    beam('Radar mast',(x,house_y,3240),(x,house_y,3770),24,24)
    for z,w in ((3400,210),(3580,150),(3710,90)):beam('Radar spar',(x-w,house_y,z),(x+w,house_y,z),10,10)
box('Aft engine room',(-1400,engine_y,1000),(1600,480,1600),white)
box('Blue funnel',(-1400,engine_y,2180),(650,430,900),navy)
box('Funnel cap',(-1400,engine_y,2640),(680,460,40),dark)
for side in (-1,1):
    decal('Funnel lettering',(-1400+side*327,engine_y,2200),400,260,(0,side,0),(side,0,0),surface,0)
    box('Lifeboat',(-1400+side*1980,house_y,630),(130,380,150),orange)
    beam('Davit',(-1400+side*1900,house_y-170,410),(-1400+side*2070,house_y-170,870),20,20)
beam('Foremast',(-1400,13900,580),(-1400,13900,1500),20,20)
for x in (-1850,-950):beam('Foremast brace',(x,13600,550),(-1400,13900,1300),8,8)
beam('Foremast crossarm',(-1700,13900,1150),(-1100,13900,1150),10,10)

prepare_uvs();bpy.ops.object.select_all(action='SELECT');bpy.context.view_layer.objects.active=hull
bpy.ops.object.convert(target='MESH');bpy.ops.object.join();obj=bpy.context.object;obj.name='SM_CMAAntoine'
bpy.context.scene.cursor.location=(0,0,0);bpy.ops.object.origin_set(type='ORIGIN_CURSOR');bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
# Hull normals were checked while it was closed. Primitive normals and explicitly
# oriented atlas quads must keep their winding; an open-quad "outside" guess can
# otherwise turn the printed markings/window planes inward.
bm=bmesh.new();bm.from_mesh(obj.data);bm.normal_update();bm.to_mesh(obj.data);bm.free()
obj.data.calc_loop_triangles();validation['triangles']=len(obj.data.loop_triangles);validation['vertices']=len(obj.data.vertices)
assert validation['triangles']<3500
validation_path=Path(__file__).resolve().parents[2]/'Document/ModelValidation/CMAAntoine.json'
validation_path.parent.mkdir(parents=True,exist_ok=True)
validation_path.write_text(json.dumps(validation,indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'SM_CMAAntoine.blend'))
for v in obj.data.vertices:v.co.y*=-1
bm=bmesh.new();bm.from_mesh(obj.data);bmesh.ops.reverse_faces(bm,faces=list(bm.faces));bm.normal_update();bm.to_mesh(obj.data);bm.free()
bpy.ops.export_scene.fbx(filepath=str(OUT/'SM_CMAAntoine.fbx'),use_selection=True,object_types={'MESH'},bake_anim=False,axis_forward='-Y',axis_up='Z',mesh_smooth_type='FACE')
print('PORTSIM_CMA_SOURCE_PASS',json.dumps(validation))
