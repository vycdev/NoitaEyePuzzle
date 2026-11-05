from gp1040_sources import *
from gp1040_plants import pool
import numpy as np
def enc(s,a):return ''.join(chr(97+ABC[a].index(c))for c in s)
def main():
    clock('stage1_prior_build_start');books=read(R/'RESERVATIONS1040.json')['books']
    subprocess.run(['clang++','-std=c++17','-O3',str(ROOT/'scripts/gp1040_model.cpp'),'-o',str(G/'models/model_tool')],check=True)
    report=[];models=[]
    for a in [27,30]:
        clock('before_alphabet_prior',A=a)
        train=[b for b in books if b['A']==a and b['role']=='prior_train'];held=[b for b in books if b['A']==a and b['role']=='prior_heldout']
        lines=[];counts={}
        for b in train:
            segs=pool([b],a);random.Random(1040100000+b['book']).shuffle(segs)
            # Equal per-book caps keep one large author from dominating.
            chosen=segs[:min(2000,len(segs))];counts[b['book']]=len(chosen)
            lines.extend(enc(s['text'][:160],a)for s in chosen)
        tp=G/f'models/A{a}_train_v2.txt';tp.write_text('\n'.join(lines)+'\n');mp=G/f'models/A{a}_prior_v2.bin'
        with tp.open()as f:
            z=subprocess.check_output([str(G/'models/model_tool'),'train',str(a),str(mp)],stdin=f,text=True,timeout=600)
        print('model',a,z.strip(),flush=True);models.append(dict(A=a,model=pin(mp),training_book_counts=counts,training=pin(tp),build=json.loads(z)))
        lines=[];bybook=[]
        for b in held:
            segs=read(b['sentence_only_segments']['path']);random.Random(1040200000+b['book']).shuffle(segs)
            selected=segs[:min(1000,len(segs))];lines.extend(enc(s['text'][:32],a)for s in selected);bybook.append(dict(book=b['book'],starts=len(selected)))
        hp=G/f'models/A{a}_heldout_v2.txt';hp.write_text('\n'.join(lines)+'\n')
        with hp.open()as f:out=subprocess.check_output([str(G/'models/model_tool'),'eval',str(mp)],stdin=f,text=True,timeout=300)
        (G/f'models/A{a}_heldout_scores_v2.jsonl').write_text(out);loss=np.array([json.loads(s)for s in out.splitlines()])
        baseline=np.memmap(H13/f'generated/models/A{a}_order5.bin',dtype=np.float32,mode='r');offset={n:sum(a**j for j in range(1,n))for n in range(1,6)};base=[]
        for line in lines:
            row=[]
            for i,c in enumerate(line):
                n=min(5,i+1);idx=0
                for x in line[i-n+1:i+1]:idx=idx*a+ord(x)-97
                row.append(-float(baseline[offset[n]+idx])/math.log(2))
            base.append(row)
        base=np.array(base);per=[]
        for n in range(1,33):per.append(dict(first_characters=n,order5_bits=float(base[:,:n].mean()),P_LONG_bits=float(loss[:,:n,0].mean()),P_WORD_bits=float(loss[:,:n,1].mean())))
        row=per[11];selected=min(['P_LONG','P_WORD'],key=lambda k:row[k+'_bits']);gain=row['order5_bits']-row[selected+'_bits']
        report.append(dict(A=a,heldout_books=bybook,starts=len(lines),per_first_n=per,selected=selected,gain_first12_bits=gain,passes=gain>=.15,heldout=pin(hp),scores=pin(G/f'models/A{a}_heldout_scores_v2.jsonl')))
        print('heldout',a,row,selected,gain,flush=True)
    passed=all(r['passes']for r in report)
    write(R/'PRIORS1040.json',dict(status='PRIOR_GAIN'if passed else'PRIOR_NO_GAIN',stage3_admitted=passed,models=models,heldout=report,choice_rule='Per-alphabet smaller heldout first12 mean log-loss; require >=.15bits/character gain in BOTH alphabets. No plant used.',model_law='Order9 interpolated absolute-discount(.75) character model, contexts0..8, explicit sentence/clause-start token. P_WORD=.7 P_LONG+.3 smoothed word-prefix completion, unigram then preceding-word counts, concentration10.',training_law='Corrected non-heading/non-abbreviation punctuation start filter; new sentence-only heldout books. At most2000 disjoint-book clause/sentence starts per training book; first160normalized characters each. No model tuning after heldout.',baseline='Exact unchanged MODELS1013 order5 floats; initial shorter-order contexts, shared opening score counts once per body.',sources=pin(R/'RESERVATIONS1040.json')))
    clock('stage1_complete',status='PRIOR_GAIN'if passed else'PRIOR_NO_GAIN')
if __name__=='__main__':main()
