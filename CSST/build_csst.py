"""Generate the CSST reference reconstruction with Blender 5.3."""
from pathlib import Path
from math import cos, sin, tau, radians, pi
import random
import sys
import bpy
from mathutils import Vector, Quaternion

sys.path.insert(0,str(Path(__file__).resolve().parents[1] / "scripts"))
import compact_spacecraft as compact

OUT = Path(__file__).resolve().parent
rng = random.Random(2026)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.length_unit = 'METERS'


def collection(name):
    group = bpy.data.collections.new(name)
    scene.collection.children.link(group)
    return group


model = collection('01  Spacecraft structure')
cladding = collection('02  Removable thermal blankets')
front = collection('03  Entrance baffle and open cover')
wings = collection('04  Four-panel solar wings')
equipment = collection('05  Platform and docking hardware')
optics = collection('06  Optical assembly | illustrative geometry')
instruments = collection('07  Instrument bays | illustrative geometry')
studio = collection('08  Studio')


def material(name, color, metal, roughness):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = (*color, 1)
    bsdf.inputs['Metallic'].default_value = metal
    bsdf.inputs['Roughness'].default_value = roughness
    return mat


silver = material('Brushed aluminum', (.42, .47, .52), .73, .34)
titanium = material('Machined titanium', (.22, .255, .29), .77, .28)
white = material('Off-white outer blanket', (.68, .71, .71), .23, .52)
dark = material('Anodized graphite', (.038, .048, .057), .52, .43)
black = material('Low-reflectance optical black', (.013, .017, .022), .12, .72)
carbon = material('Dark composite', (.068, .077, .090), .41, .46)
rim = material('Light champagne rim', (.66, .54, .35), .62, .35)
red = material('Red-brown insulation seam', (.25, .063, .035), .36, .49)
foil = material('Silver thermal blanket', (.50,.53,.53), .63, .44)
foil_patch = material('Silver blanket seam tab', (.41,.43,.43), .57, .51)
copper = material('Gold foil edge tape', (.60, .34, .095), .66, .45)
mirror = material('Reflective mirror coating (visual)', (.77, .82, .86), 1, .115)
circuit = material('Instrument PCB', (.034, .20, .17), .35, .44)
cell_colors = [material(f'Photovoltaic cell {i+1}', (r,g,b), .47, .30+i*.018)
               for i,(r,g,b) in enumerate([(.018,.048,.15),(.022,.059,.184),
                   (.028,.078,.22),(.036,.090,.24),(.036,.073,.182)])]
grid = material('Solar cell busbars', (.23,.31,.42), .65, .38)
gold = [material(f'Aluminized gold blanket {i+1}', (r,g,b), .69, .38+i*.025)
        for i,(r,g,b) in enumerate([(.63,.39,.115),(.74,.50,.188),
                            (.63,.40,.138),(.69,.46,.17),(.77,.55,.235)])]


def place(obj, name, mat, group):
    for current in list(obj.users_collection):
        current.objects.unlink(obj)
    group.objects.link(obj)
    obj.name = name
    if mat is not None:
        obj.data.materials.append(mat)
    return obj


def mesh(name, verts, faces, materials, group, indices=None, smooth=False):
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    data.update()
    obj = bpy.data.objects.new(name, data)
    group.objects.link(obj)
    for mat in materials:
        data.materials.append(mat)
    for i, polygon in enumerate(data.polygons):
        polygon.use_smooth = smooth
        if indices is not None:
            polygon.material_index = indices[i]
    return obj


def finish(obj, bevel):
    if bevel:
        fillet = obj.modifiers.new('Edge radii', 'BEVEL')
        fillet.width = bevel
        fillet.segments = 2
        obj.modifiers.new('Weighted normals', 'WEIGHTED_NORMAL')
    return obj


def box(name, loc, size, mat, group, bevel=.025, angle=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    obj = bpy.context.object
    obj.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.rotation_euler.z = angle
    return finish(place(obj, name, mat, group), bevel)


def rod(name, p, q, radius, mat, group, sides=24):
    p, q = Vector(p), Vector(q)
    vector = q-p
    bpy.ops.mesh.primitive_cylinder_add(vertices=sides, radius=radius,
                                       depth=vector.length, location=(p+q)/2)
    obj = place(bpy.context.object, name, mat, group)
    obj.rotation_euler = vector.to_track_quat('Z','Y').to_euler()
    for poly in obj.data.polygons:
        poly.use_smooth = len(poly.vertices) == 4
    return obj


def polar(radius, angle, z):
    return radius*cos(angle), radius*sin(angle), z


def lathe(name, profile, mat, group, center=(0,0,0), steps=96, start=0, sweep=tau):
    verts = [tuple(a+b for a,b in zip(polar(r,start+sweep*j/steps,z), center))
             for r,z in profile for j in range(steps+1)]
    stride = steps+1
    faces = [(i*stride+j, i*stride+j+1, (i+1)*stride+j+1, (i+1)*stride+j)
             for i in range(len(profile)-1) for j in range(steps)]
    return mesh(name, verts, faces, [mat], group, smooth=True)


def hoop(name, radius, z, thickness, mat, group, center=(0,0,0)):
    return lathe(name, [(radius-thickness,z-thickness), (radius,z-thickness),
                 (radius,z+thickness), (radius-thickness,z+thickness),
                 (radius-thickness,z-thickness)], mat, group, center)


def blanket(name, low, high, rlow, rhigh, a0, a1, mats, group):
    # Mesh relief survives glTF export and approximates quilting between seams.
    n, m = 34, 19
    verts = []
    for i in range(n+1):
        u = i/n
        for j in range(m+1):
            v = j/m
            envelope = sin(pi*u)*sin(pi*v)
            wrinkle = (.009*sin(tau*(11*u+v+0.13*sin(11*v))) +
                       .013*sin(tau*(3*v+0.52*cos(9*u))) +
                       .004*sin(65*u+51*v))*envelope
            verts.append(polar(rlow+(rhigh-rlow)*u+wrinkle,
                               a0+(a1-a0)*v,low+(high-low)*u))
    faces, assigned = [], []
    for i in range(n):
        for j in range(m):
            k = i*(m+1)+j
            faces.append((k,k+1,k+m+2,k+m+1))
            assigned.append(0 if len(mats)==1 or rng.random()>.018 else 1)
    return mesh(name, verts, faces, mats, group, assigned, True)


# Axial coordinate z. The nominal 14 m body runs from -7 m to +7 m.
# A maximum equipment envelope of 4.5 m is based on the earlier public figure.
for label, z, radius in [('Platform aft deck',-6.22,2.10),('Docking deck neck',-6.63,1.25),
                         ('Platform crown',-2.20,2.04),('OTA interface',-1.98,2.14),
                         ('Primary shroud ring',.55,2.10),('Taper shoulder',3.83,1.35)]:
    hoop(label, radius, z, .055, titanium, model)

for i in range(12):
    angle = i*tau/12
    rod('OTA axial rib %02d'%i,polar(2.04,angle,-1.96),
        polar(2.04,angle,.56),.055,silver,model)
    rod('OTA tapered rib %02d'%i,polar(2.04,angle,.56),
        polar(1.335,angle,3.81),.049,silver,model)
    rod('OTA diagonal brace %02d'%i,polar(2.018,angle,-1.96),
        polar(2.018,angle+tau/12,.55),.037,titanium,model)
    for low, high, a, b in [(-1.97,.56,2.09,2.09),(.56,3.84,2.09,1.39)]:
        start, stop = angle+.007, angle+tau/12-.007
        blanket(f'OTA blanket sector {i+1:02d} | {low:.2f} m',
                low,high,a,b,start,stop,([foil,foil_patch] if low>.5 or i in {0,1,5,6,7,11}
                                           else [gold[i%5],gold[(i+1)%5]]),cladding)
        rod('Blanket seam tape',polar(a+.006,start,low),
            polar(b+.006,start,high),.014,rim,cladding)
        for step in [.08,.24,.43,.64,.81,.94]:
            rr=a+(b-a)*step
            zz=low+(high-low)*step
            for az in (start+.026, stop-.026):
                rod('Thermal blanket fastener',polar(rr,az,zz),
                    polar(rr+.023,az,zz),.020,titanium,cladding,10)

lathe('Aft cylinder',[(1.75,-6.3),(1.92,-5.95),(1.92,-2.23),(1.78,-2.08)],
      carbon,equipment)
for i in range(16):
    a = i*tau/16
    mat = white if i%4 in (0,1,2) else gold[i%5]
    blanket(f'Platform thermal patch {i+1:02d}',-5.98,-2.25,1.95,1.95,
            a+.017,a+tau/16-.017,[mat],equipment)
for z, radius in [(-6.31,2.12),(-6.10,2.01),(-5.49,1.99),(-2.49,1.99),(-2.21,2.12)]:
    hoop('Platform seam band',radius,z,.038,silver,equipment)
lathe('Aft structural skirt',[(1.86,-5.94),(2.13,-6.31),(.97,-6.39),(.97,-6.62)],dark,equipment)
hoop('Docking collar',1.015,-6.58,.16,titanium,equipment)
hoop('Docking contact face',.94,-6.92,.08,silver,equipment)
rod('Docking well floor',(0,0,-6.57),(0,0,-6.59),.84,black,equipment,64)
for i in range(18):
    a=i*tau/18
    rod('Docking flange fastener',polar(.89,a,-6.90),polar(.89,a,-6.99),.046,titanium,equipment,12)
for i in range(8):
    a=(i+.5)*tau/8
    rod('Interface clamp',polar(2.06,a,-2.31),polar(2.10,a,-1.89),.065,titanium,equipment,12)
    box('Platform external service panel',polar(1.98,a,-4.86),(.10,.54,.62),
        white,equipment,.025,a)
    box('Platform external panel inset',polar(2.035,a,-4.86),(.034,.38,.32),
        silver,equipment,.016,a)

# Cylindrical entrance shade with true open bore.
lathe('Entrance baffle shell',[(1.28,3.79),(1.30,6.84),(1.32,6.99),
      (1.247,6.99),(1.237,6.85),(1.237,3.79),(1.28,3.79)],dark,front)
for idx in range(15):
    z=4.01+idx*.196
    lathe(f'Internal stray-light vane {idx+1:02d}',
          [(1.246,z-.028),(1.247,z+.027),(1.154+(idx/2000),z+.051),
           (1.154+(idx/2000),z+.044),(1.246,z-.028)],black,front)
for z,r,mat in [(3.86,1.35,rim),(4.02,1.318,titanium),(6.79,1.321,titanium),
                (6.97,1.355,rim)]:
    hoop('Entrance tube rim',r,z,.034,mat,front)
for i in range(20):
    a=i*tau/20
    rod('Aperture rim fastener',polar(1.306,a,6.98),polar(1.306,a,7.013),.018,dark,front,10)

# Open cover and linkages. Tilt and hardware are inferred from published views.
cover_normal=Vector((0,-.77,.638)).normalized()
cover_center=Vector((0,2.25,8.12))
cover_mat=material('Cover ribs and honeycomb',(.19,.215,.24),.66,.41)
cover_parts=[]
cover_parts.append(rod('Open aperture cover', (0,0,-.067),(0,0,.067),1.302,carbon,front,96))
cover_parts.append(hoop('Cover edge gasket',1.327,0,.036,rim,front))
for i in range(-8,9):
    x=i*.137
    length=(1.233**2-x**2)**.5
    cover_parts.append(rod('Cover stiffening rib',(x,-length,.085),(x,length,.085),
                           .018,cover_mat,front,12))
q=cover_normal.to_track_quat('Z','Y')
for obj in cover_parts:
    obj.location=cover_center+q@obj.location
    obj.rotation_euler=(q@obj.rotation_euler.to_quaternion()).to_euler()
for side in [-1,1]:
    box('Cover hinge saddle',(side*.67,1.18,6.79),(.37,.26,.22),titanium,front)
    rod('Cover hinge barrel',(side*.52,1.35,6.87),(side*.83,1.35,6.87),.10,silver,front)
    end=cover_center+q@Vector((side*.64,-.87,-.055))
    rod('Cover extension strut',(side*.68,1.25,5.89),end,.035,titanium,front)
    rod('Cover actuator housing',(side*.68,1.25,5.89),
        Vector((side*.68,1.25,5.89)).lerp(end,.42),.068,silver,front)

# Off-axis optical components are separately selectable for educational cutaways.
# M1 usable aperture = 2 m. Sag here gives a visual cue only.
def dish(name, center, diameter, sag, tilt):
    prof=[(.0001,-sag)]
    prof += [(diameter*.5*i/40,-sag*(1-(i/40)**2)) for i in range(1,41)]
    obj=lathe(name,list(reversed(prof)),mirror,optics)
    obj.rotation_euler.x=radians(tilt)
    obj.location=center
    backing=rod(name+' support', (0,0,-.195),(0,0,-.12),diameter*.50,
                titanium,optics)
    backing.location=Vector(center)+obj.rotation_euler.to_matrix()@Vector((0,0,-.1575))
    backing.rotation_euler=obj.rotation_euler
    return obj


dish('M1 | 2.000 m clear aperture',(0,.15,.98),2,.047,0)
dish('M2 | illustrative',(0,1.02,3.10),.402,.019,162)
dish('Steering fold mirror | illustrative',(0,1.31,2.16),.35,.002,147)
dish('M3 | illustrative',(0,1.16,.32),.49,.025,-13)
for sign in [-1,1]:
    rod('Off-axis mirror mount',(.22*sign,1,3.10),(.66*sign,1.34,3.31),.038,titanium,optics)
for idx in range(6):
    a=(idx+.5)*tau/6
    r=1.22
    name=['SC | survey camera','CPI-C | coronagraph','MCI | multichannel imager',
          'IFS | integral field spectrograph','TS | THz spectrometer','Reserved interface'][idx]
    if idx:
        box(name, polar(r,a,-.91),(.73,.68,1.19), [circuit,copper,dark,silver,carbon,titanium][idx],
            instruments,.045,a)
    else:
        # Open housing for the 2026 survey-camera focal plane.
        sc_origin=Vector(polar(r,a,-.91))
        sc_rot=Quaternion((0,0,1),a)
        def scbox(name,local,size,mat):
            return box('SC '+name,sc_origin+sc_rot@Vector(local),size,mat,instruments,.002,a)
        scbox('optical bench', (0,0,-.44),(.82,.79,.050),titanium)
        for side in [-1,1]:
            scbox('wall rail',(side*.396,0,-.12),(.030,.74,.55),silver)
            scbox('support strut',(side*.36,.30,.14),(.044,.043,.49),dark)
            scbox('thermal conductance bar',(side*.34,0,-.08),(.035,.59,.05),copper)
        scbox('rear electronics', (0,.28,-.31),(.57,.117,.10),circuit)
        scbox('detector mounting plate',(0,0,.15),(.74,.69,.033),dark)
        # 6 x 5 primary layout, plus the flank v-band CCD and the SWIR mosaic.
        rows=[('GI','GV','GU','GU','GV'),('WI','i','g','r','GI'),
              ('z','NUV','NUV','u','WV'),('WV','u','NUV','NUV','z'),
              ('GI','r','g','i','WI'),('GV','GU','GU','GV','GI')]
        spectra={'GU','GV','GI'}
        img_mat=material('SC imaging sensor coating',(.096,.18,.30),.63,.31)
        grism_mat=material('SC slitless channels',(.55,.30,.10),.62,.35)
        ir_mat=material('SC short-wave infrared detector',(.11,.24,.15),.47,.34)
        for i,row in enumerate(rows):
            for j,band in enumerate(row):
                x,y=(j-2)*.102,(2.5-i)*.101
                scbox(f'optical detector {i*5+j+1:02d} {band}',(x,y,.190),(.091,.091,.013),
                      grism_mat if band in spectra else img_mat)
                for offset in ([-.026,0,.026] if band in spectra else []):
                    scbox('grism groove reference',(x+offset,y,.1975),(.0025,.083,.002),silver)
        scbox('optical detector 00 v',(-.308,.198,.190),(.085,.084,.013),img_mat)
        for i in range(4):
            for j in range(2):
                scbox(f'SWIR detector {51+2*i+j}',(.280+j*.048,-.044-i*.050,.188),
                      (.041,.042,.012),ir_mat)
    for z in ([-1.54,-.32] if idx else [-1.54]):
        box('Instrument mounting plate',polar(r,a,z),(.86,.82,.07),silver,instruments,.022,a)
    for line in range(6):
        box('Instrument cooling fin',polar(r+.39,a,-1.31+line*.148),
            (.12,.63,.046),titanium,instruments,.009,a)

# Four-panel T-shaped arrays per wing, matching the recent overview silhouette.
# x = deployed span; the panels are nearly in the x-z plane.
def panel(tag, x, z, width, height):
    y=.19
    box(tag+' carbon substrate',(x,y,z),(width,.077,height),carbon,wings,.035)
    for side in [-1,1]:
        box(tag+' axial rail',(x+side*(width/2-.045),y-.032,z),
            (.070,.082,height-.02),titanium,wings,.014)
        box(tag+' cross rail',(x,y-.031,z+side*(height/2-.043)),
            (width-.14,.082,.070),silver,wings,.014)
    verts, faces, colors = [],[],[]
    def quad(x0,x1,z0,z1,y0,col):
        k=len(verts)
        verts.extend([(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)])
        faces.append((k,k+1,k+2,k+3))
        colors.append(col)

    nx,nz=31,19
    dx,dz=(width-.16)/nx,(height-.155)/nz
    for u in range(nx):
        for v in range(nz):
            x0=x-width/2+.08+u*dx
            z0=z-height/2+.078+v*dz
            quad(x0+.005,x0+dx-.005,z0+.004,z0+dz-.004,y-.043,rng.randrange(5))
        x0=x-width/2+.08+u*dx
        quad(x0+dx*.78,x0+dx*.78+.0022,z-height/2+.082,z+height/2-.082,y-.044,5)
    mesh(tag+' photovoltaic cells',verts,faces,cell_colors+[grid],wings,colors)
    for j in [-1,0,1]:
        box(tag+' rear stiffener',(x+width*j*.28,y+.057,z),
            (.045,.055,height-.14),dark,wings,.008)


for side, label in [(-1,'Port'),(1,'Starboard')]:
    z=-2.46
    rod(label+' gimbal axle',(side*1.79,.190,z),(side*2.33,.190,z),.25,titanium,wings,48)
    rod(label+' gimbal interface',(side*2.03,.190,z),(side*2.25,.190,z),.30,silver,wings,48)
    verts=[(side*x,y,z+dz) for y in [.125,.256] for x,dz in
           [(2.10,-.255),(4.81,-.88),(4.81,.88),(2.10,.255)]]
    faces=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    if side==1:
        faces=[tuple(reversed(f)) for f in faces]
    mesh(label+' trapezoidal wing yoke',verts,faces,[carbon],wings)
    for j in [-1,1]:
        rod(label+' yoke brace',(side*2.20,.076,z+j*.25),
            (side*4.77,.076,z+j*.82),.045,titanium,wings)
    for k in [-1,0,1]:
        panel(f'{label} inner panel {k+2}',side*6.58,z+k*2.185,3.48,2.13)
    panel(label+' outer panel',side*10.235,z,3.53,2.13)
    for k in [-1,1]:
        rod(label+' fold hinge',(side*5.13,.19,z+k*1.0925),
            (side*8.03,.19,z+k*1.0925),.064,titanium,wings)
        rod(label+' outer hinge',(side*8.405,.19,z+k*.81),
            (side*8.405,.19,z+k*.54),.105,titanium,wings)

# Surface hardware proportions and positions are visually inferred.
for a in [radians(26),radians(155),radians(208),radians(333)]:
    box('Platform equipment housing',polar(2.055,a,-3.14),(.29,.47,.74),white,equipment,.048,a)
    box('Platform equipment cap',polar(2.205,a,-3.14),(.09,.36,.58),titanium,equipment,.020,a)
for a in [radians(-28),radians(168)]:
    p=Vector(polar(1.33,a,3.56))
    end=Vector(polar(1.75,a,3.67))
    rod('External sensor stand',p,end,.047,titanium,model)
    box('External sensor shield',end,(.24,.19,.23),red,model,.026,a)
for a in [radians(56),radians(217),radians(304),radians(123)]:
    p=polar(1.81,a,-6.25)
    end=polar(1.86,a,-6.48)
    rod('Aft platform nozzle rim',p,end,.125,titanium,equipment)
    rod('Recessed nozzle mouth',end,polar(1.863,a,-6.495),.085,black,equipment)

# Fold repeated brackets into named components for Blender and GLB.
base=[model,cladding,front,wings,equipment,optics,instruments]
original=[o for c in base for o in c.objects]
root=compact.group('CSST | China Space Station Survey Telescope')
system=compact.group('1 Observatory structure',root)
compact.numbered(system,[('Optical bench and truss',list(model.objects)),
                         ('Removable thermal blankets',list(cladding.objects)),
                         ('Service platform and docking fittings',list(equipment.objects))])
system=compact.group('2 Aperture and cover',root)
compact.numbered(system,[('Entrance tube and baffle vanes',[o for o in front.objects if 'cover' not in o.name.lower()]),
                         ('Open aperture cover and hinges',[o for o in front.objects if 'cover' in o.name.lower()])])
system=compact.group('3 Solar arrays',root)
compact.numbered(system,[(label+' four-panel wing',[o for o in wings.objects if o.name.startswith(label)])
                         for label in ['Port','Starboard']])
system=compact.group('4 Off-axis optical assembly',root)
mirror_names=('M1 |','M2 |','Steering','M3 |')
compact.numbered(system,[(prefix.strip('| ')+' and support',[o for o in optics.objects if o.name.startswith(prefix)])
                         for prefix in mirror_names]+[('Off-axis fixtures',[o for o in optics.objects if not o.name.startswith(mirror_names)])])
system=compact.group('5 Instrument bay',root)
camera_group=compact.group('5.1 Main survey camera',system)
camobjs=[o for o in instruments.objects if o.name.startswith('SC ')]
camera_parts=compact.numbered(camera_group,[
    ('Open camera body and thermal hardware',[o for o in camobjs if not o.name.startswith(('SC optical detector','SC grism','SC SWIR'))]),
    ('Optical focal plane | 31 detectors',[o for o in camobjs if o.name.startswith(('SC optical detector','SC grism'))]),
    ('SWIR focal plane | 8 detectors',[o for o in camobjs if o.name.startswith('SC SWIR')])])
camera_parts[1]['Optical detectors']=31
camera_parts[2]['SWIR detectors']=8
for i,prefix in enumerate(('CPI-C','MCI','IFS','TS','Reserved'),2):
    compact.merged(system,f'5.{i} {prefix} instrument envelope',[o for o in instruments.objects if o.name.startswith(prefix)])
compact.merged(system,'5.7 Instrument mounts and cooling fins',[o for o in instruments.objects if o.name.startswith('Instrument')])
compact.remove_old(base,original)

# Keep reference metadata in the source and within the blend project.
scene['reference'] = 'CSST Collaboration, arXiv:2507.04618v2, Fig. 1 and Sect. 3'
scene['scale'] = '1 Blender unit = 1 meter'
scene['precision'] = 'See SOURCES.md. External reconstruction; no optical or mechanical certification.'
notes=bpy.data.texts.new('CSST | Source and scale notes')
notes.write((OUT/'SOURCES.md').read_text())

def aim(obj, point, roll=0):
    orient=(Vector(point)-obj.location).to_track_quat('-Z','Y')
    obj.rotation_euler=(orient @ Quaternion((0,0,1),radians(roll))).to_euler()


def camera(name, xyz, target, scale, roll=0):
    data=bpy.data.cameras.new(name)
    obj=bpy.data.objects.new(name,data)
    studio.objects.link(obj)
    obj.location=xyz
    data.type='ORTHO'
    data.ortho_scale=scale
    aim(obj,target,roll)
    return obj


def light(name, xyz, point, power, size, color):
    data=bpy.data.lights.new(name,'AREA')
    data.energy=power
    data.shape='DISK'
    data.size=size
    data.color=color
    obj=bpy.data.objects.new(name,data)
    studio.objects.link(obj)
    obj.location=xyz
    aim(obj,point)


scene.camera=camera('Overview', (14,-31,23),(0,0,1.05),27.2,-17)
camera('Detail of aperture and optical facility',(7,-12,22),(0,.1,3.45),11.6,-16)
camera('Front elevation',(0,-36,.9),(0,0,.9),27.9)
light('Key | broad daylight',(5,-15,17),(0,0,1),9800,11,(1,.94,.84))
light('Fill | cool bounce',(-10,-6,1),(0,0,-1),5350,12,(.72,.85,1))
light('Rim',(1,9,11),(0,0,1),11200,8,(.94,.97,1))
light('Aft fill',(1,2,-12),(0,0,-3),3500,8,(.79,.88,1))
world=bpy.data.worlds.new('Slate studio')
world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(.045,.056,.087,1)
world.node_tree.nodes['Background'].inputs[1].default_value=.40
scene.world=world
scene.view_settings.view_transform='AgX'
scene.render.engine='CYCLES'
scene.cycles.samples=26
scene.cycles.use_denoising=True
scene.render.resolution_x=1650
scene.render.resolution_y=1120
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.filepath='//CSST-preview.png'
bpy.ops.object.select_all(action='DESELECT')
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.region_3d.view_rotation=scene.camera.rotation_euler.to_quaternion()
            space.region_3d.view_location=(0,0,.05)
            space.region_3d.view_distance=28
            space.region_3d.view_perspective='ORTHO'
            space.overlay.show_floor=False
            space.overlay.show_axis_x=False
            space.overlay.show_axis_y=False
            space.overlay.show_extras=False
            space.shading.color_type='MATERIAL'
            space.shading.show_cavity=True

from optical_guides import add_guide
add_guide(scene,OUT.name)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'CSST.blend'))
for obj in bpy.data.objects:
    obj.select_set(obj.type in {'EMPTY','MESH'})
bpy.ops.export_scene.gltf(filepath=str(OUT/'CSST.glb'),export_format='GLB',
                         use_selection=True,export_apply=True,export_extras=True)
bpy.ops.object.select_all(action='DESELECT')
if '--render' in sys.argv:
    bpy.ops.render.render(write_still=True)
    camera_target=sc_origin+Vector((0,0,.06))
    scene.camera=camera('Survey camera focal plane',camera_target+Vector((.58,-.59,2.35)),
                        camera_target,1.64,5)
    for obj in scene.objects:
        if obj.type=='MESH':
            obj.hide_render=obj not in camera_parts
    scene.render.resolution_x=1460
    scene.render.resolution_y=1230
    scene.render.filepath='//CSST-detail.png'
    bpy.ops.render.render(write_still=True)
