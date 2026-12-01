"""Small opaque surface atlas: text/details rasterized once, not mesh glyphs.
Blender-only helper. Source meshes keep independent UVs for atlas quads.
"""
import bpy, math
from mathutils import Vector

def atlas(out, prefix, background, labels, detail='Door'):
    original=bpy.context.scene
    scene=bpy.data.scenes.new(prefix+' surface atlas');bpy.context.window.scene=scene
    def emission(name,color):
        m=bpy.data.materials.new(name);m.use_nodes=True
        n=m.node_tree.nodes;n.clear();e=n.new('ShaderNodeEmission');e.inputs[0].default_value=(*color,1)
        o=n.new('ShaderNodeOutputMaterial');m.node_tree.links.new(e.outputs[0],o.inputs[0]);return m
    bg=emission('atlas background',background);fg=emission('atlas lettering',(.94,.96,.98) if prefix in ('AGV','SHIP','CMA','HMM') else (.005,.045,.22))
    dark=emission('atlas recess',(.012,.018,.025));silver=emission('atlas bolt',(.52,.57,.62))
    def rectangle(x,y,w,h,z,material):
        bpy.ops.mesh.primitive_plane_add(size=1,location=(x,y,z));o=bpy.context.object;o.scale=(w,h,1);o.data.materials.append(material)
    for i,value in enumerate(labels+[detail,'Hub']):
        x=-2+4*(i%2);y=1.5-(i//2)
        tile_bg=emission('sign white',(.92,.94,.95)) if (prefix in ('RMG','STS') and i<3) or (prefix in ('SHIP','CMA','HMM') and i==6) else bg
        rectangle(x,y,4,1,0,tile_bg)
        if value=='Windows':
            for col in range(8):
                for row in range(4):rectangle(x-1.65+col*.47,y-.34+row*.22,.12,.065,.02,dark)
        elif value==detail:
            for sign in (-1,1):
                rectangle(x+sign*1.86,y,.025,.78,.01,silver)
                for off in (-.31,.31):rectangle(x+sign*1.72,y+off,.04,.06,.02,silver)
            rectangle(x+1.15,y,.04,.2,.02,dark)
        elif value=='Hub':
            rectangle(x,y,4,1,.01,dark)
            # Circular disk becomes round on a square hub face, compensating tile aspect.
            for layer,(r,m) in enumerate(((.46,silver),(.37,dark),(.26,silver))):
                bpy.ops.mesh.primitive_circle_add(vertices=64,radius=r,fill_type='NGON',location=(x,y,.02+layer*.01))
                o=bpy.context.object;o.scale.x=4;o.data.materials.append(m)
            for j in range(10):
                a=2*math.pi*j/10;rectangle(x+1.25*math.cos(a),y+.31*math.sin(a),.10,.025,.05,silver)
        else:
            c=bpy.data.curves.new(value,'FONT');c.body=value;c.align_x='CENTER';c.align_y='CENTER';c.size=.6
            o=bpy.data.objects.new(value,c);scene.collection.objects.link(o);o.location=(x,y,.02);c.materials.append(fg)
            bpy.context.view_layer.update();s=min(3.7/max(.01,o.dimensions.x),.65/max(.01,o.dimensions.y));o.scale=(s,s,s)
    camera_data=bpy.data.cameras.new('Atlas camera');camera=bpy.data.objects.new('Atlas camera',camera_data);scene.collection.objects.link(camera)
    camera.location=(0,0,10);camera_data.type='ORTHO';camera_data.ortho_scale=8;scene.camera=camera
    scene.render.engine='CYCLES';scene.cycles.samples=1;scene.render.resolution_x=1024;scene.render.resolution_y=512;scene.render.resolution_percentage=100
    scene.view_settings.view_transform='Standard';scene.render.image_settings.file_format='PNG';scene.render.filepath=str(out/('T_'+prefix+'_Surface.png'))
    bpy.ops.render.render(write_still=True)
    bpy.context.window.scene=original
    for o in list(scene.objects):bpy.data.objects.remove(o,do_unlink=True)
    bpy.data.scenes.remove(scene)
    m=bpy.data.materials.new(prefix+'_Atlas');m.use_nodes=True
    image=bpy.data.images.load(str(out/('T_'+prefix+'_Surface.png')),check_existing=True)
    node=m.node_tree.nodes.new('ShaderNodeTexImage');node.image=image
    m.node_tree.links.new(node.outputs['Color'],m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
    return m

def decal(name,pos,width,height,right,normal,material,tile):
    p=Vector(pos)/100;r=Vector(right)*width/200;u=Vector((0,0,1))*height/200
    # Hub faces use their local XY plane with local Z axle.
    if abs(normal[2])>.5:u=Vector((0,1,0))*height/200
    verts=[p-r-u,p+r-u,p+r+u,p-r+u];mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(verts,[],[(0,1,2,3)]);mesh.materials.append(material)
    uv=mesh.uv_layers.new();col=tile%2;row=tile//2
    for loop,co in zip(uv.data,[(0,0),(1,0),(1,1),(0,1)]):loop.uv=((col+co[0]*.98+.01)/2,1-(row+1-co[1]*.98-.01)/4)
    obj=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(obj);obj['surface_atlas']=True;return obj

def prepare_uvs():
    for obj in list(bpy.context.scene.objects):
        if obj.type!='MESH' or obj.get('surface_atlas'):continue
        bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
        bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.cube_project(cube_size=1);bpy.ops.object.mode_set(mode='OBJECT')
