"""Static geometric plot derived only from W718's checked boundary."""
from fractions import Fraction as F
import json
from xml.etree import ElementTree as ET

from base import OUT, area
from decision import decompose


def run():
    data = json.loads((OUT/'support.json').read_text())
    loops = decompose([tuple(map(F,v)) for v in data['edges']])
    spec = json.loads((OUT/'decision.json').read_text())['components']
    palette = ['#006f72','#8545a1','#b35309','#255db2']
    xml = ['<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="664" viewBox="0 0 1040 664" role="img">',
           '<title>Four regions admit a full table</title>',
           '<desc>Magnified lower left of the sampler triangle. A reaches the offset axis. D reaches the scale axis. B and C are interior. The four regions occupy 0.91517 percent of the triangle.</desc>',
           '<rect width="1040" height="664" fill="#ffffff"/>',
           '<g font-family="Arial, Helvetica, sans-serif" fill="#142d43">']
    def label(x,y,t,size=16,weight=400,anchor='start',color='#142d43'):
        xml.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-weight="{weight}" font-size="{size}" fill="{color}">{t}</text>')
    def line(x,y,r,s,color='#dce4ec',w=1):
        xml.append(f'<path d="M{x} {y} L{r} {s}" stroke="{color}" stroke-width="{w}" fill="none"/>')
    label(35,42,'Where one sampler can finish 82 rows',28,700)
    label(35,71,'83 bins, one freely chosen hold per row, last eligible label filled without a draw',18)
    left,bottom,scale = 88,591,1590
    def coords(a,b):
        return left+float(a)*scale,bottom-float(b)*scale
    for i in range(8):
        x,y = coords(i/20,0)
        line(x,y,x,bottom-0.30*scale)
        label(x,y+24,f'{i/20:.2f}',15,400,'middle')
    for j in range(7):
        x,y = coords(0,j/20)
        line(x,y,left+0.35*scale,y)
        label(x-12,y+5,f'{j/20:.2f}',15,400,'end')
    line(left,bottom,left+0.35*scale,bottom,'#658099',1.4)
    line(left,bottom,left,bottom-0.30*scale,'#658099',1.4)
    label(left,102,'Offset b',16,700)
    label(366,647,'Scale increment a',16,700,'middle')
    line(684,95,684,626)
    label(718,121,'Share of full triangle',20,700)
    label(718,158,'0.91517% in total',22,700)
    label(718,192,'Backward draw offsets',16,700)
    for i,(poly,color,comp) in enumerate(zip(loops,palette,spec)):
        assert 2*area(poly)==F(comp['area'])
        pts=' '.join('%.3f,%.3f'%coords(a,b) for a,b in poly)
        xml.append(f'<polygon points="{pts}" fill="{color}" fill-opacity="0.22" stroke="{color}" stroke-width="2.2" stroke-linejoin="round"/>')
        tx,ty=[(174,157),(322,161),(382,413),(583,506)][i]
        x = sum(float(a) for a,b in poly)/len(poly)
        y = sum(float(b) for a,b in poly)/len(poly)
        line(tx,ty+10,*coords(x,y),color,1.4)
        label(tx,ty,chr(65+i),19,700,'middle',color)
        sy = 223+38*i
        label(718,sy,chr(65+i),17,700,'start',color)
        label(745,sy,', '.join(str(d) for d,j in comp['tests']),16)
        label(1005,sy,f"{float(F(comp['area'])):.4%}",16,700,'end',color)
    line(718,363,1005,363)
    label(718,398,'Full domain',17,700)
    label(718,421,'The box shows the plotted range.',15)
    xml.append('<path d="M749 615 V449 L915 615 Z" fill="#eff3f8" stroke="#688097" stroke-width="1.3"/>')
    xml.append('<rect x="749" y="565.2" width="58.1" height="49.8" fill="#c6d6e8" stroke="#688097"/>')
    for poly,color in zip(loops,palette):
        pts = ' '.join('%.3f,%.3f'%(749+166*float(a),615-166*float(b)) for a,b in poly)
        xml.append(f'<polygon points="{pts}" fill="{color}"/>')
    label(736,458,'1',14,400,'end')
    label(737,621,'0',14,400,'end')
    label(911,636,'1',14)
    label(861,510,'a + b = 1',15)
    xml.extend(['</g>','</svg>'])
    result = '\n'.join(xml)+'\n'
    ET.fromstring(result)
    (OUT/'region.svg').write_text(result)


if __name__ == '__main__':
    run()
