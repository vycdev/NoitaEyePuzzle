"""Replay final CP equations after exact injectivity caching was added."""
from m100_1169_common import *
from m100_1169_stage1 import run_control

def main():
    clock('final_cp_controls_before');rows=[]
    for name in read(R/'DECODE_PROBES1169.json')['selected']:
        p=G/f'controls/{name}_final.json';m=run_control('scripts/m100_1169_controls.py',[name,p],'final_controls_'+name)
        assert m['final']['reason']=='EXIT',m
        x=read(p);assert x['status']=='PASS';write(R/f'FINAL_CONTROLS_{name}_1169.json',x);rows.append(dict(id=name,status='PASS',monitor=m['final']))
    write(R/'FINAL_CP_CONTROLS1169.json',dict(rows=rows,code=pin(ROOT/'scripts/m100_1169_named.py'),change='Exact cache of source variables for identical(phase,chart,glyph); explicit all-different ranks for distinct glyphs in the same phase/chart. These are permutation consequences, no new source/copy assumption.'))
    checkpoint('final exact CP controls before fresh naming-hidden ladder')
if __name__=='__main__':main()
