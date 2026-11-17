"""Exact bank I/O round trip and late Q25 dependency-scope audit."""
from ng1381_run import *
def run():
 clock('BANK_IO_CONTROL',True);beg=awake();bp=bank('EN_a');banks=bankread(bp);K=max(map(len,banks));seeds=G/'inputs/EN_BANK_IO_SEEDS.txt'
 with seeds.open('w') as f:
  f.write(str(K)+'\n')
  for j in range(K):
   for rows in banks:f.write(' '.join(map(str,rows[j%len(rows)]))+'\n')
 tool=ROOT/'generated/b2_1358/banks_tool';out=G/'banks/EN_BANK_IO_ROUND.bank';meta=G/'outputs/EN_BANK_IO_ROUND.json';args=[str(tool),'build',str(ROOT/'generated/b2_1358/inputs/EN_a.in'),str(ROOT/'generated/b2_1358/lm_en.bin'),str(seeds),str(out),'0','0',str(meta),'-'];log=(G/'tmp/EN_BANK_IO.log').open('w');cp=subprocess.Popen(args,cwd=G,stdout=log,stderr=subprocess.STDOUT);event('CHILDREN',event='launch',tag='BANK_IO_CONTROL_LM',pid=cp.pid,cap=30,argv=args)
 try:rc=cp.wait(timeout=30)
 except subprocess.TimeoutExpired:cp.kill();cp.wait();raise
 finally:log.close();event('CHILDREN',event='reap',tag='BANK_IO_CONTROL_LM',pid=cp.pid,returncode=cp.returncode,seconds=awake()-beg)
 assert rc==0;assert pin(out)['sha256']==pin(bp)['sha256'];rss=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss;assert rss<3*1024**3
 expected=next(x for x in read(ROOT/'results/bankrepair_1376_20261117/PINS.json')['read_only'] if x['path']=='generated/b25_1363/banks/EN_a_d2_deg.bank')
 checkpoint('Q25_SCOPE_RESOLUTION',status='EXACT_BANK_IO_PASS_Q25_STILL_BLOCKED',known_bank=pin(bp),roundtrip=pin(out),builder=pin(tool),seed_packet=pin(seeds),peak_rss_bytes=rss,expected_Q25_bank=expected,description='Allowed compiled1358 bank builder found during closeout. CLI build takes puzzle input, language table, original row-seed packet, output bank, conjugation depth, degenerate expansion, metadata and optional secondary output. Zero-depth seed roundtrip exactly reproduces the known3/8 bank; no new puzzle plant.',missing='The original Q25 row-seed packet is absent from allowed directories. It is an input to, not an output of, this bank builder. Q25 bank itself is outside the explicit read allowlist. No exact reconstruction without those frozen inputs was available; using new fitted/true rows would substitute a different bank.',supersedes='Q25_BLOCKER claim that no generator exists. A generator exists; its frozen Q25 row-seed input and bank are not accessible within the task read scope.',native_binary_unchanged=True,seconds=awake()-beg,adapter_correction='First helper invocation supplied a naming pool as the LM argument and exited LM_READ; corrected to the allowed frozen lm_en.bin before the exact bank roundtrip. No main solver input or result changed.')
if __name__=='__main__':run()
