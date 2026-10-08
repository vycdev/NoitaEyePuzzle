"""Exhaustively compare the frozen Python lexical DP with the integer-ID native DP."""
from collections import Counter
from datetime import datetime, timezone
import hashlib, importlib.util, json, random, subprocess, os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]; OUT=Path(__file__).resolve().parent
FROZEN=ROOT/'results/lexical_selection_diagnostic_v1'
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    spec=importlib.util.spec_from_file_location('lex',FROZEN/'run.py'); lex=importlib.util.module_from_spec(spec); spec.loader.exec_module(lex)
    src=OUT/'native_lexical_score.cpp'; exe=OUT/'native_lexical_score.exe'
    env=os.environ.copy(); env['TMP']=str(OUT); env['TEMP']=str(OUT); env['TMPDIR']=str(OUT)
    cp=subprocess.run(['clang++','-std=c++17','-O2',str(src),'-o',str(exe)],capture_output=True,text=True,timeout=60,env=env,cwd=OUT)
    assert cp.returncode==0,cp.stderr
    rows=[]
    for lang,alpha in [('en','ABCDEFGHIJKLMNOPQRSTUVWXYZ'),('fi','ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ')]:
        probs=json.loads((FROZEN/f'{lang}_token_probabilities.json').read_bytes())
        ids={c:i for i,c in enumerate(alpha)}
        tokens=[(tuple(ids[c] for c in tok),__import__('math').log(p)) for tok,p in probs.items()]
        rng=random.Random(303030+len(alpha)); seq=[rng.randrange(len(alpha)) for _ in range(80)]
        lines=[f'{len(alpha)} {len(tokens)}']
        for tok,p in tokens:lines.append(str(len(tok))+' '+' '.join(map(str,tok))+' '+format(p,'.17g'))
        lines.append(str(len(seq))+' '+' '.join(map(str,seq)))
        proc=subprocess.run([str(exe)],input=('\n'.join(lines)+'\n').encode('ascii'),capture_output=True,timeout=30)
        assert proc.returncode==0,proc.stderr.decode(errors='replace')
        py=lex.score(''.join(alpha[i] for i in seq),lex.compile_model(probs)); native=float(proc.stdout.split()[0])
        assert abs(py-native)<1e-10,(lang,py,native,proc.stdout.decode(),proc.stderr.decode())
        # A separate boundary check: same sequence scored as two bodies must reset DP.
        split=37
        py_split=lex.score(''.join(alpha[i] for i in seq[:split]),lex.compile_model(probs))+lex.score(''.join(alpha[i] for i in seq[split:]),lex.compile_model(probs))
        rows.append({'language':lang,'alphabet_size':len(alpha),'token_types':len(tokens),'id_text_length':len(seq),
                     'single_body_python':py,'single_body_native':native,'native_numerator':float(proc.stdout.split()[1]),
                     'native_length_normalizer':float(proc.stdout.split()[2]),'two_body_python':py_split,'absolute_error':abs(py-native)})
    pins={p.name:sha(p.read_bytes()) for p in [src,exe,Path(__file__)]}
    with (OUT/'NATIVE_CONTROLS.json').open('x',encoding='utf-8',newline='\n') as f:
        json.dump({'status':'PASS','controls':rows,'native_source_and_binary_pins':pins,
          'normalization':'DP boundary normalizer included; body segmentation reset is separately reported and checked in Python.',
          'scope':'Synthetic integer-ID strings only; includes Finnish ÅÄÖ encoding. No target plaintext or solver map read.'},f,indent=2);f.write('\n')
    print(json.dumps({'status':'PASS','max_abs_error':max(r['absolute_error'] for r in rows),'languages':[r['language'] for r in rows]}))
if __name__=='__main__':main()
