from fn1074_sources import *
def main():
 clock('source_preflight_before');res=read(R/'RESERVATIONS1074.json');rows=[]
 for b in res['reserved_ids']:
  if sum(r['status']=='PASS'for r in rows)>=64:break
  try:row=fetch(b)
  except Exception as e:row=dict(book=b,status='FETCH_FAILED',error=repr(e))
  rows.append(row);write(R/'SOURCES1074.json',dict(rows=rows,used_ids=[],before_plants=True));print('SOURCE',b,row['status'],flush=True)
 good=[r['book']for r in rows if r['status']=='PASS'];assert len(good)>=48,len(good)
 alloc=dict(free_pilot={m:good[4*i:4*i+4]for i,m in enumerate(MODELS)},affine_pilot={m:good[16+4*i:20+4*i]for i,m in enumerate(MODELS)},affine_gate={m:good[32+4*i:36+4*i]for i,m in enumerate(MODELS)},remaining=good[48:])
 write(R/'SOURCES1074.json',dict(rows=rows,allocation=alloc,used_ids=[],before_plants=True,filter='English prose-title metadata,public START/END,15000normalized chars;fresh IDs/raw and normalized hashes. No scientific result selects books.'));clock('source_preflight_complete',good=len(good))
if __name__=='__main__':main()
