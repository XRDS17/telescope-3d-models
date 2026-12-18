"""Build Einstein Probe as an editable Blender scene and a hierarchical GLB."""
from pathlib import Path
import math
import random
import sys
import bpy
from mathutils import Vector, Quaternion, noise

OUT = Path(__file__).resolve().parent
sys.path.insert(0,str(OUT.parent / "scripts"))
import compact_spacecraft as compact
from observatory_components import animate_euler
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.name = 'Einstein Probe | operational configuration'
scene.unit_settings.system = 'METRIC'
rng = random.Random(240109)
TAU = math.tau


def collection(name, parent=None):
    coll = bpy.data.collections.new(name)
    (parent.children if parent else scene.collection.children).link(coll)
    return coll


def assembly(name, parent=None, loc=(0, 0, 0), orient=None):
    coll = collection(name, parent.users_collection[0] if parent else None)
    obj = bpy.data.objects.new(name, None)
    coll.objects.link(obj)
    obj.parent = parent
    obj.location = loc
    obj.empty_display_size = .055
    if orient:
        obj.rotation_mode = 'QUATERNION'
        obj.rotation_quaternion = orient
    return obj


def material(name, rgb, metallic, roughness, bump=0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*rgb, 1)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    bsdf = nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = (*rgb, 1)
    bsdf.inputs['Metallic'].default_value = metallic
    bsdf.inputs['Roughness'].default_value = roughness
    if bump:
        tex = nodes.new('ShaderNodeTexNoise')
        tex.inputs['Scale'].default_value = 113
        tex.inputs['Detail'].default_value = 3
        uv = nodes.new('ShaderNodeTexCoord')
        mat.node_tree.links.new(uv.outputs['Object'], tex.inputs['Vector'])
        relief = nodes.new('ShaderNodeBump')
        relief.inputs['Strength'].default_value = bump
        relief.inputs['Distance'].default_value = .009
        mat.node_tree.links.new(tex.outputs['Fac'], relief.inputs['Height'])
        mat.node_tree.links.new(relief.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


white = material('Z-93 style thermal white | visual', (.78,.80,.79), .12,.42)
ceramic = material('Light grey baffle walls', (.47,.50,.49), .19,.49)
al = material('Machined aluminum', (.53,.57,.61), .78,.30)
titanium = material('Dark brushed titanium', (.24,.27,.30), .74,.37)
carbon = material('Graphite composite', (.029,.036,.045), .43,.39)
black = material('Low-reflectance black', (.008,.011,.014), .12,.63)
bolt = material('Black oxide fasteners', (.060,.067,.068), .62,.34)
pcb = material('Electronics solder mask', (.032,.19,.12), .30,.45)
ceramic_gold = material('Gold-coated nickel | visual', (.73,.52,.19), .89,.22)
sensor = material('CCD and CMOS | visual', (.20,.25,.39), .63,.25)
copper = material('Copper heat pipe | visual', (.63,.33,.12), .67,.35)
mica = material('Insulating edge gasket', (.23,.18,.29), .31,.46)
foil = [
    material('MLI blanket gold %02d'%i, (rr,gg,bb), .81, .31+i*.014, .33)
    for i,(rr,gg,bb) in enumerate([(.70,.46,.115),(.76,.52,.158),(.67,.41,.09),
                                  (.75,.48,.123),(.82,.58,.19)])
]
mpo = [material('MPO segmented panel %02d'%i,(.04+i*.010,.045+i*.010,.054+i*.010),
                .46,.38+i*.023,.15) for i in range(4)]
grid = material('MPO gold-toned carrier ribs', (.63,.51,.26),.67,.38)
pv = [material('Solar cell laminate %02d'%i,(.009+i*.003,.020+i*.005,.085+i*.012),
               .22,.36+i*.018) for i in range(5)]
pv_grid = material('Solar cell contacts', (.35,.45,.63), .61,.34)


def mesh(parent, name, vertices, faces, mats, indices=None, smooth=False):
    data = bpy.data.meshes.new(name)
    data.from_pydata(vertices, [], faces)
    data.update()
    obj = bpy.data.objects.new(name, data)
    parent.users_collection[0].objects.link(obj)
    obj.parent = parent
    for mat in mats:
        data.materials.append(mat)
    for i, face in enumerate(data.polygons):
        face.use_smooth = smooth
        if indices is not None:
            face.material_index = indices[i]
    return obj


def bevel(obj, amount):
    if amount:
        mod = obj.modifiers.new('Edge radius', 'BEVEL')
        mod.width = amount
        mod.segments = 2
        obj.modifiers.new('Corner normals', 'WEIGHTED_NORMAL')
    return obj


def box(parent, name, p, d, mat, edge=.004, rot=None):
    x,y,z = [a/2 for a in d]
    verts = [(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),
             (-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
    faces = [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    obj = mesh(parent,name,verts,faces,[mat])
    obj.location = p
    if rot:
        obj.rotation_mode = 'QUATERNION'
        obj.rotation_quaternion = rot
    return bevel(obj,edge)


def rod(parent,name,p,q,r,mat,n=16):
    p,q=Vector(p),Vector(q)
    h=(q-p).length/2
    v=[(r*math.cos(TAU*j/n),r*math.sin(TAU*j/n),z) for z in [-h,h] for j in range(n)]
    f=[(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)]
    f.extend([tuple(reversed(range(n))),tuple(range(n,2*n))])
    obj=mesh(parent,name,v,f,[mat],smooth=True)
    obj.data.polygons[-1].use_smooth=False
    obj.data.polygons[-2].use_smooth=False
    obj.location=(p+q)/2
    obj.rotation_mode='QUATERNION'
    obj.rotation_quaternion=(q-p).to_track_quat('Z','Y')
    return obj


def lathe(parent,name,profile,mat,n=80):
    verts=[(rr*math.cos(TAU*i/n),rr*math.sin(TAU*i/n),z) for rr,z in profile for i in range(n)]
    faces=[(k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i)
           for k in range(len(profile)-1) for i in range(n)]
    return mesh(parent,name,verts,faces,[mat],smooth=True)


def hoop(parent,name,r,z,w,h,mat):
    return lathe(parent,name,[(r-w,z-h/2),(r,z-h/2),(r,z+h/2),
                             (r-w,z+h/2),(r-w,z-h/2)],mat)


def blanket(parent,name,origin,u,v,idx,amp=.012,nu=94,nv=72):
    origin,u,v=map(Vector,(origin,u,v))
    normal=u.cross(v).normalized()
    vertices=[]
    for j in range(nv+1):
        t=j/nv
        for i in range(nu+1):
            s=i/nu
            p=origin+s*u+t*v
            strength=(math.sin(math.pi*t)*math.sin(math.pi*s))**.28
            wrinkle=noise.fractal(p*Vector((13,16,17))+Vector((idx*1.6,0,0)),1.1,2.1,4)
            folds=math.sin(15*(s+.17*math.sin(9*t))+5*t)*.32
            vertices.append(p+normal*(amp*(wrinkle+folds)*strength))
    stride=nu+1
    faces=[(k,k+1,k+stride+1,k+stride) for j in range(nv)
           for k in range(j*stride,j*stride+nu)]
    return mesh(parent,name,vertices,faces,[foil[idx%5]],smooth=True)


def cable(parent,name,points,r,mat):
    p=[Vector(x) for x in points]
    rings=[]
    for i,q in enumerate(p):
        direction=(p[min(i+1,len(p)-1)]-p[max(i-1,0)]).normalized()
        a=direction.cross(Vector((1,0,0)))
        if a.length<.05:
            a=direction.cross(Vector((0,1,0)))
        a.normalize()
        b=direction.cross(a)
        rings.extend(q+r*(math.cos(k*TAU/8)*a+math.sin(k*TAU/8)*b) for k in range(8))
    faces=[(i*8+j,i*8+(j+1)%8,(i+1)*8+(j+1)%8,(i+1)*8+j)
           for i in range(len(p)-1) for j in range(8)]
    return mesh(parent,name,rings,faces,[mat],smooth=True)


def fasteners(parent,name,points,r=.008,mat=bolt, axis=(0,0,1)):
    direction=Vector(axis).normalized()
    rot=direction.to_track_quat('Z','Y')
    verts=[];faces=[]
    for position in points:
        p=Vector(position)
        k=len(verts)
        verts.extend(p+rot@Vector((r*math.cos(TAU*j/8),r*math.sin(TAU*j/8),z))
                     for z in [-.0015,.0025] for j in range(8))
        faces.extend((k+j,k+(j+1)%8,k+(j+1)%8+8,k+j+8) for j in range(8))
        faces.append(tuple(k+8+j for j in range(8)))
    return mesh(parent,name,verts,faces,[mat])


root=assembly('Einstein Probe | TianGuan')
bus=assembly('01 Service module',root)
payload=assembly('02 Payload deck and sunshield',root)
wxt=assembly('03 WXT | 12 lobster-eye modules',root)
fxt=assembly('04 FXT | twin Wolter-I telescopes',root)
solar=assembly('05 Solar arrays',root)
avionics=assembly('06 External fittings',root)
root['Scale']='Meters. +Z towards FXT aperture. Wings along X.'
root['Precision']='Public reference reconstruction. See SOURCES.md.'
root['Configuration']='Flight appearance with deployed wings and open FXT covers.'
wxt['Modules']=12
wxt['Focal length m']=.375
fxt['Modules']=2
fxt['Focal length m']=1.60

# White service module below the faceted, gold-covered payload deck.
box(bus,'Bus structural core',(0,0,-.67),(2.00,1.82,1.03),carbon,.035)
for j,y in enumerate([-1,1]):
    face=assembly(('Minus' if y<0 else 'Plus')+' Y service face',bus,
                  (0,y*.928,-.67),Quaternion((0,0,1),0 if y<0 else math.pi))
    for i in [-1,0,1]:
        box(face,'White access panel',(i*.665,-.019,0),(.653,.055,1),white,.012)
        box(face,'Anodized vertical stiffener',(i*.665-.308,-.049,0),(.020,.020,.94),al,.003)
    fasteners(face,'Access panel attachment points',
             [(i*.665+x,-.048,z) for i in [-1,0,1] for x in [-.27,.27]
             for z in [-.42,-.22,0,.25,.42]],.006,axis=(0,-1,0))
    for x in [-.88,-.36,.32,.87]:
        box(face,'Service mounting block',(x,-.063,-.19),(.078,.046,.064),al,.005)
    for x in [-.76,.72]:
        cable(face,'External harness',[(x,-.07,-.43),(x+.075,-.081,-.34),
              (x+.096,-.08,-.18),(x+.097,-.08,.075),(x+.18,-.071,.16)],.013,carbon)
for side in [-1,1]:
    box(bus,'Wing-side exterior panel',(side*1.020,0,-.66),(.049,1.81,1.0),white,.013)
    fasteners(bus,'Wing-side panel screws',
              [(side*1.046,y,z) for y in [-.81,-.55,-.27,0,.27,.55,.81]
               for z in [-1.11,-.26]],.006,axis=(side,0,0))
    for y,z in [(-.60,-.94),(.60,-.91),(-.59,-.41),(.60,-.35)]:
        box(bus,'Stand-off block',(side*1.063,y,z),(.082,.082,.069),carbon,.008)
box(bus,'Aft service plate',(0,0,-1.20),(2.015,1.80,.083),al,.033)
adapter=assembly('Launch interface and aft hardware',bus,(0,0,-1.23))
hoop(adapter,'Interface ring',.61,-.055,.055,.13,titanium)
hoop(adapter,'Annular interface face',.595,-.126,.033,.021,al)
fasteners(adapter,'Aft flange fasteners',[(.573*math.cos(TAU*i/36),.573*math.sin(TAU*i/36),-.139)
          for i in range(36)],.009,axis=(0,0,-1))
for x in [-.62,.62]:
    for y in [-.40,.40]:
        p=(x,y,-.01);q=(1.10*x,1.10*y,-.16)
        rod(adapter,'Aft fitting',p,q,.064,titanium)
        rod(adapter,'Recess dark face',q,(q[0]*1.005,q[1]*1.005,q[2]-.006),.048,black)

def polygon_ring(rx,ry,cut,z):
    return [(rx-cut,-ry,z),(rx,-ry+cut,z),(rx,ry-cut,z),(rx-cut,ry,z),
            (-rx+cut,ry,z),(-rx,ry-cut,z),(-rx,-ry+cut,z),(-rx+cut,-ry,z)]


levels=[(1.06,.97,.15,-.18),(1.24,1.14,.19,.12),(1.25,1.15,.20,.46),
        (1.12,1.065,.26,.69)]
rings=[polygon_ring(*dims) for dims in levels]
verts=sum(rings,[])
faces=[(k*8+i,k*8+(i+1)%8,(k+1)*8+(i+1)%8,(k+1)*8+i)
       for k in range(3) for i in range(8)]
faces.append(tuple(range(24,32)))
mesh(payload,'Faceted load-bearing deck',verts,faces,[carbon])
mli=assembly('Removable MLI blankets',payload)
for j in range(3):
    for i in range(8):
        a,b,c=map(Vector,(rings[j][i],rings[j][(i+1)%8],rings[j+1][i]))
        normal=(b-a).cross(c-a).normalized()
        blanket(mli,f'Deck blanket {j+1}.{i+1}',a+normal*.014,(b-a)*.997,c-a,j+i,
                nu=64,nv=24)
for i in range(8):
    p,q=Vector(rings[-1][i]),Vector(rings[-1][(i+1)%8])
    rod(payload,'Payload deck edge reinforcement',p,q,.012,titanium)
    for t in [.12,.50,.87]:
        pos=p.lerp(q,t)
        box(payload,'Payload clamp',pos+Vector((0,0,.012)),(.044,.037,.024),al)
blanket(mli,'Top deck insulation',(-1.06,-1.00,.715),(2.12,0,0),(0,2.00,0),4,.009)
shield=assembly('Standing sunshield',payload,(0,1.10,.14),
                Quaternion((1,0,0),math.radians(-13)))
box(shield,'Shield core',(0,0,.865),(2.84,.035,1.728),carbon,.009)
for i in range(4):
    x=-1.418+i*.709
    blanket(shield,f'Sunshield gold facing {i+1}',(x,-.043,.005),(.708,0,0),
            (0,0,1.717),i,.019,55,125)
    blanket(shield,f'Sunshield back blanket {i+1}',(x,.036,1.719),(.708,0,0),
            (0,0,-1.713),i+1,.009,42,91)
    box(shield,'Shield longitudinal strip',(x+.012,-.045,.862),(.020,.012,1.718),foil[i],.002)
for z in [0.013,1.719]:
    box(shield,'Shield edge strip',(0,0,z),(2.85,.093,.026),al,.003)
for x in [-1.24,-.39,.39,1.24]:
    rod(shield,'Shield brace',(x,0,.25),(x,.36,.024),.015,titanium)
    box(shield,'Support foot',(x,0,.075),(.090,.096,.036),al)

# Instrument frame coordinates are model axes, not official WXT FM numbering.
def aperture(parent):
    front=.444
    base=front-.121
    throat=.332
    outside=.493
    v=[(x*h,y*h,z) for h,z in [(throat/2,base),(throat/2+.008,front),(outside/2,front)]
       for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    f=[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)]
    f+= [(4+i,8+i,8+(i+1)%4,4+(i+1)%4) for i in range(4)]
    bevel(mesh(parent,'Square light-shielding aperture',v,f,[ceramic,white],[0]*4+[1]*4),.003)
    box(parent,'External radiator extension',(0,.289,front-.011),(.493,.175,.022),white,.005)
    for x in [-.144,.144]:
        box(parent,'White radiator riser',(x,.294,front+.004),(.031,.084,.009),white,.004)
    for x,y in [(-.247,0),(.247,0),(0,-.247),(0,.247)]:
        box(parent,'Radiator sheet edge',(x,y,front-.010),
            (.010,.493,.022) if x else (.493,.010,.022),white,.003)
    fasteners(parent,'Faceplate screws',
              [(s*.225,y,front+.002) for s in [-1,1] for y in [-.21,-.13,.08,.20,.34]]
              +[(x,.351,front+.002) for x in [-.15,-.07,.07,.15]],.005)


def make_wxt(parent):
    skin=assembly('01 External housing and radiator',parent)
    internal=assembly('02 MPO optics and focal plane',parent)
    aperture(skin)
    box(skin,'Base electronics housing',(0,0,-.189),(.32,.339,.121),white,.009)
    box(skin,'Optics enclosure lower flange',(0,0,-.104),(.479,.477,.028),mica,.005)
    for side in [-1,1]:
        box(skin,'Optics mounting side flange',(side*.192,0,.299),
            (.093,.469,.034),al,.006)
        box(skin,'Optics mounting end flange',(0,side*.190,.299),
            (.291,.089,.034),al,.006)
        box(internal,'Electron diverter rail | indicative',(side*.149,0,.268),
            (.018,.266,.024),titanium,.003)
    for x in [-1,1]:
        box(skin,'Side radiating wall',(x*.215,0,.095),(.019,.431,.376),ceramic,.005)
        box(skin,'Fore aft optomechanical wall',(0,x*.215,.095),(.421,.019,.376),ceramic,.005)
        for y in [-.16,.16]:
            rod(skin,'Corner stay',(x*.218,y,-.10),(x*.218,y,.302),.009,al)
            box(skin,'Bracket shoe',(x*.218,y,-.08),(.056,.050,.032),titanium,.003)
        cable(skin,'External heat pipe',[(x*.207,.120,-.225),(x*.239,.145,-.183),
              (x*.244,.176,-.121),(x*.244,.176,.09),(x*.236,.174,.263),
              (x*.192,.209,.316),(x*.141,.240,.329)],.012,copper)
    # MPO facet size and thickness are physical input values. One shallow spherical mosaic.
    size=.0425
    pitch=.0450
    radius=.75
    z_ap=.303
    z_focus=z_ap-.375
    for i in range(6):
        for j in range(6):
            x=(i-2.5)*pitch;y=(j-2.5)*pitch
            z=z_ap-(x*x+y*y)/(2*radius)
            orientation=Vector((x/radius,y/radius,1)).to_track_quat('Z','Y')
            box(internal,f'MPO tile {j+1}.{i+1}',(x,y,z),(size,size,.0025),
                mpo[(j+3*i)%4],.00055,orientation)
    for i in range(7):
        x=(i-3)*pitch
        w=.008 if i in [0,3,6] else .0016
        for a in [0,1]:
            points=[]
            for s in range(17):
                t=(s-8)*pitch*3/8
                pt=(x,t,z_ap+.003-(x*x+t*t)/(2*radius))
                points.append(pt if a==0 else (pt[1],pt[0],pt[2]))
            cable(internal,'MPO lattice rib',points,w*.5,grid)
    for sx in [-1,1]:
        for sy in [-1,1]:
            x,y=sx*.035,sy*.035
            box(internal,'CMOS carrier',(x,y,z_focus-.012),(.065,.065,.012),pcb,.002)
            box(internal,'CMOS | 60 mm square',(x,y,z_focus),(.060,.060,.003),sensor,.0006)
    box(internal,'Focal detector electronic board',(0,0,-.137),(.171,.155,.016),pcb,.003)
    for x in [-.076,0,.076]:
        box(internal,'Front electronics IC',(x,.042,-.123),(.035,.029,.008),black,.001)
    parent['Focal length m']=.375
    parent['MPO tiles']=36
    parent['CMOS sensors']=4


placements=[]
for sy in [1,-1]:
    for x in [-.772,-.262,.262,.772]:
        placements.append((x,sy*.737,sy,0))
for sx in [-1,1]:
    for y in [-.271,.271]:
        placements.append((sx*.956,y,0,sx))
for index,(x,y,sy,sx) in enumerate(placements,1):
    if sy:
        normal=Vector((x*.26,sy*.44,1))
        heading=0 if sy>0 else math.pi
    else:
        normal=Vector((sx*.56,y*.43,1))
        heading=-sx*math.pi/2
    rot=Vector((0,0,1)).rotation_difference(normal.normalized()) @ Quaternion((0,0,1),heading)
    module=assembly(f'WXT layout {index:02d}',wxt,(x,y,.815),rot)
    make_wxt(module)

# Two full assemblies. Actual Wolter surface prescriptions are not public.
for tag,x in [('FXT-A',-.258),('FXT-B',.258)]:
    unit=assembly(tag,fxt,(x,0,0))
    barrel=assembly('01 Open cover and thermal baffle',unit)
    core=assembly('02 Nested Wolter-I mirror shells',unit)
    lower=assembly('03 Filter wheel and detector',unit)
    lathe(barrel,'Black thermal baffle',[(.234,.69),(.233,.91),(.209,1.130),
        (.210,1.303),(.212,1.322),(.199,1.322),(.195,1.298),(.194,.94),
        (.196,.79),(.226,.69),(.234,.69)],carbon)
    for z,r in [( .686,.249),(.717,.238),(.921,.236),(1.131,.215),(1.317,.214)]:
        hoop(barrel,'Outer instrument flange',r,z,.010,.017,titanium)
    for z in [1.04,1.09,1.14,1.19,1.238,1.285]:
        hoop(barrel,'Internal stray light baffle',.198,z,.009,.008,black)
    for i in range(12):
        a=TAU*i/12
        box(barrel,'Instrument flange tab',(.225*math.cos(a),.225*math.sin(a),.714),
              (.033,.038,.047),al,.005,Quaternion((0,0,1),a))
    lid=assembly('Open hinged cover',barrel,(0,-.278,1.119),
                 Quaternion((1,0,0),math.radians(74)))
    rod(lid,'Circular cover plate',(0,0,-.009),(0,0,.010),.209,al,80)
    hoop(lid,'Cover gasket edge',.216,0,.010,.024,carbon)
    rod(lid,'Outer cover blanket face',(0,0,.011),(0,0,.015),.201,foil[0],80)
    for sx in [-1,1]:
        box(barrel,'Cover hinge clevis',(sx*.124,-.154,1.28),(.058,.040,.095),al,.009,
            Quaternion((1,0,0),math.radians(38)))
        rod(barrel,'Hinge pivot',(sx*.127-.031,-.188,1.27),
            (sx*.127+.031,-.188,1.27),.020,titanium)
        rod(barrel,'Hinge linkage',(sx*.122,-.136,1.284),
            (sx*.122,-.249,1.269),.012,al)
    box(barrel,'Latch block',(0,.19,1.292),(.065,.050,.042),al,.007)
    # The published ~76 mm figure is the inner aperture diameter.
    for i in range(54):
        radius=.038+(.180-.038)*i/53
        delta=.002+radius*.017
        z0=.488
        z1=.816
        ri=radius-delta
        lathe(core,f'Wolter-I shell {i+1:02d}',
              [(ri,z0),(radius-delta*.36,.650),(radius,z1),
               (radius-.00060,z1),(radius-delta*.36-.00060,.650),
               (ri-.00060,z0),(ri,z0)],ceramic_gold,80)
    hoop(core,'Mirror assembly entrance ring',.190,.826,.010,.029,titanium)
    for i in range(8):
        a=TAU*i/8
        rod(core,'Optics spider vane',(.037*math.cos(a),.037*math.sin(a),.838),
            (.189*math.cos(a),.189*math.sin(a),.838),.0026,titanium,8)
    hoop(core,'Spider centre ring',.040,.838,.005,.013,titanium)
    hoop(lower,'Contamination tube lower ring',.184,-.684,.015,.035,al)
    lathe(lower,'Anticontamination tube',[(.176,-.728),(.176,.474),(.171,.474),
          (.171,-.728),(.176,-.728)],titanium)
    for sx in [-1,1]:
        for sy in [-1,1]:
            rod(lower,'Focus bench longitudinal strut',(sx*.188,sy*.189,-.78),
                (sx*.188,sy*.189,.689),.012,al)
        rod(lower,'Focus bench diagonal',(sx*.188,-.189,-.78),
            (sx*.188,.189,.689),.013,copper)
    housing=hoop(lower,'Filter wheel housing',.162,-.769,.017,.064,al)
    housing.location.x=.086
    wheel=assembly('FXT six-position wheel',lower,(.086,0,-.755))
    hoop(wheel,'Perimeter rotor ring',.144,0,.016,.017,titanium)
    rod(wheel,'Drive hub',(0,0,-.017),(0,0,.013),.025,al,40)
    positions=('Thin','Medium','Open','Hole','Closed','Calibration')
    for k,label in enumerate(positions):
        a=math.pi+(k-2)*TAU/6
        x,y=.086*math.cos(a),.086*math.sin(a)
        frame=hoop(wheel,label+' position frame',.039,0,.007,.013,al)
        frame.location=(x,y,0)
        rod(wheel,'Rotor mounting web',(0,0,-.008),(x*.64,y*.64,-.008),.012,titanium)
        if label=='Hole':
            aperture=hoop(wheel,'Partial aperture and thin membrane assembly',.032,0,.024,.007,ceramic_gold)
            aperture.location=(x,y,0)
        elif label!='Open':
            mat={'Thin':ceramic_gold,'Medium':mica,'Closed':carbon,'Calibration':copper}[label]
            rod(wheel,label+' insert',(x,y,-.003),(x,y,.003),.032,mat,48)
            if label=='Calibration':
                rod(wheel,'Calibration source insert',(x,y,.004),(x,y,.010),.010,al,24)
    wheel['Positions']='Thin, Medium, Open, Hole, Closed, Calibration'
    box(lower,'pnCCD ceramic carrier',(0,0,-.788),(.055,.054,.007),pcb,.002)
    box(lower,'pnCCD | 28.8 mm active square',(0,0,-.784),(.0288,.0288,.003),sensor,.0006)
    box(lower,'Detector cooling hardware',(.083,0,-.905),(.096,.159,.094),titanium,.011)
    box(lower,'FXT front electronics',(0,0,-1.031),(.227,.181,.130),al,.012)
    for j in range(8):
        box(lower,'Cooling fin',(-.083+j*.023,0,-1.106),(.006,.167,.025),al,.002)
    unit['Shell count']=54
    unit['Entrance max diameter m']=.36
    unit['Focal length m']=1.60
    unit['Detector active side m']=.0288

# Star sensors and antenna-like visible fittings. Functional IDs are marked in notes.
for i,(x,y,z) in enumerate([(0,-.416,.98),(0,.371,.99),(.613,-.978,.125)],1):
    fitting=assembly(f'External sensor barrel {i}',avionics,(x,y,z))
    lathe(fitting,'Sensor hood',[(.065,-.083),(.065,.083),(.059,.089),
          (.052,.089),(.051,-.07),(.065,-.083)],black,48)
    for k in range(5):
        hoop(fitting,'Sensor internal baffle',.053,.035+k*.009,.004,.004,carbon)
    rod(fitting,'Sensor window',(0,0,-.056),(0,0,-.053),.051,sensor,40)
    box(fitting,'Sensor rectangular shoe',(0,0,-.089),(.139,.128,.024),al,.008)
for side in [-1,1]:
    for y in [-.77,.72]:
        p=Vector((side*.86,y,-.94))
        tip=p+Vector((side*.120,-.062,-.307))
        rod(avionics,'Short external whip',p,tip,.012,al)
        rod(avionics,'Whip base collet',p,p.lerp(tip,.19),.024,ceramic_gold)
        axis=(tip-p).normalized()
        a=axis.cross(Vector((1,0,0))).normalized()
        b=axis.cross(a)
        cable(avionics,'Helical external whip detail',
              [p.lerp(tip,.16+.82*i/96)+.014*(a*math.cos(TAU*i/12)+b*math.sin(TAU*i/12))
               for i in range(97)],.0023,titanium)
rod(avionics,'Aft external mast',(0,-.73,-1.21),(0,-.73,-1.545),.065,foil[1],40)
for z in [-1.265,-1.344,-1.419,-1.481]:
    hoop(avionics,'Aft mast band',.071,z,.009,.016,titanium)

# Two three-panel solar wings. Geometry is readable at close range in both formats.
def make_panel(parent, number, xpos):
    panel=assembly(f'Panel {number:02d}',parent,(xpos,0,0))
    width,height=1.25,1.53
    box(panel,'Honeycomb panel',(0,0,0),(width,height,.026),carbon,.008)
    for side in [-1,1]:
        box(panel,'Short aluminum edge',(side*(width/2-.009),0,.002),(.017,height-.009,.028),al,.003)
        box(panel,'Long aluminum edge',(0,side*(height/2-.009),.002),(width-.032,.017,.027),al,.003)
    cells=assembly('Cells and printed contacts',panel)
    nx,ny=24,27
    sx,sy=(width-.05)/nx,(height-.050)/ny
    verts=[];faces=[];indices=[]
    def rectangle(x0,y0,x1,y1,z,c):
        k=len(verts)
        verts.extend([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)])
        faces.append((k,k+1,k+2,k+3));indices.append(c)
    for i in range(nx):
        for j in range(ny):
            x=-width/2+.025+i*sx;y=-height/2+.025+j*sy
            color=rng.choices(range(5),[12,23,52,11,2])[0]
            rectangle(x+.00105,y+.00115,x+sx-.00105,y+sy-.00115,.014,color)
        x=-width/2+.025+i*sx
        rectangle(x+sx*.72,-height/2+.027,x+sx*.72+.00125,height/2-.027,.0148,5)
    mesh(cells,'Photovoltaic mosaic',verts,faces,pv+[pv_grid],indices)
    rear=assembly('Rear stiffeners and wiring',panel)
    for y in [-.54,0,.54]:
        box(rear,'Panel rear hat stiffener',(0,y,-.019),(width-.065,.035,.019),titanium,.004)
    for i in [-1,1]:
        for j in [-1,1]:
            x,y=i*.28,j*.46
            rod(panel,'Hold-down boss',(x,y,.015),(x,y,.025),.016,al,20)
            rod(panel,'Boss recess',(x,y,.025),(x,y,.026),.008,carbon,14)
    cable(rear,'Rear wiring run',[(-.59,-.31,-.025),(-.45,-.30,-.032),
          (.07,-.30,-.032),(.36,-.20,-.027),(.60,-.20,-.030)],.004,black)


for side,label in [(-1,'Port'),(1,'Starboard')]:
    wing=assembly(label+' wing | 3 panels',solar,(0,-.04,-.50))
    hinge=assembly('Drive yoke and deployment hinges',wing)
    rod(hinge,'Solar drive spindle',(side*1.016,0,0),(side*1.32,0,0),.104,titanium,40)
    rod(hinge,'Solar drive collar',(side*1.04,0,0),(side*1.095,0,0),.145,carbon,40)
    for s in [-1,1]:
        p=(side*1.22,0,0)
        q=(side*1.45,s*.31,0)
        tip=(side*1.63,s*.725,0)
        rod(hinge,'Yoke leg',p,q,.029,carbon)
        rod(hinge,'Yoke extension',q,tip,.023,carbon)
        rod(hinge,'Yoke joint pin',(q[0],q[1],-.037),(q[0],q[1],.038),.032,titanium)
    rod(hinge,'Cross-axis yoke stiffener',(side*1.45,-.31,0),(side*1.45,.31,0),.019,carbon)
    for i in range(3):
        xpos=side*(2.255+1.268*i)
        make_panel(wing,i+1,xpos)
        inter=side*(1.63+1.268*i)
        for y in [-.72,.72]:
            rod(hinge,'Folding joint pin',(inter,y-.042,0),(inter,y+.041,0),.018,al)
            box(hinge,'Hinge block',(inter+side*.022,y,-.001),(.055,.069,.041),titanium,.005)
        if i:
            cable(hinge,'Panel-to-panel bridge',[(inter-side*.037,-.22,-.02),
                  (inter,-.208,-.052),(inter+side*.043,-.20,-.019)],.005,black)

old_root=root
old_objects=[old_root]+list(old_root.children_recursive)
old_collections=[old_root.users_collection[0]]+list(old_root.users_collection[0].children_recursive)
root=compact.group('Einstein Probe | TianGuan')
root['Scale']='Meters. +Z towards FXT aperture. Wings along X.'
root['Configuration']='Deployed wings, open FXT covers, six-position FXT filter wheels'
for i,(node,title) in enumerate([(bus,'Service module'),(payload,'Payload deck and sunshield')],1):
    system=compact.group(f'{i} {title}',root)
    buckets=[('Main assembly',[o for o in node.children if o.type=='MESH'])]
    buckets += [(child.name,compact.mesh_children(child)) for child in node.children if child.type=='EMPTY']
    buckets=[v for v in buckets if v[1]]
    compact.numbered(system,buckets)
system=compact.group('3 WXT | lobster-eye modules',root)
for i,module in enumerate(wxt.children,1):
    item=compact.group(f'3.{i} WXT module {i:02d}',system)
    for j,child in enumerate(module.children,1):
        obj=compact.merged(item,f'3.{i}.{j} '+('Radiator and housing' if j==1 else 'MPO and CMOS focal plane'),
                          compact.mesh_children(child))
        if j==2:
            obj['MPO tiles']=36
            obj['CMOS sensors']=4
system=compact.group('4 FXT | Wolter-I telescopes',root)
wheel_objs=[]
for i,unit in enumerate(fxt.children,1):
    item=compact.group(f'4.{i} FXT-'+('A' if i==1 else 'B'),system)
    for j,child in enumerate(unit.children,1):
        entries=compact.mesh_children(child)
        wheel=next((o for o in child.children if o.name.startswith('FXT six-position wheel')),None)
        if wheel:
            exclude=set(compact.mesh_children(wheel))
            entries=[o for o in entries if o not in exclude]
        obj=compact.merged(item,f'4.{i}.{j} '+('Baffle and cover','Wolter-I shell stack','Bench, wheel housing and pnCCD')[j-1],entries)
        if j==2:
            obj['Mirror shells']=54
        if wheel:
            rotor=compact.merged(item,f'4.{i}.4 Six-position filter rotor',compact.mesh_children(wheel),basis=wheel)
            rotor['Filter positions']=6
            animate_euler(rotor,2,[(1,0),(13,0),(25,math.pi/3),(37,math.pi/3),(49,0)],
                          f'FXT-{chr(64+i)} | Index filter wheel')
            wheel_objs.append(rotor)
system=compact.group('5 Solar arrays',root)
for i,wing in enumerate(solar.children,1):
    item=compact.group(f'5.{i} '+('Port' if i==1 else 'Starboard')+' solar wing',system)
    compact.numbered(item,[(o.name,compact.mesh_children(o)) for o in wing.children])
system=compact.group('6 External fittings',root)
compact.merged(system,'6.1 External sensors and antenna fittings',compact.mesh_children(avionics))
compact.remove_old(old_collections,old_objects)
scene.frame_start=1
scene.frame_end=49
scene.render.fps=24
scene.frame_set(1)

notes=bpy.data.texts.new('EP | sources and limits')
notes.write((OUT/'SOURCES.md').read_text())
scene['Source']='Yuan et al., arXiv:2209.09763, figs. 7, 12, 18; WXT calibration 2505.18939'
studio=collection('07 Studio | excluded from GLB')


def aim(obj,target,roll=0):
    q=(Vector(target)-obj.location).to_track_quat('-Z','Y')
    obj.rotation_euler=(q@Quaternion((0,0,1),math.radians(roll))).to_euler()


def camera(name,loc,target,scale,roll):
    data=bpy.data.cameras.new(name)
    obj=bpy.data.objects.new(name,data)
    studio.objects.link(obj)
    obj.location=loc
    data.type='ORTHO'
    data.ortho_scale=scale
    aim(obj,target,roll)
    return obj


def light(name,loc,target,power,size,tone):
    data=bpy.data.lights.new(name,'AREA')
    data.energy=power
    data.shape='DISK'
    data.size=size
    data.color=tone
    obj=bpy.data.objects.new(name,data)
    studio.objects.link(obj)
    obj.location=loc
    aim(obj,target)


scene.camera=camera('Orbit configuration overview',(5.9,-9.6,9.0),(0,0,.25),10.95,4)
detail=camera('Payload deck close-up',(3.05,-6.5,8.8),(0,.17,.76),4.28,6)
light('Key | large softbox',(1,-5,7),(0,0,.3),2400,5.3,(1,.94,.84))
light('Fill | blue white',(-4,-1,4),(0,0,.1),1350,4.0,(.76,.85,1))
light('Edge | shield highlights',(2,4,5),(0,0,.6),2000,4.4,(.97,.97,1))
light('Lower bounce',(-1,-3,-3),(0,0,-.5),460,3.8,(.77,.86,1))
world=bpy.data.worlds.new('Studio slate')
world.use_nodes=True
world.node_tree.nodes.get('Background').inputs[0].default_value=(.041,.054,.084,1)
world.node_tree.nodes.get('Background').inputs[1].default_value=.44
scene.world=world
scene.view_settings.view_transform='AgX'
scene.render.engine='CYCLES'
scene.cycles.samples=32
scene.cycles.use_denoising=True
scene.render.image_settings.file_format='PNG'
scene.render.resolution_x=2000
scene.render.resolution_y=1375
scene.render.resolution_percentage=100
scene.render.filepath='//EP-preview.png'
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.region_3d.view_rotation=scene.camera.rotation_euler.to_quaternion()
            space.region_3d.view_location=(0,0,.24)
            space.region_3d.view_distance=9.8
            space.region_3d.view_perspective='ORTHO'
            space.overlay.show_floor=False
            space.overlay.show_axis_x=False
            space.overlay.show_axis_y=False
            space.overlay.show_extras=False
            space.shading.type='SOLID'
            space.shading.color_type='MATERIAL'
            space.shading.show_cavity=True
from optical_guides import add_guide
add_guide(scene,OUT.name)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'EP.blend'))
for obj in scene.objects:
    obj.select_set(obj.type in {'EMPTY','MESH'})
bpy.ops.export_scene.gltf(filepath=str(OUT/'EP.glb'),export_format='GLB',
                         use_selection=True,export_apply=True,export_extras=True)
if '--render' in sys.argv:
    bpy.ops.render.render(write_still=True)
    scene.camera=detail
    scene.render.resolution_x=1620
    scene.render.resolution_y=1430
    scene.render.filepath='//EP-payload.png'
    bpy.ops.render.render(write_still=True)
    target=wheel_objs[0].location.copy()
    scene.camera=camera('FXT filter rotor | isolated',target+Vector((.44,-.65,1.35)),target,.42,-8)
    for obj in scene.objects:
        if obj.type=='MESH':
            obj.hide_render=obj is not wheel_objs[0]
    scene.render.resolution_x=1370
    scene.render.resolution_y=1190
    scene.render.filepath='//EP-detail.png'
    bpy.ops.render.render(write_still=True)
