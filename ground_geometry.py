"""Meters, part meshes, and shallow assembly trees for the ground telescopes."""
from pathlib import Path
from math import sin, cos, tau, pi, sqrt
import bpy
from mathutils import Vector, Quaternion, Matrix


def material(name, color, metallic=.25, roughness=.34):
    item=bpy.data.materials.new(name)
    item.diffuse_color=(*color,1)
    bsdf=item.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value=(*color,1)
    bsdf.inputs['Metallic'].default_value=metallic
    bsdf.inputs['Roughness'].default_value=roughness
    return item


def palette():
    global steel, alloy, bolt, black, gold, glass, mirror, warm, amber, teal, blue, violet
    steel=material('Painted structural grey',(.31,.37,.45),.43)
    alloy=material('Machined aluminium',(.57,.66,.73),.75,.29)
    bolt=material('Black oxide steel',(.072,.085,.101),.71,.36)
    black=material('Optical black',(.014,.020,.031),.24,.49)
    gold=material('Anodized gold',(.61,.35,.073),.71,.31)
    glass=material('Lens coating | tinted solid',(.039,.24,.27),.61,.21)
    mirror=material('Reflective optical aluminium',(.66,.80,.87),.96,.15)
    warm=material('Warm white paint',(.73,.73,.65),.31,.4)
    amber=material('Amber hard anodize',(.56,.21,.060),.62)
    teal=material('Turquoise enamel',(.027,.38,.40),.43,.30)
    blue=material('Mayall and JUST structural blue',(.025,.18,.39),.45)
    violet=material('Detector coating',(.105,.07,.22),.58,.25)


def point(r,a,z):
    return (r*cos(a), r*sin(a), z)


def direction(p,q):
    return (Vector(q)-Vector(p)).to_track_quat('Z','Y')


class Part:
    def __init__(self):
        self.vertices=[]
        self.faces=[]
        self.materials=[]
        self.material_indices=[]
        self.smooth=[]

    def add(self,vertices,faces,mat,smooth=False):
        if mat not in self.materials:
            self.materials.append(mat)
        idx=self.materials.index(mat)
        offset=len(self.vertices)
        self.vertices.extend(vertices)
        for face in faces:
            self.faces.append(tuple(offset+i for i in face))
            self.material_indices.append(idx)
            self.smooth.append(smooth)

    def box(self,p,d,mat,rotation=None):
        a,b,c=[q/2 for q in d]
        coords=[(-a,-b,-c),(a,-b,-c),(a,b,-c),(-a,b,-c),
                (-a,-b,c),(a,-b,c),(a,b,c),(-a,b,c)]
        center=Vector(p)
        v=[center+(rotation@Vector(q) if rotation else Vector(q)) for q in coords]
        self.add(v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)
        return self

    def rod(self,p,q,r,mat,n=16):
        p,q=map(Vector,(p,q))
        half=(q-p).length/2
        frame=direction(p,q)
        v=[(p+q)/2+frame@Vector(point(r,i*tau/n,z))
           for z in [-half,half] for i in range(n)]
        f=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        self.add(v,f,mat,True)
        self.add(v,[tuple(range(n-1,-1,-1)),tuple(range(n,n*2))],mat)
        return self

    def beam(self,p,q,w,d,mat):
        p,q=map(Vector,(p,q))
        return self.box((q+p)/2,(w,d,(q-p).length),mat,direction(p,q))

    def lathe(self,profile,mat,n=96,start=0,sweep=tau,center=(0,0,0),rotation=None):
        closed=abs(sweep-tau)<1e-7
        row=n if closed else n+1
        center=Vector(center)
        vertices=[]
        for r,z in profile:
            for j in range(row):
                v=Vector(point(r,start+sweep*j/n,z))
                vertices.append(center+(rotation@v if rotation else v))
        faces=[(i*row+j,i*row+(j+1)%row,(i+1)*row+(j+1)%row,(i+1)*row+j)
               for i in range(len(profile)-1) for j in range(n)]
        offset=len(self.faces)
        self.add(vertices,faces,mat,True)
        for i in range(len(profile)-1):
            if abs(profile[i][1]-profile[i+1][1])<1e-8:
                self.smooth[offset+i*n:offset+(i+1)*n]=[False]*n
        if not closed:
            cap=[i*row for i in range(len(profile)-1)]
            other=[i+row-1 for i in reversed(cap)]
            self.add(vertices,[tuple(reversed(cap)),tuple(reversed(other))],mat)
        return self

    def ring(self,ro,ri,z,h,mat,**options):
        return self.lathe([(ri,z-h/2),(ro,z-h/2),(ro,z+h/2),(ri,z+h/2),(ri,z-h/2)],
                          mat,**options)

    def solid(self,r,z,h,mat,n=96,center=(0,0,0),rotation=None):
        c=Vector(center)
        p=Vector((0,0,z-h/2))
        q=Vector((0,0,z+h/2))
        return self.rod(c+(rotation@p if rotation else p),c+(rotation@q if rotation else q),r,mat,n)

    def bolt_ring(self,r,z,count,diam,mat,rotation=None,center=(0,0,0)):
        for j in range(count):
            a=j*tau/count
            p=Vector(point(r,a,z))
            q=p+Vector((0,0,diam*.36))
            if rotation:
                p,q=rotation@p,rotation@q
            c=Vector(center)
            self.rod(p+c,q+c,diam/2,mat,8)
        return self

    def tube_path(self,points,r,mat):
        for p,q in zip(points,points[1:]):
            self.rod(p,q,r,mat,12)
        return self

    def mesh(self,name):
        data=bpy.data.meshes.new(name)
        data.from_pydata(self.vertices,[],self.faces)
        data.update()
        for m in self.materials:
            data.materials.append(m)
        data.polygons.foreach_set('material_index',self.material_indices)
        data.polygons.foreach_set('use_smooth',self.smooth)
        return data


class Telescope:
    def __init__(self,title,path):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.scene=bpy.context.scene
        self.scene.unit_settings.system='METRIC'
        self.scene.unit_settings.length_unit='METERS'
        self.path=Path(path).resolve()
        self.title=title
        self.root=self.group(None,title)
        self.root['Units']='Meters'
        self.root['Sources']='SOURCES.md'
        self.root['Optical axis']='+Z faces sky'
        self.labels={}
        self.studio=bpy.data.collections.new('Studio | Blender only')
        self.scene.collection.children.link(self.studio)
        palette()

    def group(self,parent,name):
        c=bpy.data.collections.new(name)
        (parent.users_collection[0].children if parent else self.scene.collection.children).link(c)
        obj=bpy.data.objects.new(name,None)
        c.objects.link(obj)
        obj.parent=parent
        obj.empty_display_size=.12
        return obj

    def part(self,parent,name,part,**extras):
        obj=bpy.data.objects.new(name,part.mesh(name))
        parent.users_collection[0].objects.link(obj)
        obj.parent=parent
        for key,value in extras.items():
            obj[key]=value
        self.labels[name.split(' ',1)[0]]=obj
        return obj

    def camera(self,name,pos,center,width,roll=0):
        data=bpy.data.cameras.new(name)
        obj=bpy.data.objects.new(name,data)
        self.studio.objects.link(obj)
        obj.location=pos
        self.aim(obj,center,roll)
        data.type='ORTHO'
        data.ortho_scale=width
        return obj

    @staticmethod
    def aim(obj,center,roll=0):
        q=(Vector(center)-obj.location).to_track_quat('-Z','Y')
        obj.rotation_euler=(q@Quaternion((0,0,1),roll*pi/180)).to_euler()

    def lighting(self,scale,center):
        for label,offset,energy,size,color in [
            ('Key',(0,-1.1,1.36),2250,1.0,(1,.94,.84)),
            ('Fill',(-.92,-.36,.55),1250,1.05,(.76,.86,1)),
            ('Rim',(.47,.97,1.00),2600,.78,(.88,.95,1)),
            ('Lower fill',(.64,-.4,-.22),310,.74,(.85,.92,1))]:
            data=bpy.data.lights.new(label,'AREA')
            data.energy=energy*(scale/5)**2
            data.size=size*scale
            data.color=color
            obj=bpy.data.objects.new(label,data)
            self.studio.objects.link(obj)
            obj.location=Vector(center)+Vector(offset)*scale
            self.aim(obj,center)
        world=bpy.data.worlds.new('Studio slate')
        world.use_nodes=True
        world.node_tree.nodes.get('Background').inputs[0].default_value=(.038,.053,.082,1)
        world.node_tree.nodes.get('Background').inputs[1].default_value=.45
        self.scene.world=world

    def save(self,overview,detail=None,hide=(),details_only=(),render=False):
        s=self.scene
        s.camera=overview
        actions=[o.animation_data.action for o in s.objects if o.animation_data and o.animation_data.action]
        if actions:
            s.frame_start=1
            s.frame_end=int(max(a.frame_range[1] for a in actions))
            s.render.fps=24
            s.frame_set(1)
        s.render.engine='CYCLES'
        s.cycles.samples=30
        s.cycles.use_denoising=True
        s.view_settings.view_transform='AgX'
        s.render.resolution_x=1650
        s.render.resolution_y=1400
        s.render.resolution_percentage=100
        s.render.image_settings.file_format='PNG'
        s.render.filepath=f'//{self.path.name}-preview.png'
        note=bpy.data.texts.new('Source notes | English')
        note.write((self.path/'SOURCES.md').read_text())
        for screen in bpy.data.screens:
            for area in screen.areas:
                if area.type=='VIEW_3D':
                    space=area.spaces.active
                    space.region_3d.view_rotation=overview.rotation_euler.to_quaternion()
                    space.region_3d.view_location=overview.location+overview.rotation_euler.to_quaternion()@Vector((0,0,-overview.location.length*.89))
                    space.region_3d.view_distance=overview.data.ortho_scale*1.06
                    space.region_3d.view_perspective='ORTHO'
                    space.overlay.show_extras=False
                    space.overlay.show_floor=False
                    space.overlay.show_axis_x=False
                    space.overlay.show_axis_y=False
                    space.shading.color_type='MATERIAL'
                    space.shading.show_cavity=True
        from optical_guides import add_guide
        add_guide(s,self.path.name)
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(self.path/f'{self.path.name}.blend'))
        for obj in s.objects:
            obj.select_set(obj.type in {'EMPTY','MESH'})
        bpy.ops.export_scene.gltf(filepath=str(self.path/f'{self.path.name}.glb'),
                                 use_selection=True,export_extras=True,export_format='GLB')
        if render:
            bpy.ops.render.render(write_still=True)
            if detail:
                s.camera=detail
                for key in hide:
                    self.labels[key].hide_render=True
                if details_only:
                    for obj in s.objects:
                        if obj.type=='MESH' and not any(obj.name.startswith(k) for k in details_only):
                            obj.hide_render=True
                s.render.filepath=f'//{self.path.name}-detail.png'
                bpy.ops.render.render(write_still=True)


def annular_mirror(radius,inner,z,thickness,curvature,mat,conic=0.0):
    def sag(r):
        return r*r/(curvature*(1+sqrt(1-(1+conic)*(r/curvature)**2)))
    return Part().lathe([(inner,z+sag(inner)-thickness),(radius,z+sag(radius)-thickness)]
                        +[(inner+(radius-inner)*i/40,z+sag(inner+(radius-inner)*i/40))
                          for i in range(40,-1,-1)]
                        +[(inner,z+sag(inner)-thickness)],mat,n=160)


def lens(r,z,t,bow,mat,other=None):
    def curve(k):
        return bow*(1-(k/24)**2)
    profile=[(max(.00001,r*k/24),z-t/2+curve(k)) for k in range(25)]
    profile += [(max(.00001,r*k/24),z+t/2+(bow if other is None else other)*(1-(k/24)**2))
                for k in range(24,-1,-1)]
    return Part().lathe(profile,mat,n=112)


def rail_arc(part,r,z,start,sweep,mat,height=.98,count=24):
    for j in range(count+1):
        a=start+sweep*j/count
        part.rod(point(r,a,z),point(r,a,z+height),.025,mat,12)
    for h in [.48,height]:
        part.tube_path([point(r,start+sweep*i/(count*2),z+h) for i in range(count*2+1)],.029,mat)
    return part


def bearing(part,x,z,ro,ri,depth,color):
    rot=Quaternion((0,1,0),pi/2)
    cg=(x,0,z)
    part.ring(ro,ri,0,depth,color,center=cg,rotation=rot)
    for end in [-1,1]:
        pos=end*depth*.57
        part.ring(ro*.93,ri*.86,pos,depth*.14,alloy,center=cg,rotation=rot)
        part.bolt_ring(ro*.82,pos+end*.055,36,ro*.055,bolt,rotation=rot,center=cg)
    part.ring(ri*.98,ri*.58,0,depth*1.27,bolt,center=cg,rotation=rot)
    return part


def truss(part,r1,z1,r2,z2,count,rad,mat,phase=0,paired=True):
    for i in range(count):
        a=phase+i*tau/count
        p=point(r1,a,z1)
        for off in ([-.46,.46] if paired else [0]):
            q=point(r2,a+off*tau/count,z2)
            part.rod(p,q,rad,mat,20)
            part.rod(p,Vector(p).lerp(Vector(q),.075),rad*1.27,alloy,16)
            part.rod(q,Vector(q).lerp(Vector(p),.060),rad*1.23,alloy,16)
    return part


def az_stage(radius,z):
    p=Part().ring(radius, radius*.48,z,.30,steel)
    p.ring(radius*.93,radius*.61,z-.23,.17,teal)
    p.ring(radius*.96,radius*.93,z-.09,.33,alloy)
    p.ring(radius*.84,radius*.73,z+.21,.10,bolt)
    p.bolt_ring(radius*.909,z+.153,72,.046,bolt)
    for i in range(48):
        a=i*tau/48
        p.box(point(radius*.945,a,z-.105),(.075,.12,.138),bolt,Quaternion((0,0,1),a))
    return p


def optic_sites(part,population,z_function,mat,rad=.0015,counts=None):
    for x,y in population:
        z=z_function(sqrt(x*x+y*y))
        part.rod((x,y,z-.013),(x,y,z),rad,mat,6)
    return part


def hex_sites(radius,pitch):
    vertices=[]
    n=round(radius/pitch)+2
    for j in range(-2*n,2*n+1):
        y=j*pitch*sqrt(3)/2
        if abs(y)>radius: continue
        for i in range(-n,n+1):
            x=(i+(j%2)/2)*pitch
            if x*x+y*y<radius*radius:
                vertices.append((x,y))
    return vertices
