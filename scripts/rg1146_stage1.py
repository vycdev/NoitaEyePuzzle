"""Independent count proof, random calibration and historical encrypter replay."""
import hashlib
import json
import math
import random
from decimal import Decimal, localcontext
from pathlib import Path
from rg1146_admin import ROOT, OUT, BULK, dump, sha, clock
from rg1146_model import NAMES, CHAIN, LENGTHS, spec, bank, chart, encode, literal_encode
from rg1146_sat import solve


def count(nkeys,mechanical_bits,naming_bits):
    with localcontext() as ctx:
        ctx.prec=60
        q=Decimal(27)/Decimal(83)
        e49=Decimal(nkeys)*q**49
        e1027=Decimal(nkeys)*q**1027
        return dict(N=nkeys,alias_classes=nkeys,aliases_per_class=1,exact_reach=27,
                    mechanical_bits=mechanical_bits,naming_bits=naming_bits,
                    mechanical_count=1 if mechanical_bits==0 else nkeys,
                    naming_count=nkeys if naming_bits else 1,
                    log10_E49=float(e49.log10()),log10_Eclasses1027=float(e1027.log10()),
                    E49=str(e49),Eclasses1027=str(e1027),admitted=e49>=1 and e1027<=Decimal('1e-6'))


def counting():
    old=json.loads((ROOT/'results/marathon96_1141_20261106/COUNTGATE_DESIGNS1141.json').read_text())['reports']
    oldchain=json.loads((ROOT/'results/chainkey_1144_20261106/COUNTGATE1144.json').read_text())['reports']
    rows=[];dis=[]
    for i,name in enumerate(NAMES+['1144_DENSITY_QUAD','1144_READER_EXCHANGE_K0']):
        rx=i==17
        p=49+i if i<16 else 49
        row=count(6806 if rx else 83**p,0 if rx else p*math.log2(83),math.log2(6806) if rx else 0)
        row['design']=name
        prior=[old[i]] if i<16 else [x for x in oldchain if x['label'].split('__')[0]==('READER_EXCHANGE_K0' if rx else 'DENSITY_QUAD')]
        comparisons=[]
        for x in prior:
            same=(row['N']==x['N'] and row['alias_classes']==x['alias_classes'] and
                  row['exact_reach']==x['exact_reach'] and row['admitted']==x['admitted'] and
                  row['aliases_per_class']==x['aliases_per_class'] and
                  row['mechanical_count']==x['mechanical_count'] and row['naming_count']==x['naming_count'] and
                  abs(row['mechanical_bits']-x['mechanical_bits'])<1e-10 and abs(row['naming_bits']-x['naming_bits'])<1e-10 and
                  abs(row['log10_E49']-x['expected_random_survivors49']['log10'])<1e-10 and
                  abs(row['log10_Eclasses1027']-x['expected_random_alias_classes1027']['log10'])<1e-10)
            comparisons.append(dict(variant=x.get('label',x.get('id')),agrees=same))
            if not same:dis.append(dict(component='COUNT',design=name,prior=x,rebuilt=row))
        row['comparisons']=comparisons
        if i<16:
            assert len(set(bank(i)))==27
            assert all(len(set(chart(b)))==83 for b in range(9))
        rows.append(row)
    dump(OUT/'COUNT1146.json',dict(rows=rows,comparisons=sum(len(x['comparisons']) for x in rows),
        agreements=sum(x['agrees'] for r in rows for x in r['comparisons']),disagreements=len(dis),
        proof='For any fixed key and uniquely decoded past, 27 source ranks emit 27 distinct glyphs. Independent uniform next glyph accepts with probability27/83. Linearity gives N(27/83)^k, without key independence. Carry is a deterministic output translation. All P dials are visited: changing one changes source-rank0 at its first visit. RX ranks0/1 at initial body distinguish u,v. Therefore singleton all-text aliases. This does not assert unique plaintext on one observed packet.',
        decision='E49>=1 AND Eclasses1027<=1e-6',numeric='Decimal60; no float underflow of Eclasses.'))
    dump(OUT/'DISAGREE1146.json',dict(rows=dis,unsettled=len(dis)))
    print('COUNT',len(rows),'models',sum(len(x['comparisons']) for x in rows),'comparisons',len(dis),'disagreements',flush=True)


def calibrate():
    rows=[]
    for name in NAMES+[CHAIN]:
        d=spec(name);trials=[]
        for case in range(64):
            seed=1146200000+case;r=random.Random(seed)
            packet=[[r.randrange(83) for _ in range(n)] for n in LENGTHS]
            result=solve(d,packet,readout=False)
            trials.append(dict(seed=seed,death=result['first_death'],status=result['status']))
        deaths=[x['death'] for x in trials if x['death'] is not None]
        row=dict(design=name,trials=trials,range=[min(deaths),max(deaths)],mean=sum(deaths)/len(deaths),
                 SAT49=sum(x['death'] is None or x['death']>49 for x in trials),SAT1027=sum(x['status']=='SAT' for x in trials))
        rows.append(row);print('RANDOM',name,row['range'],row['mean'],flush=True)
    dump(OUT/'RANDOM_BANDS1146.json',dict(rows=rows,strings=64,design_string_calls=64*17,
        framing='Actual nine-body lengths, one-based flattened deaths; shared seeds pair designs.',
        limitation='Empirical min/max of64, not a confidence interval. Different fresh seeds and framing from old single-stream COUNT band; decision comparison uses exact expectations.'))


def historical_encryption():
    rows=[];total=0
    configs=[(1141,2,'marathon96_1141_20261106','m96_1141'),(1144,3,'chainkey_1144_20261106','ck1144')]
    for step,lane,folder,bulkname in configs:
        root=ROOT.parent/('NoitaEyePuzzle-lane'+str(lane))
        manifest=json.loads((ROOT/f'results/{folder}/GENERATED_MANIFEST{step}.json').read_text())
        files={x['path']:x for x in manifest['files']}
        for path,meta in files.items():
            if '/answers/' not in path or not any(s in path for s in ['development','_plant']):continue
            ap=root/path
            assert sha(ap)==meta['sha256'],path
            answer=json.loads(ap.read_text())
            if step==1141:
                design=next(name for name in NAMES if name in path)
            else:
                design=CHAIN if 'DELAY49_CT_LAST' in path else 'DENSITY_QUAD'
            ip=path if 'ciphertext' in answer else path.replace('/answers/','/inputs/')
            if ip not in files and step==1144 and 'development' in path:
                # This committed manifest seals only the source/key for these
                # two pre-admission cases, not a ciphertext. They are outside
                # the pilot/gate planted-input requirement; do not invent a
                # historical byte comparison.
                continue
            assert ip in files,(path,ip)
            assert sha(root/ip)==files[ip]['sha256']
            packet=json.loads((root/ip).read_text())['ciphertext']
            rebuilt=encode(spec(design),answer['key'],answer['plaintext'])
            literal=literal_encode(spec(design),answer['key'],answer['plaintext'])
            ok=bytes(sum(rebuilt,[]))==bytes(sum(packet,[])) and literal==packet
            if not ok:
                raise RuntimeError('HISTORICAL_ENCRYPTION_DISAGREEMENT '+path)
            characters=sum(map(len,packet));total+=characters
            rows.append(dict(design=design,answer=path,clone=lane,answer_sha256=meta['sha256'],
                             input_sha256=files[ip]['sha256'],ciphertext_byte_sha256=hashlib.sha256(bytes(sum(packet,[]))).hexdigest(),
                             characters=characters,byte_identical=True,literal_identical=True))
    dump(OUT/'ENC1146.json',dict(status='AGREES',packets=len(rows),characters=total,rows=rows,
         scope='All60 Marathon development/pilot/gate planted packets and all8 chained pilot/gate planted packets. Two1144 development source/key files have no committed ciphertext and are not counted. Original generated data opened only after independent forward code was written. No original runtime executed.'))
    print('ENC',len(rows),total,'all match',flush=True)


if __name__=='__main__':
    clock('Stage1 compute');counting();historical_encryption();calibrate();clock('Stage1 complete')
