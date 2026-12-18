"""JUST segmented mirror and folded Nasmyth layout from the project design."""
from math import sin, cos, sqrt, pi, tau
from pathlib import Path
import sys
from mathutils import Vector, Quaternion
sys.path.insert(0,str(Path(__file__).resolve().parents[1] / "scripts"))
import ground_geometry as g
from ground_geometry import Telescope, Part, point
from observatory_components import enclosure, spectrograph, animate_euler

t=Telescope('JUST | 4.4 m spectroscopic telescope',Path(__file__).parent)
t.root['Configuration']='Project design at zenith; folded dual Nasmyth'
t.root['Nominal aperture m']=4.4
mount=t.group(t.root,'1 Alt-azimuth mount')
t.part(mount,'1.1 Azimuth bearing and rotating deck',
       g.az_stage(3.05,-2.48).ring(4.46,.99,-1.97,.18,g.blue).ring(4.49,4.42,-1.86,.070,g.alloy))
piers=Part()
drive=Part()
decks=Part()
for s in [-1,1]:
    for y in [-1.36,1.36]:
        piers.beam((s*3.74,y,-1.87),(s*3.09,y*.46,.62),.36,.42,g.blue)
        piers.beam((s*2.42,y,-1.89),(s*3.09,y*.46,.62),.20,.28,g.blue)
        decks.rod((s*4.56,y,-1.89),(s*4.56,y,.26),.087,g.steel)
    piers.box((s*3.08,0,.63),(.74,1.39,.39),g.blue)
    g.bearing(drive,s*2.99,.69,1.10,.49,.57,g.blue)
    rot=Quaternion((0,1,0),pi/2)
    drive.ring(.44,.37,0,.045,g.alloy,center=(s*3.325,0,.69),rotation=rot)
    lower=-.92 if s>0 else pi-.92
    decks.ring(5.04,3.08,.23,.116,g.blue,n=48,start=lower,sweep=1.84)
    g.rail_arc(decks,4.985,.29,lower,1.84,g.bolt,.92,18)
    for i in range(7):
        a=lower+.105+i*1.62/6
        decks.solid(.061,.295,.016,g.alloy,center=point(4.44,a,0),n=16)
t.part(mount,'1.2 Elevation piers and bracing',piers)
t.part(mount,'1.3 Elevation bearings and hollow axes',drive)
t.part(mount,'1.4 Nasmyth service platforms and rails',decks)
structure=t.group(t.root,'2 Optical support structure')
truss=Part()
phase=pi/6
for i in range(6):
    a=phase+i*tau/6
    nxt=a+tau/6
    for rad,z in [(2.70,1.02),(2.54,4.57),(2.62,-.68)]:
        truss.rod(point(rad,a,z),point(rad,nxt,z),.100 if z>4 else .109,g.teal,24)
        truss.solid(.130,z,.19,g.teal,center=point(rad,a,0),n=20)
    truss.rod(point(2.70,a,1.02),point(2.54,a,4.57),.099,g.teal,20)
    truss.rod(point(2.70,a,1.02),point(2.54,nxt,4.57),.081,g.teal,20)
    truss.rod(point(2.62,a,-.68),point(2.70,nxt,1.02),.084,g.teal,20)
    truss.rod(point(2.62,a,-.68),point(2.70,a,1.02),.082,g.teal,20)
    truss.beam(point(2.54,a,4.57),point(.58,a,4.52),.097,.076,g.bolt)
    truss.beam(point(2.54,a,4.67),point(.58,a+.17,4.52),.068,.059,g.bolt)
t.part(structure,'2.1 Hexagonal upper cage and Serrurier truss',truss)
cell=Part().ring(2.46,.55,-.35,.21,g.steel,n=72).ring(2.54,2.40,-.26,.15,g.teal)
cell.bolt_ring(2.477,-.180,54,.048,g.alloy)
for i in range(12):
    a=i*tau/12
    cell.beam(point(.56,a,-.55),point(2.47,a,-.56),.102,.14,g.teal)
t.part(structure,'2.2 Segment support frame and cell',cell)
optics=t.group(t.root,'3 Optical train')
m1=t.group(optics,'3.1 Segmented M1 | 4.4 m nominal')
segments=[]
supports=Part()
radius=.55
for q in range(-2,3):
    for r in range(-2,3):
        if max(abs(q),abs(r),abs(q+r))>2 or (q==0 and r==0):
            continue
        x=sqrt(3)*radius*(q+r/2)
        y=1.5*radius*r
        segments.append((x,y))
segments.sort(key=lambda p:(round(p[1],5),p[0]))
for i,(x,y) in enumerate(segments,1):
    def optic_point(rr,a):
        xx,yy=x+rr*cos(a),y+rr*sin(a)
        return xx,yy,(xx*xx+yy*yy)/40
    rr=.5486
    verts=[(x,y,(x*x+y*y)/40)]
    for j in range(1,7):
        verts.extend(optic_point(rr*j/6,pi/6+k*tau/36) for k in range(36))
    # Sample each straight hexagonal edge in six pieces.
    for j in range(1,7):
        for k in range(36):
            a=pi/6+(k//6)*tau/6
            b=a+tau/6
            f=(k%6)/6
            v=Vector(optic_point(rr*j/6,a)).lerp(Vector(optic_point(rr*j/6,b)),f)
            v.z=(v.x*v.x+v.y*v.y)/40
            verts[1+(j-1)*36+k]=v
    faces=[(0,1+k,1+(k+1)%36) for k in range(36)]
    faces.extend((1+(j-1)*36+k,1+j*36+k,1+j*36+(k+1)%36,1+(j-1)*36+(k+1)%36)
             for j in range(1,6) for k in range(36))
    part=Part()
    part.add(verts,faces,g.mirror,True)
    rim=verts[-36:]
    side=rim+[Vector(v)-Vector((0,0,.085)) for v in rim]
    part.add(side,[(k,k+36,(k+1)%36+36,(k+1)%36) for k in range(36)]+[tuple(range(71,35,-1))],g.alloy)
    t.part(m1,f'3.1.{i} M1 hexagonal segment',part,nominal_corner_diameter_m=1.10)
    for k in range(3):
        r0=.27; xx=x+r0*cos(k*tau/3); yy=y+r0*sin(k*tau/3)
        supports.rod((xx,yy,-.35),(xx,yy,(xx*xx+yy*yy)/40-.066),.042,g.amber)
        supports.rod((x,y,-.25),(xx,yy,-.22),.024,g.alloy)
t.part(structure,'2.3 Segment actuators and support tripods',supports)
m2=g.annular_mirror(.65,.0001,0,.115,8,g.mirror)
rot=Quaternion((1,0,0),pi)
m2.vertices=[rot@Vector(v)+Vector((0,0,4.39)) for v in m2.vertices]
m2.ring(.70,.62,4.53,.29,g.bolt).ring(.59,.49,4.76,.16,g.steel).solid(.49,4.787,.06,g.bolt)
t.part(optics,'3.2 M2 secondary and upper support',m2)
m3=Part()
tilt=Quaternion((0,1,0),pi/4)
m3.solid(.444,0,.047,g.mirror)
m3.ring(.481,.425,-.043,.083,g.steel)
fold=t.group(optics,'3.3 Nasmyth folding assembly')
moving=t.part(fold,'3.3.1 M3 folding mirror',m3,plane='Two 45 degree demonstration positions')
moving.location=(0,0,.69)
animate_euler(moving,1,[(1,pi/4),(15,pi/4),(27,-pi/4),(41,-pi/4),(57,pi/4)],'JUST | Switch Nasmyth focus')
t.part(fold,'3.3.2 Fixed bearing and rotary housing',Part().ring(.399,.34,.28,.48,g.bolt))
focus=t.group(t.root,'4 Dual Nasmyth platforms')
rot=Quaternion((0,1,0),pi/2)
f1=Part().ring(.33,.19,0,.42,g.alloy,center=(-3.34,0,.69),rotation=rot)
f1.box((-3.66,0,.69),(.49,.57,.48),g.steel)
f1.box((-3.91,0,.69),(.058,.22,.22),g.violet)
t.part(focus,'4.1 Nasmyth 1 | narrow-field instrument interface',f1)
f2=t.group(focus,'4.2 Nasmyth 2 | multi-object survey focus')
instrument=Part().ring(.46,.39,0,.66,g.steel,center=(3.43,0,.69),rotation=rot)
instrument.ring(.52,.41,0,.12,g.alloy,center=(3.79,0,.69),rotation=rot)
for x,r in [(3.20,.342),(3.39,.315),(3.60,.302)]:
    instrument.solid(r,0,.045,g.glass,center=(x,0,.69),rotation=rot)
t.part(f2,'4.2.1 Corrected wide-field barrel',instrument)
focal=Part().solid(.285,0,.018,g.bolt,center=(3.91,0,.69),rotation=rot)
fibers=g.optic_sites(Part(),g.hex_sites(.281,.01195),lambda r:.021,g.gold,.00195)
fibers.vertices=[rot@Vector(v)+Vector((3.91,0,.69)) for v in fibers.vertices]
t.part(f2,'4.2.2 Focal plate | 570 mm',focal,diameter_m=.570)
t.part(f2,'4.2.3 Nominal fiber field',fibers)
feed=t.group(t.root,'5 Science terminals and fiber transfer')
run=Part()
for s in [-1,1]:
    for j in range(5):
        y=(j-2)*.075
        run.tube_path([(s*3.95,y,.675),(s*4.14,y,.62),(s*4.34,y+.14,.52),
                       (s*4.53,y+.39,.44),(s*4.72,y+.56,.46)],.022,g.violet)
t.part(feed,'5.1 Fiber looms from both Nasmyth stations',run,layout='Schematic')
terminal=Part().box((-4.47,.64,.53),(.81,.61,.28),g.bolt)
for i in range(2):
    terminal.box((-4.64+i*.28,.325,.56),(.22,.050,.17),g.alloy)
terminal.ring(.16,.095,0,.11,g.steel,center=(-4.12,.57,.56),rotation=rot)
t.part(feed,'5.2 Narrow-field and IFU front-end packages',terminal,layout='Schematic')
devices=Part()
for y,z in [(-.54,.424),(.49,.424),(-.44,.98),(.51,.98)]:
    spectrograph(devices,4.37,y,z,.77,.67,.34,cutaway=(y<0 and z>.8))
t.part(feed,'5.3 Multi-object spectrograph rack and open reference unit',devices,layout='Illustrative rack population')
hr=spectrograph(Part(),-4.37,-.69,.42,.90,.70,.44,cutaway=True)
t.part(feed,'5.4 High-resolution spectrograph bench',hr,layout='Illustrative optical package')
enclosure(t,6,8.4,-2.77,1.32,8.20,'round',(.54,.55,.55))

cam=t.camera('JUST overview',(11,-19,14),(0,1.0,1.96),21.2,-5)
detail=t.camera('JUST M1 segments and M3',(-1.28,-2.58,9.25),(0,0,.29),6.72,0)
t.lighting(6.7,(0,0,1.0))
t.save(cam,detail,details_only=('2.2 ','3.1.','3.3.'),render='--render' in sys.argv)
