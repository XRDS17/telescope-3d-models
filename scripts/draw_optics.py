"""Draw original, topology-only optical diagrams as accessible SVG files."""
from argparse import ArgumentParser
from html import escape
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
INK='#183045'
BLUE='#1868a6'
AMBER='#9b581d'
TEAL='#1e776b'
GRAY='#536677'
PAPER='#f5f8fb'


class Diagram:
    def __init__(self,title,subtitle,source):
        self.items=['<rect width="1160" height="720" fill="#fff"/>',
                    '<rect x="36" y="114" width="1088" height="504" rx="8" fill="#f5f8fb" stroke="#dae4ec"/>']
        self.label(38,60,title,40,bold=True)
        self.label(39,93,subtitle,19,color=GRAY)
        self.label(39,657,'Schematic layout · component spacing and ray angles are illustrative.',16,color=GRAY)
        self.label(39,684,source,16,color=GRAY)
        self.title=title

    def label(self,x,y,t,size=18,anchor='start',color=INK,bold=False):
        self.items.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{color}" font-size="{size}" '
                          f'font-weight="{700 if bold else 400}">{escape(t)}</text>')

    def route(self,points,color=BLUE,arrow=True,dash=False,width=3.8):
        coords=' '.join(f'{x},{y}' for x,y in points)
        marker=f' marker-end="url(#{"amber" if color==AMBER else "blue"})"' if arrow else ''
        pattern=' stroke-dasharray="9 7"' if dash else ''
        self.items.append(f'<polyline points="{coords}" fill="none" stroke="{color}" stroke-width="{width}"'
                          f' stroke-linecap="round" stroke-linejoin="round"{pattern}{marker}/>')

    def arc(self,d,color=INK,width=6):
        self.items.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"/>')

    def block(self,x,y,w,h,caption='',color=TEAL):
        self.items.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="#fff" stroke="{color}" stroke-width="2.3"/>')
        if caption:
            self.label(x+w/2,y+h/2+6,caption,17,'middle',color,True)

    def divider(self,y):
        self.route([(60,y),(1100,y)],'#c8d6e0',arrow=False,width=1)

    def note(self,x,y,t):
        self.label(x,y,t,16,color=GRAY)

    def write(self,name):
        defs='<defs>'+''.join(f'<marker id="{i}" viewBox="0 0 12 12" refX="10" refY="6" markerWidth="8" markerHeight="8" orient="auto" markerUnits="userSpaceOnUse"><path d="M1 1 L11 6 L1 11 z" fill="{c}"/></marker>' for i,c in [('blue',BLUE),('amber',AMBER)])+'</defs>'
        svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1160 720" role="img" font-family="Inter,Helvetica,Arial,sans-serif"><title>{escape(self.title)}</title>{defs}'+''.join(self.items)+'</svg>\n'
        (ROOT/name/f'{name}-optics.svg').write_text(svg)


def csst():
    d=Diagram('CSST · Off-axis telescope','Cook-type three-mirror anastigmat and the main survey camera',
              'Sources: CSST project review §3.2 and the Joint Science Center focal-plane update, April 2026.')
    d.label(69,184,'Incoming light',21,bold=True)
    d.arc('M681 166 Q715 228 681 298')
    d.arc('M327 288 Q305 315 310 347')
    d.arc('M295 422 L337 451')
    d.arc('M612 465 Q640 504 617 539')
    for a in [-15,15]:
        d.route([(76,231+a),(694,231+a),(317,318+a*.30),(316,436+a*.24),
                 (626,500+a*.18),(792,402+a*.04)],width=2.6)
    d.route([(80,231),(696,231),(317,318),(316,437),(626,500),(792,402)])
    d.label(708,217,'M1',22,bold=True)
    d.note(708,242,'2 m primary')
    d.label(278,365,'M2',21,bold=True)
    d.label(226,477,'Steering mirror',19,bold=True)
    d.label(588,565,'M3',21,bold=True)
    d.block(784,370,109,64,'Image plane')
    d.route([(893,402),(945,402)],TEAL,arrow=False)
    d.block(946,352,137,100,'Survey camera')
    d.note(925,486,'31 optical detectors')
    d.note(925,508,'8 short-wave IR detectors')
    d.write('CSST')


def ep():
    d=Diagram('Einstein Probe · X-ray optics','Two instruments with different ways of focusing X-rays',
              'Sources: Einstein Probe mission review, WXT ground calibration and FXT filter calibration.')
    d.label(68,155,'WXT · Lobster-eye micro-pore optics',22,bold=True)
    d.block(283,191,150,69,'MPO plates')
    for i in range(5):
        x=298+i*25
        d.route([(x,198),(x+16,230),(x,252)],TEAL,arrow=False,width=1.3)
    d.route([(78,225),(275,225)])
    d.route([(434,201),(701,224)])
    d.route([(434,248),(701,224)])
    d.block(705,193,172,65,'Four CMOS sensors')
    d.note(280,296,'36 plates per module')
    d.note(535,296,'375 mm focal length')
    d.note(898,229,'12 modules')
    d.divider(331)
    d.label(68,372,'FXT · Wolter-I grazing-incidence optics',22,bold=True)
    for j in range(6):
        i=j*4
        d.route([(270,408+i),(347,423+i),(405,449+i)],INK,arrow=False,width=1.3)
        d.route([(270,550-i),(347,535-i),(405,509-i)],INK,arrow=False,width=1.3)
    d.route([(78,412),(316,420),(392,446),(632,475),(800,480)])
    d.route([(78,546),(316,538),(392,512),(632,485),(800,480)])
    d.block(633,453,108,52,'Filter wheel')
    d.block(802,454,104,52,'pnCCD')
    d.note(264,579,'54 nested shells per telescope')
    d.note(544,579,'1,600 mm focal length')
    d.note(634,529,'6 selectable positions')
    d.note(927,481,'2 telescopes')
    d.write('EP')


def reflected(d,secondary=False,bore=False):
    d.label(73,159,'Incoming light',20,bold=True)
    if secondary or bore:
        d.arc('M140 415 Q258 463 368 464')
        d.arc('M420 464 Q538 462 647 415')
    else:
        d.arc('M140 415 Q392 514 647 415')
    d.label(76,447,'M1',20,bold=True)
    d.route([(158,187),(158,420)])
    d.route([(607,187),(607,427)])
    if secondary:
        d.arc('M337 237 Q390 221 444 237')
        d.label(390,200,'M2',19,'middle',bold=True)
        d.route([(158,420),(349,233),(389,474)])
        d.route([(607,427),(432,233),(397,474)])
    else:
        d.route([(158,420),(380,235)])
        d.route([(607,427),(410,235)])
    d.note(74,484,'Primary mirror')


def must():
    d=Diagram('MUST · Cassegrain spectroscopy','A 6.5 m primary feeds a five-lens wide-field corrector and fiber focal plane',
              'Sources: 2026 MUST project review, Figs. 1, 3, 4 and 6.')
    reflected(d,True)
    d.block(325,474,139,42,'L1–L5 corrector')
    d.route([(395,517),(395,545)])
    d.block(317,545,156,41,'Fiber focal plane')
    d.route([(474,565),(660,565),(782,473)],AMBER,dash=True)
    d.block(783,433,283,70,'Three-channel spectrographs')
    d.note(784,530,'Fiber routing to the room below the telescope')
    d.write('MUST')


def just():
    d=Diagram('JUST · Two Nasmyth stations','The central tertiary directs the beam to one of two selectable stations',
              'Source: JUST project paper, Fig. 4 and spectrograph specifications.')
    d.arc('M285 441 Q416 492 543 491')
    d.arc('M617 491 Q745 492 875 441')
    d.arc('M511 242 Q580 219 650 242')
    d.label(581,203,'M2',20,'middle',bold=True)
    d.label(266,486,'M1',20,bold=True)
    d.route([(306,177),(306,450),(534,236),(580,418)])
    d.route([(853,177),(853,449),(625,236),(580,418)])
    d.route([(559,443),(600,393)],INK,arrow=False,width=6)
    d.route([(559,394),(601,441)],GRAY,arrow=False,dash=True,width=3.3)
    d.label(600,382,'M3',20,bold=True)
    d.route([(580,419),(335,419),(305,419)])
    d.route([(580,419),(831,419)],BLUE,dash=True)
    d.block(107,395,195,48,'Nasmyth 1')
    d.block(836,395,208,48,'Nasmyth 2')
    d.note(107,470,'10 arcmin field')
    d.note(836,470,'1.2° corrected field')
    d.route([(204,445),(204,526)],AMBER,dash=True)
    d.route([(940,445),(940,526)],AMBER,dash=True)
    d.block(107,527,195,49,'Narrow-field terminals')
    d.block(836,527,208,49,'Multi-object spectrographs')
    d.write('JUST')


def prime(name, title, subtitle, source, head, flow):
    d=Diagram(title,subtitle,source)
    reflected(d,bore=name=='DESI')
    d.block(321,198,148,42,head,TEAL)
    d.route([(395,198),(395,176),(719,176),(719,229)])
    for i,(caption,desc) in enumerate(flow):
        y=229+i*105
        if i:
            d.route([(719,y-45),(719,y)],
                    AMBER if name=='DESI' else BLUE,dash=name=='DESI')
        d.block(627,y,188,58,caption)
        d.note(836,y+33,desc)
    d.write(name)


def desi():
    prime('DESI','DESI · Fibers to spectra','Mayall 4 m prime-focus corrector and ten focal-plane petals',
          'Sources: DESI instrumentation overview and corrector optical prescription.',
          'Six-lens corrector',[('Petal focal plane','5,000 science and 20 sky-monitor positions'),
                                ('Fiber feed','Ten science bundles'),
                                ('Spectrographs','Blue, red and near-infrared arms')])


def wfst():
    prime('WFST','WFST · Wide-field imaging','Mozi 2.5 m prime-focus camera',
          'Sources: WFST telescope and camera description, and astrometric calibration paper.',
          'Corrector + ADC',[('Filter and shutter','One of u, g, r, i, z or w'),
                             ('Dewar window','L5 in the integrated corrector'),
                             ('Science mosaic','3 × 3 CCDs with guide and wavefront sensors')])


if __name__=='__main__':
    builders={'CSST':csst,'EP':ep,'MUST':must,'JUST':just,'DESI':desi,'WFST':wfst}
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('model',nargs='?',choices=tuple(builders))
    args=parser.parse_args()
    for name,build in builders.items():
        if args.model is None or args.model==name:
            build()
