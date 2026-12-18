"""2026 MUST design reference. Run from Blender; geometry is in meters."""
from math import pi, sin, cos, sqrt, tau
from pathlib import Path
import sys
from mathutils import Vector, Quaternion
sys.path.insert(0,str(Path(__file__).resolve().parents[1] / "scripts"))
import ground_geometry as g
from ground_geometry import Telescope, Part, point
from observatory_components import enclosure, spectrograph

m=Telescope('MUST | 6.5 m spectroscopic survey telescope',Path(__file__).parent)
m.root['Reference epoch']='2026 design review; design-state reconstruction'
m.root['Effective focal length m']=24.088
mount=m.group(m.root,'1 Azimuth and elevation mount')
m.part(mount,'1.1 Azimuth bearing and drive track',g.az_stage(5.37,-2.80).solid(4.68,-2.60,.18,g.steel))
columns=Part()
drives=Part()
walk=Part()
for s in [-1,1]:
    for y in [-1.25,1.25]:
        p=(s*4.15,y,-2.55);q=(s*4.39,y*.74,1.19)
        columns.beam(p,q,1.18,.66,g.steel)
        columns.beam((s*3.16,y*.90,-2.53),q,.38,.44,g.steel)
    columns.box((s*4.35,0,1.06),(.91,2.88,.46),g.steel)
    g.bearing(drives,s*4.43,1.23,1.53,.50,.46,g.steel)
    g.bearing(drives,s*4.80,1.23,.61,.21,.27,g.amber)
    for y in [-1.10,1.10]:
        walk.box((s*4.86,y,.45),(1.39,1.61,.12),g.steel)
        for j in range(7):
            py=y-.77+j*.255
            walk.rod((s*5.52,py,.51),(s*5.52,py,1.37),.025,g.alloy)
        for dz in [.44,.86]:
            walk.rod((s*5.52,y-.78,.51+dz),(s*5.52,y+.78,.51+dz),.028,g.alloy)
    for j in range(10):
        y=-3.18+j*.185; z=-2.42+j*.215
        walk.box((s*4.43,y,z),(.75,.19,.052),g.alloy)
    for k in [-1,1]:
        walk.rod((s*4.43+k*.36,-3.25,-1.56),(s*4.43+k*.36,-1.47,.51),.034,g.alloy)
m.part(mount,'1.2 Elevation piers and braces',columns)
m.part(mount,'1.3 Elevation bearings and drive housings',drives)
m.part(mount,'1.4 Service decks, stairways and rails',walk)
structure=m.group(m.root,'2 Optical support structure')
cell=Part().ring(3.62,.98,-.34,.33,g.steel).ring(3.69,3.39,.27,.91,g.steel)
cell.ring(3.74,3.39,.77,.135,g.alloy).ring(3.72,3.43,-.52,.15,g.alloy)
cell.bolt_ring(3.56,.843,88,.049,g.bolt)
for i in range(20):
    a=i*tau/20
    rot=Quaternion((0,0,1),a)
    cell.box(point(3.63,a,.18),(.160,.42,.28),g.bolt,rot)
    cell.beam(point(1.08,a,-.64),point(3.42,a,-.55),.16,.12,g.steel)
m.part(structure,'2.1 Primary cell and instrument bulkhead',cell)
frame=g.truss(Part(),3.47,.82,3.16,6.18,4,.137,g.steel,pi/4)
frame.ring(3.24,2.95,6.20,.24,g.steel).bolt_ring(3.06,6.327,56,.044,g.bolt)
for i in range(4):
    a=i*tau/4+pi/4
    frame.beam(point(3.02,a,6.25),point(1.25,a,6.69),.15,.20,g.amber)
    frame.beam(point(3.02,a,6.25),point(1.25,a,6.25),.15,.16,g.steel)
m.part(structure,'2.2 Upper ring, truss and secondary spider',frame)
support=Part()
for r,count in [(1.2,12),(1.78,18),(2.4,24),(2.94,30)]:
    for i in range(count):
        a=(i+.35)*tau/count
        support.rod(point(r,a,-.53),point(r,a,-.205),.075,g.bolt)
        support.rod(point(r,a,-.207),point(r,a,-.135+r*r/88),.048,g.alloy)
m.part(structure,'2.3 Distributed primary support hardware',support,layout='Illustrative')
optics=m.group(m.root,'3 Mirrors and corrector')
m.part(optics,'3.1 M1 concave primary | 6.50 m',g.annular_mirror(3.25,.88,.01,.29,42,g.mirror),
       clear_aperture_m=6.50)
secondary=g.annular_mirror(1.20,.0001,0,.15,13,g.mirror)
# Reflective face of the convex secondary points back towards the primary.
rot=Quaternion((1,0,0),pi)
secondary.vertices=[rot@Vector(v)+Vector((0,0,6.11)) for v in secondary.vertices]
secondary.ring(1.28,1.15,6.32,.31,g.bolt).solid(1.15,6.49,.087,g.bolt).bolt_ring(1.21,6.492,34,.042,g.alloy)
m.part(optics,'3.2 M2 convex secondary | 2.40 m',secondary,diameter_m=2.40)
wfc=m.group(optics,'3.3 Five-element wide-field corrector')
housing=Part().ring(.90,.825,.32,.35,g.bolt).ring(.89,.826,-.39,1.05,g.steel)
housing.ring(.89,.737,-1.32,.67,g.steel).ring(1.02,.81,-.82,.105,g.alloy)
housing.ring(.93,.75,-1.64,.104,g.bolt).ring(.91,.825,.52,.10,g.alloy)
for i in range(24):
    a=i*tau/24
    housing.box(point(.89,a,-1.08),(.13,.055,.45),g.alloy,Quaternion((0,0,1),a))
housing.bolt_ring(.85,.575,40,.028,g.bolt)
m.part(wfc,'3.3.1 Corrector barrel and flexures',housing,length_m_approx=2.3)
for k,(r,z,t,bow) in enumerate([(.800,.44,.105,.036),(.777,.06,.10,-.03),
                                (.707,-.78,.095,.018),(.696,-.99,.100,-.022),
                                (.659,-1.51,.10,.038)],2):
    piece=g.lens(r,z,t,bow,g.glass).ring(r+.031,r-.006,z,t+.008,g.alloy)
    m.part(wfc,f'3.3.{k} L{k-1}'+(' | ADC' if k in (4,5) else ''),piece)
instrument=m.group(m.root,'4 Cassegrain focal plane')
z0=-1.94
def sag(r):
    rmm=r*1000
    c=1/11698.7
    return (c*rmm*rmm/(1+sqrt(1-c*c*rmm*rmm))+3.76762e-11*rmm**4-5.86796e-17*rmm**6)/1000
carrier=Part().lathe([(0.0001,z0-.07),(.594653,z0+.02),(.594653,z0+sag(.594653))]
       +[(max(.0001,.594653*i/45),z0+sag(.594653*i/45)) for i in range(44,-1,-1)]
       +[(.0001,z0-.07)],g.bolt)
carrier.ring(.666,.597,z0,.09,g.alloy).bolt_ring(.63,z0+.046,48,.025,g.bolt)
m.part(instrument,'4.1 Published aspheric focal surface and carrier',carrier,diameter_m=1.189306)
sites=g.hex_sites(.588,.0079)
m.part(instrument,'4.2 Nominal fiber-positioner field',g.optic_sites(Part(),sites,lambda r:z0+sag(r)+.014,g.gold,.00132),
       site_count=len(sites),layout='Illustrative lattice, not as-built metrology')
feed=m.group(m.root,'5 Fiber distribution and spectrograph room')
bundles=Part()
for i in range(16):
    a=i*tau/16
    bundles.tube_path([point(.66,a,-1.94),point(.80,a,-2.28),point(.93,a,-2.77),
                       point(1.40,a,-3.38),point(2.50,a,-3.87),point(3.38,a,-4.04)],
                      .027,g.violet)
m.part(feed,'5.1 Cassegrain fiber trunk and fan-out',bundles,layout='Representative routes')
room=Part().ring(4.70,.62,-4.77,.20,g.steel)
room.ring(4.62,4.47,-4.10,1.23,g.steel,start=.12,sweep=pi-.24)
for i in range(24):
    a=i*tau/24
    room.rod(point(4.43,a,-4.64),point(4.43,a,-3.52),.034,g.alloy)
m.part(feed,'5.2 Environmental room | sectional',room)
devices=Part()
for tier in range(2):
    for j in range(20):
        a=(j+.5)*tau/20
        holder=Part()
        spectrograph(holder,0,0,0,.77,.76,.34,cutaway=(j==14 and tier==1))
        v=[Quaternion((0,0,1),a-pi/2)@Vector(q)+Vector(point(3.64,a,-4.65+tier*.51)) for q in holder.vertices]
        n=len(devices.vertices)
        devices.vertices.extend(v)
        devices.faces.extend(tuple(n+k for k in f) for f in holder.faces)
        slots=[]
        for mat in holder.materials:
            if mat not in devices.materials: devices.materials.append(mat)
            slots.append(devices.materials.index(mat))
        devices.material_indices.extend(slots[k] for k in holder.material_indices)
        devices.smooth.extend(holder.smooth)
m.part(feed,'5.3 Forty three-channel spectrograph positions',devices,planned_units=40)
enclosure(m,6,11.0,-5.13,4.55,6.1,'sliding',(.46,.50,.53))

cam=m.camera('MUST overview',(15,-27,18),(0,1.8,3.0),29.3,-4)
detail=m.camera('Corrector and focal plane',(4.7,-7,2.6),(0,0,-.58),4.40,-7)
m.lighting(8,(0,0,1.55))
m.save(cam,detail,details_only=('3.3.','4.'),hide=('3.3.1',),render='--render' in sys.argv)
