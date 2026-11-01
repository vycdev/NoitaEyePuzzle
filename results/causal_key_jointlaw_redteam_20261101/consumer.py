"""Final consumer: report parser first, then independent inverse/constraint laws."""
import json
from collections import Counter
from functools import lru_cache
import itertools

def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()+b'\n'

def render(obj):
    return (b'# Step834 complete finite law\n\nVerdict: '+obj['decision']['law'].encode()+
            b'\n\n```json\n'+canonical(obj)+b'```\n')

def parse(report):
    prefix=b'# Step834 complete finite law\n\nVerdict: '
    if not report.startswith(prefix) or not report.endswith(b'```\n'):
        raise ValueError('REPORT_FRAME')
    head,body=report[len(prefix):].split(b'\n\n```json\n',1)
    obj=json.loads(body[:-4])
    return head.decode(),obj

@lru_cache(None)
def constraint_law(model,a,b,coupling):
    # Count assignments compatible with each DESIRED pair of wires. This does
    # not generate responses or call either physical/recursive producer.
    wires=[''.join(map(str,w)) for w in itertools.product(range(3),repeat=3)]
    counts=[]
    for left in wires:
        for right in wires:
            required={}
            possible=True
            for body,(source,wire) in enumerate(((a,left),(b,right))):
                previous=0
                for time in range(3):
                    image=int(wire[time])
                    if image==previous:
                        possible=False
                        break
                    low,high=tuple(x for x in range(3) if x!=previous)
                    coin=int(source[time]) ^ (image==high)
                    context=('P',source[:time]) if model=='P' else ('F',time,previous)
                    if coupling=='independent':
                        context=(body,context)
                    if context in required and required[context]!=coin:
                        possible=False
                        break
                    required[context]=coin
                    previous=image
                if not possible:
                    break
            counts.append((128 >> len(required)) if possible else 0)
    return counts

def consume(report):
    errors=[]
    evidence=dict(parser_entered=True,consumer_entered=True,oracle_byte_comparison_before_consumer=False,
                  physical_audit_charge=2304)
    try:
        headline,obj=parse(report)
    except Exception as exc:
        return dict(ok=False,errors=['INTERFACE:'+str(exc)],**evidence)
    evidence['parsed']=True
    def check(condition,code):
        if not condition and code not in errors:
            errors.append(code)
    try:
        sources=['']+[''.join(x) for x in itertools.product('01',repeat=3)]
        wires=[''.join(x) for x in itertools.product('012',repeat=3)]
        check(obj['schema']=='step834.v1','SCHEMA')
        check(obj['domain']==dict(N=3,A=2,L=3,keys=128,sources=sources,wires=wires),'DOMAIN')
        naming=obj['naming']
        check(sorted(naming)==[0,1,2] and obj['reset']==naming[0],'NAMING_RESET')
        inverse={str(y):str(x) for x,y in enumerate(naming)}
        table={}
        for row in obj['rows']:
            model,key,source=row['m'],row['k'],row['s']
            check(model in ('P','F') and key in range(128) and source in sources,'ROW_ID')
            ident=(model,key,source)
            check(ident not in table,'DUPLICATE_ROW')
            wire=''.join(inverse[y] for y in row['w'])
            table[ident]=wire
            check(len(wire)==len(source) and len(row['tr'])==len(source),'WIRE_LENGTH')
            previous=0
            decoded=''
            for t,ychar in enumerate(wire):
                y=int(ychar)
                check(y!=previous,'PHYSICAL_NO_DOUBLE')
                # Explicit tree slots, distinct from producer arithmetic.
                path=1
                for char in source[:t]:
                    path=2*path+int(char)
                slot=path-1 if model=='P' else (0 if t==0 else 3*t-2+previous)
                bit=(key//2**slot)%2
                natural=tuple(label for label in (0,1,2) if label!=previous)
                if y in natural:
                    decoded+=str(natural.index(y)^bit)
                check(row['tr'][t]==[t,source[:t],previous,slot,bit,y],'PHYSICAL_CONTEXT_TRACE')
                previous=y
            check(decoded==source==row['d'],'PHYSICAL_INVERSE_REENCRYPT')
        expected_ids={(m,k,s) for m in ('P','F') for k in range(128) for s in sources}
        check(set(table)==expected_ids,'ALL_RESPONSE_ROWS')
        evidence['response_rows']=len(table)
        if set(table)==expected_ids:
            for model in ('P','F'):
                for source in sources[1:]:
                    one=Counter(table[model,k,source] for k in range(128))
                    check(len(one)==8 and set(one.values())=={16},'SINGLE_WORD_UNIFORM')
            funcs={m:Counter('|'.join(table[m,k,s] for s in sources) for k in range(128)) for m in ('P','F')}
            support=obj['support']
            # Compare canonical JSON because integer histogram keys parse as strings.
            check(canonical(support['functions'])==canonical(funcs),'FUNCTION_MULTIPLICITIES')
            p,f=set(funcs['P']),set(funcs['F'])
            check((len(p),len(f),len(p&f),len(p-f),len(f-p))==(128,64,64,64,0),'DETERMINISTIC_SUPPORT')
            expected=dict(sizes=[len(p),len(f)],intersection=len(p&f),p_only=len(p-f),f_only=len(f-p),
                          relation='F_PROPER_SUBSET_P',entropy_bits={'P':7.0,'F':6.0},
                          duplicate_multiplicities={'P':{'1':128},'F':{'2':64}},
                          witness={'shared':min(p&f),'prefix_only':min(p-f)})
            for field,value in expected.items():
                check(canonical(support[field])==canonical(value),'SUPPORT_'+field)
            # Naming is normalized here; report support is also canonical-coordinate.
            if obj['companion']=='padding_flip':
                check(all(table['F',k,s]==table['F',k^2,s] for k in range(128) for s in sources),'PADDING_FLIP')
        lawrows={}
        for law in obj['laws']:
            ident=(law['m'],law['a'],law['b'])
            check(ident not in lawrows,'DUPLICATE_PAIR')
            lawrows[ident]=law['n']
        check(set(lawrows)=={(m,a,b) for m in ('P','F') for a in sources[1:] for b in sources[1:]},'ALL_ORDERED_PAIRS')
        for (m,a,b),counts in lawrows.items():
            check(len(counts)==729,'ALL_ZERO_CELLS')
            check(all(type(n)==int and n>=0 for n in counts) and sum(counts)==128,'PROBABILITY_MASS')
            check(counts==constraint_law(m,a,b,obj['coupling']),'SHARED_CONTEXT_JOINT_LAW')
        evidence['pair_tables']=len(lawrows)
        check(obj['coupling'] in ('shared','independent'),'COUPLING')
        sums={}
        for m in ('P','F'):
            counts=lawrows[m,'000','100']
            fields=[0,0,0,0]
            for i,n in enumerate(counts):
                x,y=wires[i//27],wires[i%27]
                for j,event in enumerate((x[0]!=y[0],x[1]==y[1],x[2]==y[2],x[1]==y[1] and x[2]==y[2])):
                    fields[j]+=n*event
            sums[m]=dict(zip(('first_different','second_equal','third_equal','joint'),fields))
            sums[m]['joint_probability']=[fields[3],128]
        check(obj['summary']==sums,'REPORT_PROBABILITY')
        true_law='NO_CONTRAST' if obj['coupling']=='independent' else 'SHARED_KEY_CONTRAST'
        check(headline==true_law,'REPORT_HEADLINE')
        expected_decision=dict(status='EXACT',law=true_law,fork=[sums['P']['joint'],sums['F']['joint']],support='F_PROPER_SUBSET_P')
        check(obj['decision']==expected_decision,'FINAL_DECISION')
        check(obj['completion']=='COMPLETE','CAP_CANNOT_BE_EXACT')
        if obj['coupling']=='shared':
            check([sums['P']['joint'],sums['F']['joint']]==[16,32],'FORK')
        else:
            check(all(lawrows['P',a,b]==lawrows['F',a,b] for a in sources[1:] for b in sources[1:]),'INDEPENDENT_NO_CONTRAST')
    except Exception as exc:
        errors.append('SEMANTIC_EXCEPTION:'+type(exc).__name__+':'+str(exc))
    return dict(ok=not errors,errors=errors,**evidence)
