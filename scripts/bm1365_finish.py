"""Compact audit/curve receipts for the open-development BLANKMAX study."""
import sys
sys.dont_write_bytecode=True
import collections,copy,csv,hashlib,itertools,json,math,os,subprocess
from pathlib import Path
import bm1365_run as b

def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def domains():
    checks=[]
    for r in b.read(b.R/'STAGE1.json')['rows']:
        data=b.read(b.G/'outputs'/(r['tag']+'.json'))
        if not (data['root_complete'] and data['root_consistent']):continue
        key=b.read(b.G/'answers'/(r['plant']+'.json'))['key']
        flat=[(v+1)%29 for row in key['T'] for v in row]+key['q']
        assert len(data['root_domains'])==len(flat)==812
        assert all(mask&(1<<v) for mask,v in zip(data['root_domains'],flat)),r['tag']
        checks.append(dict(tag=r['tag'],true_entries_retained=812))
    b.write(b.R/'ROOT_DOMAIN_AUDIT.json',dict(status='PASS',rows=checks,entries=len(checks)*812,scope='Necessary root-domain membership of each planted key entry; no uniqueness or exhaustiveness claim.'))
    # Requested enumeration-size extrapolation, on the full-blank result only.
    # Fixing q and every used-letter action leaves any unused action independent.
    op=b.G/'outputs/fi0_k27_3.json'
    if op.exists() and b.read(op).get('certified_best'):
        b.common();o=b.read(op)['certified_best'];key={k:o[k] for k in ('q','T')};text=o['plaintext'];seen={x for r in text for x in r};unused=[x for x in range(27) if x not in seen];rs=b.readers(29);holes=set(range(29))-set(rs);counts={x:0 for x in unused};examples={x:[] for x in unused}
        def rows():
            base=list(range(29));yield base
            for u,v,w in itertools.combinations(range(29),3):
                row=base[:];row[u],row[v],row[w]=v,w,u;yield row
                row=base[:];row[u],row[v],row[w]=w,u,v;yield row
            for u,v,w,z in itertools.combinations(range(29),4):
                for a,c,d,e in ((u,v,w,z),(u,w,v,z),(u,z,v,w)):
                    row=base[:];row[a],row[c]=row[c],row[a];row[d],row[e]=row[e],row[d];yield row
        for row in rows():
            for x in unused:
                if x==0 and row!=list(range(29)):continue
                if row.index((rs[x]-1)%29) not in holes:continue
                counts[x]+=1
                if len(examples[x])<2:examples[x].append(row)
        witnesses=[];packet=b.read(b.G/'inputs/fi0.json')
        for j in range(2):
            alternate=copy.deepcopy(key)
            for x in unused:alternate['T'][x]=examples[x][j%len(examples[x])]
            assert b.certificate(packet,alternate,text)
            assert b.physical(text,alternate,29)==packet['ciphertext']
            assessment=b.assess(packet,dict(key=alternate,plaintext=text),-2.46)
            assert not assessment['accepted']
            witnesses.append(dict(key=alternate,correct=984,assess=assessment))
        b.write(b.R/'UNUSED_ROW_WITNESSES.json',dict(witnesses=witnesses,plaintext_output=b.pin(op),input=b.pin(b.G/'inputs/fi0.json')))
        full=[r for r in b.read(b.R/'STAGE1.json')['rows'] if r['plant']=='fi0' and r['k']==27];rates=[r['prefix_completions']/r['seconds'] for r in full];size=math.prod(counts.values())
        b.write(b.R/'UNUSED_ROW_FAMILY.json',dict(status='PASS',unused_letters=''.join('abcdefghijklmnopqrstuvwxyz '[x] for x in unused),legal_rows_per_unused_letter=counts,cartesian_same_text_keys=size,reader_holes=sorted(holes),physical_witnesses=2,witness_pin=b.pin(b.R/'UNUSED_ROW_WITNESSES.json'),proof='The full legal L1249 catalogue is identity,3-cycles,and two disjoint swaps, with the reader prohibition checked via its unique target preimage. Each unused letter row is chosen independently. Encryption of the certified text never consults those rows, so every cartesian choice produces the same exact nine ciphertexts under a legal key.',observed_full_blank_visits_per_second=rates,conditional_family_enumeration_hours=[size/max(rates)/3600,size/min(rates)/3600],limit='Throughput extrapolation for visiting one same-text key family; not a time-to-correct prediction, search-order claim, or family exclusion.'))

def plot(rows,plants=('en0','fi0'),filename='CAPACITY.png'):
    # Standard plotting tool; all font/config caches stay inside task storage.
    os.environ['MPLCONFIGDIR']=str(b.G/'cache/matplotlib')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    colors={'CERTIFIED_CORRECT':'#17824f','CERTIFIED_WRONG':'#cc6c13','CAPPED':'#8b939d','PROVEN_NONE':'#343b43'}
    fig,axes=plt.subplots(2,2,figsize=(10,6),sharex=True)
    for col,plant in enumerate(plants):
        for r in [r for r in rows if r['plant']==plant]:
            j=int(r['tag'].rsplit('_',1)[1]);x=r['k']+(-.18,0,.18,.36)[j];marker='*' if r['kind']=='most_used_known' else 'o';size=90 if marker=='*' else 28
            for row,y in enumerate((r['seconds'],r['prefix_completions'])):
                axes[row,col].scatter(x,y,c=colors.get(r['outcome'],'#8b939d'),s=size,marker=marker,edgecolors='white',linewidths=.4,zorder=3)
        axes[0,col].set_title(plant+' — all 29 names blank')
        axes[0,col].set_ylim(0,110);axes[1,col].set_yscale('symlog',linthresh=1);axes[1,col].set_ylim(-.1,600000)
        axes[1,col].set_xlabel('Blank rows (row 0 remains forced)')
        for ax in axes[:,col]:ax.set_xticks((16,19,22,24,25,27));ax.grid(alpha=.2);ax.set_axisbelow(True)
    axes[0,0].set_ylabel('Refill child time (seconds)');axes[1,0].set_ylabel('Prefix key completions (symlog)')
    legend=[Line2D([0],[0],marker='o',color='none',markerfacecolor=c,label=t,markersize=6) for c,t in [('#17824f','certified, ≥98%'),('#cc6c13','certified, <98%'),('#8b939d','no certificate')]]
    legend.append(Line2D([0],[0],marker='*',color='none',markerfacecolor='#343b43',label='most-used set; circles=random',markersize=9))
    fig.legend(handles=legend,loc='lower center',ncol=4,frameon=False,fontsize=8)
    fig.suptitle('BLANKMAX1365: capacity at frozen 50/100-second caps',fontsize=13)
    fig.tight_layout(rect=(0,.06,1,.95));fig.savefig(b.R/filename,dpi=140);plt.close(fig)
def run():
    b.timed([b.PY,'-B',__file__,'domains'],'root_domain_audit',60)
    s=b.read(b.R/'STAGE1.json');rows=s['rows'];groups=[]
    for plant in ('en0','fi0','en1','fi1'):
        for k in sorted({r['k'] for r in rows if r['plant']==plant}):
            rr=[r for r in rows if r['plant']==plant and r['k']==k];randoms=[r for r in rr if r['kind']=='random']
            groups.append(dict(plant=plant,k=k,cap=rr[0]['cap'],random_correct=sum(r['outcome']=='CERTIFIED_CORRECT' for r in randoms),random_wrong=sum(r['outcome']=='CERTIFIED_WRONG' for r in randoms),most_used=next(r['outcome'] for r in rr if r['kind']=='most_used_known'),prefix_completions=[r['prefix_completions'] for r in rr],certified_completions=[r['certified_completions'] for r in rr],nodes=[r['nodes'] for r in rr],seconds=[r['seconds'] for r in rr],root_seconds=[r['root_seconds'] for r in rr],root_fixed=[r['root_fixed'] for r in rr],root_complete=[r['root_complete'] for r in rr]))
    wrong=[r for r in rows if r['outcome']=='CERTIFIED_WRONG'];keys=set();texts=set()
    for r in wrong:
        o=b.read(b.G/'outputs'/(r['tag']+'.json'))['certified_best'];keys.add(digest({k:o[k] for k in ('q','T')}));texts.add(digest(o['plaintext']))
    probabilities=[dict(k=k,pool=27,wrong_rows=12,coverage_probability=math.comb(15,k-12)/math.comb(27,k),ideal_expected_draws=math.comb(27,k)/math.comb(15,k-12)) for k in (16,19,22,24,25,27)]
    events=[json.loads(x) for x in (b.R/'CHILDREN.jsonl').read_text().splitlines()];active=set();maximum=0
    for e in events:
        if e['event']=='launch':assert e['pid'] not in active;active.add(e['pid']);maximum=max(maximum,len(active))
        else:assert e['pid'] in active;active.remove(e['pid'])
    assert not active and maximum==1
    result=dict(status='PASS',groups=groups,plants=s['plants'],calls=len(rows),prefix_completion_visits=sum(r['prefix_completions'] for r in rows),certificate_visits=sum(r['certified_completions'] for r in rows),outcomes=dict(collections.Counter(r['outcome'] for r in rows)),wrong_runs=len(wrong),distinct_wrong_keys=len(keys),distinct_wrong_texts=len(texts),wrong_correct_counts=sorted({r['certified_best']['correct'] for r in wrong}),wrong_accepts=sum(r['certified_best']['accept_rule']['accepted'] for r in wrong),wrong_suffix_means=sorted({r['certified_best']['accept_rule']['suffix_mean'] for r in wrong}),blind_row_coverage=probabilities,coverage_limit='Only containment of12 wrong rows among27, not a decoder success probability; assumes all other errors/names can be repaired. Includes forced identity row0; excludes no row by selector.',children_launched=sum(e['event']=='launch' for e in events),children_reaped=sum(e['event']=='reap' for e in events),maximum_simultaneous_direct_children=maximum,all_children_reaped=True,source_pins_unchanged=True)
    for p in b.read(b.R/'PINS.json')['pins']:
        if p.get('kind')=='freeze' or ('path' in p and p['path'].endswith('.py')):assert b.pin(p['path'])['sha256']==p['sha256']
    assert b.pin(b.G/'refill')==b.read(b.R/'LADDER_FREEZE.json')['binary']
    assert b.pin(b.ROOT/'scripts/bm1365_run.py')==b.read(b.R/'LADDER_FREEZE.json')['sources'][0]
    b.write(b.R/'AUDIT.json',result)
    with (b.R/'CURVE.csv').open('w',newline='') as f:
        fields=('plant','k','kind','cap','seconds','outcome','root_fixed','root_seconds','nodes','prefix_completions','certified_completions')
        writer=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');writer.writeheader();writer.writerows(rows)
    plot(rows)
    if any(r['plant']=='en1' for r in rows):plot(rows,('en1','fi1'),'EXTRA_CAPACITY.png')
    b.checkpoint('CLOSEOUT_AUDIT',status='PASS',calls=len(rows),all_children_reaped=True)
    # Task-owned synthetic files only, including full outputs retained in ignored storage.
    manifest=[b.pin(p) for p in sorted(b.G.rglob('*')) if p.is_file()]
    b.write(b.R/'BULK_MANIFEST.json',dict(files=manifest,total_bytes=sum(x['bytes'] for x in manifest),generated_root=str(b.G),regeneration=b.pin(b.R/'ENVIRONMENT.json'),dependencies=b.pin(b.R/'PINS.json'),seeds=b.pin(b.R/'LADDER_FREEZE.json'),note='Time-capped counts are hardware/contention dependent. Source, binary, inputs, named outputs and exact correctness checks are pinned. Only four open development answers; no sealed gates or Eye data.'))
    print(json.dumps({k:result[k] for k in ('status','calls','outcomes','wrong_accepts','children_launched','children_reaped')}))

if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='domains':domains()
    else:run()
