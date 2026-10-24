"""Full-string reading batches; marks are written only after the assistant reads."""
import argparse,json,re,hashlib
import dictionary_key_sweep as base
GEN=base.GEN

def sha(s):return hashlib.sha256(s.encode('utf8')).hexdigest()
def load():return json.loads((GEN/'BEST200_FULL.json').read_bytes())
def texts():
 out={}
 for r in load():
  for m in r['messages']:
   h=sha(m['text']);out.setdefault(h,dict(text=m['text'],examples=[]))['examples'].append(dict(rank=r['rank'],message=m['message'],family=r['family']))
 return out

def next_batch(limit):
 seen=json.loads((GEN/'READ_STRINGS.json').read_bytes()) if (GEN/'READ_STRINGS.json').exists() else {};data=texts();lines=['BEGIN FULL-STRING READING; ~ = one invalid slot, ~(n) = n consecutive invalid slots.'];pending=[];size=0
 for h,r in data.items():
  if h in seen:continue
  text=re.sub('�{4,}',lambda match:'~('+str(len(match[0]))+')',r['text']).replace('�','~');e=r['examples'][0];line=h[:12]+' rank='+str(e['rank'])+' '+e['message']+' '+e['family']+' length='+str(len(r['text']))+' copies='+str(len(r['examples']))+' | '+text
  if pending and size+len(line)>limit:break
  lines.append(line);pending.append(h);size+=len(line)
 lines.append('END FULL-STRING READING count='+str(len(pending))+' characters='+str(size));(GEN/'READ_PENDING.json').write_text(json.dumps(pending),encoding='utf8');print('\n'.join(lines),flush=True)
 print(json.dumps(dict(total_current_distinct=len(data),already_read=sum(h in seen for h in data),batch=len(pending),unread=sum(h not in seen for h in data))),flush=True)

def mark(status):
 data=texts();seen=json.loads((GEN/'READ_STRINGS.json').read_bytes()) if (GEN/'READ_STRINGS.json').exists() else {};pending=json.loads((GEN/'READ_PENDING.json').read_bytes());now=base.datetime.now(base.timezone.utc).isoformat()
 for h in pending:assert h in data;seen[h]=dict(read_utc=now,decision=status,characters=len(data[h]['text']))
 (GEN/'READ_STRINGS.json').write_text(json.dumps(seen),encoding='utf8');print(json.dumps(dict(marked=len(pending),read_distinct_total=len(seen))),flush=True)

def finalize():
 records=load();data=texts();seen=json.loads((GEN/'READ_STRINGS.json').read_bytes());missing=[h for h in data if h not in seen];assert not missing,missing;assert all(seen[h]['decision']=='NOTHING' for h in data)
 r=base.load('SELECTION.json');r['reading_status']='COMPLETE: all200 candidates/1800 full outputs covered by exact string identity; no sustained Finnish/English';base.save('SELECTION.json',r)
 base.save('INSPECTION.json',dict(completed_utc=base.datetime.now(base.timezone.utc).isoformat(),selected_candidates=len(records),complete_message_outputs=9*len(records),distinct_full_strings_read=len(data),read_characters=sum(len(r['text']) for r in data.values()),all_selected_strings_covered=True,substantive_readable_passages=0,verdict='NOTHING in the selected complete outputs; lower-ranked outputs have not been read.',display='Exact full strings with reversible invalid-run compression. Identical full message strings are read once and linked to every selected occurrence; no fragment joining or complete-key equivalence claim.',selection_sha256=base.sha((base.OUT/'SELECTION.json').read_bytes()),full_output_sha256=base.sha((GEN/'BEST200_FULL.json').read_bytes()),reading_receipt_sha256=base.sha((GEN/'READ_STRINGS.json').read_bytes())))
 print(json.dumps(base.load('INSPECTION.json')),flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=['next','mark','finalize']);p.add_argument('--max-chars',type=int,default=16000);p.add_argument('--status',choices=['NOTHING','SIGNAL']);a=p.parse_args()
 if a.mode=='next':next_batch(a.max_chars)
 elif a.mode=='mark':assert a.status;mark(a.status)
 else:finalize()
