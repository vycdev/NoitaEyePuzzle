"""Fail-closed interpreter of the pinned, bounded x86 Eye rendering slice.

No executable is launched. Instruction text must match exact PE bytes. Graphics
submission is stopped after the complete CPU raster is known. Runtime allocation
and string models are explicit, not claims of full native library emulation.
"""
import argparse, collections, hashlib, json, re, struct, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'results/typography_render_trace_20261024'
EXE=ROOT/'results/historical_first_release_v1/generated/payload-2326595580679356504/noita.exe'
EXE_SHA='c3c7d0c132033a8282ef4a6106f6f53e8bbf59cb991298eb309969b126c4e965'
MASK=0xffffffff
COLOR=0xff0a0b0d
DEADLINE=1792849747

def sha(b):return hashlib.sha256(b).hexdigest()
def signed(x,bits=32):return x-(1<<bits) if x&(1<<(bits-1)) else x

def parse_pe(b):
    pe=struct.unpack_from('<I',b,0x3c)[0]; assert b[pe:pe+4]==b'PE\0\0'
    n=struct.unpack_from('<H',b,pe+6)[0]; sz=struct.unpack_from('<H',b,pe+20)[0]; opt=pe+24
    assert struct.unpack_from('<H',b,opt)[0]==0x10b
    imagebase=struct.unpack_from('<I',b,opt+28)[0]; sec=[]
    for i in range(n):
        p=opt+sz+i*40; vs,va,rs,rp=struct.unpack_from('<4I',b,p+8); sec.append((imagebase+va,vs,rs,rp))
    def offset(va):
        for start,vs,rs,rp in sec:
            if start<=va<start+rs:return rp+va-start
        raise ValueError('Unmapped PE VA '+hex(va))
    def cstr(p):return b[p:b.index(b'\0',p)].decode('ascii')
    imp_rva,imp_size=struct.unpack_from('<2I',b,opt+104); imports={}
    ip=offset(imagebase+imp_rva)
    while any(b[ip:ip+20]):
        orig,ts,fw,name,first=struct.unpack_from('<5I',b,ip); dll=cstr(offset(imagebase+name)); tp=offset(imagebase+(orig or first)); i=0
        while (th:=struct.unpack_from('<I',b,tp+4*i)[0]):
            name=('ordinal_'+str(th&0xffff)) if th&0x80000000 else cstr(offset(imagebase+th)+2)
            imports[imagebase+first+4*i]=dll+'!'+name; i+=1
        ip+=20
    return offset,sec,imports

REGS=['eax','ecx','edx','ebx','esp','ebp','esi','edi']
ALIASES={}
for i,n in enumerate(REGS):
    ALIASES[n]=(i,0,32); ALIASES[n[1:]]=(i,0,16)
    if i<4:ALIASES[n[1]+'l']=(i,0,8); ALIASES[n[1]+'h']=(i,8,8)

def operand(s):
    s=s.strip()
    if s in ALIASES:return ('r',*ALIASES[s])
    if re.fullmatch(r'xmm[0-7]',s):return ('x',int(s[3:]))
    if '[' not in s:
        if re.fullmatch(r'-?(?:0x[0-9a-f]+|[0-9]+)',s): return ('i',int(s,0))
        return ('unsupported',s)
    bits=8 if s.startswith('byte ptr') else 16 if s.startswith('word ptr') else 128 if s.startswith('xmmword ptr') else 32
    expr=s[s.index('[')+1:s.index(']')].replace(' ','').replace('-','+-')
    terms=[]
    for t in expr.split('+'):
        if not t:continue
        sign=-1 if t.startswith('-') else 1;t=t.lstrip('-')
        if '*' in t:
            a,b=t.split('*'); reg=a if a in ALIASES else b; coeff=int(b if a in ALIASES else a,0)*sign;terms.append((ALIASES[reg][0],coeff))
        elif t in ALIASES:terms.append((ALIASES[t][0],sign))
        else:terms.append((-1,sign*int(t,0)))
    if 'fs:' in s:terms.append((-1,0x30000000))
    return ('m',terms,bits)

class Program:
    def __init__(self):
        b=EXE.read_bytes();assert sha(b)==EXE_SHA;self.binary=b;self.offset,self.sections,self.imports=parse_pe(b);self.ins={};self.files=[]
        paths=[ROOT/'results/historical_first_release_v1/generated/retail_initializer.asm',*(ROOT/'results/historical_renderer_v1/generated'/x for x in ['october_glyph_init.asm','october_string_parse.asm','october_string_renderer.asm']),*(BASE/'generated'/x for x in ['image_blit.asm','qword_vector.asm','image_vector.asm','runtime_divide.asm','image_construct.asm','raster_submit.asm','integer_string.asm','qword_reserve.asm','image_reserve.asm','image_reallocate.asm','memset_thunk.asm'])]
        pat=re.compile(r'^\s*([0-9a-f]+):\s+((?:[0-9a-f]{2}\s+)+)\t(\S+)(?:\t(.*))?$')
        for p in paths:
            text=p.read_text(encoding='utf-8-sig');count=0;numbytes=0
            for line in text.splitlines():
                m=pat.match(line)
                if not m:continue
                va=int(m[1],16);raw=bytes.fromhex(m[2]);off=self.offset(va);assert b[off:off+len(raw)]==raw,(p,hex(va))
                op=m[3];arg=(m[4] or '').split(' <')[0];args=[operand(x) for x in arg.split(', ')] if arg and op not in ('int3',) else []
                row=(va+len(raw),op,args,arg)
                if va in self.ins:assert self.ins[va]==row
                self.ins[va]=row;count+=1;numbytes+=len(raw)
            self.files.append({'path':str(p.relative_to(ROOT)).replace('\\','/'),'sha256':sha(p.read_bytes()),'instruction_rows':count,'bytes_rebound':numbytes})

class Cpu:
    def __init__(self,program):
        self.p=program;self.r=[0]*8;self.r[4]=0x200ff000;self.flags={'z':False,'s':False,'c':False,'o':False};self.heap=0x10000000
        self.segments=[(0x10000000,bytearray(16*1024*1024)),(0x20000000,bytearray(1024*1024)),(0x30000000,bytearray(4096))]
        self.xmm=[0]*8;self.count=0;self.visits=collections.Counter();self.stub_counts=collections.Counter();self.cells=[];self.pairs=[];self.stream=None;self.image=None;self.start=time.monotonic();self.cap=180
    def mem(self,a,n):
        for start,b in self.segments:
            if start<=a and a+n<=start+len(b):return b,a-start
        off=self.p.offset(a);assert off+n<=len(self.p.binary);return self.p.binary,off
    def read(self,a,bits=32):
        b,p=self.mem(a,bits//8);return int.from_bytes(b[p:p+bits//8],'little')
    def write(self,a,v,bits=32):
        b,p=self.mem(a,bits//8);assert isinstance(b,bytearray);b[p:p+bits//8]=(v&((1<<bits)-1)).to_bytes(bits//8,'little')
    def blob(self,a,n):b,p=self.mem(a,n);return bytes(b[p:p+n])
    def put(self,a,b):m,p=self.mem(a,len(b));assert isinstance(m,bytearray);m[p:p+len(b)]=b
    def alloc(self,n):
        assert 0<=n<8*1024*1024;n=max(n,16);a=self.heap;self.heap+=(n+15)&~15;assert self.heap<0x11000000;return a
    def addr(self,o):return sum((self.r[r]*n if r>=0 else n) for r,n in o[1])&MASK
    def get(self,o):
        if o[0]=='i':return o[1]&MASK
        if o[0]=='x':return self.xmm[o[1]]
        if o[0]=='r':return (self.r[o[1]]>>o[2])&((1<<o[3])-1)
        return self.read(self.addr(o),o[2])
    def set(self,o,v):
        if o[0]=='x':self.xmm[o[1]]=v&((1<<128)-1)
        elif o[0]=='r':
            _,i,sh,bits=o;m=((1<<bits)-1)<<sh;self.r[i]=(self.r[i]&~m)|((v<<sh)&m)
        elif o[0]=='m':self.write(self.addr(o),v,o[2])
        else:raise ValueError('Write immediate')
    def bits(self,o):return o[3] if o[0]=='r' else o[2] if o[0]=='m' else 32
    def push(self,v):self.r[4]-=4;self.write(self.r[4],v)
    def pop(self):v=self.read(self.r[4]);self.r[4]+=4;return v
    def args(self,n):return [self.read(self.r[4]+4*i) for i in range(n)]
    def arithmetic(self,a,b,bits,sub=False,carry=0):
        mask=(1<<bits)-1;a&=mask;b&=mask;full=a-b-carry if sub else a+b+carry;v=full&mask;sgn=1<<(bits-1)
        self.flags={'z':v==0,'s':bool(v&sgn),'c':full<0 if sub else full>mask,'o':bool(((a^b)&(a^v) if sub else (~(a^b)&(a^v)))&sgn)};return v
    def logic(self,v,bits):
        v&=(1<<bits)-1;self.flags={'z':v==0,'s':bool(v&(1<<(bits-1))),'c':False,'o':False};return v
    def condition(self,c):
        z,s,cf,o=(self.flags[x] for x in ['z','s','c','o'])
        return {'e':z,'z':z,'ne':not z,'nz':not z,'a':not cf and not z,'ae':not cf,'b':cf,'be':cf or z,'s':s,'ns':not s,'l':s!=o,'le':z or s!=o,'g':not z and s==o,'ge':s==o}[c]
    def string(self,a):return self.blob(self.read(a) if self.read(a+20)>=16 else a,self.read(a+16))
    def string_set(self,a,b):
        if len(b)<=15:self.put(a,b+b'\0');cap=15
        else:p=self.alloc(len(b)+1);self.put(p,b+b'\0');self.write(a,p);cap=len(b)
        self.write(a+16,len(b));self.write(a+20,cap)
    def stub(self,target):
        if target in (0xcd24ec,0xcd24f0,0xcd2500):
            assert target in self.p.imports;name=self.p.imports[target];self.stub_counts[name]+=1
            if target==0xcd24ec:self.r[0]=self.alloc(self.args(1)[0])
            return True
        if target==0xc18b3e:
            a,v,n=self.args(3);self.put(a,bytes([v&255])*n);self.r[0]=a
        elif target==0x7a59e0:
            n=self.pop();assert n==5;v=self.r[1];p=self.alloc(n*8);self.write(v,p);self.write(v+4,p);self.write(v+8,p+n*8);self.r[0]=1
        elif target==0x7a7470:
            n=self.pop();v=self.r[1];assert self.read(v)==self.read(v+4)==0 and n==5;p=self.alloc(n*32);self.write(v,p);self.write(v+4,p);self.write(v+8,p+n*32)
        elif target==0x7a5a50:
            n=self.pop();v=self.r[1];assert n==1;begin,end,cap=(self.read(v+i) for i in [0,4,8]);old=end-begin;p=self.alloc(max(256,old+8));
            if old:self.put(p,self.blob(begin,old))
            self.write(v,p);self.write(v+4,p+old);self.write(v+8,p+max(256,old+8))
        elif target==0x7fd7b0:
            a=self.r[1];v=signed(self.read(self.r[2]));assert 0<=v<=5;self.string_set(a,str(v).encode());self.r[0]=a
        elif target==0x437f70:
            src,pos,n=self.args(3);self.r[4]+=12;assert pos==0 and n==MASK;a=self.r[1];self.string_set(a,self.string(a)+self.string(src));self.r[0]=a
        elif target==0x79c1c0:
            n,ch=self.args(2);self.r[4]+=8;self.string_set(self.r[1],bytes([ch])*n)
        elif target==0x5a7480:
            im=self.args(1)[0];w,h=self.read(im),self.read(im+4);self.image={'width':w,'height':h,'raster':self.blob(self.read(im+24),w*h*4),'world_x':signed(self.r[1]),'world_y':signed(self.r[2])};self.halted=True
        elif target==0xc1758a:pass
        else:return False
        self.stub_counts[hex(target)]+=1;return True
    def run(self,pc,stop=None,max_steps=4000000):
        for step in range(max_steps):
            if pc==stop or getattr(self,'halted',False):return
            self.count+=1
            if self.count%10000==0:assert time.time()<DEADLINE and time.monotonic()-self.start<self.cap,'Interpreter time cap'
            self.visits[pc]+=1
            if pc==0x5a7af6:
                x,y=self.args(2);self.cells.append({'x':signed(x),'y':signed(y),'glyph_ptr':self.r[2]})
            if pc==0x5a8cee:self.stream=self.string(self.args(1)[0]).decode('ascii')
            nxt,op,a,arg=self.p.ins[pc]
            try:
                if op in ('mov','movdqu'):self.set(a[0],self.get(a[1]))
                elif op=='xorps':self.set(a[0],self.get(a[0])^self.get(a[1]))
                elif op=='lea':self.set(a[0],self.addr(a[1]))
                elif op=='movzx':self.set(a[0],self.get(a[1]))
                elif op in ('add','sub','adc','sbb','cmp'):
                    v=self.arithmetic(self.get(a[0]),self.get(a[1]),self.bits(a[0]),op in ('sub','sbb','cmp'),int(self.flags['c']) if op in ('adc','sbb') else 0)
                    if op!='cmp':self.set(a[0],v)
                elif op in ('xor','or','and','test'):
                    x,y=self.get(a[0]),self.get(a[1]);v=x^y if op=='xor' else x|y if op=='or' else x&y;v=self.logic(v,self.bits(a[0]))
                    if op!='test':self.set(a[0],v)
                elif op in ('inc','dec'):
                    cf=self.flags['c'];self.set(a[0],self.arithmetic(self.get(a[0]),1,self.bits(a[0]),op=='dec'));self.flags['c']=cf
                elif op=='neg':self.set(a[0],self.arithmetic(0,self.get(a[0]),self.bits(a[0]),True))
                elif op in ('shl','shr','sar'):
                    n=(self.get(a[1]) if len(a)>1 else 1)&31;v=self.get(a[0]);bits=self.bits(a[0])
                    if n:
                        cf=bool((v>>(bits-n if op=='shl' else n-1))&1);v=v<<n if op=='shl' else signed(v,bits)>>n if op=='sar' else v>>n;self.set(a[0],self.logic(v,bits));self.flags['c']=cf
                elif op=='shrd':
                    n=self.get(a[2])&31;lo=self.get(a[0]);hi=self.get(a[1]);self.set(a[0],(lo>>n)|(hi<<(32-n)))
                elif op=='imul':
                    assert len(a)==2;v=signed(self.get(a[0]))*signed(self.get(a[1]));self.set(a[0],v);self.flags['c']=self.flags['o']=v!=signed(v&MASK)
                elif op=='div':
                    v=(self.r[2]<<32)|self.r[0];q,rem=divmod(v,self.get(a[0]));assert q<=MASK;self.r[0]=q;self.r[2]=rem
                elif op=='cdq':self.r[2]=MASK if self.r[0]&0x80000000 else 0
                elif op=='push':self.push(self.get(a[0]))
                elif op=='pop':self.set(a[0],self.pop())
                elif op.startswith('cmov'):
                    if self.condition(op[4:]):self.set(a[0],self.get(a[1]))
                elif op=='jmp':nxt=self.get(a[0])
                elif op.startswith('j'):
                    if self.condition(op[1:]):nxt=self.get(a[0])
                elif op=='call':
                    target=a[0][1] if a[0][0]=='i' else self.addr(a[0]) if a[0][0]=='m' else self.get(a[0])
                    if target==0x792260 and getattr(self,'capture_pairs',False):self.pairs.append([self.read(self.args(1)[0]),self.read(self.args(1)[0]+4)])
                    if not self.stub(target):self.push(nxt);nxt=target
                elif op=='ret':nxt=self.pop();self.r[4]+=self.get(a[0]) if a else 0
                elif op=='nop':pass
                else:raise ValueError('Unsupported instruction '+op)
            except Exception as e:raise RuntimeError(f'{hex(pc)} {op} {arg}: {e}') from e
            pc=nxt
        raise RuntimeError('Instruction cap')
    def invoke(self,pc,ecx=0,edx=0,args=()):
        saved=self.r[4]
        for v in reversed(args):self.push(v)
        self.push(0xdeadbeef);self.r[1]=ecx;self.r[2]=edx;self.run(pc,0xdeadbeef);self.r[4]=saved


def glyphs(cpu):
    v=cpu.alloc(12);cpu.invoke(0x5a7740,ecx=v);p,end=cpu.read(v),cpu.read(v+4);assert end-p==5*32
    images=[]
    for i in range(5):
        im=p+32*i;w,h=cpu.read(im),cpu.read(im+4);assert (w,h)==(11,7)
        pix=[cpu.read(cpu.read(im+24)+4*j) for j in range(w*h)];images.append({'digit':i,'pixels':[''.join('#' if x else '.' for x in pix[r*w:(r+1)*w]) for r in range(h)],'colors':sorted(set(pix))})
    return v,images

def parse(cpu,stream,vector):
    s=cpu.alloc(24);cpu.string_set(s,stream.encode('ascii'));im=cpu.alloc(32);cpu.write(im+16,im);cpu.cells=[]
    cpu.invoke(0x5a79b0,ecx=s,edx=im,args=[vector]);start=cpu.read(vector)
    cells=[{'x':c['x'],'y':c['y'],'orientation':(c['glyph_ptr']-start)//32} for c in cpu.cells]
    w,h=cpu.read(im),cpu.read(im+4);pix=cpu.blob(cpu.read(im+24),w*h*4)
    return {'width':w,'height':h,'cells':cells,'raster_sha256':sha(pix),'raster':pix}



def manual_layout(text):
    cells=[];r=0;c=0;lengths=[]
    for ch in text:
        if ch=='5':lengths.append(c);r+=1;c=0
        else:cells.append({'x':12*c+6*(r%2),'y':6*r,'orientation':int(ch) if ch in '01234' else 0});c+=1
    return 12*max((n+1 for n in lengths),default=0)+7,6*len(lengths)+2,cells

def manual_raster(w,h,cells,images):
    dst=[0]*(w*h)
    for c in cells:
        image=images[c['orientation']]['pixels']
        for y,line in enumerate(image):
            for x,ch in enumerate(line):
                dx,dy=c['x']+x,c['y']+y
                if ch=='#' and 0<=dx<w and 0<=dy<h:dst[dy*w+dx]=COLOR
    return struct.pack('<'+'I'*len(dst),*dst)

def check_controls(program,out):
    import itertools,random
    cpu=Cpu(program);vec,images=glyphs(cpu)
    old=json.loads((ROOT/'results/historical_renderer_v1/REVIEW.json').read_text())['glyph_transform']['decoded']
    assert [x['pixels'] for x in images]==[x['pixels'] for x in old]
    fixed=['','012345','01253450','5505','01234','555','05','450505','67895']
    rng=random.Random(2026102411)
    for _ in range(75):
        rows=[''.join(str(rng.randrange(5)) for _ in range(rng.randrange(9))) for _ in range(rng.randrange(1,7))]
        fixed.append('5'.join(rows)+'5')
    cases=[]
    for text in fixed:
        cpu.start=time.monotonic();got=parse(cpu,text,vec);w,h,cells=manual_layout(text)
        assert (got['width'],got['height'],got['cells'])==(w,h,cells),text
        assert got['raster']==manual_raster(w,h,cells,images),text
        cases.append({'input':text,'width':w,'height':h,'cells':len(cells),'raster_sha256':got['raster_sha256']})
    # The native unsigned division routine itself is interpreted; the divisor is
    # exactly seven, matching the executed Eye path, including 64-bit dividends.
    values=[0,1,6,7,8,48,49,50,2**32-1,2**32,2**64-1]+[rng.randrange(2**64) for _ in range(250)]
    d=Cpu(program)
    for n in values:
        d.invoke(0xc18570,args=[n&MASK,n>>32,7,0]);assert (d.r[2]<<32|d.r[0])==n//7
    # Flag/partial-register checks cover the operations used by the pixel loop.
    arithmetic_checks=0
    for bits in [8,16,32]:
        mask=(1<<bits)-1
        for x,y in itertools.product([0,1,2,(1<<(bits-1))-1,1<<(bits-1),mask],repeat=2):
            for sub in [False,True]:
                v=d.arithmetic(x,y,bits,sub);raw=x-y if sub else x+y
                assert v==raw&mask and d.flags['z']==(v==0) and d.flags['c']==(x<y if sub else raw>mask)
                sx,sy=signed(x,bits),signed(y,bits);expect=sx-sy if sub else sx+sy
                assert d.flags['o']==(not -(1<<(bits-1))<=expect<(1<<(bits-1)))
                arithmetic_checks+=1
    d.r[0]=0x12345678;d.set(operand('al'),0xab);assert d.r[0]==0x123456ab;d.set(operand('ah'),0xcd);assert d.r[0]==0x1234cdab
    # Exercise the blitter's alpha and bounds tests independently of Eye bitmaps.
    blit_checks=0
    for x,y in [(-2,-1),(-1,0),(0,0),(2,1),(4,3),(5,4)]:
        b=Cpu(program);src=b.alloc(32);dst=b.alloc(32);sp=b.alloc(4*6);dp=b.alloc(4*20)
        for a,w,h,p in [(src,3,2,sp),(dst,5,4,dp)]:b.write(a,w);b.write(a+4,h);b.write(a+24,p)
        pixels=[0xff010203,0x00112233,0x80030405,0,0xffffffff,0x01000000]
        for i,v in enumerate(pixels):b.write(sp+4*i,v)
        b.invoke(0x801fe0,ecx=dst,edx=src,args=[x&MASK,y&MASK]);expected=[0]*20
        for iy in range(2):
            for ix in range(3):
                v=pixels[3*iy+ix];dx,dy=x+ix,y+iy
                if v&0xff000000 and 0<=dx<5 and 0<=dy<4:expected[dy*5+dx]=v
        assert b.blob(dp,80)==struct.pack('<20I',*expected);blit_checks+=1
    packed_cases=['','05','015','012345','012345012345','012345012345015','0123450123450125','01234501234501235','012345'*4,'012345'*8]
    for text in packed_cases:
        # Independent forward construction of deliberately short packed arrays.
        pairs=[]
        for begin in range(0,len(text),10):
            n=0
            for ch in text[begin:begin+10]:n=7*n+int(ch)+1
            n*=7;pairs.append([n&MASK,n>>32])
        c=Cpu(program);table=c.alloc(8*len(pairs));c.r[5]=0x200fe000;c.r[4]=c.r[5]-256
        for i,(lo,hi) in enumerate(pairs):c.write(table+8*i,lo);c.write(table+8*i+4,hi)
        c.write(c.r[5]-0x58,table);c.write(c.r[5]-0x54,table+8*len(pairs));c.run(0x5a8baf)
        assert c.stream==text and c.image is not None
        base=c.cells[0]['glyph_ptr']-int(next(ch for ch in text if ch!='5'))*32 if c.cells else 0
        cells=[{'x':v['x'],'y':v['y'],'orientation':(v['glyph_ptr']-base)//32} for v in c.cells]
        w,h,expected=manual_layout(text);assert cells==expected
        assert c.image['raster']==manual_raster(w,h,cells,images)
    receipt={'status':'ARTIFICIAL_ARRAY_AND_NATIVE_ARITHMETIC_CONTROLS_PASS','seed':2026102411,'glyphs_match_prior_independent_bitmaps':5,'array_cases':len(cases),'array_cell_checks':sum(x['cells'] for x in cases),'whole_rasters_match_independent_compositor':len(cases),'packed_array_to_raster_cases':len(packed_cases),'packed_array_cases':packed_cases,'native_division_checks':len(values),'arithmetic_flag_checks':arithmetic_checks,'partial_register_checks':2,'independent_clipped_alpha_blits':blit_checks,'cases':cases,'notes':['Trailing ASCII5 controls sizing: unterminated final rows can clip. This is intentionally retained in malformed artificial cases.','Invalid non-5 characters choose glyph0 in the parser. All real stored digits are 0..5.','No language/key recovery and no original-key gate credit.']}
    out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(receipt,indent=2)+'\n');return receipt

def message_run(program,selector,out):
    cpu=Cpu(program);cpu.capture_pairs=True;cpu.invoke(0x5a7c20,ecx=1000,edx=(-2000)&MASK,args=[selector]);assert cpu.image is not None
    corpus=json.loads((ROOT/'data/derived/messages.json').read_text())['messages'];name,m=next((n,m) for n,m in corpus.items() if m['engine_id']==selector)
    ref=json.loads((ROOT/'results/game_assets.json').read_text())['binaries']['noita.exe']['eye_constants'][selector]
    assert cpu.pairs==ref['pairs'];assert cpu.stream==m['rendered_stream']
    start=cpu.cells[0]['glyph_ptr']-int(cpu.stream[0])*32
    cells=[{'x':c['x'],'y':c['y'],'orientation':(c['glyph_ptr']-start)//32} for c in cpu.cells]
    expected=[{'x':6*c['x2'],'y':6*c['row'],'orientation':c['orientation']} for c in m['glyphs']]
    assert cells==expected
    width,height=cpu.image['width'],cpu.image['height'];assert (width,height)==manual_layout(cpu.stream)[:2]
    # Every actual 11x7 glyph lies inside the allocated image, including ragged tails.
    assert all(0<=c['x'] and c['x']+11<=width and 0<=c['y'] and c['y']+7<=height for c in cells)
    prior_images=json.loads((ROOT/'results/historical_renderer_v1/REVIEW.json').read_text())['glyph_transform']['decoded']
    assert cpu.image['raster']==manual_raster(width,height,cells,prior_images)
    # Triangles are checked only as a repository readout of the resolved cells;
    # the native trace never creates triangle objects or numeric trigram values.
    lookup={(c['y']//6,(c['x']-6*((c['y']//6)%2))//12):c['orientation'] for c in cells}
    tri=[]
    for t in m['trigrams']:
        digits=[lookup[tuple(c)] for c in t['coordinates']];assert digits==t['digits'];tri.append(25*digits[0]+5*digits[1]+digits[2])
    assert tri==m['values']
    visits={hex(k):v for k,v in sorted(cpu.visits.items())};bulk={'message':name,'stream':cpu.stream,'pairs':cpu.pairs,'cells':cells,'instruction_visits':visits}
    out.parent.mkdir(parents=True,exist_ok=True);gen=out.parent/'generated';gen.mkdir(exist_ok=True);bp=gen/(name+'_cells.json');bp.write_text(json.dumps(bulk,indent=2)+'\n');rp=gen/(name+'_raster.bgra');rp.write_bytes(cpu.image['raster'])
    receipt={'status':'CPU_RENDER_MATCHES_RECONSTRUCTION','message':name,'selector':selector,'pair_count':len(cpu.pairs),'ordered_packed_pairs_match':True,'decoded_stream_match':True,'cells':len(cells),'rows':len(m['rows']),'row_lengths':[len(x) for x in m['rows']],'orientations_and_coordinates_match':True,'native_coordinate_formula':'top-left x=12*col+6*(row mod2), y=6*row; centre offset=(5,3)','repository_x2_scale':6,'width':width,'height':height,'all_actual_glyphs_unclipped':True,'independent_cpu_raster_match':True,'trigram_readout_matches':len(tri),'native_triangle_operation':False,'submission_world_coordinate_inputs':[cpu.image['world_x'],cpu.image['world_y']],'raster_sha256':sha(cpu.image['raster']),'raster_bytes':len(cpu.image['raster']),'cell_log_sha256':sha(bp.read_bytes()),'instruction_steps':cpu.count,'visited_instruction_addresses':len(cpu.visits),'models_used':dict(cpu.stub_counts),'elapsed_seconds':round(time.monotonic()-cpu.start,6),'unresolved_native_graphics':'UNKNOWN: 0x5a7480 cache/texture upload and virtual sprite/graphics methods are not emulated; no complete live on-screen or reachability claim.'}
    out.write_text(json.dumps(receipt,indent=2)+'\n');return receipt

def summarize(out):
    p=Program();rows=[json.loads((BASE/f'MESSAGE_{i}.json').read_text()) for i in range(9)];used=set()
    for row in rows:
     log=json.loads((BASE/'generated'/f"{row['message']}_cells.json").read_text());used.update(int(k,16) for k in log['instruction_visits'])
    result={'status':'ALL_NINE_CPU_RASTERS_AND_CELLS_MATCH_WITH_DECLARED_RUNTIME_MODELS','executable_sha256':EXE_SHA,'disassembler':{'path':'C:/Program Files/LLVM/bin/llvm-objdump.exe','version':'21.1.8','sha256':'a3be577fb4ce2267477af45614d011c4b12a1e968aee4c8651ea22a3dc55091a'},'message_count':9,'packed_pairs':sum(r['pair_count'] for r in rows),'cells':sum(r['cells'] for r in rows),'rows':sum(r['rows'] for r in rows),'repository_trigram_readouts':sum(r['trigram_readout_matches'] for r in rows),'instruction_steps':sum(r['instruction_steps'] for r in rows),'distinct_interpreted_instruction_addresses':len(used),'distinct_interpreted_instruction_bytes':sum(p.ins[v][0]-v for v in used),'all_actual_glyphs_unclipped':True,'loaded_disassembly_bindings':p.files,'imports':{hex(k):v for k,v in p.imports.items() if k in (0xcd2214,0xcd24ec,0xcd24f0,0xcd2500,0xcd2318,0xcd24fc)},'models':[{'address':'0x7a5a50','contract':'Grow qword-vector capacity; preserve existing 8-byte elements. Actual 0x792260 append is interpreted, including both low/high copies. Allocation size/capacity are abstracted.'},{'address':'0x7a59e0','contract':'Reserve five qwords; native 0x7921f0 initialization and encoded-word stores are interpreted. 0x7a59e0 source checks 5*8 allocation and vector fields.'},{'address':'0x7a7470','contract':'Allocate five 32-byte image objects. Native resize 0x7937f0 and zero-object constructor 0x84e660 are interpreted. Reserve/reallocate implementation was source-inspected for empty vector.'},{'address':'0x7fd7b0','contract':'Signed-int decimal formatting for only 0..5. Source calls imported MSVCP120 ostream insertion for int. Full locale/runtime implementation is not emulated.'},{'address':'0x437f70','contract':'Append full source string at offset0, requested length0xffffffff. MSVC small-string length/capacity/pointer convention is modelled.'},{'address':'0x79c1c0','contract':'Resize destination string to known length and fill0, before native reversal loop overwrites every byte.'},{'address':'0xc18b3e / 0xcd2318','contract':'Imported memset, verified thunk and PE import binding.'},{'address':'0xcd24ec / 0xcd24f0 / 0xcd2500','contract':'PE-bound malloc/free/operator delete, successful allocation only. No claim for out-of-memory/exception behavior.'},{'address':'0x5a7480','contract':'STOP after complete dimensions, raster bytes and world coordinates are known. No drawing behavior is assumed.'}],'unknown_native':[{'address':'0x43e500','scope':'Upstream terrain gate and whole-engine reachability; inherited UNKNOWN, not executed.'},{'address':'0xbc9a90','scope':'Coordinate-derived name/cache lookup in submission; may skip texture creation. UNKNOWN.'},{'address':'0xe52010 virtual +0x1c and graphics methods +0x68,+0x84,+0x74','scope':'Device lookup/texture creation/configuration/upload; raster pointer and dimensions at call sites known, implementations UNKNOWN.'},{'address':'0xbc9750 and sprite virtual methods +0x04,+0x08,+0x4c; manager virtual +0x20','scope':'Sprite construction, queried extents, position and registration. Entire on-screen placement/transform/camera/runtime visibility UNKNOWN.'}],'answers':{'c0':'No special CPU rendering operation; all three marker eyes are ordinary cells. This supplies no cipher semantics.','first_15_symbols':'No header-length branch. Literal0xf values are MSVC inline string capacity, not fifteen trigrams.','triangles':'No native triangle grouping or base-five trigram conversion. Native serialization is row-major with ASCII5 row breaks and alternating horizontal offset.','east_west':'Placement caller selects side using ID parity. No orientation flip/reversal in resolved rendering slice.','message_ID':'Selects constant list only; ID is not passed to parser or raster submission.','reading_order':'Stored digit order becomes left-to-right/top-to-bottom raster cells. No code evidence selects a cipher traversal or digit significance within repository triangles.'},'limits':'Conditional static equivalence at CPU cell/raster boundary under listed standard runtime contracts. It is not native whole-program execution, final GPU/on-screen equivalence, a verified decoder, or a proof of author intent.'}
    out.write_text(json.dumps(result,indent=2)+'\n');return result



def prepare():
    import subprocess
    tool=Path('C:/Program Files/LLVM/bin/llvm-objdump.exe')
    assert sha(tool.read_bytes())=='a3be577fb4ce2267477af45614d011c4b12a1e968aee4c8651ea22a3dc55091a'
    assert sha(EXE.read_bytes())==EXE_SHA
    windows=[('raster_submit',0x5a7480,0x5a7740),('image_blit',0x801fe0,0x802300),('qword_vector',0x7921f0,0x7922f0),('image_vector',0x7937f0,0x7938f0),('runtime_divide',0xc18570,0xc18680),('integer_string',0x7fd7b0,0x7fd880),('image_construct',0x84e660,0x84e740),('qword_reserve',0x7a59e0,0x7a5a50),('image_reserve',0x7a7470,0x7a74f0),('memset_thunk',0xc18b3e,0xc18b60),('image_reallocate',0x7c73e0,0x7c7560)]
    files=[]
    for name,start,stop in windows:
        assert time.time()<DEADLINE
        args=[str(tool),'--disassemble','--x86-asm-syntax=intel',f'--start-address={hex(start)}',f'--stop-address={hex(stop)}',EXE.relative_to(ROOT).as_posix()]
        p=subprocess.run(args,cwd=ROOT,capture_output=True,timeout=30,check=True)
        path=BASE/'generated'/(name+'.asm');path.parent.mkdir(parents=True,exist_ok=True)
        if path.exists():assert path.read_bytes()==p.stdout
        else:path.write_bytes(p.stdout)
        files.append({'path':str(path.relative_to(ROOT)).replace('\\','/'),'bytes':len(p.stdout),'sha256':sha(p.stdout),'command':args})
    return {'status':'BOUNDED_DISASSEMBLY_PREPARED_OR_REVERIFIED','windows':files}

def main():
    global DEADLINE
    ap=argparse.ArgumentParser();ap.add_argument('--message',type=int);ap.add_argument('--controls',action='store_true');ap.add_argument('--summary',action='store_true');ap.add_argument('--prepare',action='store_true');ap.add_argument('--receipt',type=Path,required=True);ap.add_argument('--deadline',type=float,default=DEADLINE);a=ap.parse_args();DEADLINE=a.deadline
    assert time.time()<DEADLINE;assert not a.receipt.exists(),'Refuse overwrite'
    a.receipt.parent.mkdir(parents=True,exist_ok=True)
    if a.prepare:
        result=prepare();a.receipt.write_text(json.dumps(result,indent=2)+'\n')
    elif a.summary:result=summarize(a.receipt)
    elif a.controls:result=check_controls(Program(),a.receipt)
    elif a.message is not None:result=message_run(Program(),a.message,a.receipt)
    else:raise ValueError('Choose controls or message')
    print(json.dumps({k:v for k,v in result.items() if k!='cases'}))

if __name__=='__main__':main()
