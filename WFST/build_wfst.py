"""WFST / Mozi 2.5 m imaging telescope and prime-focus camera."""
from pathlib import Path
from math import cos, sin, pi, tau
import sys
from mathutils import Vector, Quaternion
sys.path.insert(0,str(Path(__file__).resolve().parents[1] / "scripts"))
import ground_geometry as g
from ground_geometry import Telescope, Part, point
from observatory_components import enclosure

t=Telescope('WFST | Mozi 2.5 m Wide Field Survey Telescope',Path(__file__).parent)
t.root['Configuration']='Prime-focus imaging at zenith'
t.root['Field diameter deg']=3
t.root['Primary substrate thickness m']=.12
mount=t.group(t.root,'1 Alt-azimuth mount')
base=g.az_stage(1.68,-2.40)
base.ring(1.52,1.02,-2.72,.33,g.warm,n=16)
for i in range(16):
    rot=Quaternion((0,0,1),i*tau/16)
    base.box(point(1.48,i*tau/16,-2.72),(.085,.385,.20),g.steel,rot)
base.ring(2.31,1.17,-1.95,.30,g.warm,n=12)
base.ring(2.30,1.28,-1.72,.125,g.alloy,n=12)
base.bolt_ring(2.08,-1.65,48,.033,g.bolt)
t.part(mount,'1.1 Azimuth bearing and platform',base)
piers=Part()
drive=Part()
for s in [-1,1]:
    piers.box((s*1.90,0,-1.04),(.64,1.29,1.21),g.warm)
    piers.beam((s*1.84,-.57,-1.64),(s*1.91,-.47,-.44),.09,.13,g.steel)
    piers.beam((s*1.84,.57,-1.64),(s*1.91,.47,-.44),.09,.13,g.steel)
    for y in [-.41,.41]:
        for z in [-1.40,-1.11,-.81]:
            piers.box((s*2.231,y,z),(.034,.22,.134),g.steel)
    for z in [-1.43,-.81]:
        piers.box((s*1.95,-.655,z),(.31,.029,.138),g.steel)
    g.bearing(drive,s*1.94,.05,.73,.252,.41,g.teal)
    axis=Quaternion((0,1,0),pi/2)
    drive.solid(.356,0,.046,g.violet,center=(s*2.234,0,.05),rotation=axis)
    for y in [-.54,.54]:
        drive.box((s*1.96,y,-.34),(.54,.238,.142),g.teal)
t.part(mount,'1.2 Warm-white elevation piers',piers)
t.part(mount,'1.3 Turquoise elevation drives',drive)
tube=t.group(t.root,'2 Serrurier tube and central hub')
hub=Part()
for i in range(4):
    a=i*pi/2
    rot=Quaternion((0,0,1),a)
    p=Vector(point(1.42,a,.10))
    hub.box(p,(.135,2.78,.81),g.warm,rot)
    for z in [-.31,.52]:
        hub.box(point(1.42,a,z),(.24,2.94,.092),g.alloy,rot)
    look=Quaternion((0,0,1),a)@Quaternion((0,1,0),pi/2)
    hub.ring(.195,.15,0,.025,g.steel,center=point(1.495,a,.09),rotation=look,n=36)
    for y in [-1.05,-.78,-.55,.55,.78,1.05]:
        v=rot@Vector((1.466,y,.565))
        hub.rod(v,v+Vector((0,0,.035)),.017,g.bolt,8)
t.part(tube,'2.1 Square centre hub and flange rails',hub)
upper=Part().ring(1.48,1.30,4.33,.165,g.warm,n=12)
upper.ring(1.49,1.30,4.23,.05,g.alloy,n=12).bolt_ring(1.374,4.43,40,.035,g.bolt)
for j in range(4):
    a=pi/4+j*pi/2
    p=point(1.89,a,.56)
    for off in [-.35,.35]:
        q=point(1.38,a+off,4.25)
        upper.rod(p,q,.069,g.warm,22)
        upper.rod(p,Vector(p).lerp(Vector(q),.075),.096,g.bolt)
    upper.beam(point(1.34,a,4.33),point(.523,a,4.40),.041,.20,g.steel)
t.part(tube,'2.2 Upper Serrurier truss, ring and four spider vanes',upper)
lower=Part().ring(1.372,1.20,-1.48,.24,g.steel).ring(1.38,1.192,-1.305,.105,g.alloy)
for j in range(4):
    a=pi/4+j*pi/2
    for off in [-.35,.35]:
        lower.rod(point(1.86,a,-.34),point(1.33,a+off,-1.30),.064,g.steel)
    for off in [-.40,0,.40]:
        lower.box(point(1.36,a+off,-1.32),(.11,.155,.15),g.bolt,Quaternion((0,0,1),a+off))
lower.bolt_ring(1.293,-1.246,48,.031,g.bolt)
t.part(tube,'2.3 Lower Serrurier truss and mirror cell',lower)
opt=t.group(t.root,'3 Primary mirror and prime-focus optics')
t.part(opt,'3.1 M1 Zerodur meniscus | 2.50 m',
       g.annular_mirror(1.25,.0001,-1.20,.12,10,g.mirror),diameter_m=2.5,thickness_m=.12)
# The attached lens hub sits above the mirror. +Z is the post-reflection propagation axis.
correct=t.group(opt,'3.2 Integrated primary-focus assembly')
barrel=Part().lathe([(.488,2.92),(.551,2.92),(.561,3.20),(.49,3.84),(.469,4.60),
                     (.49,4.87),(.499,4.99),(.455,4.99),(.42,4.57),(.423,3.86),(.481,3.21),(.488,2.92)],g.steel)
for z,r in [(2.94,.563),(3.26,.562),(3.85,.505),(4.31,.479),(4.89,.503)]:
    barrel.ring(r,r-.057,z,.079,g.alloy).bolt_ring(r-.024,z+.042,40,.022,g.bolt)
for i in range(10):
    a=i*tau/10
    p=point(.488,a,4.26)
    barrel.box(p,(.093,.083,.28),g.bolt,Quaternion((0,0,1),a))
t.part(correct,'3.2.1 Barrel, flanges and lens supports',barrel)
for i,(name,r,z,h,bow) in enumerate([
        ('L1',.485,3.01,.082,.031),('L2',.438,3.27,.075,-.014),
        ('ADC1',.393,3.54,.052,.010),('ADC2',.391,3.64,.055,-.010),
        ('L3',.350,3.90,.058,.014),('L4',.315,4.12,.049,.013),
        ('L5 | cryostat window',.245,4.44,.062,-.020)],2):
    part=g.lens(r,z,h,bow,g.glass).ring(r+.021,r-.004,z,h+.016,g.alloy)
    t.part(correct,f'3.2.{i} {name}',part,diameter_m=r*2)
camera=t.group(t.root,'4 Filters and focal-plane camera')
filters=t.group(camera,'4.1 Six-band filter cassette and shutter')
colors=[(.22,.095,.42),(.06,.31,.42),(.15,.43,.13),(.45,.24,.06),(.43,.075,.045),(.29,.21,.27)]
for j,(band,color) in enumerate(zip('ugrizw',colors),1):
    mat=g.material(f'Filter {band} | representative tint',color,.37,.21)
    a=(j-2)*tau/5
    c=(0,0,0) if j==1 else point(.52,a,0)
    element=Part().solid(.195,4.28,.010,mat,center=c).ring(.207,.193,4.28,.016,g.bolt,center=c)
    t.part(filters,f'4.1.{j} {band} band filter',element,nominal_diameter_m=.4)
shutter=Part().box((0,.239,4.54),(.403,.045,.043),g.steel).box((0,-.239,4.54),(.403,.045,.043),g.steel)
for x in [-.216,.216]:
    shutter.box((x,0,4.54),(.029,.46,.032),g.bolt)
for s in [-1,1]:
    shutter.rod((-.205,s*.239,4.544),(.205,s*.239,4.544),.021,g.bolt)
    shutter.box((0,s*.206,4.543),(.396,.034,.004),g.black)
    shutter.box((s*.237,s*.239,4.54),(.063,.056,.067),g.steel)
t.part(filters,'4.1.7 Rolling shutter, drums and open curtains',shutter,opening_mm=400)
swap=Part()
for j in range(5):
    a=j*tau/5
    for dy in [-.105,.105]:
        q=Quaternion((0,0,1),a)@Vector((.49,dy,4.275))
        p=Quaternion((0,0,1),a)@Vector((.25,dy,4.275))
        swap.beam(p,q,.029,.025,g.alloy)
    swap.box(point(.738,a,4.286),(.10,.17,.07),g.steel,Quaternion((0,0,1),a))
    swap.box(point(.682,a,4.301),(.046,.085,.046),g.bolt,Quaternion((0,0,1),a))
t.part(filters,'4.1.8 Filter exchange rails, carriers and positioning clamps',swap,layout='Illustrative')
rotator=Part().ring(.396,.346,4.731,.068,g.alloy).ring(.391,.353,4.770,.038,g.bolt)
rotator.bolt_ring(.378,4.790,32,.012,g.gold)
rotator.box((.409,0,4.749),(.074,.12,.092),g.steel)
t.part(camera,'4.4 Camera rotator, bearing and drive',rotator)
fp=t.group(camera,'4.2 Mosaic and auxiliary sensors')
z=4.76
plate=Part().solid(.217,z+.018,.024,g.bolt).ring(.243,.215,z+.004,.032,g.alloy)
plate.bolt_ring(.229,z+.022,32,.008,g.bolt)
t.part(fp,'4.2.1 Focal plane carrier',plate)
pitch=.098
for j in range(3):
    for i in range(3):
        x,y=(i-1)*pitch,(j-1)*pitch
        ccd=Part().box((x,y,z+.004),(.095,.095,.010),g.gold)
        ccd.box((x,y,z-.003),(.09216,.09216,.005),g.violet)
        t.part(fp,f'4.2.{2+j*3+i} Science CCD | row {j+1} column {i+1}',
               ccd,active_pixels_per_side=9216,pixel_pitch_um=10)
aux=Part()
for v in [-.023,.023]:
    for s in [-1,1]:
        for x,y in [(s*.171,v),(v,s*.171)]:
            aux.box((x,y,z+.003),(.041,.041,.011),g.gold)
            aux.box((x,y,z-.003),(.039,.039,.004),g.black)
for s in [-1,1]:
    for d in [-1,1]:
        aux.box((s*.173,d*.095,z+.002),(.041,.032,.014),g.teal)
        aux.box((s*.170,d*.095,z-.006),(.018,.014,.005),g.glass)
t.part(fp,'4.2.11 Wavefront and guide CCDs',aux,wavefront=8,guide=4)
dewar=Part().ring(.342,.252,4.82,.29,g.steel).solid(.334,4.99,.058,g.alloy)
dewar.bolt_ring(.316,5.023,32,.017,g.bolt)
for i in range(12):
    a=i*tau/12
    dewar.box(point(.349,a,4.83),(.034,.082,.23),g.bolt,Quaternion((0,0,1),a))
t.part(camera,'4.3 Cryogenic dewar and camera electronics',dewar)
enclosure(t,5,5.7,-2.92,2.89,4.3,'round',(.62,.64,.66))
cam=t.camera('WFST overview',(9.8,-16,12.6),(0,.90,1.82),15.4,-4)
detail=t.camera('CCD mosaic from incoming-light side',(0.18,-.42,2.81),(0,0,4.76),.65,0)
t.lighting(5.2,(0,0,1.05))
t.save(cam,detail,details_only=('4.2.',),render='--render' in sys.argv)
