import faulthandler;faulthandler.enable()
import sys,time,traceback,hashlib
print('ENTRY',flush=True)
from core import ROOT,UNIT,STREAMS,contexts,Meter,pipeline,write,dump,strict,same,visit
from controls import ROSTER,control_spec

def output(label,impl,actual):
    folder=ROOT/'generated'/label
    assert not folder.exists(),'absent-storage prerequisite'
    folder.mkdir()
    meter=Meter(folder/'meter.json',1)
    started=time.process_time()
    try:
        result=pipeline(impl,contexts('full',actual),meter)
        report=result['report'];streams={k:report[k] for k in ['graph','path','physical','inverse','observer','decision','metadata']}
        streams.update(report=report,parsed=result['parsed'],C=result['C'],witness=result['witness'])
        sizes={};hashes={}
        for k in STREAMS:
            data=result['encoded'] if k=='report' else dump(streams[k]);(folder/(k+'.json')).write_bytes(data)
            sizes[k]=len(data);hashes[k]=hashlib.sha256(data).hexdigest()
        assert sum(sizes.values())<=UNIT['serialize'][3]
        receipt={'label':label,'impl':impl,'actual':actual,'summary':report['summary'],'C':result['C'],
          'calls':meter.calls,'stream_bytes':sizes,'hashes':hashes,'parser_visits':meter.parser_visits,
          'cpu':time.process_time()-started,'status':'SEALED','storage_absent_at_entry':True}
        write(ROOT/(label+'_RECEIPT.json'),receipt)
        print(receipt['summary'],flush=True)
    finally:meter.save()

def controls():
    progress=[]
    for name in ROSTER:
        spec=control_spec(name);meter=Meter(ROOT/'generated/controls'/name/'meter.json',1/64);outcome=None;cert=None;message=None
        try:
            try:
                result=pipeline(spec['impl'],spec['ctx'],meter,spec['edit'],spec['syntax'])
                cert=result['C'];outcome=cert['verdict']
            except AssertionError as e:outcome='semantic';message=str(e)
            except (ValueError,UnicodeError) as e:outcome='syntax';message=str(e)
            receipt={'name':name,'expected':spec['expected'],'actual':outcome,'calls':meter.calls,'C':cert,'message':message}
            progress.append(receipt);write(ROOT/'CONTROLS.json',progress)
            assert outcome==spec['expected'],receipt
            assert meter.calls=={'parser':spec['promised_parser'],'C':spec['promised_C']},receipt
        finally:meter.save()
    assert len(progress)==len(ROSTER)
    print('CONTROLS',len(progress),'PASS',flush=True)

def compare(left,right,label):
    # One comparison parse per distinct stream file; no extra preparation/C pass.
    result=[];start=time.process_time()
    for k in STREAMS:
        a=(ROOT/'generated'/left/(k+'.json')).read_bytes();b=(ROOT/'generated'/right/(k+'.json')).read_bytes()
        assert a==b,(k,'bytes')
        pa=strict(a);pb=strict(b);assert same(pa,pb),(k,'semantics')
        visits=visit(pa)+visit(pb)
        result.append({'stream':k,'bytes_per_side':len(a),'bytes_equal':True,'semantics_equal':True,'parser_visits':visits})
    assert sum(x['parser_visits'] for x in result)<=2*UNIT['compare'][2]
    assert sum(x['bytes_per_side']*4 for x in result)<=2*UNIT['compare'][3]
    write(ROOT/(label+'.json'),{'left':left,'right':right,'streams':result,'cpu':time.process_time()-start,
      'bytes_per_side':sum(x['bytes_per_side'] for x in result),'status':'MATCH'})
    print(label,'MATCH',flush=True)

if __name__=='__main__':
    action=sys.argv[1]
    if action=='produce':output(sys.argv[2],sys.argv[3],sys.argv[4])
    elif action=='controls':controls()
    elif action=='compare':compare(*sys.argv[2:5])
    elif action=='probe':
        print('OWNED_PROBE_READY',flush=True);time.sleep(30)
    else:raise ValueError(action)
