"""Compare standard puzzle-QR encodings and independently inspect its bit stream."""
from qr1382_common import *
check('stage1_begin')
import itertools,re
import numpy as np
import segno, qrcode
from qrcodegen import QrCode,QrSegment
from qrcode import constants as qc, util as qu, base as qb
from segno import encoder as se
im,mod=image(); margins=np.abs(2*np.load(BULK/'votes.npy').astype(int)-144)
levels={'L':qc.ERROR_CORRECT_L,'M':qc.ERROR_CORRECT_M,'Q':qc.ERROR_CORRECT_Q,'H':qc.ERROR_CORRECT_H}
# Both physical format copies, independently read in least-significant-bit order.
vpos=[(i,8) if i<6 else (i+1,8) if i<8 else (33-15+i,8) for i in range(15)]
hpos=[(8,33-i-1) if i<8 else (8,15-i) if i<9 else (8,15-i-1) for i in range(15)]
words=[sum(int(mod[r,c])<<i for i,(r,c) in enumerate(pos)) for pos in (vpos,hpos)]
formats=[(sum((word^qu.BCH_type_info((ec<<3)|mask)).bit_count() for word in words),lvl,mask) for lvl,ec in levels.items() for mask in range(8)]
bchdist,lvl,mask=min(formats); assert bchdist==0 and words[0]==words[1]
assert min(d for d,l,m in formats if (l,m)!=(lvl,mask))==14
assert segno.make(URL,version=4,error='L',micro=False,boost_error=False).mode=='byte'
trials=[]; best=None
alpha=set(b'0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ $%*+-./:')
for slash in (True,False):
    data=URL if slash else URL[:-1]
    runs=[(m.start(),m.end()) for m in re.finditer(rb'[0-9A-Z $%*+./:\-]+',data)]
    # Every choice of switching each maximal eligible run into alphanumeric mode.
    # No digits in this URL; whole-string alphanumeric is impossible. Gratuitous
    # splits inside byte runs are not alternative canonical mode selections.
    choices=[]
    for flags in itertools.product((False,True),repeat=len(runs)):
        segs=[]; cursor=0
        for (a,b),take in zip(runs,flags):
            if not take: continue
            if a>cursor: segs.append((data[cursor:a],'byte'))
            segs.append((data[a:b],'alphanumeric'));cursor=b
        if cursor<len(data): segs.append((data[cursor:],'byte'))
        choices.append((segs,'byte' if not any(flags) else 'mixed:'+''.join(str(int(f)) for f in flags)))
    for level in levels:
        for mask_id in range(8):
            for segs,mode in choices:
                try:
                    qr=qrcode.QRCode(version=4,error_correction=levels[level],border=0,mask_pattern=mask_id)
                    for segment,segment_mode in segs: qr.add_data(qu.QRData(segment,mode=qu.MODE_8BIT_BYTE if segment_mode=='byte' else qu.MODE_ALPHA_NUM),optimize=0)
                    qr.make(fit=False)
                except qrcode.exceptions.DataOverflowError:
                    trials.append({'slash':slash,'level':level,'mask':mask_id,'mode':mode,'status':'does_not_fit_v4'});continue
                m=np.array(qr.modules,dtype=bool);d=int(np.count_nonzero(m!=mod))
                trial={'slash':slash,'level':level,'mask':mask_id,'mode':mode,'distance':d};trials.append(trial)
                if best is None or d<best[0]: best=(d,trial,m)
independent_encoders=[]
for slash in (True,False):
    data=URL if slash else URL[:-1]
    for level in levels:
        for mask_id in range(8):
            qr=qrcode.QRCode(version=4,error_correction=levels[level],border=0,mask_pattern=mask_id)
            qr.add_data(qu.QRData(data,mode=qu.MODE_8BIT_BYTE),optimize=0)
            try:qr.make(fit=False)
            except qrcode.exceptions.DataOverflowError:continue
            nayuki=QrCode.encode_segments([QrSegment.make_bytes(data)],getattr(QrCode.Ecc,{'L':'LOW','M':'MEDIUM','Q':'QUARTILE','H':'HIGH'}[level]),minversion=4,maxversion=4,mask=mask_id,boostecl=False)
            mat=np.array([[nayuki.get_module(x,y) for x in range(33)] for y in range(33)])
            assert np.array_equal(mat,np.array(qr.modules))
            independent_encoders.append([slash,level,mask_id])
# Construct a function-pattern reservation map using independent qrcode routines.
q=qrcode.QRCode(version=4,error_correction=levels[lvl],border=0)
q.modules_count=33;q.modules=[[None]*33 for _ in range(33)]
q.setup_position_probe_pattern(0,0);q.setup_position_probe_pattern(26,0);q.setup_position_probe_pattern(0,26)
q.setup_position_adjust_pattern();q.setup_timing_pattern();q.setup_type_info(False,mask)
coords=[];up=True
for right in range(32,0,-2):
    if right<=6:right-=1
    for r in (range(32,-1,-1) if up else range(33)):
        for c in (right,right-1):
            if q.modules[r][c] is None:coords.append((r,c))
    up=not up
bits=[int(mod[r,c])^int(qu.mask_func(mask)(r,c)) for r,c in coords]
assert len(bits)==807
cw=[sum(bits[i+j]<<(7-j) for j in range(8)) for i in range(0,800,8)]
blocks=qb.rs_blocks(4,levels[lvl]); db=[[] for _ in blocks];eb=[[] for _ in blocks];idx=0
for j in range(max(b.data_count for b in blocks)):
    for i,b in enumerate(blocks):
        if j<b.data_count:db[i].append(cw[idx]);idx+=1
for j in range(max(b.total_count-b.data_count for b in blocks)):
    for i,b in enumerate(blocks):
        if j<b.total_count-b.data_count:eb[i].append(cw[idx]);idx+=1
# Direct GF(256), primitive polynomial 0x11d: all RS syndromes must vanish.
def mul(a,b):
    z=0
    while b:
        if b&1:z^=a
        a<<=1
        if a&256:a^=0x11d
        b>>=1
    return z
syndromes=[]
for data,ec in zip(db,eb):
    syn=[];root=1
    for j in range(len(ec)):
        v=0
        for byte in data+ec:v=mul(v,root)^byte
        syn.append(v);root=mul(root,2)
    syndromes.append(syn)
assert all(v==0 for row in syndromes for v in row)
data=list(itertools.chain.from_iterable(db));databits=[(x>>i)&1 for x in data for i in range(7,-1,-1)]
def num(a,b):return sum(v<<(b-a-1-j) for j,v in enumerate(databits[a:b]))
assert num(0,4)==4
n=num(4,12);payload=bytes(num(12+8*i,20+8*i) for i in range(n));assert payload==URL
end=12+8*n;term=databits[end:end+4];align=databits[end+4:((end+4+7)//8)*8];padstart=(end+4+7)//8
padding=data[padstart:];expected=[0xec if j%2==0 else 0x11 for j in range(len(padding))]
assert not any(term+align) and padding==expected
(d,trial,m)=best
diffs=[{'row':int(r),'col':int(c),'observed':int(mod[r,c]),'standard':int(m[r,c]),'vote_margins':{name:int(margins[i,r,c]) for i,name in enumerate(['combined','R','G','B'])}} for r,c in np.argwhere(mod!=m)]
assert set(map(tuple,np.argwhere(mod!=m)))==set(coords[800:])
receipt={'format_copies_hex':[hex(w) for w in words],'format_bch_distance':bchdist,'format_level':lvl,'format_mask':mask,'best':trial,'hamming_distance':d,'differing_modules':diffs,'independent_encoder_agreement_cases':len(independent_encoders),'standard_encoders':['qrcode 8.2','qrcodegen 1.8.0'],'global_minimum_proof':{'different_format_at_least_modules':14,'same_format_different_RS_stream_at_least_codeword_bits':21,'same_format_remainder_difference_bits':7,'conclusion':'Other format is >=14 away; another L/3 codeword stream is >=21+7=28 away. This proves 7 is the global minimum even for unenumerated gratuitous segment splits.'},'trials':len(trials),'feasible':sum('distance'in t for t in trials),'mode_scope':'Byte mode plus every subset of maximal alphanumeric-eligible runs; automatic segmentation is byte; no numeric characters. Noncanonical gratuitous splits within byte runs not enumerated.','url_length':n,'codewords_hex':bytes(cw).hex(),'data_codewords_hex':bytes(data).hex(),'padding_hex':bytes(padding).hex(),'padding_standard':padding==expected,'remainder_standard':not any(bits[800:]),'terminator_bits':term,'alignment_bits':align,'remainder_bits':bits[800:],'rs_blocks':[{'data':b.data_count,'total':b.total_count} for b in blocks],'rs_syndromes':syndromes,'payload':payload.decode(),'extra_payload':None,'conclusion':'Identical to a standard encoding' if d==0 else 'Nonstandard modules'}
dump('stage1.json',receipt);dump('encoding_trials.json',trials)
print(json.dumps(receipt,indent=2));check('stage1_complete')
