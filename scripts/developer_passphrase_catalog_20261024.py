"""Supplement strict CamelCase inventory with acronyms and single-letter words."""
import collections,csv,json,re,time
from pathlib import Path
import developer_passphrases_20261024 as t
t.END=time.monotonic()+60;t.guard();game=Path('C:/Program Files (x86)/Steam/steamapps/common/Noita');catalog={};pins=[]
for name in ['noita.exe','noita_dev.exe']:
 b=(game/name).read_bytes();pins.append(dict(name=name,bytes=len(b),sha256=t.sha(b)));found=collections.Counter()
 for m in re.finditer(rb'[\x20-\x7e]{6,}',b):
  for x in re.finditer(rb'[A-Za-z][A-Za-z0-9]*',m[0]):
   s=x[0].decode('ascii')
   if not re.fullmatch('[A-Z][A-Za-z]+',s):continue
   words=re.findall(r'[A-Z]+(?=[A-Z][a-z]|$)|[A-Z]?[a-z]+',s)
   if len(words)>=3 and ''.join(words)==s:found[s]+=1
 catalog[name]=found
all_names=sorted(set().union(*(set(v) for v in catalog.values())))
with (t.OUT/'CAMELCASE_BROAD.csv').open('w',encoding='utf8',newline='') as f:
 w=csv.writer(f);w.writerow(['phrase','retail_occurrences','dev_occurrences','strict_three_TitleCase_words','classification'])
 for s in all_names:
  strict=''.join(re.findall('[A-Z][a-z]+',s))==s and len(re.findall('[A-Z][a-z]+',s))>=3
  if strict:continue # Already listed, flagged and reviewed in CAMELCASE.csv.
  w.writerow([s,catalog['noita.exe'].get(s,0),catalog['noita_dev.exe'].get(s,0),False,'C++ type/mangled/API identifier or incidental binary token; no additional passphrase selected'])
t.save('CAMELCASE_BROAD.json',dict(utc=t.utc(),counts={k:len(v) for k,v in catalog.items()},union=len(all_names),supplement_only='CAMELCASE_BROAD.csv excludes strict entries already in CAMELCASE.csv; together list every maximal alphabetic identifier under either declared case-splitting rule.',rule='Uppercase-leading, maximal ASCII identifier token; whole token alphabetic; conventional acronym/single-capital/title-word split has>=3 pieces. Printable source runs>=6 bytes; scan complete files. Numeric/mangled alphanumeric runs are not called CamelCase word phrases.',extra_passphrase_flags=[],notes='Expanded list is dominated by RTTI/mangling prefixes such as AV/PAV/AU, APIs and type names. These prefixes are not stripped to invent new key phrases.',executable_pins=pins))
print('CATALOG',len(all_names),flush=True)
