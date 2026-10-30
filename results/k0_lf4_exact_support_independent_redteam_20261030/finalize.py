#!/usr/bin/env python3
import json,pathlib,sys

def verdict(report, enumeration_complete):
 if not enumeration_complete:return 'INCOMPLETE'
 return 'MISSING' if any(v['missing'] for v in report.values()) else 'COMPLETE'
def render(n, report, enumeration_complete):
 lines=[f'# N={n} support report', '', f'Status: {verdict(report,enumeration_complete)}', '', '| Reader | Mode | Length | Covered | Targets | Missing |','|---|---|---:|---:|---:|---:|']
 for key,v in sorted(report.items(),key=lambda x:tuple(map(int,x[0].split(',')))):
  r,m,l=map(int,key.split(','));lines.append(f'| {("K0","LF4")[r]} | {("relaxed","common","cycle")[m]} | {l} | {v["covered"]} | {v["target"]} | {len(v["missing"])} |')
 return '\n'.join(lines)+'\n'
if __name__=='__main__':
 d=pathlib.Path(sys.argv[1]);n=int(sys.argv[2]);complete=sys.argv[3]=='complete';report=json.loads((d/f'report{n}.json').read_text());(d/f'table{n}.md').write_text(render(n,report,complete))
