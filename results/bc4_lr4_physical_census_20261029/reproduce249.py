"""Non-destructive scientific-summary replay, optionally full frozen-seed replay."""
from census import *
from run249 import verify
import sys

def main():
 dest=Path(sys.argv[1]).resolve();assert str(dest).startswith(str(GEN.resolve())+os.sep) and not dest.exists();dest.mkdir(parents=True)
 p=verify();trials=p['trial_lists']['main'];want=identities(trials);q=writer.read(GEN/'main_packets.jsonl',want);old=writer.read(GEN/'main_scores.jsonl',want)
 scored=[score(x) for x in q];assert [clean(x) for x in scored]==old
 s=finalize(dest,trials,q,scored);assert clean(s)==read('MAIN_SUMMARY.json')
 if '--full' in sys.argv:
  src=dest/'trials.json';src.write_text(json.dumps(trials));base=dest/'bases.jsonl';envr=env();envr['NOITA_DATA_ROOT']='/Users/vycdev/code/NoitaEyePuzzle';envr['NOITA_ALLOWED249']=str(OUT/'ALLOWLIST249.json')
  subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'source_worker.cjs'),str(src),str(base)],cwd=ROOT,env=envr,check=True)
  previous={x['trial']:x for x in records(GEN/'main_bases.jsonl')};new=records(base)
  assert all(b==previous[b['trial']] for b in new)
  oldq={(x['trial'],x['id'],x['control']):x for x in q}
  for x in make_packets(new,'main'):
   z=oldq[x['trial'],x['id'],x['control']];assert all(x[k]==z[k] for k in x)
 (dest/'REPRODUCTION.json').write_text(json.dumps(dict(status='PASS',packets=len(q),groups=len(trials),summary_reproduced=True,full_source_key_packet_replay='--full' in sys.argv),indent=2)+'\n')
 print((dest/'REPRODUCTION.json').read_text())
if __name__=='__main__':main()
