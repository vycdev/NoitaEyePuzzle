from study import *

def main():
 tag=sys.argv[1] if len(sys.argv)>1 else 'clean_replay';dest=GEN/tag;assert not dest.exists();dest.mkdir()
 clock('before clean replay');records=[]
 stages=[('rehearsal',370090000,2,CANDIDATES),('pilot',370100000,8,CANDIDATES)]
 if (OUT/'MAIN.json').exists():stages.append(('main',370200000,32,read('SELECTION.json')['selected']))
 for name,base,n,arms in stages:
  stage(name,base,n,arms,directory=dest,receipts=False)
  for suffix in ['_packets.jsonl','_scores.jsonl','_tables.json']:
   a,b=GEN/(name+suffix),dest/(name+suffix);assert a.read_bytes()==b.read_bytes(),suffix;records.append(dict(stage=name,suffix=suffix,original=pin(a),replay=pin(b),identical=True))
 from report import render
 text=render();assert text==(ROOT/'notes/MARATHON22_S2_LATE_RETURNS_20261030.md').read_text()
 save('REPLAY.json',dict(status='PASS',records=records,source_key_ciphertext_null_scores_tables_byte_identical=True,report_regenerated=True))
 clock('clean replay checkpoint')
if __name__=='__main__':main()
