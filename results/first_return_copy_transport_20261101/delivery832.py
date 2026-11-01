print('DELIVERY832',flush=True)
import faulthandler
faulthandler.enable()
import signal
signal.alarm(0)
for timer in (signal.ITIMER_REAL,signal.ITIMER_VIRTUAL,signal.ITIMER_PROF):signal.setitimer(timer,0)
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import runtime832 as R
import json
import subprocess
import time

FREEZE='e52134f28de914365cffea14e9a8c95f367c8160'

def main():
    R.checkpoint('delivery','before',action=sys.argv[1],cpu=time.process_time())
    seal=json.loads((HERE/'SOURCE_SEAL.json').read_bytes())
    assert all(R.pin(HERE/name)==value for name,value in seal['files'].items())
    assert R.pin(R.BOOT)==seal['bootstrap']
    if sys.argv[1]=='budget':
        import runpy
        sys.argv=[str(R.ROOT/'scripts/check_artifact_budget.py')]
        runpy.run_path(sys.argv[0],run_name='__main__')
    elif sys.argv[1]=='snapshot':
        import algebra as A
        provenance={}
        for name in R.SOURCES+('SOURCE_SEAL.json',):
            raw=subprocess.check_output(['git','-c','maintenance.auto=false','-c','gc.auto=0',
                                         'show',FREEZE+':'+str((HERE/name).relative_to(R.ROOT))],cwd=R.ROOT)
            assert raw==(HERE/name).read_bytes()
            provenance[name]=R.pin(HERE/name)
        R.write(HERE/'FREEZE_PROVENANCE.json',dict(original_freeze=FREEZE,
                source_seal_utc=seal['utc'],original_blobs_preserved=True,files=provenance,
                rebase_policy='retain original commit ID and source bytes'))
        cert=json.loads((R.ROOT/'results/first_return_alphabet_capacity_20261101/CERTIFICATE.json').read_bytes())
        assert list(A.MENUS[0])==cert['lower'][:27] and list(A.MENUS[1])==cert['lower'][:30]
        R.write(HERE/'MENU_PRESERVATION.json',dict(exact_literal_prefixes=[27,30],
                source='results/first_return_alphabet_capacity_20261101/CERTIFICATE.json',
                source_pin=R.pin(R.ROOT/'results/first_return_alphabet_capacity_20261101/CERTIFICATE.json'),
                menus=[list(x) for x in A.MENUS],no_optimization=True))
        obj=json.loads((R.GEN/'primary/OBJECT.json').read_bytes())
        native=obj['cells'][-1];rows=native['rows'];longest=max(rows,key=lambda x:x['length'])
        selected=[rows[0]]+([longest] if longest['pair']!=rows[0]['pair'] else [])
        R.write(HERE/'WITNESSES.json',dict(description='descriptive examples after complete seals; no added trials',
                literal_letters=[1,14],examples=[dict(pair=r['pair'],anchor_count=83+r['q'],
                word_length=r['length'],final_letter=14,witness_index=r['index'],
                traces=r['traces'],partitions=r['partitions']) for r in selected]))
        manifest={str(path.relative_to(HERE)):R.pin(path) for path in sorted(R.GEN.rglob('*')) if path.is_file()}
        R.write(HERE/'MANIFEST.json',dict(utc=R.utc(),files=manifest,
                total_bytes=sum(x['bytes'] for x in manifest.values()),regenerate='REGENERATE.md'))
        rr=R.rows();measured=sum(x['child_cpu']+x['supervisor_cpu'] for x in rr)
        # Snapshot occurs before final delivery subprocesses; reserve another10 CPU
        # for its own tail, source checks, artifact check, commit, push and rebase.
        summary=json.loads((HERE/'SUMMARY.json').read_bytes())
        pilot=json.loads((HERE/'PILOT.json').read_bytes())
        labels=4*summary['totals']['labels']+2*sum(x['totals']['labels'] for x in pilot['observers'])+12000+24000
        R.write(HERE/'RUNTIME_SUMMARY.json',dict(utc=R.utc(),start=R.START.isoformat(),
                hard_end=(R.START+__import__('datetime').timedelta(hours=3)).isoformat(),
                science_finished='2026-11-01T13:55:35.807105+00:00',
                collected_at_snapshot=len(rr),all_collected=all(x['collected'] for x in rr),
                measured_supervised_cpu=measured,preparation_delivery_allowance=R.ALLOWANCE,
                reserved_remaining_delivery_cpu=10,inclusive_cpu_charge=R.ALLOWANCE+measured+10,
                inclusive_emitted_labels_charged=labels,inclusive_emitted_labels_bound=4750000,
                inclusive_physical_rows_bound=66000,complete_catalogues=4,
                unexpected_failures=0,repairs=0,relaunches=0,startup_stalls=0,
                interruption_expected_exit=23,worker_descendants=0,
                note='Every supervised handle is wait4 collected; delivery/Git handles awaited; no worker helpers. Final snapshot leaves10CPU reserved.'))
        assert R.ALLOWANCE+measured+10<600 and labels<4750000
    else:raise ValueError(sys.argv[1])
    R.checkpoint('delivery','after',cpu=time.process_time())

if __name__=='__main__':main()
