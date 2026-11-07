"""Calibration-only process reuse of the unchanged frozen pure consumer.

Only its immutable @lru_cache catalog persists. Every call creates new local
phase domains and receives the same300second cap. Eye calls remain isolated.
"""
from m98_1158_models import *
import signal
def alarm(*_):raise TimeoutError('Frozen per-packet300second cap')
def main():
    spec=read(sys.argv[1]);rows=[];signal.signal(signal.SIGALRM,alarm)
    for r in spec['records']:
        ip,op=map(Path,[r['input'],r['output']]);inp=read(ip);tick=time.monotonic()
        signal.setitimer(signal.ITIMER_REAL,spec['cap'])
        try:o=consume(inp['name'],inp['ciphertext'])
        except TimeoutError:o=dict(status='CAPPED',complete=False,seconds=time.monotonic()-tick)
        finally:signal.setitimer(signal.ITIMER_REAL,0)
        write(op,o);rows.append(dict(input=pin(ip),output=pin(op),status=o['status']))
    write(sys.argv[2],dict(status='PASS',rows=rows,per_call_cap=spec['cap'],catalog_cache='Existing immutable @lru_cache; local domains reset inside unchangedconsume().',model_and_consumer=pin(ROOT/'scripts/m98_1158_models.py')))
if __name__=='__main__':main()
