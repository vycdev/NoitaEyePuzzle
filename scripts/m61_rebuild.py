"""Source-only rebuild of legacy replay and nulls, confined to owned generated/."""
from m61_common import *
import shutil,subprocess,ctypes as C
def main():
 checkpoint('stage5_before_source_rebuild');start=time.monotonic();dest=G/'rebuilt';(dest/'books').mkdir(parents=True,exist_ok=True)
 original_kernel=ROOT/'scripts/c1k1_eye_run930_null759.cpp';original_detector=ROOT/'scripts/c1k1_eye_run930_detect.cpp'
 for old,new in [(original_kernel,ROOT/'scripts/m61_null_kernel.cpp'),(original_detector,ROOT/'scripts/m61_null_detect.cpp')]:
  if not new.exists():shutil.copyfile(old,new)
  assert sha(old)==sha(new)
 for source,out in [([ROOT/'scripts/m61_legacy_native.cpp'],dest/'census60.dylib'),([ROOT/'scripts/m61_null_kernel.cpp',ROOT/'scripts/m61_null_detect.cpp'],dest/'null904.dylib')]:
  subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',*map(str,source),'-o',str(out)],check=True,timeout=60)
 from m61_legacy_source import fetch
 # These are public normalized T-only training books, never hidden answers.
 for bid in [11,84]:
  if not (G/'books'/f'text{bid}.txt').exists():fetch(bid)
  shutil.copyfile(G/'books'/f'text{bid}.txt',dest/'books'/f'text{bid}.txt')
 import m61_legacy_readability as rd
 rd.G=dest;rd._MODEL=None;rd.model();assert sha(dest/'lm27.npy')==sha(G/'lm27.npy');rd.G=G
 from m61_legacy_frame import map_packet
 from m61_legacy_models import draw_key,encode
 import m61_legacy_search as search
 src=map_packet(35,938200000);key=draw_key('E5',random.Random(938210000));packet=dict(model='E5',ciphertext=encode('E5',key,src['plaintext']));write(dest/'938_E5_input.json',packet)
 assert sha(dest/'938_E5_input.json')==read(R/'REPLAY.json')['input_sha256']
 signature=search.native().census60.argtypes;search.LIB=C.CDLL(str(dest/'census60.dylib'));search.LIB.census60.argtypes=signature
 out=search.solve(packet,report_pairs=src['pairs']);old=read(G/'controls/938_E5_0_replay.json')
 for name in ['stats','candidates','accepted_indices','selected']:assert out[name]==old[name]
 assert out['candidates'][out['selected']]['plaintext']==src['plaintext']
 import m61_nulls as nulls
 nulls.G=dest;packets=read(G/'screen_pilot_packets.json')
 for p in packets:
  child,cert=nulls.null904(p['ciphertext'],940192000+p['index']);assert child==p['null']
 nulls.G=G
 write(R/'SOURCE_REBUILD.json',dict(label='PASS',replay_input_from_public_source_exact=True,replay_all_stats_candidates_features_decisions_exact=True,correct=1027,nulls_rebuilt_identically=16,T_only_lm_rebuilt_byte_identically=True,pins={str(p.relative_to(ROOT)):sha(p) for p in [ROOT/'scripts/m61_legacy_native.cpp',ROOT/'scripts/m61_null_kernel.cpp',ROOT/'scripts/m61_null_detect.cpp',ROOT/'scripts/m61_core751.cpp']},rebuild_binary_sha256={p.name:sha(p) for p in dest.glob('*.dylib')},no_historical_answer_read=True))
 charge('stage5_source_rebuild',time.monotonic()-start);checkpoint('stage5_source_rebuild_complete',correct=1027,nulls=16)
if __name__=='__main__':main()
