"""Shared enclosure and terminal-instrument display geometry, in meters."""
from math import cos, sin, pi, tau, sqrt
from mathutils import Quaternion, Vector
import ground_geometry as g
from ground_geometry import Part, point


def enclosure(telescope, index, radius, base, spring, height, kind, color, estimate=True):
    """Build a front sectional view as a normal selectable enclosure group."""
    group=telescope.group(telescope.root,f'{index} Dome enclosure | cutaway')
    group['Outside radius m']=radius
    group['Dimensions']='Scaled from published view' if estimate else 'Published outside radius; section heights are approximate'
    group['Section']='Front side omitted to show telescope'
    clad=g.material('Enclosure metal cladding',color,.43,.47)
    inside=g.material('Enclosure interior coating',tuple(v*.54 for v in color),.22,.54)
    start,end=.14,pi-.14
    shell=Part()
    r=radius
    thick=max(.08,r*.013)
    shell.ring(r,r-thick,(base+spring)*.5,spring-base,inside,start=start,sweep=end-start)
    for z,h in [(base,.24),(spring-.23,.21),(spring-.058,.11)]:
        shell.ring(r+.075,r-thick*1.7,z,h,clad,start=start,sweep=end-start)
    for i in range(1,19):
        a=start+(end-start)*i/19
        shell.beam(point(r-thick*1.12,a,base),point(r-thick*1.12,a,spring),.09,.08,g.steel)
        for z in [base+.30,spring-.37]:
            shell.box(point(r-thick*1.18,a,z),(.12,.19,.093),g.alloy,Quaternion((0,0,1),a))
    # Profile is in radius and height. The raised shutters mark the central slit.
    roof=Part()
    if kind=='sliding':
        samples=[]
        steps=36
    elif kind=='faceted':
        samples=[(0,0),(.22,.42),(.43,.70),(.74,.94),(1,.99)]
        steps=21
    elif kind=='low':
        samples=[(0,0),(.30,.62),(.58,.88),(.84,.98),(1,1)]
        steps=37
    else:
        samples=[(i/16,sin(pi*i/32)) for i in range(17)]
        steps=40
    if kind=='sliding':
        wall_top=spring+height*.80
        shell=Part().ring(r,r-thick,(base+wall_top)*.5,wall_top-base,inside,start=start,sweep=end-start)
        for z in [base+.12,spring-.22,spring+.18,wall_top-.12]:
            shell.ring(r+.058,r-thick*1.34,z,.15,clad,start=start,sweep=end-start)
        for j in range(12):
            a=start+(end-start)*j/11
            shell.beam(point(r-thick-.07,a,spring),point(r-thick-.07,a,wall_top),.17,.12,g.alloy)
            if j:
                prev=start+(end-start)*(j-1)/11
                shell.beam(point(r-thick-.09,prev,spring),point(r-thick-.09,a,wall_top),.11,.11,g.steel)
        profile=[(r,wall_top),(r*.97,wall_top+.30),(r*.69,wall_top+.47),(r*.30,wall_top+.57)]
    else:
        profile=[(max(r*.075,r*sqrt(max(0,1-y*y))),spring+height*x) for x,y in samples]
    slit=pi/2
    clear=.22 if kind!='low' else .26
    contour=profile+[(max(r*.07,w-thick),z-.10) for w,z in reversed(profile)]+[profile[0]]
    for p,q in [(start,slit-clear),(slit+clear,end)]:
        roof.lathe(contour,clad,n=steps,start=p,sweep=q-p)
        for j in range(1,7):
            a=p+(q-p)*j/7
            roof.tube_path([point(w+thick*.015,a,z+.020) for w,z in profile],r*.0052,g.alloy)
    for side in [-1,1]:
        a=slit+side*(clear+.028)
        roof.tube_path([point(w+.08,a,z+.065) for w,z in profile],r*.015,g.steel)
        roof.tube_path([point(w+.08,a+side*.038,z+.079) for w,z in profile],r*.0077,g.alloy)
    telescope.part(group,f'{index}.1 Wall, bearing track and interior ribs',shell)
    telescope.part(group,f'{index}.2 Roof and observing slit',roof)
    return group


def spectrograph(part, x, y, z, width, depth, height, cutaway=False):
    part.box((x,y,z),(width,depth,.035),g.alloy)
    part.box((x,y+depth*.44,z+height*.46),(width,.035,height*.86),g.steel)
    for side in [-1,1]:
        part.box((x+side*width*.481,y,z+height*.45),(.035,depth,height*.86),g.bolt)
    if not cutaway:
        part.box((x,y,z+height*.90),(width,depth,.039),g.steel)
        for j in [-1,0,1]:
            part.box((x+j*width*.295,y-depth*.48,z+height*.43),
                     (width*.20,.022,height*.54),g.black)
        for j in range(5):
            part.box((x,y+(.17-.075*j)*depth,z+height*.95),(width*.78,.022,.028),g.steel)
        return part
    # Common slit and collimator, two dichroics, optical package in each arm.
    part.box((x,y-depth*.40,z+height*.27),(width*.22,.041,height*.31),g.gold)
    part.rod((x,y+depth*.29,z+height*.30),(x,y+depth*.24,z+height*.30),width*.093,g.mirror,32)
    for j in [-1,1]:
        part.box((x+j*width*.12,y+depth*.024,z+height*.33),
                 (width*.096,.017,height*.35),g.glass,Quaternion((0,0,1),j*.50))
    for j,mat in zip([-1,0,1],[g.blue,g.teal,g.amber]):
        a=x+j*width*.28
        part.box((a,y-depth*.11,z+height*.29),(width*.11,.033,height*.31),mat)
        part.rod((a,y-depth*.18,z+height*.25),(a,y-depth*.30,z+height*.25),width*.075,g.alloy,24)
        part.box((a,y-depth*.35,z+height*.25),(width*.16,.066,height*.43),g.violet)
    return part


def animate_euler(obj, axis, keys, name):
    """Key a named short loop and leave the object at its initial angle."""
    obj.rotation_mode='XYZ'
    for frame,angle in keys:
        obj.rotation_euler[axis]=angle
        obj.keyframe_insert(data_path='rotation_euler',index=axis,frame=frame)
    obj.animation_data.action.name=name
    obj.rotation_euler[axis]=keys[0][1]
