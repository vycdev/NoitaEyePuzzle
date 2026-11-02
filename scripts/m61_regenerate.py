"""Timeless source-only reproduction; writes only owned ignored generated/."""
from m61_common import *
import shutil,subprocess
def main():
 started=time.monotonic();dest=G/'regenerated';(dest/'books').mkdir(parents=True,exist_ok=True)
 import m61_legacy_source as source
 source.G=dest;source.BOOKS.clear()
 books=[11,84,35,46,74,76,1661]
 for bid in books:
  old=G/'books'/f'text{bid}.txt'
  if old.exists():shutil.copyfile(old,dest/'books'/old.name)
  else:source.fetch(bid)
 for row in read(R/'DIAGNOSIS_SOURCES.json')['rows']:assert sha(dest/'books'/f"text{row['book']}.txt")==row['normalized_sha256']
 training=read(ROOT/'results/marathon60_20261102/EYE_PACKAGE_FREEZE.json')['training_texts']
 for bid,h in training.items():assert sha(dest/'books'/f'text{bid}.txt')==h
 builds=[(['m61_core751.cpp'],'core751.dylib'),(['m61_legacy_native.cpp'],'census60.dylib'),(['m61_null_kernel.cpp','m61_null_detect.cpp'],'null904.dylib')]
 for sources,name in builds:subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',*[str(ROOT/'scripts'/s) for s in sources],'-o',str(dest/name)],check=True,timeout=60)
 import m61_legacy_readability as rd
 rd.G=dest;rd._MODEL=None;rd.model();assert sha(dest/'lm27.npy')==read(ROOT/'results/marathon60_20261102/EYE_PACKAGE_FREEZE.json')['lm_sha256']
 import m61_legacy_search as search
 import m61_legacy_models as old
 import m61_card as counter
 import m61_nulls as nulls
 from m61_legacy_frame import map_packet
 search.G=dest;search.LIB=None;counter.G=dest;counter.LIB=None;nulls.G=dest
 src=map_packet(35,938200000);key=old.draw_key('E5',random.Random(938210000));packet=dict(model='E5',ciphertext=old.encode('E5',key,src['plaintext']));write(dest/'938_E5_input.json',packet);assert sha(dest/'938_E5_input.json')==read(R/'REPLAY.json')['input_sha256']
 out=search.solve(packet,report_pairs=src['pairs']);science={k:out[k] for k in ['stats','candidates','accepted_indices','selected']};assert digest(science)==read(R/'REPLAY_EXPECTED.json')['scientific_output_sha256'];assert out['candidates'][out['selected']]['plaintext']==src['plaintext']
 checks=0
 for mi,m in enumerate(['E1','E5','E2','N3']):
  expected=read(R/'DIAGNOSIS.json')['models'][mi]
  for i in range(16):
   src=map_packet([46,74,76,1661][i%4],940000000+i);key=old.draw_key(m,random.Random(940010000+100*mi+i));ct=old.encode(m,key,src['plaintext']);c,H=counter.card(ct);wanted=expected['rows'][i];assert digest(ct)==wanted['ciphertext_sha256'] and digest(src['plaintext'])==wanted['source_sha256']
   for k in list(counter.FLOORS)+['triangle_failures','doubles','labels']:assert c[k]==wanted[k],(m,i,k)
   checks+=1
 from m61_screen import quotient_source
 import m61_models as new
 certs=read(R/'SCREEN_PILOT_NULL_CERTIFICATES.json')['rows'];rows=read(R/'SCREEN_PILOT.json')['rows'];paired=0
 for i in range(16):
  pt,_=quotient_source(940190000+i);ct=new.encode('A4',[7,11,17,29],pt);child,cert=nulls.null904(ct,940192000+i);assert child is not None;assert digest(ct)==certs[i]['parent_sha256'] and digest(child)==certs[i]['null_sha256']
  for arm,values in [('positive',ct),('null',child)]:
   c,H=counter.card(values)
   for k in list(counter.FLOORS)+['triangle_failures','doubles','labels']:assert c[k]==rows[i][arm][k],(i,arm,k)
   paired+=1
 result=dict(label='PASS',exact_replay_scientific_output=True,correct_replay=1027,diagnosis_packets_identical=checks,pilot_original_null_packets_identical=paired,gate_calls=0,eye_reads=0,no_historical_answer_files=True,seconds=time.monotonic()-started)
 write(dest/'REGENERATION.json',result);print(canon(result))
if __name__=='__main__':main()
