#!/usr/bin/env python3
import hashlib, json, itertools
from pathlib import Path
ROOT=Path(__file__).resolve().parent
G=ROOT/'generated'; G.mkdir(exist_ok=True)
MASK='1'*24+'0'*4+'1'*4+'0'*4+'1'*13

def count(s):
    if len(s)!=49 or set(s)-set('01'): raise ValueError('carrier')
    start=s.find('0',24); first=None if start<0 else start
    any13='1'*13 in s[24:]
    ret=first is not None and '1'*13 in s[first+1:]
    bursts=[];i=24
    while i<49:
        if s[i]=='1': i+=1;continue
        j=i
        while j<49 and s[j]=='0': j+=1
        if i>0 and s[i-1]=='1' and j<49: bursts.append(j-i)
        i=j
    return {'mask':s==MASK,'any13':any13,'return13':ret,'bursts':bursts}

def independent(s):
    chunks=[(c,len(list(g))) for c,g in itertools.groupby(s)]
    first=s.find('0',24)
    runs=[]; cursor=0
    for c,n in chunks:
        end=cursor+n
        if c=='0' and cursor>=24 and cursor>0 and end<49: runs.append(n)
        cursor=end
    return {'mask':s==MASK,'any13':max([len(x) for x in s[24:].split('0')],default=0)>=13,'return13':first>=0 and max([len(x) for x in s[first+1:].split('0')],default=0)>=13,'bursts':runs}

def digest(record): return hashlib.sha256(json.dumps(record,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def record(name,s):
    obj={'id':name,'bits':s,'metrics':count(s)};obj['sha256']=digest(obj);return obj

def validate(rows,expected):
    if len(rows)!=len(expected): raise ValueError('record count')
    if len({r['id'] for r in rows})!=len(rows): raise ValueError('duplicate id')
    if {r['id'] for r in rows}!=set(expected): raise ValueError('ids')
    for r in rows:
        h=r['sha256']; obj={k:v for k,v in r.items() if k!='sha256'}
        if digest(obj)!=h: raise ValueError('hash')
        if independent(r['bits'])!=r['metrics']: raise ValueError('semantic metrics')
        if r['bits']!=expected[r['id']]: raise ValueError('carrier mismatch')
    return {r['id']:independent(r['bits']) for r in sorted(rows,key=lambda x:x['id'])}

def main():
    cases={'k0':'1'*49,'all_unequal':'1'*24+'0'*25,'run13':'1'*24+'0'+'1'*13+'0'*11,'run17':'1'*24+'0'+'1'*17+'0'*7,'mixed':'1'*24+'0'*2+'1'+'0'*13+'1'+'0'*8,'mask':MASK,'broken':MASK[:40]+'0'+MASK[41:],'censored':'1'*24+'0'*4+'1'*4+'0'*17,'burst17':'1'*24+'0'*17+'1'*8,'mixed_2_13_17':'1'*3+'0'*2+'1'+'0'*13+'1'+'0'*17+'1'*12}
    rows=[record(k,v) for k,v in cases.items()];path=G/'carriers.jsonl';path.write_text(''.join(json.dumps(r,sort_keys=True)+'\n' for r in rows))
    loaded=[json.loads(x) for x in path.read_text().splitlines()]; table=validate(loaded,cases)
    assert table['k0']=={'mask':False,'any13':True,'return13':False,'bursts':[]}
    assert table['mask']['bursts']==[4,4] and table['mask']['mask'] and not table['broken']['mask']
    faults={'missing':loaded[:-1], 'duplicate':loaded[:-1]+[loaded[0]], 'semantic':json.loads(json.dumps(loaded))}
    faults['semantic'][0]['metrics']['any13']=False; rr=faults['semantic'][0];rr['sha256']=digest({k:v for k,v in rr.items() if k!='sha256'})
    rejected={}
    for name,bad in faults.items():
        try: validate(bad,cases)
        except ValueError as e: rejected[name]=str(e)
        else: raise RuntimeError('validator accepted '+name)
    report={'cases':table,'rejections':rejected}; (ROOT/'INSTRUMENT.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    # Rebuild independently after clean JSON reload.
    assert json.dumps(validate([json.loads(x) for x in path.read_text().splitlines()],cases),sort_keys=True)==json.dumps(table,sort_keys=True)
    print(json.dumps(rejected))
if __name__=='__main__':main()
