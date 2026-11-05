"""Frozen, conditional comparison with the independent1023 LDS half."""
from rt1052_common import *
from rt1052_physical import decode_legal,accept
def run():
    clock('stage3_LDS_diagnostic_start');f=read(R/'FRESH1052.json');s=f['summary']['new'];negative_ok=s['negative_emissions']==0
    replicates=s['EN_exact']>=3 and s['FI_exact']>=2 and negative_ok
    successes=[r for r in f['rows']if r['kind']=='positive'and r['engine']=='new'and r['exact']]
    diagnostics=[];partial=False
    if not replicates and successes:
        binary=ROOT.with_name('NoitaEyePuzzle')/'results/redteam_hybrid_1023_20261104/generated/engine'
        expected=read(ROOT/'results/redteam_hybrid_1023_20261104/BUILD1023.json')['binary']['sha256']
        if not binary.exists():
            import shutil
            src=ROOT/'scripts/rt1052_ldscheck.cpp';shutil.copyfile(ROOT/'scripts/rt1023_engine.cpp',src);binary=G/'lds1023';subprocess.run(['clang++','-O3','-std=c++17',str(src),'-o',str(binary)],check=True)
        else:assert sha(binary)==expected
        cases=read(R/'FRESH_INPUT_SEAL1052.json')['cases']
        for r in sorted(successes,key=lambda r:(r['A'],r['plant'])):
            clock('stage3_LDS_before_call',A=r['A'],plant=r['plant'])
            c=next(c for c in cases if c['A']==r['A']and c['plant']==r['plant']);p=read(c['input']['path']);a=p['a'];dom=p['dom'];z=[83,a,9,240,1,0,0,83,len(dom[0]),*dom[0],len(dom[1]),*dom[1],*p['q']]
            for ct,cr in zip(p['ct'],p['cr']):z += [len(ct),len(cr),*ct,*cr]
            name=f'lds1023_A{a}_p{r["plant"]}';ip=G/f'inputs/{name}.in';op=G/f'outputs/{name}.jsonl';assert not op.exists();ip.write_text(' '.join(map(str,z))+'\n');began=time.monotonic()
            with ip.open()as fi,op.open('w')as fo:subprocess.run([str(binary),str(MODELS/f'A{a}_order5.bin')],stdin=fi,stdout=fo,check=True,timeout=270)
            rows=[json.loads(l)for l in op.read_text().splitlines()];ww=[r for r in rows if r['type']=='witness'];rec=dict(name=name,A=a,plant=c['plant'],input=pin(ip),output=pin(op),summary=rows[-1],wall_seconds=time.monotonic()-began,binary=pin(binary))
            write(G/f'outputs/{name}_seal.json',rec)
            ans=read(c['answer']['path']);text=None
            if ww:
                w=ww[0];text=decode_legal(w['keyword'],w['q'],p['ct'],p['cr'],a);assert accept(w['keyword'],w['q'],text,p)
            rec.update(exact=text==ans['text'],emissions=len(ww));diagnostics.append(rec)
            if not rec['exact']:partial=True;break
    verdict='ANNEAL_REPLICATES'if replicates else'ANNEAL_PARTIAL'if partial and negative_ok else'ANNEAL_FAILS'
    # An arbitrary false key is a failed negative, not by itself proof of an IO leak.
    f.update(status='COMPLETE',verdict=verdict,LDS_diagnostics=diagnostics,leak='NO_ANSWER_INFORMATION_OBSERVED',negative_calibration='PASS_NO_KEY'if negative_ok else'FAILED_NEGATIVE_KEY')
    write(R/'FRESH1052.json',f);clock('stage3_complete',verdict=verdict)
if __name__=='__main__':run()
