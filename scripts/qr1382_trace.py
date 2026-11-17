"""Address-based static xrefs and selected disassembly for the 34-orb image."""
from qr1382_common import *
import argparse,struct
parser=argparse.ArgumentParser();parser.add_argument('--va',type=lambda x:int(x,0));parser.add_argument('--size',type=lambda x:int(x,0),default=512);parser.add_argument('--refs',type=lambda x:int(x,0));parser.add_argument('--initial',action='store_true');args=parser.parse_args()
p=StaticPE()
def around(va,before=48,after=200):
    o=p.off(va);st=p.data.rfind(b'\x55\x8b\xec',max(0,o-30000),o)
    if st<0:st=max(0,o-before)
    start=p.va(st)
    return '\n'.join(p.line(i) for i in p.dis(start,min(o-st+after,40000)))
if args.initial:
    check('stage2_begin')
    for va,size,name in [(0x6ca100,0x1900,'credits'),(0x811a70,0x1200,'generic_loader'),(0x81b8d0,0x600,'gui_texture'),(0x81b4e0,0x3f0,'gui_size')]:
        (BULK/(name+'.txt')).write_text('\n'.join(p.line(i) for i in p.dis(va,size))+'\n')
    rows=[]
    for text in (b'[__34_orb_end_credits]',b'Kiitoksia kaloista!'):
        off=p.data.find(text);va=p.va(off);refs=p.refs(va)
        rows.append({'string':text.decode(),'offset':off,'va':hex(va),'refs':[hex(v) for v in refs]})
        for v in refs:(BULK/f'xref_{v:x}.txt').write_text(around(v,after=1000))
    calls=p.calls(0x811975)
    rows.append({'loader_callers':[hex(v) for v in calls]})
    for v in calls:(BULK/f'caller_{v:x}.txt').write_text(around(v,after=1500))
    for va in (0xf08bd0,0x1153568,0x115356c,0x1153570,0x1153580,0x1153584):
        rows.append({'global':hex(va),'raw_immediate_xrefs':[hex(v) for v in p.refs(va)]})
    dump('stage2_xrefs.json',rows);print(json.dumps(rows,indent=2))
if args.refs is not None:
    print('Immediate refs',*[hex(v) for v in p.refs(args.refs)])
    print('Direct callers',*[hex(v) for v in p.calls(args.refs)])
if args.va is not None:
    print('\n'.join(p.line(i) for i in p.dis(args.va,args.size)))
