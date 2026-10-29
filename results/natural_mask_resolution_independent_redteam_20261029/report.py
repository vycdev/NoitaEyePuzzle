"""Generate the same compact report from serialized production aggregates."""
import json,pathlib,sys

def render(aggregate):
 obj=json.loads(pathlib.Path(aggregate).read_text());rows=[x for x in obj['rows'] if x['language']=='all'];lines=['# Synthetic packet summary','','Counts are per matched source/key group, conditional on this finite source and key law.','', '|Cell|Arm|Eligible packets|Mask|Any >=13|Mask two-sided 95% CI|EN mask/any13|FI mask/any13|','|---|---|---:|---:|---:|---|---|---|']
 lookup={(x['cell'],x['arm'],x['language']):x for x in obj['rows']}
 for x in rows:
  en=lookup.get((x['cell'],x['arm'],'en'));fi=lookup.get((x['cell'],x['arm'],'fi'))
  fmt=lambda y: f"{y['mask']}/{y['any13']} of {y['n']}" if y else '—'
  lines.append(f"|{x['cell']}|{x['arm']}|{x['mask_eligible_packets']}|{x['mask']}|{x['any13']}|[{x['mask_ci95'][0]:.6f}, {x['mask_ci95'][1]:.6f}]|{fmt(en)}|{fmt(fi)}|")
 return '\n'.join(lines)+'\n'
if __name__=='__main__':pathlib.Path(sys.argv[2]).write_text(render(sys.argv[1]))
