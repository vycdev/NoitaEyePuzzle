"""Twelve frozen encoders: supplied-key replay, power,cheap gate,full card."""
from marathon7_20261029 import *
def budget(stage):
    s=clock('B '+stage);left=487.696594541+7200-s
    if left<120:raise RuntimeError('B cap/delivery reserve')
    return min(left-60,600)
def catalog():
    assert read('CONTROLS.json')['status']=='PASS';verify_card();budget('before encoder catalog freeze')
    roles=['83-contact rotor-machine engineer','two-day game-jam Lua programmer','puzzle-hunt constructor','medieval nomenclator clerk','tracker sound/music designer','combinatorial-group theorist']
    specs=[
      ('R01',0,'Three-wheel plaintext-stepped rotor',True,'Three random83-contact rotors with conjugated phase,letter-dependent fast-wheel advances and two carry notches. Rank encoder removes last output from the instantaneous contact order.','IM6-M13 two7/11pin wheels;U2 3x5odometer;PMG conditional affine rotor restrictions. Actual three full wired rotors/carries differ from those exact encoders.'),
      ('R02',0,'Cycle-walked seven-bit Feistel wheel',True,'Six unequal3/4-bit Feistel rounds on128contacts;cycle walk until inside83. Plaintext-dependent phase changes the round functions after emission.','IM6-M01 affine cocycle/M03 cubic chart/M04 permutation commutator;no128-contact cycle-walked Feistel construction in checked ledger.'),
      ('L01',1,'Nonzero82-step Lua accumulator',False,'Output lab[(last_coordinate+1+(rank+phase mod82))mod83];update phase by letter step modulo82. Each increment in1..82 excludes previous.','Marathon3 P1 nonzero random-rank ring steps;IM6-M02 additive displacement. New bounded source/card screen,not new mechanism.'),
      ('L02',1,'Dissipative83-site sandpile interpreter',True,'Stable83-site path with threshold3;add1..3grains at a keyed letter site,topple3sending1to each neighbor and dissipating remainder. Sort sites by stable height/priority,rotate by plaintext accumulator,exclude previous.','IM6-M12 two-register shear andM13pin wheels;no persistent83-site chip-firing load state. Unlike a hash/cutoff change,the whole local toppling state evolves.'),
      ('H01',2,'Adaptive bigram frequency ranker',True,'Persistent A-by-A online transition counts,initially1;rank letters by the row for preceding plaintext,ties by keyed order. Emit through rotating no-repeat83contact pool.','A80 global cumulative character-frequency list;IM6-M11 fixed four-character suffix. Per-context learned transition tables are a different state architecture,not another initial alphabet.'),
      ('H02',2,'LZ78 phrase-trie rank encoder',True,'Unbounded learned character trie;known children lead the letter order. Follow known edge,otherwise create a new phrase node and reset to root. Node index selects83contact rotation;exclude previous.','IM6-M16 bounded16whole-word cache selecting3fixedcharts;U3 fixed grammar copies. Persistent character LZ78 insertion/parsing is distinct from those closed tests.'),
      ('N01',3,'Rotating homophone nomenclator',False,'83labels distributed overA disjoint cyclic pools of2or3faces;running plaintext sum rotates which letter owns each pool. Advance selected pool cursor,skip last output.','A51 literal triple homophones,G01marathon2 dropped;complete stationary homophone bounds do not cover changing pool meanings. Non-new twist on known homophony.'),
      ('N02',3,'Previous-letter nomenclator columns',False,'Same disjoint homophone pools;previous plaintext letter+1 selects the next ownership rotation instead of cumulative sum. Cursor emits next unused face.','IM6-M05/M11 finite context charts andN01samepool machinery;no new mechanism credit. Exact stationary-pool exclusion is inapplicable because meanings change.'),
      ('T01',4,'Eight-voice tracker with voice stealing',True,'Eight voices hold keyed pitches,ages,amplitudes. Contact order follows summed triangular pitch energy;letters replace one voice,space releases oldest. Running interval phase and exclusion give83outputs.','IM6-M12 register/M13pin wheels/M16phrasecache;new multi-voice age/amplitude/voice-stealing state,not fixedperiod or changed hash.'),
      ('T02',4,'Sixteen-row tracker phase table',False,'Keyed16row note-offset pattern plus plaintext-driven running phase,read alphabet rank from cyclic contact order excluding previous.','U2 odometer andIM6-M13 two plaintext pin wheels;new literal16-row schedule,not new state family.'),
      ('G01',5,'Latin isotope nonzero-step transducer',False,'A keyed83-row permutation chooses a phase inZ82 from previous ciphertext;letter rank chooses nonzero83increment through a common label permutation.','IM6-M01 affine andM02 scalar displacement;L01feedback is a nearby implementation. No novelty from a Latin/quasigroup label.'),
      ('G02',5,'Punctured projective-group walk',False,'State inSL(2,83),right multiply by keyed letter shear pair. Fractional-linear action on84projective points,cycle walk past infinity to83contacts,exclude previous.','Existing projective/affine conditional coordinate screens,IM6-M01/M12;different punctured84point encoder,new exact source/card test but conservative no new-family credit.')]
    lgfact=lambda n:math.lgamma(n+1)/math.log(2);f=lgfact(83);l=math.log2(83);b=math.log2(82)
    bits=lambda id,A:{'R01':4*f+5*l+A*b,'R02':f+24+l+A*b,'L01':f+l+A*b,'L02':2*f+83+l+f-lgfact(83-A),'H01':f+lgfact(A)+l,'H02':f+lgfact(A)+l,'N01':f+l,'N02':f+l,'T01':2*f+f-lgfact(83-A)+A*b+l,'T02':f+17*l,'G01':2*f,'G02':f+A*b}[id]
    ideas=[dict(id=id,persona=roles[role],name=name,scoped_new=new,equation_and_state=mechanism,checked_IDEAS_rows=overlap,non_deck=True,no_double_proof='Instantaneous contact list is a permutation and explicitly removes previous output before selecting an injective plaintext rank. L01/G01 instead use distinct nonzero increments1..82;N01/N02 use disjoint pools with>=2faces and skip previous. Consequently any adjacent equal output is an implementation bug,not an expected finite-memory collision.',decoder='Recompute exactly the same pre-emission state/order/pool;invert the current injective letter bank,then update using recovered letter. All messages reset;no key inference.',mechanical_encoding_upper_bits={str(A):bits(id,A) for A in [27,30]},key_bits_limit='Nominal used-parameter encoding bound,not uniform distinct-key entropy. Nonuniform initial phases,unused-state equivalences and conjugation freedoms can lower it. No card-derived recovered key bits;0 certified bit restrictions.') for id,role,name,new,mechanism,overlap in specs]
    data=dict(frozen_utc=now().isoformat(),ideas=ideas,built=12,scoped_new=6,personas=roles,persona_novelty_limit='Owner-selected Lua role overlaps marathon3 Lua/C++ programmer;rotor engineering is close to marathon5 rotor-machine conservator. Six requested perspectives used,not six historically new occupations. No subagents.',novelty='Repository-scoped mechanisms,not worldwide novelty. Checked IDEAS rows plus research map before implementation. Six genuine state/encoder architectures versus exact closed tests;other6explicit extensions charged to menu.',card_sha256=pin('results/marathon7_20261029/FINGERPRINT_CARD.json')['sha256'],protocol_sha256=pin('results/marathon7_20261029/B_PROTOCOL.json')['sha256'],code=[pin('scripts/marathon7_encoders_20261029.cjs'),pin('scripts/marathon7_20261029.cjs')],selection='All12 retained;no retuning after plants;roundtrip32pilot each. Scalar separations use Bonferroni12 per encoder,or all6structure items >=4/32. Cheap uses32fresh;survivors128fresh,paired sources across laws. No fitted-key work or recovery-gate credit.')
    put('CATALOG.json',data);(OUT/'CATALOG.sha256').write_text(pin('results/marathon7_20261029/CATALOG.json')['sha256']+'\n');budget('catalog frozen checkpoint')
def verify():
    verify_card();assert read('CONTROLS.json')['status']=='PASS'
    assert pin('results/marathon7_20261029/CATALOG.json')['sha256']==(OUT/'CATALOG.sha256').read_text().strip()
    for q in read('CATALOG.json')['code']:assert pin(q['path'])==q
def cohort(id,stage,n):
    p=read('B_PROTOCOL.json');base={'pilot':32100000,'cheap':32200000,'main':32300000}[stage];name=id+'_'+stage;path=generate(name,[dict(id=id,trial=t) for t in balanced(base,n)],min(300,budget(id+' before '+stage+' generation')))
    rows=measure(path,name,min(450,budget(id+' before '+stage+' scoring')));assert len(rows)==n and all(q['roundtrip'] for q in rows)
    return rows
def screen():
    verify();budget('before12encoder screens');out=[];controls=json.loads((GEN/'controls_statistics.json').read_text());p=read('B_PROTOCOL.json')
    initial=OUT/'ENCODERS.json'
    if initial.exists() and not (OUT/'ENCODERS_INITIAL_STOP.json').exists():(OUT/'ENCODERS_INITIAL_STOP.json').write_bytes(initial.read_bytes())
    for idea in read('CATALOG.json')['ideas']:
        id=idea['id'];budget(id+' stage start');pilot=cohort(id,'pilot',32);tests=[]
        for k in ['flatness','b','bc','T_b','T_bc','EW_b']:
            a=[q[k] for q in pilot]
            for control in ['m8','full']:
                b=[q[k] for q in controls if q['id']==control];valid=all(v is not None for v in a+b)
                pv=float(mannwhitneyu(a,b,alternative='two-sided',method='asymptotic',use_continuity=True).pvalue) if valid else None
                tests.append(dict(item=k,control=control,raw_p=pv,corrected_p=min(1.,12*pv) if valid else None))
        sep=any(q['corrected_p'] is not None and q['corrected_p']<.05 for q in tests);cs=card_score(pilot);structures=all(q['passes'] for q in cs['items'] if q['item'] in ['passages','extras','max_offsets','closures','noncommuting','triangle_agreements'])
        row=dict(id=id,name=idea['name'],scoped_new=idea['scoped_new'],roundtrips=32,pilot=dict(n=32,separates=sep,reproduces_structure=structures,tests=tests,card=cs,counter_caps=sum(q['counter_status']!='ok' for q in pilot)))
        if not(sep or structures):row.update(verdict='UNTESTABLE',failed_items=['pilot power'])
        else:
            cheap=cohort(id,'cheap',32);row['roundtrips']+=32;cf=statistics_median([q['flatness'] for q in cheap]);ct=statistics_median([q['T_bc'] for q in cheap]);reasons=[]
            if sum(q['doubles'] for q in cheap):reasons.append('adjacent doubles')
            if cf is not None and not p['cheap']['flatness_accept_median'][0]<=cf<=p['cheap']['flatness_accept_median'][1]:reasons.append('flatness median outside expanded reference envelope')
            if ct is not None and not p['cheap']['T_bc_accept_median'][0]<=ct<=p['cheap']['T_bc_accept_median'][1]:reasons.append('T_bc median outside expanded reference envelope')
            row['cheap']=dict(n=32,doubles=sum(q['doubles'] for q in cheap),flatness_median=cf,T_bc_median=ct,killed=bool(reasons),reasons=reasons)
            if reasons:row.update(verdict='KILL',failed_items=reasons)
            elif cf is None or ct is None:row.update(verdict='UNTESTABLE',failed_items=['undefined cheap statistic'])
            else:
                main=cohort(id,'main',128);row['roundtrips']+=128;score=card_score(main);row['main']=dict(n=128,card=score,counter_caps=sum(q['counter_status']!='ok' for q in main),doubles=sum(q['doubles'] for q in main))
                row.update(verdict='KILL' if row['main']['doubles'] else 'CANDIDATE' if score['passes'] else 'PARTIAL',failed_items=score['failed'])
                if row['verdict']=='CANDIDATE':row.update(mechanical_encoding_upper_bits=idea['mechanical_encoding_upper_bits'],deduced_key_bits=0,key_bits_limit=idea['key_bits_limit'])
        out.append(row);put('ENCODERS.json',dict(status='IN_PROGRESS',built=12,new=6,rows=out,counts={v:sum(q['verdict']==v for q in out) for v in ['KILL','PARTIAL','CANDIDATE','UNTESTABLE']},last_child_budget_seconds=budget(id+' complete checkpoint')));print(json.dumps({k:row[k] for k in ['id','verdict','failed_items','roundtrips']}),flush=True)
    result=read('ENCODERS.json');result['status']='COMPLETE';result['supplied_key_roundtrips']=sum(q['roundtrips'] for q in out);put('ENCODERS.json',result);budget('all encoder screens checkpoint')
def statistics_median(a):return float(np.median(a)) if all(x is not None for x in a) else None
if __name__=='__main__':globals()[sys.argv[1]]()
