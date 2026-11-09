"""Preserve full addback certificates as ignored bulk; publish compact receipts."""
from cf1232_common import *
def main():
    p=R/'ADDBACK1232.json';x=read(p)
    bulk=G/'outputs/ADDBACK1232_FULL.json'
    if 'detail' in x:x=read(bulk)
    else:bulk.write_bytes(p.read_bytes())
    rows=[]
    for panel in x['rows']:
        rr=[]
        for call in panel['rows']:
            r=call['root'];keys=r['rows'];bad=next((z for z in keys if z['status']=='REJECTS'),None)
            if bad:bad={k:v for k,v in bad.items() if k!='cells'}
            rr.append(dict(window=call['window'],included=call['included'],status=r['status'],seconds=r['seconds'],surviving_keys=[z['key'] for z in keys if z['status']=='SURVIVES'],first_key_failure=bad))
        rows.append({k:v for k,v in panel.items() if k!='rows'}|dict(rows=rr))
    dump('ADDBACK1232',dict(utc=x['utc'],copyfree_survivors=x['copyfree_survivors'],rows=rows,detail=pin(bulk),protocol=x['protocol'],necessary_only=True,format_note='All numerical calls completed before the prospective artifact-budget check rejected an oversized7.4MB receipt. Full certificates are preserved byte-for-byte in ignored bulk; no call repeated or verdict changed.'))
    dump('ADDBACK_SUMMARY1232',dict(utc=utc(),calls=sum(len(z['rows']) for z in rows),Eye=[dict(design=z['design'],mode=z['mode'],first_killing_window=z['first_killing_window'],killing_windows=[r['window'] for r in z['rows'] if r['status']=='REJECTS'])for z in rows if z['packet']=='Eye'],parent_panels=len([z for z in rows if z['packet']!='Eye']),all_cumulative_Eye_killed_by_0_plus_1=all(z['first_killing_window']==1 for z in rows if z['packet']=='Eye' and z['mode']=='cumulative'),detail=pin(bulk)))
    checkpoint('stage5 compact addback certificates; preserve full detail as ignored bulk')
if __name__=='__main__':main()
