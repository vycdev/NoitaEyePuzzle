"""Isolated x86 placement replay against synthetic memory, with no engine calls."""
import collections
import json
import random
import struct
import time

import capstone
import unicorn as uc
from unicorn import x86_const as x
import eye_placement_trace_20261025 as t

M=2147483647
SCALE=4.656612875e-10
PARAM={
 'october':dict(entry=0x5a8d40,end=0x5a8ffb,init=0x5a7c20,get=0x4371e0,game=0xe5371c,config=0xe41114,seed=0xe40d08,countoff=0xb8,modoff=0x114,rng=(0x448680,0x4486e6),strcmp=(0x43e500,0x43e55a),memcmp=(0x42b1d0,0x42b230),attempt=0x5a8e40),
 'current':dict(entry=0x61fe80,end=0x62013b,init=0x61ed60,get=0x439bb0,game=0x122374c,config=0x1205010,seed=0x1205004,countoff=0xc0,modoff=0x120,rng=(0x44d070,0x44d0d6),strcmp=(0x442220,0x44227a),memcmp=None,attempt=0x61ff80),
}


def f32(v): return struct.unpack('<f',struct.pack('<f',v))[0]


def step(s):
    v=s*16807%M
    return v if v else M


def initial(seed):
    n=seed^0x0e4bc7e0
    value=float(n)
    if value>=M:value*=.5
    return step(int(value))


def model(seed,side,w,h,ox,oy,grid,mod=False,count=0):
    out=[];tries=[]
    if mod or count>0:return out,tries
    s=initial(seed)
    for mid in range(9):
        if (mid%2==0 and side==-1) or (mid%2==1 and side==1):continue
        for attempt in range(1000):
            s=step(s);i=int((float(s)*SCALE)*float(w))
            s=step(s);j=int((float(s)*SCALE)*float(h))
            tries.append((mid,i,j))
            if 0<=i<w and 0<=j<h and grid[j*w+i]==1:
                px=int(f32(f32(f32(f32(side*512.0)*f32(w))+f32(i*512.0-ox))+48.0))
                py=int(f32(f32(j*512.0-oy)+64.0))
                out.append((mid,px,py));break
    return out,tries


class Machine:
    def __init__(self,name):
        self.p=t.PE(name);self.name=name;self.k=dict(PARAM[name])
        if self.k['memcmp'] is None:
            cs=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
            calls=[z for z in cs.disasm(self.p.data(self.k['strcmp'][0],90),self.k['strcmp'][0]) if z.mnemonic=='call']
            assert len(calls)==1
            start=int(calls[0].op_str,0);self.k['memcmp']=(start,start+0x60)
        self.u=uc.Uc(uc.UC_ARCH_X86,uc.UC_MODE_32)
        hi=max(self.p.base+s['rva']+max(s['raw_size'],s['virtual_size']) for s in self.p.sections)
        self.u.mem_map(self.p.base,(hi-self.p.base+4095)&~4095)
        for s in self.p.sections:self.u.mem_write(self.p.base+s['rva'],self.p.b[s['raw_offset']:s['raw_offset']+s['raw_size']])
        self.u.mem_map(0,0x1000);self.u.mem_map(0x20000000,0x200000);self.u.mem_map(0x30000000,0x10000)
        self.u.reg_write(x.UC_X86_REG_CR4,self.u.reg_read(x.UC_X86_REG_CR4)|0x200)
        self.u.reg_write(x.UC_X86_REG_MXCSR,0x1f80)
        self.u.hook_add(uc.UC_HOOK_CODE,self.hook)
        self.allowed=[(self.k['entry'],self.k['end']),self.k['rng'],self.k['strcmp'],self.k['memcmp']]
        self.visits=collections.Counter()

    def put(self,a,v):self.u.mem_write(a,struct.pack('<I',v&0xffffffff))
    def get(self,a):return struct.unpack('<I',self.u.mem_read(a,4))[0]
    def ret(self):
        sp=self.u.reg_read(x.UC_X86_REG_ESP);dest=self.get(sp);self.u.reg_write(x.UC_X86_REG_ESP,sp+4);self.u.reg_write(x.UC_X86_REG_EIP,dest)

    def hook(self,u,a,n,data):
        self.steps+=1;self.visits[a]+=1
        if self.steps%10000==0:
            assert time.time()<t.DEADLINE and time.monotonic()-self.started<15, 'emulator time cap'
        if a==0x30000000:u.emu_stop();self.finished=True;return
        if a==self.k['get']:
            # The inspected pre-existing-singleton branch returns this global.
            u.reg_write(x.UC_X86_REG_EAX,self.get(self.k['game']));self.ret();return
        if a==self.k['init']:
            sp=u.reg_read(x.UC_X86_REG_ESP)
            signed=lambda z:z-0x100000000 if z&0x80000000 else z
            self.out.append((self.get(sp+4),signed(u.reg_read(x.UC_X86_REG_ECX)),signed(u.reg_read(x.UC_X86_REG_EDX))))
            self.ret();return
        if a==self.k['attempt']:
            bp=u.reg_read(x.UC_X86_REG_EBP);self.attempt_ids.append(self.get(bp-0x14))
        if not any(lo<=a<hi for lo,hi in self.allowed):raise RuntimeError('Unresolved executed code '+hex(a))

    def run(self,seed,side,w,h,ox,oy,grid,mod=False,count=0):
        self.steps=0;self.out=[];self.attempt_ids=[];self.started=time.monotonic();self.finished=False
        assert len(grid)==w*h and w*h<=10000
        game,config,world,bmap,cells=0x20000000,0x20001000,0x20002000,0x20003000,0x20010000
        self.put(self.k['game'],game);self.put(self.k['config'],config);self.put(self.k['seed'],seed)
        self.put(game+0xc,world);self.put(world+0x48,bmap);self.put(game+self.k['countoff'],count)
        self.u.mem_write(config+self.k['modoff'],bytes([int(mod)]))
        self.put(bmap+0x50,w);self.put(bmap+0x54,h);self.put(bmap+0x68,cells)
        self.u.mem_write(bmap+0x38,struct.pack('<dd',ox,oy))
        strings={1:b'data/weather_gfx/background_cave_02.png',2:b'wrong/background.png',3:b'data/weather_gfx/background_cave_02.png.extra',4:b'',5:b'data/weather_gfx/background_cave_02.pn'}
        for kind,body in strings.items():
            obj=0x20020000+kind*0x100;st=obj+0x20;ptr=obj+0x60
            self.put(st+0x10,len(body));self.put(st+0x14,0xf if len(body)<16 else len(body))
            if len(body)<16:self.u.mem_write(st,body+b'\0')
            else:self.put(st,ptr);self.u.mem_write(ptr,body+b'\0')
        self.u.mem_write(cells,b''.join(struct.pack('<I',0 if k==0 else 0x20020000+k*0x100) for k in grid))
        sp=0x201ff000;self.put(sp,0x30000000);self.u.reg_write(x.UC_X86_REG_ESP,sp);self.u.reg_write(x.UC_X86_REG_ECX,side&0xffffffff)
        self.u.emu_start(self.k['entry'],0,timeout=15000000,count=3000000)
        assert self.finished, ('emulator instruction/time limit',self.name,seed,side,w,h,self.steps,hex(self.u.reg_read(x.UC_X86_REG_EIP)))
        return self.out,collections.Counter(self.attempt_ids),self.steps


def controls():
    t.clock('synthetic native placement replay preflight')
    rng=random.Random(2026102501);seeds=[0,1,0xe4bc7e0,0x7fffffff,0x80000000,0xffffffff]+[rng.randrange(2**32) for _ in range(10)]
    cases=[];machines={n:Machine(n) for n in PARAM}
    # Distinguish equality from prefix/substring/case-free matching, and null cells.
    grids=[('all_eligible',9,7,[1]*63),('mixed',9,7,[(i*17+3)%6 for i in range(63)]),('no_eligible',2,2,[0,2,3,4]),('empty_width',0,4,[])]
    for name,m in machines.items():
        for title,w,h,g in grids:
            for seed in seeds[:(16 if title=='mixed' else 2)]:
                for side in [-1,1]:
                    ox,oy=2304.0,7168.0
                    expected,tries=model(seed,side,w,h,ox,oy,g)
                    got,cnt,steps=m.run(seed,side,w,h,ox,oy,g)
                    assert got==expected,(name,title,seed,side,got,expected)
                    assert cnt==collections.Counter(row[0] for row in tries)
                    cases.append({'build':name,'map':title,'seed':seed,'side':side,'placements':len(got),'attempts':sum(cnt.values()),'steps':steps})
        for mod,count in [(True,0),(False,1),(False,-1)]:
            expected,tries=model(1,1,2,2,512.0,1024.0,[1]*4,mod,count)
            got,cnt,steps=m.run(1,1,2,2,512.0,1024.0,[1]*4,mod,count)
            assert got==expected and sum(cnt.values())==len(tries)
            cases.append({'build':name,'mod':mod,'count':count,'placements':len(got),'attempts':sum(cnt.values()),'steps':steps})
    # A paired replay shares accepted cells, including capped/skipped ranks.
    pair_checks=0;duplicate_example=None
    for seed in seeds:
        g=[(i*17+3)%6 for i in range(63)]
        e,_=model(seed,1,9,7,2304,7168,g);w,_=model(seed,-1,9,7,2304,7168,g)
        assert all(a[0]==b[0]-1 and a[1]-b[1]==2*9*512 and a[2]==b[2] for a,b in zip(e[:4],w))
        pair_checks+=len(w)
        one,_=model(seed,1,1,1,0,0,[1])
        assert len({r[1:] for r in one})==1
        duplicate_example=one
    used={}
    for name,m in machines.items():
        cs=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
        used[name]=[{'address':hex(a),'bytes':m.p.data(a,len(next(cs.disasm(m.p.data(a,15),a)).bytes)).hex(),'visits':n} for a,n in sorted(m.visits.items()) if a not in [0x30000000,m.k['get'],m.k['init']]]
    p=t.GEN/'EMULATOR_VISITS.json';t.save(p,used)
    result={'status':'PASS','completed_utc':__import__('datetime').datetime.now(__import__('datetime').timezone.utc).isoformat(),'unicorn':uc.__version__,'capstone':capstone.__version__,'cases':cases,'case_count':len(cases),'paired_rank_checks':pair_checks,'duplicate_cell_control':duplicate_example,'distinct_native_addresses':{n:len(m.visits) for n,m in machines.items()},'instruction_steps':sum(c['steps'] for c in cases),'bindings':PARAM,'visit_manifest':{'path':p.relative_to(t.ROOT).as_posix(),'sha256':t.sha(p.read_bytes()),'bytes':p.stat().st_size},'models':['Pre-existing native Game singleton getter returns pinned global pointer; no allocation path is entered.','Stop at the packed-message initializer and record its ID/x/y arguments; no engine or graphics code is entered.','Synthetic biome records and dimensions/offsets provide controlled inputs; this does not execute complete world generation.'],'limits':'Native placement/RNG/string-equality instructions replay in Unicorn memory. No host execution of the game, OS API, final graphics, engine reachability or author-intent proof. Unknown positive count semantics remain separate from its tested signed >0 gate.'}
    t.save(t.OUT/'EMULATION.json',result);print(json.dumps({k:result[k] for k in ['status','case_count','paired_rank_checks','instruction_steps','distinct_native_addresses']}))


if __name__=='__main__':controls()
