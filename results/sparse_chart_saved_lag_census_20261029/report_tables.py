"""Write compact stage/arm/language tables from finalized census tables."""
import csv,json,sys,pathlib

def fmt(x):
 if x is None:return ''
 if isinstance(x,dict):return f"{x['numerator']}/{x['denominator']}"
 return str(x)
def render(tables,destination):
 fields=['stage','arm','language','n','bins_count','bins_opportunities','pooled_ratios','mean_packet_ratios','S2_median_range','E8_median_range','F_early_median_range','F_late_median_range','slope_median_range','R_early_over_R_flat_median_range','Lmax_median_range','N4_median_range','N8_median_range','RF_median_range','run_histogram','events_ge13','cp95_low','cp95_high','undefined']
 with pathlib.Path(destination).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
  for t in tables:
   m=t['marginals'];r={k:t[k] for k in ('stage','arm','language','n')};r.update({'bins_count':' / '.join(str(b['count']) for b in t['bins']),'bins_opportunities':' / '.join(str(b['opportunities']) for b in t['bins']),'pooled_ratios':' / '.join(fmt(b['pooled']) for b in t['bins']),'mean_packet_ratios':' / '.join(fmt(b['mean_packet_ratio']) for b in t['bins'])})
   for key in ('S2','E8','F_early','F_late','slope','R_early_over_R_flat','Lmax','N4','N8','RF'):
    r[key+'_median_range']=f"{fmt(m[key]['median'])} [{fmt(m[key]['min'])}, {fmt(m[key]['max'])}]"
   r['run_histogram']=json.dumps(t['run_histogram'],sort_keys=True,separators=(',',':'));r['events_ge13']=t['event13'];ci=t['event13_cp95_iid_reference'];r['cp95_low']=ci[0] if ci else '';r['cp95_high']=ci[1] if ci else '';r['undefined']=json.dumps({k:v['missing'] for k,v in m.items() if v['missing']},sort_keys=True);w.writerow(r)
if __name__=='__main__':render(json.loads(pathlib.Path(sys.argv[1]).read_text()),sys.argv[2])
