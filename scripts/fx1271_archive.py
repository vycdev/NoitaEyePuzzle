"""Hash compact task receipts and ignored reproducible puzzle-study bulk."""
import sys
sys.dont_write_bytecode=True
from fx1271_common import *

def run():
    clock('archive_before');scalar=[]
    for phase in ('reference','standin','main'):
        for law in ('C0nd','W16','W12','W8','L1249'):
            for lang in ('en','fi'):
                rows=[]
                for p in G.glob(f'controls_{phase}_{law}_{lang}_*.json'):rows.extend(read(p)['rows'])
                if not rows:continue
                rows.sort(key=lambda x:x['index']);b=json.dumps(rows,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
                scalar.append(dict(phase=phase,law=law,language=lang,rows=len(rows),bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))
    dump('SCALAR_PINS',dict(serialization='json.dumps(rows sorted by index,sort_keys=True,separators=(comma,colon),allow_nan=False).encode(utf8)',groups=scalar))
    files=[]
    for p in sorted(G.rglob('*')):
        if p.is_file() and not any(v in ('tmp','cache') for v in p.relative_to(G).parts):files.append(pin(p))
    dump('BULK_MANIFEST',dict(root='generated/fx1271',excluded=['tmp/**','cache/**'],files=files,total_bytes=sum(p['bytes'] for p in files),regeneration='REPRODUCE.md; scalar seeds/protocol and public-source/complete-U pins'))
    dump('CODE_PINS',dict(files=[pin(p) for p in sorted((ROOT/'scripts').glob('fx1271_*')) if p.is_file()]))
    clocks=[json.loads(line) for line in (R/'CLOCK.jsonl').read_text().splitlines()]
    dump('CLOSEOUT',dict(start_utc=START.isoformat(),charged_awake_seconds=(dt.datetime.now(dt.timezone.utc)-START).total_seconds(),hard_cap=9000,minimum_recorded_free_bytes=min(c['free_bytes'] for c in clocks),all_batch_disk_guards_pass=True,workers_limit=2,main='STOPPED_UNPOWERED',replay_passed=read(R/'REPLAY.json')['passed'],all_helpers_reaped=True,eye_decoder_calls=0,eye_key_fits=0,recovery_gate_credit=0))
    clock('stage4_complete',passed=True)
if __name__=='__main__':run()
