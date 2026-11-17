"""Static 34-orb puzzle-image helpers; never execute a game file."""
import os
for _v in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[_v] = '1'
import datetime, hashlib, json, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
BULK = Path(os.environ.get('QR1382_BULK',str(ROOT / 'generated/qr1382')))
OUT = Path(os.environ.get('QR1382_OUT',str(ROOT / 'results/qrorb_1382_20261117')))
EXE = Path.home() / 'noita_game/current/noita.exe'
URL = b'https://noitagame.com/for_the_seekers_of_truest_of_knowledge/'
START = os.environ.get('QR1382_REPLAY_START','2026-11-17T18:08:36+00:00')
EXPECTED = '808d2a0ab51ea0b46e9ad2aeb3327a4b0ce3feae04f32ba26326bf585b5779bd'
BULK.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)
def sha(b): return hashlib.sha256(b).hexdigest()
def dump(name, obj):
    (OUT / name).write_text(json.dumps(obj, indent=2, sort_keys=True) + '\n')
def check(stage):
    now = datetime.datetime.now(datetime.timezone.utc)
    elapsed = (now-datetime.datetime.fromisoformat(START)).total_seconds()
    print(json.dumps({'stage':stage,'utc':now.isoformat(),'conservative_elapsed_s':elapsed}),flush=True)
    assert elapsed < 10800, 'Three-hour task cap'
    p = OUT/('checkpoints_replay.json' if 'QR1382_REPLAY_START' in os.environ else 'checkpoints.json')
    a = json.loads(p.read_text()) if p.exists() else []
    a.append({'stage':stage,'utc':now.isoformat(),'elapsed_s':elapsed})
    p.write_text(json.dumps(a,indent=2)+'\n')
def image():
    import numpy as np
    return np.load(BULK/'decoded.npy'), np.load(BULK/'modules.npy')
class StaticPE:
    def __init__(self, path=EXE):
        import pefile, capstone
        self.path=Path(path); self.data=self.path.read_bytes()
        self.pe=pefile.PE(data=self.data,fast_load=True)
        self.base=self.pe.OPTIONAL_HEADER.ImageBase
        self.md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
        self.md.detail=True
        self.text=next(s for s in self.pe.sections if s.Name.rstrip(b'\0')==b'.text')
    def off(self,va):
        rva=va-self.base
        for section in self.pe.sections:
            delta=rva-section.VirtualAddress
            if 0<=delta<max(section.Misc_VirtualSize,section.SizeOfRawData):
                if delta>=section.SizeOfRawData:
                    raise ValueError(f'{va:#x} is zero-initialized virtual memory, not file bytes')
                return section.PointerToRawData+delta
        raise ValueError(f'{va:#x} is outside the PE sections')
    def va(self,off): return self.base+self.pe.get_rva_from_offset(off)
    def dis(self,va,size):
        o=self.off(va)
        return list(self.md.disasm(self.data[o:o+size],va))
    def line(self,i): return f'{i.address:08x} {i.bytes.hex():24} {i.mnemonic:8} {i.op_str}'.rstrip()
    def refs(self,va):
        import struct,re
        raw=self.text.PointerToRawData
        text=self.data[raw:raw+self.text.SizeOfRawData]
        return [self.va(raw+m.start()) for m in re.finditer(re.escape(struct.pack('<I',va)),text)]
    def calls(self,va):
        import struct
        raw=self.text.PointerToRawData
        text=self.data[raw:raw+self.text.SizeOfRawData]
        ret=[]; start=0
        while True:
            o=text.find(b'\xe8',start)
            if o<0 or o+5>len(text): break
            src=self.va(raw+o)
            if src+5+struct.unpack_from('<i',text,o+1)[0]==va: ret.append(src)
            start=o+1
        return ret
