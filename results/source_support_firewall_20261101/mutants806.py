"""Planted faults tested as actual membership/report decisions."""
import ast,json
import support806 as support
import historical806 as historical
import report806 as report
import validate806 as validator

def noise_capped_zero(p,text):
    if support.tree_reason(p,text):return False
    for M,starts,children in support.candidates(p):
        writers=support.writer_map(p,M,starts,children)
        for i,row in enumerate(writers):
            for t,term in enumerate(row):
                if term is None:
                    row[t]=('base',t)
                    for j,(clock,g,ch) in enumerate(p['forks']):
                        if clock==t:
                            for h,group in enumerate(ch):
                                if i in group:row[t]=('fork',j,h)
        if support.visible_values(p,text,writers) is not None:return True
    return False

def fork_only(p,text):
    return all(text[i][p['prefix'][k]]!=text[j][p['prefix'][k]] for k,(i,j) in enumerate(( (i,j) for i in range(9) for j in range(i+1,9))))

def controls(records,local,source):
    out=list(local['examples'].values())
    prefix=records[2]
    rejected=next(f for f in records if f.get('zero_certificate',{}).get('kind')=='fork_inequality')
    out.append({'id':'omitted_fork_conditions','expected':False,'actual':support.member(rejected['p'],rejected['text'],accepted=False)['member'],'context':'literal rejected history with a hidden fork injection'})
    out.append({'id':'omitted_prefix_and_background','expected':False,'actual':fork_only(prefix['p'],prefix['text']),'context':'joint deletion of prefix equalities and shared background bindings'})
    low=records[1]
    out.append({'id':'noise_capped_as_zero','expected':True,'actual':noise_capped_zero(low['p'],low['text']),'context':'full original candidate range, all positive substitutions incorrectly forbidden'})
    # An isolated prefix equality deletion leaves shared background in force.
    redundant={'id':'isolated_omitted_prefix','expected':False,'actual':fork_only(prefix['p'],prefix['text']) and support.member(prefix['p'],prefix['text'],accepted=False)['member'],'classification':'redundant isolated restriction'}
    code=historical.selected('encoder_template795.py',['source'])
    needle='M.add(obs == token).only_enforce_if(edited.Not())'
    assert code.count(needle)==1
    mutated=code.replace(needle,'M.add(obs == token)')
    scope={};exec(compile(mutated,'<owned no-exemption mutant>','exec'),scope)
    positive=records[0]
    result=historical.compiled(positive['p'],positive['text'],scope['source'])
    out.append({'id':'edited_coordinate_exception_omitted','expected':True,'actual':result['member'],'context':result})
    assert all(row['expected']!=row['actual'] for row in out)
    assert redundant['expected']==redundant['actual']
    return out,redundant

def pipeline(records,local,rows,directory):
    directory.mkdir(parents=True,exist_ok=False)
    for row in rows:
        controls=[row]
        label='FAILED_CONTROL' if row['expected']!=row['actual'] else 'SOURCE_SUPPORT_EQUIVALENCE'
        raw={'label':label,'records':records,'local':local,'control_results':controls,'claimed':report.totals(records)}
        wire=json.loads(json.dumps(raw));final=report.finalize(wire)
        text=report.render(final);parsed=report.parse(text)
        assert validator.validate(records,parsed,local['counts'],label,controls)
        (directory/(row['id']+'.md')).write_text(text)
    return len(rows)
