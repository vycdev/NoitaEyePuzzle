from alph969_common import *
def main():
 old=read(ROOT/'results/alphabet_967_20261103/PINS.json');checks={p:sha(ROOT/p)==h for p,h in old['files'].items()};assert all(checks.values()),checks
 paths=['scripts/efrt959_frame.py','scripts/efrt959_nulls.py','results/eye_framing_redteam_959_20261103/FRAMING_RESULT.json','scripts/alph967_short.cpp','scripts/alph967_shortnative.py','scripts/alph967_shortref.py','scripts/alph967_nulls.py','scripts/alph967_nullcheck.py','scripts/alph967_null_kernel.cpp','scripts/alph967_null_detect.cpp','scripts/m62_native.cpp','scripts/m62_models.py','scripts/m62a30954_models.py','results/alphabet_967_20261103/SHORT_COST.json','results/alphabet_967_20261103/MISMATCH_FRESH_FREEZE.json']
 # Exact existing framing certificate path is discovered within the named959 catalogue only.
 if not (ROOT/paths[2]).exists():
  found=list((ROOT/'results').glob('*959*/FRAMING_RESULT.json'));assert len(found)==1,found;paths[2]=str(found[0].relative_to(ROOT))
 assert read(ROOT/paths[2])['label']=='FRAMING_SOUND'
 drafts=list((ROOT/'results/alphabet_967_20261103').glob('REQUEST_DRAFT_*.json'));assert len(drafts)==18
 slot=subprocess.check_output(['/Users/vycdev/eyeloop/longjob_runner.sh','status'],text=True).strip();tail=subprocess.check_output(['tail','-n','6','/Users/vycdev/eyeloop/longjob/job.log'],text=True)
 assert 'running'in slot,'TERMINAL_SLOT_REQUIRES_COLLECTION'
 write(R/'PINS.json',dict(label='CONTROLS_PASS',prior_pin_checks=checks,files={p:sha(ROOT/p)for p in paths},drafts={str(p.relative_to(ROOT)):sha(p)for p in drafts},packet_sha256=old['packet_sha256'],packet_content_accessed=False,slot=slot,log_tail=tail,stage0b='NOT_APPLICABLE_RUNNING',one_numerical_worker=True,alphabet_note='A30P preserves step967 exact definition: a-z, space, period, comma, apostrophe. It is not literally no-space.'))
 for suffix in ['short.cpp','shortnative.py','shortref.py','nulls.py','nullcheck.py','null_kernel.cpp','null_detect.cpp']:
  s=(ROOT/f'scripts/alph967_{suffix}').read_text().replace('alph967_common','alph969_common').replace('short967.dylib','short969.dylib').replace('null967.dylib','null969.dylib');(ROOT/f'scripts/alph969_{suffix}').write_text(s)
 # Keep an independently compiled, unmodified full-leaf implementation for zero-preimage checks.
 s=(ROOT/'scripts/alph969_short.cpp').read_text();(ROOT/'scripts/alph969_verifyshort.cpp').write_text(s)
 for src,out,flags in [('short.cpp','short969.dylib',[]),('verifyshort.cpp','shortverify969.dylib',['-DMODE942=0'])]:
  subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',*flags,f'scripts/alph969_{src}','-o',str(G/out)],check=True)
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib','scripts/alph969_null_kernel.cpp','scripts/alph969_null_detect.cpp','-o',str(G/'null969.dylib')],check=True)
 clock('stage0_pins_checkpoint',slot=slot)
if __name__=='__main__':stage('stage0',main)
