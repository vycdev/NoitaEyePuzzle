"""Create an owned, hash-authenticated 644 factory copy; only corpus selectors change."""
import datetime, hashlib, json, pathlib, shutil, difflib
from acquire import D, G, put

ROOT=D.parents[1]
OLD=ROOT/'results/r63_held_out_card_20261030'

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    bibliography=json.loads((D/'BIBLIOGRAPHY.json').read_text()); assert bibliography['status']=='PASS'
    books=bibliography['candidates']; assert len(books)==12
    target=G/'factory'; target.mkdir()
    pins=[]
    for item in json.loads((OLD/'FREEZE_644.json').read_text())['files']:
        source=ROOT/item['path']; assert sha(source)==item['sha256'],source
        relative=source.relative_to(OLD); dest=target/relative
        dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,dest)
        pins.append(dict(path=item['path'],sha256=item['sha256'],bytes=source.stat().st_size))
    public=target/'public/texts'; public.mkdir(parents=True)
    for b in books:
        p=D/b['path']; assert sha(p)==b['raw_sha256'];shutil.copyfile(p,public/p.name)
    changes=[]
    def replace(rel,old,new,count=None):
        p=target/rel;s=p.read_text();n=s.count(old)
        assert n and (count is None or n==count),(rel,old,n,count)
        z=s.replace(old,new);p.write_text(z)
        changes.append(dict(path=rel,before=old,after=new,occurrences=n))
    v='reused611/vendor/'
    for rel in ['scripts/fingerprint_catalogue_20261029.cjs','scripts/repetition_structure_20261029.cjs',
                'scripts/post_divergence_returns_20261029.cjs','scripts/mixing_dial_confirmation_20261029.cjs']:
        p=target/v/rel
        if '[trial%9]' in p.read_text():replace(v+rel,'[trial%9]','[trial%12]')
    source=v+'results/marathon31_delayed_commit_20261030/source.cjs'
    replace(source,'[q.source_trial%9]','[q.source_trial%12]',1)
    replace(source,"module.exports={packet,forks}","module.exports={packet,forks,editedSource}",1)
    replace(source,"q.trial%9<3?'en':'fi'","q.trial%12<6?'en':'fi'",1)
    replace('worker621.cjs',"q.trial%9<3?'en':'fi'","q.trial%12<6?'en':'fi'",1)
    p=target/v/'results/fingerprint_catalogue_20261029/PROTOCOL.json'; old=json.loads(p.read_text())
    old['source']['books']=[dict(language=b['language'],book=b['id'],path=f"texts/pg{b['id']}.txt",bytes=b['raw_bytes'],sha256=b['raw_sha256']) for b in books]
    put(p,old);changes.append(dict(path=str(p.relative_to(target)),field='source.books',new_ids=[b['id'] for b in books]))
    put(D/'FACTORY_ADAPTER.json',dict(status='PASS',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                                    inherited_pins=pins,changes=changes,
                                    source_export='editedSource exposed to bypass unused TB3 encoder/measurements; eight full-base equality checks required before pilot',
                                    unchanged='All source loops, RNG constants, key priors, encoder, queue/reset, detector and rejection limits; trial inputs are fresh namespace 707000000+'))
    # Allocation and audits depend only on the bibliography and integer quotas.
    def allocate(n,base,stage):
        assert n%2==0 and base%12==0
        jobs=[]
        for language in ('en','fi'):
            bs=[(i,b) for i,b in enumerate(books) if b['language']==language]
            for k in range(n//2):
                slot,b=bs[k%len(bs)];trial=base+12*(k//len(bs))+slot
                jobs.append(dict(trial=trial,book=b['id'],language=language,stage=stage))
        return jobs
    main_jobs=allocate(1024,707100000,'main'); pilot_jobs=allocate(32,707010000,'pilot')
    precheck_jobs=allocate(8,707001000,'adapter_precheck')
    slow=[]
    for language in ('en','fi'):
        candidates=[j for j in main_jobs if j['language']==language]
        selected=[next(j for j in candidates if j['book']==b['id']) for b in books if b['language']==language]
        selected+= [j for j in candidates if j not in selected][:8-len(selected)]
        slow+=selected
    regen=[]
    for language in ('en','fi'):
        regen+= [j for j in slow if j['language']==language][:4]
    for name,jobs in [('main',main_jobs),('pilot',pilot_jobs),('adapter_precheck',precheck_jobs)]:
        (G/name).mkdir();put(G/name/'jobs.json',jobs)
    freeze=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),bibliography_sha256=sha(D/'BIBLIOGRAPHY.json'),
                namespace=707000000,arms=['R_6_3','K0'],main_blocks=1024,pilot_blocks=32,
                per_language_main=512,source='Unchanged TB3 over A+BE3: P.source dose 0, exact opening manufacture, independent 12% substitutions, totalEye .6 with 4 forced motif copies, TB3 3-token child edits; no new delay/edit law',
                alphabets={'en':'ABCDEFGHIJKLMNOPQRSTUVWXYZ ','fi':'ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÅ '},
                lengths=[98,102,117,101,136,123,118,119,113],reset='fresh original deck, empty delay queue and last=-1 for every body',
                key_prior='Unchanged 644 TC m16 level3 c=.015673386, RA12 core8; R SND six disjoint ordered rail pairs, d=3, guard=false; K0 original RA12 eight-pair actions, d=0, guard=true; actual plaintext/TC base key/core/deck shared within pair; EN27/FI30 remain distinct key domains',
                seeds='707001000 precheck, 707010000 pilot, 707100000 main; each divisible by12, trial=base+12*within-book ordinal+ordered bibliography index. Inherited tagged RNG namespace constants unchanged.',
                main_allocation=main_jobs,pilot_allocation=pilot_jobs,slow_audit=slow,slow_packet_ids=[[j['trial'],a] for j in slow for a in ('R_6_3','K0')],regenerate=regen,
                J5=dict(passages=18,extras=13,known_closures=69,noncommuting=119,triangle_support=25,triangle_conflicts=0,unknown_closure_allowed=False),
                C5='J5 AND no doubles AND 45<=S2<=95 AND both first bins have real positive opportunities AND 144*early_hits<=6*early_opportunities AND 144*next_hits>=8*next_opportunities; offset report-only',
                closure='Complete canonical partial maps; timed simple cycles up to8, inverse edge exclusion; count saturates at69 (proven lower bound), otherwise exhaustive exact. No arbitrary graph cap, time failure is missing.',
                failures='Keep all planned blocks; no outcome rejection/replacement. Record source/key exception and construction attempts; any missing/undefined pair excluded from complete-pair estimate but retained in planned-stratum worst-case bounds [-1,+1]. Empty strata/languages not estimable. Bootstrap available complete pairs within fixed actual strata.',
                primary='Equal-language/equal-retained-book mean of paired C5 R-K; also allocation and within-language means; one-sided exact discordance binomial p for each finite paired scope, descriptive unweighted exact paired test alongside standardized contrast',
                bootstrap=dict(seed=70720261030,resamples=2000,unit='whole paired nine-body block',strata='fixed language/book; same draws reused for all deletions',interval='pointwise percentile2.5/97.5 using linear quantile'),
                exploratory_book_bootstrap=dict(seed=70720261031,resamples=2000,unit='whole book with replacement within each language; preserve each book mean',limit='very few purposively selected books; no population guarantee'),
                cohort_comparison='Old/new unpaired; old reference authenticated saved644/671 same unchanged C5 and standardized arm rates, fixed-stratum bootstrap difference via independent seeds',
                power=dict(seed=70720261032,allocations=2000,n=1024,positive_probabilities={'00':.70,'01':.05,'10':.20,'11':.05},zero_probabilities={'00':.70,'01':.125,'10':.125,'11':.05},detection='actual report consumer one-sided exact paired p<.01',release='two-sided Clopper-Pearson lower95% power >.80; natural pilot counts do not release/stop'),
                runtime='Before main, twice all remaining timed forecast +1500s reserve must fit remaining14400s; do not shrink1024',
                excluded_inputs='No Eye arrays/hash/fit, private fixture, historical answers or unrelated tasks680/690/701/705',recovery_credit=0)
    put(D/'PROTOCOL.json',freeze)
    put(D/'PRECEDENTS.json',dict(read_notes=['R63_MAIN_BOOK_LEVERAGE_REDTEAM_20261030.md','R63_ENGLISH_OUTLIER_LEVERAGE_20261030.md','K0_NEAR_FULL_DOSE_REDTEAM_20261030.md'],
                               scoped_ledger='IDEAS rows for632/644/661/668/671/675/697 and research-map R63 next item; no shared files modified',
                               distinction='675 uses a separate step582 corner; this task uses explicit671 J5/C5 thresholds. 668 late reversal control qualification preserved. 671 fixed nine books are exposed; new12 source works prospectively fixed.'))
    print('prepared',len(pins),'pins; frozen',len(main_jobs),'main pairs; slow',len(slow),'regen',len(regen))

if __name__=='__main__': main()
