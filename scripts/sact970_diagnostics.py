"""Post-pilot component probes; no regrading or owner-gate credit."""
from sact970_model import *

def main():
    boundary('stage2_diagnostics_start');tic=time.monotonic()
    families=[r['family'] for r in read(D/'PILOT_RESULTS.json')['families'] if r['label']!='FAMILY_SOLVES']
    protocol=dict(families=families,cap_seconds=12,
       arms=['A: all true action maps; labels/readers/origin unknown','R: true ordered reader bank/origin; labels/family parameters unknown'],
       role='Post-pilot localization only; no model tuning, pipeline change, regrading or recovery-gate credit.',workers=1)
    write(D/'DIAGNOSTIC_PROTOCOL.json',protocol)
    rows=[]
    for family in families:
        name=NAMES[family];ident=f'P_{name}_0'
        p=read(G/'inputs'/f'{ident}.json');a=read(G/'answers'/f'{ident}.json')
        for arm in ('A','R'):
            tag=f'D_{name}_{arm}';fixed={'swaps':a['key']['swaps']} if arm=='A' else {'read':a['key']['read']}
            path=G/'inputs'/f'{tag}.txt'
            native_input(path,p,a['source']['pt'],family,12,970601000+10*family+(arm=='R'),fixed)
            result=run_native(tag,path,12);valid=False
            if result.get('key'):
                legal(result['key']);family_legal(family,result['key'])
                assert encrypt(result['key'],a['source']['pt'])==p['cipher'];valid=True
            rows.append(dict(family=family,name=name,arm=arm,status=result['status'],seconds=result['seconds'],valid=valid,
                         output=pin(G/'outputs'/f'{tag}.json'),seal=pin(G/'outputs'/f'{tag}.SEAL.json')))
    write(D/'COMPONENT_PROBES.json',dict(rows=rows,no_regrading=True))
    charge('stage2_diagnostic_administration',max(0,time.monotonic()-tic-sum(read(G/'outputs'/f"D_{r['name']}_{r['arm']}.SEAL.json")['wall_seconds'] for r in rows)))
    boundary('stage2_diagnostics_complete');print('Component probes sealed',flush=True)

if __name__=='__main__':main()
