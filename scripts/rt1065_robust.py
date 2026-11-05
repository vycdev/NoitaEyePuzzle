from rt1065_screen import *
def thin(row):
    out=dict(row)
    if out.get('certificate'):
        c=dict(out['certificate']);c.pop('arrows',None);out['certificate']=c
    if 'component' in out:out['component_size']=len(out.pop('component'))
    return out

def run():
    clock('stage2_removals_start');hits=read(R/'MAPS1065.json');rows=[]
    for count in (1,2):
        for removed in itertools.combinations(range(len(hits)),count):
            keep=[h for k,h in enumerate(hits) if k not in removed]
            verdict=predicates(keep)
            # D82 has at most two active fixed points unless it is identity.
            if not verdict['RAILRING']['refuted']:
                p=verdict['FOLDMOB']['certificate'];verdict['RAILRING']=dict(refuted=bool(p),method='dihedral82_max_two_fixed_word',certificate=p)
            row=dict(removed=list(removed),original_indices=[k for k in range(len(hits)) if k not in removed],models={m:thin(r) for m,r in verdict.items()})
            rows.append(row)
            if len(rows)%12==0:print('removals',len(rows),'lost',[(r['removed'],m) for r in rows[-12:] for m,z in r['models'].items() if not z['refuted']],flush=True)
        write(G/f'removal_{count}_details1065.json',[r for r in rows if len(r['removed'])==count]);clock('stage2_removal_checkpoint',removed_count=count,cases=sum(len(r['removed'])==count for r in rows))
    summary={}
    for m in MACHINES:
        singles=[r['removed'] for r in rows if len(r['removed'])==1 and not r['models'][m]['refuted']]
        pairs=[r['removed'] for r in rows if len(r['removed'])==2 and not r['models'][m]['refuted']]
        summary[m]=dict(classification='SINGLE_FRAGILE' if singles else 'PAIR_FRAGILE' if pairs else 'ROBUST',critical_singles=singles,critical_pairs=pairs,refuted_single=18-len(singles),refuted_pair=153-len(pairs),failure_scope='Lost sound certificate, not automatically a group-realisation witness. Any such case must be investigated before exclusion.')
    write(R/'ROBUSTNESS1065.json',dict(models=summary,cases=len(rows),details=[pin(G/f'removal_{k}_details1065.json') for k in [1,2]],counts=dict(collections.Counter(x['classification'] for x in summary.values()))))
    packet=read(G/'packet1065.json')['ciphertext'];shifts=[]
    # 2 translated windows plus four endpoint trim/extend choices per passage.
    for k,h in enumerate(hits):
        for ds,de,name in [(-1,-1,'translate_minus'),(1,1,'translate_plus'),(-1,0,'extend_left'),(1,0,'trim_left'),(0,-1,'trim_right'),(0,1,'extend_right')]:
            z=dict(h,s=h['s']+ds,u=h['u']+ds,t=h['t']+de,v=h['v']+de);z['n']=z['t']-z['s']
            if min(z['s'],z['u'])<0 or z['t']>len(packet[z['i']]) or z['v']>len(packet[z['j']]):shifts.append(dict(passage=k,variant=name,status='OUT_OF_BOUNDS'));continue
            f={};inverse={};conflicts=[]
            for a,b in zip(packet[z['i']][z['s']:z['t']],packet[z['j']][z['u']:z['v']]):
                if (a in f and f[a]!=b) or (b in inverse and inverse[b]!=a):conflicts.append([a,b])
                f[a]=b;inverse[b]=a
            if conflicts:
                shifts.append(dict(passage=k,variant=name,status='NOT_A_PARTIAL_BIJECTION',conflicts=conflicts,models={m:dict(refuted=True,method='copy_bijection_violation') for m in MACHINES}));continue
            z['arrows']=sorted(f.items());changed=list(hits);changed[k]=z;v=predicates(changed)
            if not v['RAILRING']['refuted']:
                p=v['FOLDMOB']['certificate'];v['RAILRING']=dict(refuted=bool(p),method='dihedral82_max_two_fixed_word',certificate=p)
            shifts.append(dict(passage=k,variant=name,status='VALID_PARTIAL_BIJECTION',models={m:thin(r) for m,r in v.items()}))
        if (k+1)%3==0:print('shifted',k+1,flush=True)
    write(G/'shift_details1065.json',shifts)
    write(R/'SHIFTS1065.json',dict(variants_per_passage=6,cases=len(shifts),status_counts=dict(collections.Counter(r['status'] for r in shifts)),not_refuted={m:[[r['passage'],r['variant']] for r in shifts if r.get('models') and not r['models'][m]['refuted']] for m in MACHINES},details=pin(G/'shift_details1065.json'),interpretation='Invalid shifted bijections refute that shifted-copy premise, not the cipher without a copy assumption. Other17 windows are retained.'))
    clock('stage2_removals_shifts_checkpoint',counts=read(R/'ROBUSTNESS1065.json')['counts'])
if __name__=='__main__':run()
