"""Frozen integrated fault recipes. Run before the exact-domain pilot."""
import copy,json,hashlib
from pathlib import Path
import primary816 as A
import independent816 as B
from spec816 import CONTROL_ID

def render(decision):
    return '# Interval816 control report\nDecision: '+decision['decision']+'\n'+A.dump(decision)
def packet(row):
    return {'status':'EXACT','expected_count':1,'present_count':1,'record':row,
            'boundaries':A.boundary_vectors(),'copied_block':A.copied_witness()}
def replace_code(row,ds):
    row['digits']=ds;row['labels'],p=A.labels(ds,row['name']);row['length']=len(ds)
    k=0
    for d in ds:k=k*82+d
    N=82**len(ds)
    row['cylinder']={'k':k,'m':len(ds),'interval':[A.pack(A.F(k,N)),A.pack(A.F(k+1,N))]}
    row['final_previous']=A.rename(p,row['name'])
    try:row['decoded']=A.decode(row['labels'],row['a'],row['name'])[0]
    except ValueError:row['decoded']=None
def audit_to_report(p):
    # Exercise the serialized path, not an in-memory assertion alone.
    serialized=A.dump(p);p=json.loads(serialized)
    dec=B.assess(p);text=render(dec);parsed=B.parse_control(text)
    B.validate_control(p,dec,text)
    if parsed!=dec:raise AssertionError('parser')
    return p,dec,text
def streaming_probe(module):
    seen=[]
    def source():
        for i in range(5):seen.append(i);yield 0
        raise AssertionError('encoder read beyond emitting prefix')
    out=module.stream(source(),2)
    try:first=next(out)
    finally:out.close()
    assert first==0 and seen==list(range(5))
    return {'source_symbols_consumed':len(seen),'first_label':first,'EOF_seen':False}
def main(directory):
    directory=Path(directory);directory.mkdir(parents=True,exist_ok=False)
    good=packet(A.row(CONTROL_ID,2,[0]*5,'identity'))
    assert good['record']['digits']==[0,19]
    _,valid,report=audit_to_report(good)
    assert valid['decision']=='ENCODER_COMPLETE'
    receipts=[];full=[]
    def fault(name,change):
        p=copy.deepcopy(good);change(p)
        p,dec,text=audit_to_report(p)
        assert dec['decision']=='FAILED_CONTROL',name
        receipts.append({'fault':name,'detected':True,'decision':dec['decision'],
                         'errors':dec['errors'],'report_sha256':hashlib.sha256(text.encode()).hexdigest()})
        full.append({'fault':name,'packet':p,'decision':dec,'report':text})
    def rcode(p,ds):replace_code(p['record'],ds)
    fault('floor_lower_instead_of_ceiling',lambda p:rcode(p,[0,18]))
    fault('reversed_digit_order',lambda p:rcode(p,[19,0]))
    fault('omitted_leading_zero',lambda p:rcode(p,[19]))
    # On the second event, label20 has exclusion rank19, not20.
    def wrong_inverse(p):
        try:value=B.decode(B.emit([0,20])[0],2)[0]
        except ValueError:value=None
        p['record']['decoded']=value
    fault('wrong_inverse_exclusion_rank',wrong_inverse)
    fault('dropped_terminal_digit',lambda p:rcode(p,[0]))
    fault('omitted_EOF_refinement',lambda p:rcode(p,A.terminal(*A.interval([0]*5,2))[0]))
    fault('source_metadata',lambda p:p['record']['word'].__setitem__(-1,1))
    fault('source_length_metadata',lambda p:p['record'].__setitem__('source_n',4))
    fault('source_law_metadata',lambda p:p['record'].__setitem__('a',3))
    def empty_collision(p):
        p['record']=A.row('a2_n0_',2,[],'identity');replace_code(p['record'],[19])
    fault('empty_word_collision',empty_collision)
    fault('shared_prefix_trace',lambda p:p['record']['trace'][-1].__setitem__('digits',[1]))
    fault('copied_block_transport_claim',lambda p:p['copied_block'].__setitem__('automatic_transport',True))
    fault('out_of_range_output',lambda p:p['record']['labels'].__setitem__(0,83))
    fault('adjacent_double_output',lambda p:p['record']['labels'].__setitem__(1,p['record']['labels'][0]))
    fault('missing_record',lambda p:p.__setitem__('record',None))
    fault('missing_count',lambda p:p.__setitem__('present_count',0))
    fault('cap_as_exact',lambda p:p['record'].__setitem__('status','CAP'))
    fault('open_lower_boundary',lambda p:p['boundaries'].__setitem__('exact_cylinder_included',False))
    fault('closed_upper_boundary',lambda p:p['boundaries'].__setitem__('upper_point_excluded',False))
    fault('crossing_upper_boundary',lambda p:p['boundaries'].__setitem__('cross_upper_rejected',False))
    # Actual terminal mutation is valid as a DIFFERENT source, not invalid syntax.
    empty=A.encode([],2)[0];mutated=[19]
    assert empty==[55] and A.decode(mutated,2)[0]==[0] and B.decode(mutated,2)[0]==[0]
    mutation={'original_source':[],'original_labels':empty,'mutated_labels':mutated,
              'valid_source':[0],'classification':'DIFFERENT_VALID_SOURCE'}
    for name,dec,text in (
        ('report_tampering',valid,report.replace('Decision: ENCODER_COMPLETE','Decision: FAILED_CONTROL')),
        ('decision_tampering',{'decision':'ENCODER_COMPLETE','errors':['hidden']},report)):
        try:B.validate_control(good,dec,text)
        except ValueError:receipts.append({'fault':name,'detected':True,'decision':'FAILED_CONTROL'})
        else:raise AssertionError(name)
    # Both incomplete and noncanonical bodies must fail exact-body decoding.
    rejection=[]
    for name,cs in [('empty_body',[]),('dropped_terminal',[0]),('trailing_body',[55,55]),
                    ('initial_excluded_seed',[82]),('out_of_range',[83]),('double',[0,0])]:
        for module in (A,B):
            try:module.decode(cs,2)
            except ValueError:pass
            else:raise AssertionError(name)
        rejection.append(name)
    probes={'A':streaming_probe(A),'B':streaming_probe(B)}
    result={'status':'PASS','required_faults':len(receipts),'detected':len(receipts),
            'receipts':receipts,'terminal_mutation':mutation,'streaming_probes':probes,
            'invalid_or_incomplete_rejections':rejection,'rebuilds':0,'pre_pilot_repairs':0,
            'control_version':'v1'}
    (directory/'CONTROL_FULL.json').write_text(A.dump(full))
    (directory/'CONTROLS.json').write_text(A.dump(result))
    print(A.dump(result),flush=True)
if __name__=='__main__':
    import sys
    main(sys.argv[1])
