"""Re-extract the puzzle QR, deriving its pixel transform from static loader bytes."""
from qr1382_common import *
check('stage0_begin')
import struct
import numpy as np
from PIL import Image
import capstone,segno,zxingcpp
p=StaticPE()
assert sha(p.data)==EXPECTED
(BULK/'noita.exe').write_bytes(p.data)
loader=p.dis(0x811975,0xf7)
(OUT/'loader_disassembly.txt').write_text('\n'.join(p.line(i) for i in loader)+'\n')
xors=[i for i in loader if i.mnemonic=='xor' and len(i.operands)==2 and i.operands[1].type==capstone.x86.X86_OP_IMM]
assert len(xors)==1
key=xors[0].operands[1].imm & 0xffffffff
# Derive the input pointer, dimensions and iteration count independently of old scripts.
assert any(i.mnemonic=='cmp' and i.op_str=='edx, 0xd5e40' for i in loader)
assert 0xd5e40 == 468*468*4
assert sum(i.mnemonic=='mov' and i.op_str.endswith(', 0x1d4') for i in loader)==2
source=[i.operands[1].mem.disp for i in loader if i.mnemonic=='mov' and i.op_str.startswith('ecx, dword ptr [edx +')]
assert p.data[p.off(0x1054400):p.off(0x1054400)+16] == struct.pack('<I',key)*4
assert len(source)==1
blob_off=p.off(source[0]); assert blob_off==11567056
raw=np.frombuffer(p.data[blob_off:blob_off+468*468*4],dtype='<u4').copy()
decoded=(raw ^ key).view(np.uint8).reshape(468,468,4)
np.save(BULK/'decoded.npy',decoded)
assert np.unique(decoded[:,:,3]).tolist()==[255]
# Majority votes of individual pixels, no old colour-difference heuristic.
thresholds=[decoded[:,:,:3].astype(np.int16).sum(2)<3*128]
thresholds += [decoded[:,:,k]<128 for k in range(3)]
votes=[]
for threshold in thresholds:
    votes.append(threshold[36:432,36:432].reshape(33,12,33,12).sum((1,3)))
mods=[v>72 for v in votes]
assert all(np.array_equal(mods[0],m) for m in mods[1:]), 'Independent colour extraction disagrees'
mod=mods[0]; np.save(BULK/'modules.npy',mod)
np.save(BULK/'votes.npy',np.array(votes))
(OUT/'modules.txt').write_text('\n'.join(''.join('1' if v else '0' for v in row) for row in mod)+'\n')
(OUT/'vote_margins.json').write_text(json.dumps({
    name:(np.abs(2*v.astype(int)-144)).tolist() for name,v in zip(['combined','R','G','B'],votes)},separators=(',',':'))+'\n')
def render(m): return np.kron(np.pad(np.where(m,0,255).astype(np.uint8),4,constant_values=255),np.ones((8,8),np.uint8))
qr=render(mod); Image.fromarray(qr).save(OUT/'modules.png')
hit=zxingcpp.read_barcode(qr)
assert hit is not None and hit.bytes==URL, repr(hit)
probe=b'QRORB1382 independent encoder decoder roundtrip'
q=segno.make(probe,version=4,error='L',mode='byte',micro=False,boost_error=False)
roundtrip=zxingcpp.read_barcode(render(np.array(q.matrix,dtype=bool)))
assert roundtrip and roundtrip.bytes==probe
# Second extraction: reopen source; parse each pixel independently with struct.
data2=EXE.read_bytes(); assert sha(data2)==EXPECTED
second=np.array([struct.unpack_from('<I',data2,o)[0]^key for o in range(blob_off,blob_off+468*468*4,4)],dtype='<u4').view(np.uint8).reshape(468,468,4)
assert np.array_equal(second,decoded)
receipt={'verdict':'PASS','exe_sha256':sha(p.data),'blob_offset':blob_off,'blob_sha256':sha(p.data[blob_off:blob_off+468*468*4]),'decoded_sha256':sha(decoded.tobytes()),'dimensions':[468,468,4],'xor_instruction':p.line(xors[0]),'xor_key':hex(key),'source_va':hex(source[0]),'decoder':'zxing-cpp','encoder':'segno','decoded_url':hit.bytes.decode(),'error_level_decoder':hit.ec_level,'roundtrip':True,'second_extraction_equal':True,'per_channel_modules_equal':True,'vote_margin_definition':'absolute dark votes minus light votes, out of 144 pixels; tie forbidden','margins':{name:{'minimum':int(np.abs(2*v.astype(int)-144).min()),'median':float(np.median(np.abs(2*v.astype(int)-144))),'max':int(np.abs(2*v.astype(int)-144).max())} for name,v in zip(['combined','R','G','B'],votes)}}
dump('stage0.json',receipt); print(json.dumps(receipt,indent=2))
check('stage0_complete')
