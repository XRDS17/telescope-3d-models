"""Mayall telescope with the DESI instrument in its prime-focus configuration."""
from pathlib import Path
from math import pi, sin, cos, atan2, sqrt, tau
import csv
import sys
from mathutils import Vector, Quaternion
sys.path.insert(0,str(Path(__file__).resolve().parents[1] / "scripts"))
import ground_geometry as g
from ground_geometry import Telescope, Part, point
from observatory_components import enclosure, spectrograph

t=Telescope('Mayall 4 m | Dark Energy Spectroscopic Instrument',Path(__file__).parent)
t.root['Configuration']='DESI prime focus; telescope posed at zenith'
t.root['Focal plane source epoch']='2024-06-24'
mount=t.group(t.root,'1 Mayall equatorial mount')
# The mount and instruments are rotated relative to one another in service.
polar=Quaternion((1,0,0),-.98)
axis=(0,0,1.05)
shoe=Part().ring(4.04,3.11,0,.59,g.blue,n=112,start=.59,sweep=tau-1.18,center=axis,rotation=polar)
shoe.ring(4.11,4.02,0,.69,g.alloy,n=112,start=.59,sweep=tau-1.18,center=axis,rotation=polar)
for i in range(56):
    a=.64+(tau-1.27)*i/55
    p=Vector(axis)+polar@Vector(point(3.98,a,.33))
    q=Vector(axis)+polar@Vector(point(3.98,a,.42))
    shoe.rod(p,q,.036,g.bolt,10)
t.part(mount,'1.1 Open horseshoe bearing and roller surface',shoe)
support=Part().ring(5.85,4.03,-4.14,.29,g.steel).ring(5.65,4.70,-4.34,.18,g.bolt)
for x in [-3.75,3.75]:
    support.box((x,-1.7,-3.48),(1.35,1.38,1.24),g.steel)
    support.beam((x,-1.69,-3.89),(x*.73,-3.30,-2.24),.62,.48,g.blue)
    support.box((x*.74,-3.27,-2.19),(.98,.65,.34),g.bolt)
support.ring(1.30,.85,0,.52,g.blue,center=(0,3.38,-2.16),rotation=polar)
support.ring(.74,.43,0,.30,g.amber,center=(0,3.38,-2.16),rotation=polar)
support.rod((0,2.90,-2.10),(0,.77,-.18),.94,g.blue,80)
support.rod((0,2.78,-2.00),(0,2.49,-1.74),1.01,g.alloy,80)
for s in [-1,1]:
    support.rod((s*.69,2.80,-2.02),(s*2.81,.58,.84),.21,g.blue,24)
t.part(mount,'1.2 Polar shaft, supports and foundation',support)
cradle=Part().ring(2.38,2.04,.01,.32,g.steel).ring(2.32,1.92,-.28,.44,g.bolt)
for j in range(30):
    a=j*tau/30
    cradle.beam(point(.91,a,-.89),point(2.26,a,-.47),.108,.15,g.steel)
cradle.bolt_ring(2.22,.19,60,.043,g.bolt)
for s in [-1,1]:
    cradle.beam((s*2.07,0,.54),(s*3.55,0,1.48),.72,.47,g.blue)
    g.bearing(cradle,s*3.57,1.48,.73,.29,.56,g.blue)
t.part(mount,'1.3 Declination cradle and primary mirror cell',cradle)
tube=t.group(t.root,'2 Telescope tube')
r1,r2,z2=2.20,1.73,9.98
cage=Part().ring(r2+.14,r2-.095,z2,.24,g.gold)
for j in range(6):
    a=j*tau/6
    cage.rod(point(r1,a,.19),point(r2,a+.10,z2-.14),.086,g.steel,24)
    cage.rod(point(r1,a,.19),point(r2,a-.44,z2-.14),.073,g.steel,24)
    cage.rod(point(r1,a,.2),point(r1,a,.51),.137,g.alloy)
cage.bolt_ring(1.76,z2+.126,48,.041,g.bolt)
t.part(tube,'2.1 Long truss and replacement top ring',cage)
p=Part()
for z in [8.43,9.38,10.68]:
    p.ring(.95,.82,z,.104,g.steel).bolt_ring(.903,z+.056,38,.023,g.bolt)
for j in range(4):
    a=pi/4+j*tau/4
    p.beam(point(.92,a,8.43),point(.92,a,10.68),.083,.071,g.bolt)
    for off in [-.082,0,.082]:
        p.beam(point(.92,a+off,9.40),point(1.65,a+off*.69,z2),.027,.116,g.alloy)
for j in range(6):
    a=j*tau/6
    pair=a+(.26 if j%2==0 else -.26)
    p.rod(point(.86,a,8.58),point(.70,pair,9.36),.028,g.amber)
    p.rod(point(.86,a,8.58),Vector(point(.86,a,8.58)).lerp(Vector(point(.70,pair,9.36)),.48),.048,g.alloy)
t.part(tube,'2.2 Prime-focus cage, vanes and hexapod',p)
optics=t.group(t.root,'3 Mirrors and prime-focus corrector')
t.part(optics,'3.1 Mayall M1 | 4.0116 m blank',
       g.annular_mirror(2.0058,.662,0,.34,21.318,g.mirror,conic=-1.09763),
       blank_diameter_m=4.0116,central_hole_m=1.324)
lenses=t.group(optics,'3.2 Six-element wide-field corrector')
# Miller et al. 2024, optical prescription tables 4–5; incoming path moves +Z after M1.
prescription=[
    ('C1',1140,-1184.990,-3296.970,136.590,475.217,()),
    ('C2',850,-12615.960,-612.426,44.720,190.874,(-1.7304552e-10,1.5352565e-16,3.6754102e-22,-9.7376415e-28)),
    ('ADC1',800,-4590.100,-1371.000,60.150,24.850,()),
    ('ADC2',804,-1392.120,-1049.580,60.150,199.257,()),
    ('C3',834,1339.997,1026.278,80.086,537.186,(1.2876124e-10,-2.4723966e-16,4.4388319e-22,-7.3773076e-27)),
    ('C4',1034,-934.200,5185.790,216.920,399.007,()),
]
def sag(radius,r,coefficients=()):
    return r*r/(radius*(1+sqrt(1-(r/radius)**2)))+sum(c*r**(4+2*i) for i,c in enumerate(coefficients))
vertex=8690.802
for n,(name,d,rfront,rback,thickness,gap,coeff) in enumerate(prescription,2):
    radius=d/2
    rows=[max(.002,radius*j/38) for j in range(39)]
    profile=[(r*.001,(vertex+sag(rfront,r,coeff))*.001) for r in rows]
    profile.extend((r*.001,(vertex+thickness+sag(rback,r))*.001) for r in reversed(rows))
    lens=Part().lathe(profile,g.glass,n=128)
    lens.ring(radius*.001+.054,radius*.001-.013,(vertex+thickness/2)*.001,.17,g.alloy)
    t.part(lenses,f'3.2.{n} {name} lens and cell',lens,diameter_mm=d,
           front_vertex_mm=vertex,center_thickness_mm=thickness)
    vertex += thickness+gap
barrel=Part().lathe([(.593,8.59),(.658,8.59),(.58,9.40),(.56,10.16),(.618,10.85),
       (.56,10.85),(.506,10.17),(.507,9.40),(.593,8.59)],g.steel)
for z,r in [(8.59,.67),(9.29,.62),(10.14,.60),(10.84,.63)]:
    barrel.ring(r,r-.075,z,.092,g.gold).bolt_ring(r-.031,z+.05,42,.020,g.bolt)
t.part(lenses,'3.2.1 Corrector enclosure and retaining rings',barrel)
metrology=Part().ring(.19,.135,-1.02,.30,g.bolt)
metrology.box((0,0,-1.24),(.37,.35,.24),g.steel).solid(.10,-.85,.049,g.glass)
t.part(optics,'3.3 Fiber View Camera below primary',metrology)
fpa=t.group(t.root,'4 Focal plane and fiber metrology')
plates=t.group(fpa,'4.1 Ten focal-plane petals')
with (Path(__file__).parent/'focalplane_2024-06-24.csv').open() as handle:
    data=list(csv.DictReader(handle))
assert len(data)==5020

def surface(r):
    return vertex*.001+sag(-4977.994,r*1000,(-2.9648197e-10,3.4523087e-15,-1.8041979e-20,3.2570782e-26))*.001

for petal in range(10):
    science=[(float(row['x_mm'])/1000,float(row['y_mm'])/1000) for row in data
             if int(row['petal'])==petal and row['type']=='POS']
    sky=[(float(row['x_mm'])/1000,float(row['y_mm'])/1000) for row in data
          if int(row['petal'])==petal and row['type']=='ETC']
    assert len(science)==500 and len(sky)==2
    a=atan2(sum(y for x,y in science),sum(x for x,y in science))-.306
    radii=[.024+j*.392/26 for j in range(27)]
    part=Part().lathe([(r,surface(r)+.004) for r in radii]
                     +[(.416,surface(.416)+.041),(.024,surface(.024)+.041),(.024,surface(.024)+.004)],
                     g.steel,n=30,start=a,sweep=.612)
    for x,y in science+sky:
        z=surface(sqrt(x*x+y*y))
        part.rod((x,y,z+.017),(x,y,z-.013),.00345 if (x,y) in sky else .00257,
                 g.teal if (x,y) in sky else g.gold,8)
        if (x,y) not in sky:
            part.rod((x,y,z-.013),(x,y,z-.016),.00109,g.bolt,8)
    t.part(plates,f'4.1.{petal+1} Petal {petal} | 500 science fibers',part,
           science_positioners=500,sky_monitor_positioners=2)
enclosure_shell=Part().ring(.555,.477,11.18,.55,g.bolt).ring(.616,.503,10.91,.101,g.gold)
enclosure_shell.ring(.611,.472,11.47,.088,g.gold).bolt_ring(.56,11.520,50,.024,g.bolt)
for j in range(10):
    a=j*tau/10
    enclosure_shell.box(point(.55,a,11.19),(.068,.16,.28),g.alloy,Quaternion((0,0,1),a))
t.part(fpa,'4.2 Insulated focal-plane enclosure',enclosure_shell)
p=Part()
for j in range(10):
    a=j*tau/10
    opening=point(.438,a,vertex*.001-.010)
    rot=Quaternion((0,0,1),a)
    p.box(opening,(.078,.048,.031),g.bolt,rot)
    p.box(Vector(opening)-Vector((0,0,.016)),(.038,.028,.005),g.violet,rot)
t.part(fpa,'4.3 Ten guide, focus and alignment sensors',p)
feed=t.group(t.root,'5 Fiber feed and spectrographs')
harness=Part()
for j in range(10):
    a=j*tau/10
    harness.tube_path([point(.58,a,11.42),point(.78,a,10.87),point(.92,a,9.17),
                       (1.24+j*.031,-.66,7.81),(1.74+j*.041,-1.00,5.19),
                       (1.93+j*.055,-1.36,2.10),(2.78+j*.087,-2.06,.32),
                       (3.22+j*.21,-2.74,-.87),(3.34+j*.10,-3.22,-3.24),(((j%5)-2)*1.62,-4.48,-3.75+(j//5)*.75)],.015,g.violet)
t.part(feed,'5.1 Ten fiber cable runs | routing schematic',harness)
rack=Part()
for x in [-4.25,4.25]:
    for y in [-5.50,-4.38]:
        rack.box((x,y,-3.30),(.077,.077,1.60),g.alloy)
for y in [-5.5,-4.38]:
    for z in [-4.04,-3.25,-2.54]:
        rack.box((0,y,z),(8.56,.065,.077),g.alloy)
t.part(feed,'5.2 Two-level spectrograph rack | 8.5 m nominal',rack)
spect=Part()
for j in range(1,10):
    x=((j%5)-2)*1.62; z=-3.75+(j//5)*.75
    spect.box((x,-4.94,z),(1.37,.85,.47),g.bolt)
    for k,mat in enumerate([g.blue,g.teal,g.amber]):
        spect.box((x+(k-1)*.40,-5.38,z),(.34,.075,.32),mat)
        spect.box((x+(k-1)*.40,-5.42,z),(.21,.012,.13),g.alloy)
    for a in range(16):
        spect.box((x-.55+a*.073,-4.90,z+.248),(.025,.59,.025),g.steel)
t.part(feed,'5.3 Nine enclosed three-channel spectrographs',spect,count=9)
t.part(feed,'5.4 Tenth spectrograph | slit, collimator, dichroics and three arms',
       spectrograph(Part(),-3.24,-4.94,-3.97,1.37,.85,.47,cutaway=True))
cal=t.group(t.root,'6 Calibration illumination')
lamp=Part()
for j in range(4):
    a=pi/4+j*pi/2
    orient=Quaternion((0,0,1),a)
    center=Vector(point(1.75,a,10.10))
    lamp.box(center,(.392,.43,.23),g.bolt,orient)
    for i in range(6):
        p=center+orient@Vector((-.08,(i-2.5)*.056,.025))
        lamp.box(p,(.191,.047,.127),g.alloy,orient)
        lamp.box(p+orient@Vector((-.102,0,-.025)),(.027,.028,.043),g.gold,orient)
t.part(cal,'6.1 Four six-drawer calibration lamp boxes',lamp,boxes=4,drawers_per_box=6)
panel=Part()
rot=Quaternion((1,0,0),pi/2)
panel.solid(2.5865,0,.036,g.warm,center=(0,14.65,8.69),rotation=rot)
panel.ring(2.675,2.577,-.043,.13,g.steel,center=(0,14.65,8.69),rotation=rot)
for side in [-1,1]:
    panel.beam((side*1.79,14.77,7.36),(side*1.98,16.20,7.02),.111,.12,g.steel)
    panel.beam((side*1.70,14.77,10.13),(side*1.91,16.03,9.36),.094,.094,g.steel)
t.part(cal,'6.2 Dome flat-field screen | 5.173 m usable diameter',panel,diameter_m=5.173,
       placement='Approximate pose on the dome side')
enclosure(t,7,16.4592,-4.50,8.14,15.2,'round',(.58,.61,.64),estimate=False)
cam=t.camera('Mayall and DESI overview',(24,-45,26),(0,4.7,8.00),42.8,0)
detail=t.camera('DESI focal plane from incoming-light side',(0.52,-1.21,8.92),(0,0,vertex*.001),1.30,0)
t.lighting(10,(0,0,4.10))
t.save(cam,detail,details_only=('4.1.','4.3 '),render='--render' in sys.argv)
