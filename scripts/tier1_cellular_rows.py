"""A71 physical-row categorical CA prediction; exact masks, no codebook fit.

Twelve fixed stencils/directions/masks; leave-one-message-out conditional
Laplace1 predictive lift compared with the same training-event output marginal.
Exposed public inputs, not fresh heldout data or a CA decoder/key recovery.
"""
from collections import Counter
from itertools import product
from pathlib import Path
import argparse
import hashlib
import json
import math
import random
import time

ROOT_INPUTS=Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
SEED=202610100071
STENCILS=((-1,1),(-3,-1,1),(-1,1,3))
SETTINGS=tuple({'id':j,'trim':trim,'time_direction':direction,'parent_row_delta':delta,
                'parent_x2_offsets':offsets}
               for j,(trim,(direction,delta),offsets) in enumerate(product(
                   (0,16),(('down',-1),('up',1)),STENCILS)))


def receipt(path):
    raw=path.read_bytes();return {'path':str(path),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}


def prepare(messages):
    """Geometry/ownership only, before any value counts or predictive scoring."""
    plans={};coverage={}
    for name,message in messages.items():
        by_rc={(g['row'],g['col']):g['x2'] for g in message['glyphs']}
        by_rx={(r,x2):(r,c) for (r,c),x2 in by_rc.items()}
        assert len(by_rc)==len(by_rx)==len(message['glyphs'])==sum(map(len,message['rows']))
        assert all(x2==2*c+r%2 for (r,c),x2 in by_rc.items())
        owner={}
        for j,trigram in enumerate(message['trigrams']):
            for rc in trigram['coordinates']:
                rc=tuple(rc);assert rc in by_rc and rc not in owner;owner[rc]=j
        assert set(owner)==set(by_rc)
        coverage[name]={}
        for setting in SETTINGS:
            kept={rc for rc in by_rc if owner[rc]>=setting['trim']};events=[]
            for target in sorted(kept):
                r,c=target;x2=by_rc[target];parent_row=r+setting['parent_row_delta']
                parents=[by_rx.get((parent_row,x2+offset)) for offset in setting['parent_x2_offsets']]
                if all(rc is not None and rc in kept for rc in parents):
                    assert list(setting['parent_x2_offsets'])==sorted(setting['parent_x2_offsets'])
                    events.append((target,tuple(parents)))
            plans[name,setting['id']]=tuple(events)
            coverage[name][str(setting['id'])]=len(events)
    return plans,coverage


def reconstruct(message,labels):
    cells={}
    for trigram in message['trigrams']:
        value=labels[trigram['value']];digits=(value//25,value//5%5,value%5)
        for rc,d in zip(trigram['coordinates'],digits):
            rc=tuple(rc);assert rc not in cells;cells[rc]=d
    assert len(cells)==sum(map(len,message['rows']))
    return cells


def event_counts(messages,cells,plans,setting):
    return {name:Counter((tuple(cells[name][parent] for parent in parents),cells[name][target])
                         for target,parents in plans[name,setting['id']]) for name in messages}


def loo(per_message,retain=False):
    """Other-message counts only; subtract heldout before computing any p."""
    total=Counter()
    for counts in per_message.values():total.update(counts)
    n_all=sum(total.values());global_all=[sum(n for (ctx,y),n in total.items() if y==k) for k in range(5)]
    context_all=Counter()
    for (context,y),n in total.items():context_all[context]+=n
    folds={}
    for name,heldout in per_message.items():
        n_hold=sum(heldout.values());assert n_hold>0
        n_train=n_all-n_hold;assert n_train>0
        own_context=Counter();own_y=[0]*5
        for (ctx,y),n in heldout.items():own_context[ctx]+=n;own_y[y]+=n
        baseline_y=[global_all[k]-own_y[k] for k in range(5)]
        assert sum(baseline_y)==n_train
        conditional_ll=baseline_ll=lift=0.0;unseen=0;distinct_heldout=set()
        for (ctx,y),n in sorted(heldout.items()):
            trained_y=total[ctx,y]-heldout[ctx,y]
            trained_ctx=context_all[ctx]-own_context[ctx]
            assert 0<=trained_y<=trained_ctx
            p_cond=(trained_y+1)/(trained_ctx+5)
            p_global=(baseline_y[y]+1)/(n_train+5)
            conditional_ll+=n*math.log(p_cond);baseline_ll+=n*math.log(p_global)
            lift+=n*math.log(p_cond/p_global)
            unseen+=n*(trained_ctx==0);distinct_heldout.add(ctx)
        folds[name]={'valid_heldout_events':n_hold,'valid_training_events':n_train,
                     'mean_log_predictive_lift':lift/n_hold,
                     'mean_conditional_log_likelihood':conditional_ll/n_hold,
                     'mean_global_log_likelihood':baseline_ll/n_hold,
                     'unseen_context_events':unseen,'distinct_heldout_contexts':len(distinct_heldout),
                     'training_global_output_counts':baseline_y}
        if retain:
            folds[name]['heldout_counts']=[{'input_tuple':ctx,'output':y,'count':n} for (ctx,y),n in sorted(heldout.items())]
    score=sum(fold['mean_log_predictive_lift'] for fold in folds.values())/len(folds)
    return score,folds


def evaluate(messages,cells,plans,retain=False):
    metrics,details={},{}
    for setting in SETTINGS:
        counts=event_counts(messages,cells,plans,setting);score,folds=loo(counts,retain)
        key='setting_'+str(setting['id']);metrics[key]=score
        details[key]={'setting':setting,'equal_message_mean_log_lift':score,'folds':folds}
    return metrics,details


def synthetic_packet(rows):
    message={'rows':[''.join(map(str,row)) for row in rows],'glyphs':[],'trigrams':[]}
    coords=[]
    for r,row in enumerate(rows):
        for c in range(len(row)):
            message['glyphs'].append({'row':r,'col':c,'x2':2*c+r%2});coords.append((r,c))
    assert len(coords)%3==0
    for j in range(0,len(coords),3):
        cs=coords[j:j+3];ds=[rows[r][c] for r,c in cs]
        message['trigrams'].append({'coordinates':cs,'value':25*ds[0]+5*ds[1]+ds[2]})
    return message


def fixtures():
    # Fixed no-wrap nearest-pair sum rule; missing boundary parent gets an
    # independent source value, never used as a padded eligible event.
    pos_rng=random.Random(710001);noise_rng=random.Random(710002)
    positive,negative={},{}
    for m in range(9):
        rows=[[pos_rng.randrange(5) for _ in range(39)]]
        for r in range(1,12):
            previous={2*c+(r-1)%2:value for c,value in enumerate(rows[-1])}
            row=[]
            for c in range(39):
                x2=2*c+r%2;parents=[previous.get(x2-1),previous.get(x2+1)]
                row.append(sum(parents)%5 if all(p is not None for p in parents) else pos_rng.randrange(5))
            rows.append(row)
        positive[str(m)]=synthetic_packet(rows)
        negative[str(m)]=synthetic_packet([[noise_rng.randrange(5) for _ in range(39)] for _ in range(12)])
    plans,coverage=prepare(positive)
    pos_cells={name:{(r,c):int(value) for r,row in enumerate(message['rows']) for c,value in enumerate(row)} for name,message in positive.items()}
    neg_cells={name:{(r,c):int(value) for r,row in enumerate(message['rows']) for c,value in enumerate(row)} for name,message in negative.items()}
    pmetrics,_=evaluate(positive,pos_cells,plans);nmetrics,_=evaluate(negative,neg_cells,plans)
    assert pmetrics['setting_0']>1.0 and pmetrics['setting_0']>nmetrics['setting_0']+1.0
    # Every fixture event matches actual physical x2 offsets and header masks,
    # including time reversal and two opposite third-parent choices.
    checked=0
    for name,message in positive.items():
        x2={(g['row'],g['col']):g['x2'] for g in message['glyphs']}
        owner={tuple(rc):j for j,t in enumerate(message['trigrams']) for rc in t['coordinates']}
        for setting in SETTINGS:
            for target,parents in plans[name,setting['id']]:
                r,c=target
                assert all(pr==r+setting['parent_row_delta'] for pr,pc in parents)
                assert [x2[parent]-x2[target] for parent in parents]==list(setting['parent_x2_offsets'])
                assert all(owner[rc]>=setting['trim'] for rc in (target,)+parents)
                checked+=1
    rename=(4,2,0,3,1)
    renamed={name:{rc:rename[d] for rc,d in cells.items()} for name,cells in pos_cells.items()}
    changed,_=evaluate(positive,renamed,plans)
    assert all(abs(pmetrics[k]-changed[k])<1e-12 for k in pmetrics)
    # Deliberate heldout-only context must NOT enter its training estimates.
    small={'heldout':Counter({((4,4),3):10}),
           'trainA':Counter({((0,0),0):10}), 'trainB':Counter({((0,0),1):10})}
    score,folds=loo(small)
    assert folds['heldout']['training_global_output_counts']==[10,10,0,0,0]
    assert folds['heldout']['unseen_context_events']==10
    assert abs(folds['heldout']['mean_log_predictive_lift']-math.log((1/5)/(1/25)))<1e-12
    # Compare subtractive implementation with independently assembled8-fold
    # (here3-message) training counters and literal event-by-event probabilities.
    direct=[]
    for held_name,hold in small.items():
        train=Counter()
        for name,counts in small.items():
            if name!=held_name:train.update(counts)
        train_n=sum(train.values());train_y=[sum(n for (ctx,y),n in train.items() if y==k) for k in range(5)]
        values=[]
        for (ctx,y),n in hold.items():
            ctx_n=sum(count for (c,yy),count in train.items() if c==ctx)
            values.extend([math.log(((train[ctx,y]+1)/(ctx_n+5))/((train_y[y]+1)/(train_n+5)))]*n)
        direct.append(sum(values)/len(values))
    assert abs(score-sum(direct)/len(direct))<1e-12
    # Common83 reconstruction changes digits/context statistics, as required.
    rng=random.Random(710003);synthetic={}
    for m in range(3):
        message=synthetic_packet([[0]*39 for _ in range(8)])
        for t in message['trigrams']:t['value']=rng.randrange(83)
        synthetic[str(m)]=message
    synth_plans,_=prepare(synthetic);labels=list(range(83));rng.shuffle(labels)
    orig,_=evaluate(synthetic,{n:reconstruct(m,list(range(83))) for n,m in synthetic.items()},synth_plans)
    perm,_=evaluate(synthetic,{n:reconstruct(m,labels) for n,m in synthetic.items()},synth_plans)
    assert orig!=perm
    return {'synthetic_CA_rule':'Next row=(nearest left+nearest right)mod5; independent boundary values, excluded from eligible missing-parent events; nine independently seeded messages.',
            'CA_positive_down_pair_lift':pmetrics['setting_0'],
            'independent_rows_negative_down_pair_lift':nmetrics['setting_0'],
            'seeds':{'CA':710001,'independent_rows':710002,'83_recode':710003},
            'physical_geometry_masks':f'{checked} fixture events verify exactx2 parents, both time directions, third-parent choices and original48-cell header masking',
            'no_heldout_leak':{'training_global_counts':folds['heldout']['training_global_output_counts'],
                               'heldout_only_context_events':10,'conditional_probability':1/5,'direct_training_oracle':True},
            'five_color_renaming':'All12 scores invariant within1e-12 under permutation[4,2,0,3,1]; no redundant symbol-bank menu',
            'common83_recode':'Synthetic score menu changes under common83-label reconstruction; not relabel-invariant in this null',
            'scope':'Independent synthetic implementation/capacity checks before Eye scoring. Not fresh Eye holdout, author provenance or unknown-key recovery.'}


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--root-inputs',type=Path,default=ROOT_INPUTS)
    ap.add_argument('--nulls',type=int,default=199);ap.add_argument('--seed',type=int,default=SEED)
    args=ap.parse_args();assert args.nulls>=199;start=time.monotonic()
    work=Path(__file__).resolve().parents[1];root=args.root_inputs.resolve()
    paths=[root/'notes/IDEAS.md',root/'data/research-map.json',root/'scripts/tier1_circulation.py']
    inputs=[receipt(path) for path in paths];assert 'A71' in paths[0].read_text(encoding='utf8')
    checks=fixtures();print('A71 synthetic CA/noise, exactstagger/mask/time/stencil, leaveout oracle and color-invariance fixtures passed BEFORE Eyes',flush=True)
    packet=root/'data/derived/messages.json';inputs.append(receipt(packet));messages=json.loads(packet.read_text(encoding='utf8'))['messages']
    plans,coverage=prepare(messages)
    output=work/'results/tier1_cellular_rows_20261010';output.mkdir(parents=True,exist_ok=True)
    base={'idea':'A71','tier':1,'date':'2026-10-10',
          'hypothesis':'Original physical rows are successive generations of a small5-state local cellular automaton.',
          'method_declared_before_Eye_values':True,
          'duplicate_check':{'aki-25cell-machine':'Abstract25-cell register permutations/taps, not adjacent physical-row prediction.',
                             'aki-25cell-kalevala-screen':'Output-source windows under those fixed register movements/reset inventories, not categorical row transitions.',
                             'A66':'Local vector-field loop circulation, not conditional tuple-output prediction.',
                             'ledger':'A71 RUNNING before evaluation; named ledger/map/source preflight found no exact local-row LOMO CA score.'},
          'menu':{'settings':list(SETTINGS),'count':12,'symbol_renaming':'No bank: categorical score is invariant to any common5-color bijection.',
                  'geometry':'x2=2col+rowparity, exact adjacent parent-row x2 positions. Ordered parent offsets[-1,+1],[-3,-1,+1],[-1,+1,+3]. No nearest replacements, zero padding, cropping, wrap or extraD4.',
                  'mask':'Full/header16 canonical ownership; target and ALL parents must exist/unmasked. Eligibility/coverage computed before glyph counts.',
                  'eligibility':'Require>=10 valid events in EVERY message/setting from geometry; fail preflight if any coverage inadequate.',
                  'score':'Leave1messageout: conditional p=(other-message tuple/output count+1)/(other-message tuple count+5); global p=(same eligible training-event output count+1)/(same training event total+5). Mean log(p_cond/p_global) per heldout message, equal9-message mean.',
                  'unknown_context':'Conditional uniform1/5 from Laplace1; no context removal or fitted smoothing.',
                  'primary':'Maximum equal-message mean log-predictive lift across all12 settings; identical complete fitting/scoring procedure in every matched control.'},
          'coverage_by_message_setting':coverage,'implementation_checks':checks,
          'limitations':['A bounded categorical local-row screen, not a complete CA decoder, unknown rule/key recovery or exclusion of cellular automata.',
                         'Count training is inherent in the predeclared predictor; stencils, geometry, smoothing and baseline are fixed. No ASCII/corpus/letter/codebook fitting.',
                         'LOMO excludes its message counts mechanically, but all9 messages are public/exposed and repeatedly reused. Folds are diagnostics, not fresh independent heldout evidence or a Tier2 recovery gate.',
                         'Null reconstructs constrained83-label trigrams and retains known equality/headers/masks; simple5-color rename alone is invariant and not a meaningful null.',
                         '199 controls give1/200 resolution; complete12-setting maximum corrected, accumulated idea-search selection uncorrected.']}
    if min(n for by_setting in coverage.values() for n in by_setting.values())<10:
        base.update(status='UNCLEAR',null={'trials':0,'p_add_one_menu':None},
                    numerical_line='A71 UNCLEAR geometry preflight:at least one message/setting has fewer than10 events;0 predictive scores/0 nulls.',
                    elapsed_seconds=time.monotonic()-start)
        generated={}
    else:
        print('All108 message/setting coverages>=10 BEFORE glyph predictive scoring',flush=True)
        identity=list(range(83));cells={name:reconstruct(message,identity) for name,message in messages.items()}
        assert all(cells[name][r,c]==int(d) for name,message in messages.items() for r,row in enumerate(message['rows']) for c,d in enumerate(row))
        observed,actual=evaluate(messages,cells,plans,True);winner=max(observed,key=lambda k:(observed[k],-int(k.split('_')[1])))
        rows=[{'metrics':observed,'maximum':observed[winner],'winning_setting':winner}];controls=[];rng=random.Random(args.seed)
        for j in range(args.nulls):
            labels=list(range(83));rng.shuffle(labels);controls.append(labels)
            recoded={name:reconstruct(message,labels) for name,message in messages.items()}
            metrics,_=evaluate(messages,recoded,plans)
            key=max(metrics,key=lambda k:(metrics[k],-int(k.split('_')[1])))
            rows.append({'metrics':metrics,'maximum':metrics[key],'winning_setting':key})
            if (j+1)%25==0:print(f'null {j+1}/{args.nulls}',flush=True)
        exceed=sum(row['maximum']>=observed[winner]-1e-12 for row in rows[1:]);p=(exceed+1)/(args.nulls+1)
        gen=output/'generated';gen.mkdir(exist_ok=True)
        (gen/'NULL.json').write_text(json.dumps({'rows':rows,'common83_labels':controls},separators=(',',':'))+'\n',encoding='utf8')
        (gen/'ACTUAL_COUNTS.json').write_text(json.dumps(actual,separators=(',',':'))+'\n',encoding='utf8')
        generated={path.name:receipt(path) for path in sorted(gen.iterdir()) if path.is_file()}
        compact={key:{**record,'folds':{name:{k:v for k,v in fold.items() if k!='heldout_counts'} for name,fold in record['folds'].items()}} for key,record in actual.items()}
        line=f'A71 {"SIGNAL" if p<=.01 else "NOTHING"}:12 row-CA settings;maxLOMOlift={observed[winner]:.9f};null{exceed}/{args.nulls},p={p:.3f}; fixedstencils/Laplace1, no fresh holdout claim.'
        base.update(status='SIGNAL' if p<=.01 else 'NOTHING',observed=compact,winning_setting=winner,
                    null={'trials':args.nulls,'seed':args.seed,'policy':'One common uniform0..82 original-label bijection across all9messages; reconstruct its canonical3base5 digits at true physical coordinates. All equality/noadjacent-label/shared-header/length/mask/coverage structure retained.',
                          'whole_menu':'Same12-setting maximum of fullLOMO score, including refitting other8-message counts per fold in every trial; conservative ties within1e-12.',
                          'exceedances':exceed,'p_add_one_menu':p,'null_min':min(row['maximum'] for row in rows[1:]),'null_max':max(row['maximum'] for row in rows[1:]),
                          'signal_rule':'Primary full-menu p<=.01 only; no selected-fold or symbolic-validity promotion.'},
                    numerical_line=line,elapsed_seconds=time.monotonic()-start)
    (output/'RESULT.json').write_text(json.dumps(base,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    manifest={'idea':'A71','inputs':inputs,'owned_paths':['scripts/tier1_cellular_rows.py','results/tier1_cellular_rows_20261010/**'],
              'script':receipt(Path(__file__).resolve()),'generated':generated,'dependencies':'Python stdlib only; root named scripts read only for duplicate scope, no imported/executed helper or game/source code.',
              'seed':args.seed,'regeneration_command_powershell':f"python '{Path(__file__).resolve()}' --root-inputs '{root}' --nulls {args.nulls} --seed {args.seed}"}
    (output/'INPUTS.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf8')
    print(base['numerical_line'],flush=True);print(f'elapsed_seconds={base["elapsed_seconds"]:.3f}',flush=True)


if __name__=='__main__':main()
