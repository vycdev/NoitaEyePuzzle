"""Run frozen pure/native controls and record probability derivation metadata."""
from datetime import datetime,timezone
import hashlib,importlib.util,json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 design=subprocess.run([sys.executable,str(ROOT/'results/contextual_lexical_design_v1/score.py')],capture_output=True,timeout=30,cwd=ROOT);assert design.returncode==0
 native=subprocess.run([sys.executable,str(OUT/'native_controls.py')],capture_output=True,timeout=40,cwd=ROOT);assert native.returncode==0
 real=subprocess.run([sys.executable,str(OUT/'contextual_model.py'),'--control'],capture_output=True,timeout=40,cwd=ROOT);assert real.returncode==0
 spec=importlib.util.spec_from_file_location('contextual_model',OUT/'contextual_model.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
 recovered={lang:mod.load_context_model(lang)[1] for lang in ('en','fi')}
 pins={p.relative_to(ROOT).as_posix():sha(p) for p in [Path(__file__),OUT/'native_controls.py',OUT/'contextual_model.py',OUT/'contextual_refiner.cpp',
  ROOT/'results/contextual_lexical_trial_v1/contextual_refiner.exe',ROOT/'results/contextual_lexical_design_v1/score.py']}
 result={'status':'PASS','utc':datetime.now(timezone.utc).isoformat(),'source_pins':pins,
  'design_toy_controls':json.loads(design.stdout),'native_python_controls':json.loads(native.stdout.decode('mbcs')),
  'real_model_smoke_control':real.stdout.decode().strip(),'recovered_word_branch':recovered,
  'normalizer':'The contextual raw score uses D[n]; the erratum confirms old renewal Z_n remains valid and fixed-length comparisons are unaffected when omitted.'}
 with (OUT/'CONTROLS.json').open('x',encoding='utf-8',newline='\n') as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write('\n')
 print(json.dumps({'status':'PASS','word_mass_EN':recovered['en']['recovered_word_mass'],'word_mass_FI':recovered['fi']['recovered_word_mass'],
  'native_python_max_abs_error':result['native_python_controls']['max_abs_error']}))
if __name__=='__main__':main()
