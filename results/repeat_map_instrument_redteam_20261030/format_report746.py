"""Whitespace-only prose formatting; preserves every non-whitespace byte."""
from instrument746 import *
import re
paths=[ROOT/'notes/REPEAT_MAP_INSTRUMENT_REDTEAM_20261030.md',ROOT/'notes/pending/step746_IDEAS_ROWS.md'];receipts=[]
protect=re.compile(r'(`[^`]*`|\[[^\]]*\]\([^)]*\)|\bq\d+(?:\.\d+)?|\bc0\b|\d[\d,.]*[Ee][+-]?\d+)')
for path in paths:
 old=path.read_text();lines=[]
 for line in old.splitlines(keepends=True):
  if line.startswith('|'):lines.append(line);continue
  parts=protect.split(line)
  for i in range(0,len(parts),2):
   parts[i]=re.sub(r'(?<=[a-z])(?=\d)|(?<=\d)(?=[A-Za-z])',' ',parts[i])
  lines.append(''.join(parts))
 new=''.join(lines);assert re.sub(r'\s','',old)==re.sub(r'\s','',new)
 path.write_text(new);receipts.append({'path':str(path.relative_to(ROOT)),'before_sha256':hashlib.sha256(old.encode()).hexdigest(),'after_sha256':hashlib.sha256(new.encode()).hexdigest(),'non_whitespace_exactly_equal':True})
z=load(D/'REPAIRS.json');assert z['formatting_repairs']==0;z['formatting_repairs']=1;z['entries'].append({'when':'delivery prose only','kind':'formatting-only repair1','finding':'Dense prose joined words to numbers.','fix':'Insert whitespace only, preserving every non-whitespace byte and every scientific value.','proof':receipts});save('REPAIRS.json',z);save('REPORT_FORMATTING.json',{'status':'PASS','receipts':receipts,'scientific_JSON_changed':False})
