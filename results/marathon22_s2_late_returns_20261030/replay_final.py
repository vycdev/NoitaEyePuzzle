"""Clean seed rebuild with the transparent final reporting taxonomy."""
from study import *
from final_report import final_text,adjudicate

def main():
 tag=sys.argv[1] if len(sys.argv)>1 else 'clean_replay';dest=GEN/tag;assert not dest.exists();dest.mkdir()
 clock('before clean seed replay');records=[]
 stages=[('rehearsal',370090000,2,CANDIDATES),('pilot',370100000,8,CANDIDATES)]
 if (OUT/'MAIN.json').exists():stages.append(('main',370200000,32,read('SELECTION.json')['selected']))
 for name,base,n,arms in stages:
  stage(name,base,n,arms,directory=dest,receipts=False)
  for suffix in ['_packets.jsonl','_scores.jsonl','_tables.json']:
   a,b=GEN/(name+suffix),dest/(name+suffix);assert a.read_bytes()==b.read_bytes(),suffix;records.append(dict(stage=name,suffix=suffix,original=pin(a),replay=pin(b),identical=True))
 assert final_text()==(ROOT/'notes/MARATHON22_S2_LATE_RETURNS_20261030.md').read_text()
 assert adjudicate()==read('FINAL_VERDICT.json')
 save('REPLAY.json',dict(status='PASS',records=records,source_key_ciphertext_null_scores_tables_byte_identical=True,report_regenerated=True,taxonomy='Transparent final task verdict; frozen raw finalizer/table bytes remain unchanged.'))
 clock('clean seed replay checkpoint')
if __name__=='__main__':main()
