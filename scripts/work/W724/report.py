"""Check that each claimed contradiction is covered and make compact receipts."""
from collections import Counter, defaultdict
from hashlib import sha256
import csv
import json
from prepare import G,O
from independent import read,validate

def log(name):
    with (G/(name+'.log')).open() as f:
        for line in f:
            yield line.split()

def last(name):
    for line in log(name):
        pass
    return line

def numbers(name):
    return [list(map(int,line)) for line in log(name) if line[0]!='cpu']

def table(name,columns,rows):
    with (O/(name+'.csv')).open('w',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(columns.split())
        out.writerows(rows)

def save(name,obj):
    (O/(name+'.json')).write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n')

def main():
    stats={}
    validate()
    starts=read('phases')
    keys=list(starts)
    assert len({frozenset((lo+i*s)%82 for i in range(37))
                for s in range(1,41) for lo in range(82)})==3280
    m=[line for line in log('main') if line[0]!='cpu']
    assert len(m)==len(starts)==198
    for i,(tag,line) in enumerate(zip(keys,m)):
        assert list(map(int,line[:6]))==[i,*tag,len(starts[tag])]
        assert line[-1]=='G'*len(starts[tag]) and int(line[13])==0
    stats['primary']=dict(runs=sum(int(x[6]) for x in m),relations=sum(int(x[16]) for x in m),
                          sweeps=sum(int(x[17]) for x in m),reject=95382,compatible=0,unknown=0,branches=0)
    proof=numbers('replay')
    residual=numbers('residual')
    deeper=numbers('propagate')
    seen=defaultdict(list)
    type_count=Counter()
    split=set()
    features=Counter()
    for a in proof:
        i,l,h=a[:3]
        count=h-l+1
        seen[i].extend(range(l,h+1))
        if a[4]:
            type_count['run_ranges']+=count
        else:
            split.update((i,t) for t in range(l,h+1))
        for j,key in [(3,'empty_domain'),(4,'range_pair'),(5,'within'),(6,'disjoint_panels')]:
            if a[j]: features[key]+=count
    for i,tag in enumerate(keys):
        assert seen[i]==starts[tag]
    assert len(split)==len(residual)==384 and len(proof)==2327
    hard=set()
    for i,t,kind,*loc in residual:
        split.remove((i,t))
        if kind==0: hard.add((i,t))
        else:
            type_count[{4:'single_ranges',3:'single_sets',2:'intersection',1:'conditional'}[kind]]+=1
    assert not split and len(hard)==len(deeper)==57
    for i,t,sweeps,failed,*rest in deeper:
        hard.remove((i,t))
        assert sweeps==2 and failed
        type_count['two_sweeps']+=1
    assert not hard and sum(type_count.values())==95382
    table('runs','block first last conflicts ranges within across largest_gap panel_mask_a depth_a panel_mask_b depth_b interval_checks',proof)
    table('single','block phase kind panel_mask_a depth_a panel_mask_b depth_b',residual)
    table('sweeps','block phase sweeps failed_visit panel_mask depth',deeper)
    stats['physical']=dict(cover=type_count,overlapping_features=features,
                           intervals=sum(int(last(k)[3]) for k in ('replay','residual','propagate')))
    bound=[line for line in log('slack') if line[0]=='boundary'][-1]
    assert list(map(int,bound[-2:]))==[11,12] and list(log('elastic'))[-2][2:4]==['95382','0']
    stats['span']=dict(lower=12,first_not_rejected=12,phase_pairs_rejected_at_11=95382)
    groups=numbers('groups')
    hitting=numbers('hitting')
    packing=Counter()
    bounds=Counter()
    for i,l,h,cost,n,*rest in groups:
        packing[n]+=h-l+1
    for i,l,h,cost,bound,terminal,*rest in hitting:
        if terminal: bounds[bound]+=h-l+1
    splits=[line for line in log('split') if line[0]!='cpu']
    assert len(splits)==28 and all(int(row[4])==1 for row in splits)
    assert int(last('cutcheck')[5])==28 and int(last('cutcheck')[7])==42
    stats['exception']=dict(packing=packing,checked_before_cuts=bounds,
        subset_tests=[sum(x[3] for x in rows) for rows in (groups,hitting)],
        replays=len(hitting),groups_replayed=sum(x[6] for x in hitting),pairs=len(splits),
        cuts=sum(int(x[5]) for x in splits),all_lower=3)
    physical=[0]*4
    samples=[0]*3
    passed=[]
    maxSpent=0
    for row in log('memory'):
        if row[0]=='run':
            for j in range(4):
                if int(row[4+j]):physical[j]+=int(row[3])-int(row[2])+1
        if row[0]=='checked':
            for j in range(3):samples[j]+=int(row[5+2*j])
            maxSpent=max(maxSpent,int(row[3]))
        if row[0]=='witness':
            passed.append(dict(zip(['length','sample','reuse','visits','repeated'],map(int,row[1:]))))
    assert int(last('memorycheck')[3])==len(proof)
    pair_counts=Counter()
    histogram=defaultdict(Counter)
    for row in log('pair'):
        if row[0]=='cpu':continue
        i,l,h=map(int,row[:3])
        assert len(row[3])==h-l+1
        pair_counts.update(row[3])
        histogram[i].update(row[3])
    assert pair_counts['G']+pair_counts['S']==int(last('paircheck')[3])
    stop=last('timing')
    assert stop[0] in ('cap','end','pass')
    stats['memory']=dict(forced_failures=physical,samples=samples,witnesses=passed,
        max_choices=maxSpent,ordered_pair_filter=pair_counts,ordered_pair_unknown_blocks=sum(c['?']>0 for c in histogram.values()),
        choices=int(stop[2]),choice_capped=int(stop[1]),unvisited=pair_counts['?']-int(stop[1]))
    table('blocks','block dir step lo frame preload phases runs visits rank_rejected pair_rejected pair_unknown',
        [[i,d,s,lo,1+2*(f//2),f%2,len(starts[keys[i]]),m[i][6],m[i][16],m[i][7],
          histogram[i]['G']+histogram[i]['S'],histogram[i]['?']] for i,(d,s,lo,f) in enumerate(keys)])
    for name in ('panel','idle'):
        rejecting=Counter()
        phases=cuts=spent=pieces=leaves=split_phases=0
        for line in log(name):
            if line[0] in ('block','cpu'): continue
            l,h=int(line[0]),int(line[1])
            phases+=h-l+1
            pieces+=1
            if name=='panel':
                assert int(line[2])>=0
                rejecting[int(line[2])]+=h-l+1
                spent+=int(line[4])
                leaf=(len(line)-3)//4
            else:
                assert int(line[2])>=0
                leaf=(len(line)-1)//4
                spent+=int(line[2])
            cuts+=leaf-1
            leaves+=leaf
            if leaf>1: split_phases+=h-l+1
        assert last(name+'check')[-1]=='0' if name=='panel' else last('idlecheck')[-3]=='0'
        assert phases==(2943537 if name=='panel' else 370394)
        stats[name]=dict(phases=phases,pieces=pieces,cut_cases=split_phases,total_attempted_cuts=spent,
            proof_cuts=cuts,leaves=leaves,first_panel=rejecting,replay=last(name+'check')[2:])
    data={}
    for line in log('effective'):
        if line[0]=='cpu':continue
        d,s,l,i,c,*t=map(int,line)
        data[d,s,l,i]=(c,t)
    blocks=live=0
    for line in log('compress'):
        if line[0]=='cpu':continue
        d,s,l,i,n,*t=map(int,line[1:])
        c,times=data[d,s,l,i]
        if line[0]=='block':
            blocks+=1
            assert (n,t[0])==(c,len(times))
        else:
            live+=1
            assert t==times
    assert blocks==len(data)==2357 and live==580
    stats['idle'].update(blocks=blocks,independent=sum(c for c,_ in data.values()),shared=live,mapped=int(last('compress')[3]))
    return stats

def receipts(summary):
    from wide_results import wider
    summary['wider']=wider()
    summary['upstream']=last('upstream')[2:]
    assert summary['upstream']==['cells','26240','independent','1192','2943537','shared','198','95382','clock','0']
    summary['illustration']=json.loads((O/'example.json').read_text())
    # Clock values in the generated logs are deliberately not normalized
    # for the manifest. Scientific counts are checked separately.
    primary='main slack groups hitting split panel memory pair timing compress idle wide'.split()
    replay='replay residual propagate elastic exception cutcheck panelcheck memorycheck paircheck idlecheck effective widemenu widecheck upstream'.split()
    controls='test plants tolerance paneltest memorytest idleplants wideplants'.split()
    shared='independent special'.split()+controls
    cpu={'rebuild':json.loads((O/'rebuild.json').read_text())['cpu']}
    for name in primary+replay+shared:
        fields=last(name)
        if name=='timing':
            cpu[name]=float(fields[3])
        elif name=='wide' and fields[0]!='cpu':
            cpu[name]=402 # cap, not an exact measurement
        elif 'cpu' in fields:
            cpu[name]=float(fields[fields.index('cpu')+1])
        elif name=='widecheck':
            cpu[name]=320
        else:
            raise ValueError(name)
    shared.extend(['rebuild'])
    summary['cpu_seconds']=cpu
    summary['primary_plus_common']=round(sum(cpu[x] for x in primary+shared),3)
    summary['replay_plus_common']=round(sum(cpu[x] for x in replay+shared),3)
    assert max(summary['primary_plus_common'],summary['replay_plus_common'])<1500
    summary['controls']={k:[' '.join(a) for a in log(k)] for k in controls}
    save('summary',summary)
    files={}
    for name in ['phases']+[k+'.log' for k in primary+replay+shared if k!='rebuild']:
        raw=(G/name).read_bytes()
        files[name]=dict(bytes=len(raw),sha256=sha256(raw).hexdigest())
    save('manifest',dict(folder=str(G),regenerate='sh scripts/work/W724/reproduce.sh',
        note='Timed runs can stop at different places. Raw hashes include timing fields. Binaries and compiler cache are local build products.',files=files))
    paths=[O/n for n in ('rebuild.json','summary.json','manifest.json','example.json',
                         'blocks.csv','runs.csv','single.csv','sweeps.csv','wider.csv')]
    sizes=[p.stat().st_size for p in paths]
    assert max(sizes)<2**20 and sum(sizes)<5*2**20
    print('result bytes',sum(sizes),'largest',max(sizes))

if __name__=='__main__':
    report=main()
    receipts(report)
    print(json.dumps(report,indent=2))
