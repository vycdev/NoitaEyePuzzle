from run751 import *
def main():
 p=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/repeat_map_delay_tension_20261030/generated/main/packets.jsonl');counts=collections.Counter();records=[]
 if not p.exists():save('SAVED_R63_PHYSICAL.json',{'status':'unavailable','blocker':str(p)+' absent; freshR63 certificates still required'});return
 for q in map(json.loads,open(p)):
  if q['id']!='R_6_3' or q['control'] or counts[q['language']]>=32:continue
  physical_parent(q);counts[q['language']]+=1;records.append({'trial':q['trial'],'language':q['language'],'packet_object_hash':digest(q)})
  if sum(counts.values())==64:break
 assert dict(counts)=={'en':32,'fi':32} or dict(counts)=={'fi':32,'en':32}
 save('SAVED_R63_PHYSICAL.json',{'status':'DONE','path':str(p),'streamed_read_only':True,'copied_bulk':False,'blocks':64,'characters':64*1027,'records':records})
if __name__=='__main__':main()
