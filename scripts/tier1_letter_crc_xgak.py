"""Fixed invented per-letter BZIP2 XGAK; one setting/eight supplied words."""
import argparse, ast, hashlib, json, unicodedata, zlib
from pathlib import Path
P,A,SCALE=2147483647,16807,4.656612875e-10
FI30=" ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6"
UNKNOWN="\ufffd"
FAMILY="independently letter-CRC seeded FI30 XGAK"
SOURCES={
"scripts/tier1_game_seeded_keyword_autokey.py":(35397,"f84d1ff366bce42dc64da037b9286beace2717159c4f25cfc0bd7b02349f24e4"),
"scripts/tier1_game_seeded_xgak.py":(30740,"9e0b18b590c768a91fd4d5059ca145e8ba4f76d83d949e82792ace85d7244b33")}
KEY="results/tier1_keyword_autokey_20261010/generated/KEYS.json"
KEYPIN=(765762,"40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835")
EYE="data/derived/messages.json"
EYEPIN=(834847,"b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08")
DOCS=["AGENTS.md","notes/SOLVE_GOAL.md","notes/IDEAS.md","data/research-map.json"]
OLD=["results/tier1_game_seeded_xgak_20261010/"+n for n in ["INPUTS.json","RESULT.json","KEY_TRIAL_ROWS.md"]]
RULE={
"keys":"Only first8 literal NFC UTF8 starter words; one independent supplied word/row, one setting",
"P":"Canonical SPACE+A..Z+\u00c5\u00c4\u00d6 with deduplicated normalized uppercase keyword prefix",
"D":"1+CRC-BZIP2(literal K UTF8)%2147483646; PM removal shuffle ascending0..82",
"Q":"For character p at r1..30: reset seed=1+CRC-BZIP2(K_UTF8+NUL+p_UTF8)%2147483646; Qr=(r,)+removal_shuffle(ascending other indices)",
"draw":"Advance16807*state mod2147483647 before every draw; -int(float(size)*(float(state)*-4.656612875e-10)); size1 included",
"metadata":"c0 not plaintext; swap observed c0 into initial deck index0",
"decode":"c1 onward: rank r1..30 displays P[r-1], newD[j]=oldD[Qr[j]], emitted card held at0",
"invalid":"First rank0/>30 halts update; that slot INVALID_RANK/U+FFFD, every remaining slot STATE_UNKNOWN/U+FFFD; no artificial invalid rows",
"frame":"Canonical forward/reset per message;15 decoded header slots c1..c15, carried BODY begins c16; no reset",
"success":"Sustained coherent FI/EN plus exact ordinary re-encryption; no scorer/null/pvalue/menu",
"limits":"Invented per-letter CRC expansion and metadata rule; unverified October sampler identity. No universal observed-isomorphism/flatness/mod101 assertion"}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def pin(path,rel=None):
 raw=path.read_bytes()
 return {"path":rel or str(path),"bytes":len(raw),"sha256":sha(raw),"canonical_LF_sha256":sha(raw.decode("utf-8-sig").replace("\r\n","\n").encode())}
def check(path,spec):
 raw=path.read_bytes();assert (len(raw),sha(raw))==spec,str(path);return raw
def put(path,x):path.write_text(json.dumps(x,ensure_ascii=True,indent=2)+"\n",encoding="utf-8",newline="\n")
def norm(s):return " ".join(unicodedata.normalize("NFC",unicodedata.normalize("NFC",s).upper()).split())
def helpers(root):
 env={"P":P,"A":A,"SCALE":SCALE};aps={};texts=[]
 for rel,names in [(list(SOURCES)[0],{"crc_bzip2","draw"}),(list(SOURCES)[1],{"removal_shuffle","encrypt_positions"})]:
  tree=ast.parse(check(root/rel,SOURCES[rel]).decode("utf-8-sig"))
  nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names]
  assert {n.name for n in nodes}==names
  module=ast.Module(body=nodes,type_ignores=[])
  aps[rel]=sha(ast.dump(module,include_attributes=False).encode())
  exec(compile(module,rel+"#guarded", "exec"),env)
  texts.extend(ast.unparse(n) for n in nodes)
 env["game"]={"P":P,"A":A,"SCALE":SCALE,"draw":env["draw"]}
 return env,aps,"\n\n".join(texts)+"\n"
def derive(k,g):
 literal=unicodedata.normalize("NFC",k["literal"]);data=literal.encode()
 text=norm(literal);assert all(c in FI30 for c in text)
 book="".join(dict.fromkeys(text+FI30))
 seed=1+g["crc_bzip2"](data)%(P-1);d,end=g["removal_shuffle"](range(83),seed,g["game"])
 rows={};seeds=[]
 for r,ch in enumerate(book,1):
  rs=1+g["crc_bzip2"](data+b"\x00"+ch.encode())%(P-1)
  tail,final=g["removal_shuffle"]([i for i in range(83) if i!=r],rs,g["game"])
  rows[r]=(r,)+tail;seeds.append({"r":r,"char":ch,"seed":rs,"final_state":final})
  assert sorted(rows[r])==list(range(83))
 assert len(book)==30 and sorted(d)==list(range(83)) and set(rows)==set(range(1,31))
 tup=sha(json.dumps([d,book,[rows[r] for r in range(1,31)]],ensure_ascii=True,separators=(",",":")).encode())
 return {"id":k["id"],"literal":literal,"normalized":text,"P":book,"D":d,"Q":rows,"D_seed":seed,"D_final_state":end,"row_seeds":seeds,"tuple_sha256":tup}
def init(d,c0):
 d=list(d);j=d.index(c0);d[0],d[j]=d[j],d[0];return d
def oracle_transition(d,q):
 out=[None]*83
 for target,origin in enumerate(q):out[target]=d[origin]
 return out
def enc(text,m,c0,g,start=None):
 d=init(m["D"],c0) if start is None else list(start)
 r=[1+m["P"].index(c) for c in text]
 cards,end=g["encrypt_positions"](r,d,m["Q"])
 return ([c0]+cards if start is None else cards),end
def oracle_enc(text,m,c0):
 d=init(m["D"],c0);out=[c0]
 for ch in text:
  r=1+m["P"].index(ch);out.append(d[r]);d=oracle_transition(d,m["Q"][r])
 return out,d
def dec(cards,m):
 assert cards and all(isinstance(c,int) and 0<=c<83 for c in cards)
 d=init(m["D"],cards[0]);chars=[];status=[];bad=None;bodydeck=None
 for pos,c in enumerate(cards[1:],1):
  if pos==16 and bad is None:bodydeck=list(d)
  if bad is not None:chars.append(UNKNOWN);status.append("STATE_UNKNOWN");continue
  r=d.index(c)
  if not 1<=r<=30:
   bad={"observed_index":pos,"decoded_index":pos-1,"rank":r,"label":c,"location":"header" if pos<16 else "body"}
   chars.append(UNKNOWN);status.append("INVALID_RANK");continue
  chars.append(m["P"][r-1]);status.append("VALID");d=[d[i] for i in m["Q"][r]];assert d[0]==c
 text="".join(chars)
 return {"c0_metadata":cards[0],"FULL":text,"HEADER15":text[:15],"BODY":text[15:],"slot_status":status,"first_invalid":bad,
 "valid_prefix":text if bad is None else text[:bad["decoded_index"]],"terminal_deck":d,"carried_body_start_deck":bodydeck}
def verify(cards,m,x,g):
 prefix=x["valid_prefix"];out,end=enc(prefix,m,cards[0],g)
 assert out==cards[:1+len(prefix)] and end==x["terminal_deck"]
 full=x["first_invalid"] is None
 if full:assert out==cards
 eligible=x["carried_body_start_deck"] is not None;bodyprefix=None;bodyfull=None
 if eligible:
  bp=prefix[15:];out,end=enc(bp,m,cards[0],g,x["carried_body_start_deck"])
  assert out==cards[16:16+len(bp)] and end==x["terminal_deck"]
  bodyprefix=True;bodyfull=full
 return {"valid_prefix_ordinary_reencrypt":True,"prefix_terminal_deck_exact":True,"ordinary_full":full,
 "body_eligible":eligible,"ordinary_body_prefix":bodyprefix,"ordinary_body_full":bodyfull}
def controls(ms,g):
 assert g["crc_bzip2"](b"123456789")==0xFC891918 and g["crc_bzip2"](b"")==0
 pool=list(range(83));state=12345;ref=[]
 for size in range(83,0,-1):
  state=16807*state%2147483647;j=-int(float(size)*(float(state)*-4.656612875e-10));assert 0<=j<size;ref.append(pool.pop(j))
 out,last=g["removal_shuffle"](range(83),12345,g["game"]);assert tuple(ref)==out and last==state and g["draw"](16807,1)==0
 texts=[""," ","TERVE MAAILMA SAMPO JA VAINAMOINEN","WELL DONE IS BETTER THAN WELL SAID","\u00c5\u00c4\u00d6 A A A"]
 count=0
 for m in ms:
  for text in texts:
   for c0 in [0,82]:
    c,d=enc(text,m,c0,g);oc,od=oracle_enc(text,m,c0);assert c==oc and d==od
    x=dec(c,m);assert x["FULL"]==text and x["first_invalid"] is None and x["terminal_deck"]==d
    assert all(a!=b for a,b in zip(c,c[1:]));verify(c,m,x,g);count+=1
  c,_=enc("ABCDE FGHIJ KLM BODY",m,3,g);x=dec(c,m)
  assert x["HEADER15"]=="ABCDE FGHIJ KLM" and x["BODY"]==" BODY" and verify(c,m,x,g)["ordinary_body_full"]
  a,_=enc("SAMA ALKU TERVE",m,7,g);b,_=enc("SAMA ALKU MAA",m,7,g);assert a[:11]==b[:11]
  d=init(m["D"],7);d2=[(v+17)%83 for v in d];ranks=[1+m["P"].index(ch) for ch in "SAMA ALKU TERVE"]
  a,ae=g["encrypt_positions"](ranks,d,m["Q"]);b,be=g["encrypt_positions"](ranks,d2,m["Q"])
  assert b==[(v+17)%83 for v in a] and be==[(v+17)%83 for v in ae]
  for r in [0,31,82]:
   d=init(m["D"],7);c=[7,d[r],d[1],d[2]];x=dec(c,m)
   assert x["slot_status"]==["INVALID_RANK","STATE_UNKNOWN","STATE_UNKNOWN"] and x["terminal_deck"]==d and x["first_invalid"]["rank"]==r
   assert not verify(c,m,x,g)["body_eligible"]
 return {"CRC_BZIP2_vectors":True,"independent_PM_removal_oracle_size1":True,"known_key_empty_space_FI_EN_roundtrips":count,
 "carried_header15_body_controls":8,"independent_transition_oracle":True,"no_adjacent_repeat_controls":80,
 "shared_prefix_controls":8,"conditional_label_conjugacy_controls":8,"invalid_rank0_31_82_halt_controls":24,
 "failed_header_no_body_check":True,"before_Eye_values":True,"not_blind_recovery":True}
def compare_old(ms,keys,g,root):
 old=json.loads((root/OLD[0]).read_text(encoding="utf-8-sig"));initial=[];same=[];charsets=[]
 assert [k["id"] for k in old["literal_keys"]]==[k["id"] for k in keys]
 spread=[1,3,6,9,12,14,17,20,23,26,28,31,34,37,40,42,45,48,51,54,56,59,62,65,68,70,73,76,79,82]
 base30="ABCDEFGHIJKLMNOPQRSTUVWXYZ \u00c5\u00c4\u00d6"
 base82="".join(sorted(" ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789\u00c5\u00c4\u00d6\u00e5\u00e4\u00f6.,:;!?'-\"()/="))
 for k in keys:
  for ri in range(4):
   data=unicodedata.normalize("NFC",k["literal"]).encode() if ri%2==0 else k["normalized"].encode()
   crc=zlib.crc32(data)&0xffffffff if ri<2 else g["crc_bzip2"](data);seed=1+crc%(P-1)
   d,s=g["removal_shuffle"](range(83),seed,g["game"]);q={}
   for r in range(83):
    tail,s=g["removal_shuffle"]([i for i in range(83) if i!=r],s,g["game"]);q[r]=(r,)+tail
   record=next(v for v in old["seed_expansions"] if v["key_id"]==k["id"] and v["recipe_index"]==ri)
   assert seed==record["seed"] and s==record["final_state"]
   for m in ms:
    tag={"new_key":m["id"],"old_key":k["id"],"old_recipe":ri}
    if tuple(d)==tuple(m["D"]):initial.append(tag)
    if all(q[r]==m["Q"][r] for r in range(1,31)):same.append(tag)
    for inv,base,positions in [("spread30",base30,spread),("complete82",base82,list(range(1,83)))]:
     for order in ["base","keyword_mixed"]:
      book=base if order=="base" else "".join(dict.fromkeys("".join(c for c in k["normalized"] if c in base)+base))
      if tuple(d)==tuple(m["D"]) and all(q[positions[book.index(ch)]]==m["Q"][r] for r,ch in enumerate(m["P"],1)):charsets.append({**tag,"inventory":inv,"order":order})
 return {"old_deck_row_recipes":32,"old_framed_cases":256,"same_initial_D":initial,"same_all_Q1_to_Q30":same,
 "same_D_FI30_character_actions":charsets,"exact_whole_rule_byte_equivalent":0,
 "scope":"Old continuous83-row rules have different character positions/inventory and decoded c0. Initial D coincidence alone is not duplicate."}
def manifest(out):
 names=["EXECUTED_SOURCE.py","GUARDED_DEFS.py","KEY_TABLES.json","CONTROLS.json","OLD_COMPARISON.json","TRANSCRIPTS.json","INSPECTION.json"]
 return {"generated/"+n:pin(out/"generated"/n,"generated/"+n) for n in names if (out/"generated"/n).exists()}
def prepare(root,out):
 assert not (out/"INPUTS.json").exists(),"Use fresh output"
 out.mkdir(parents=True,exist_ok=True);(out/"generated").mkdir(exist_ok=True)
 g,aps,defs=helpers(root);keys=json.loads(check(root/KEY,KEYPIN))["keys"][:8]
 assert [k["id"] for k in keys]==[f"K{i:04d}" for i in range(1,9)]
 ms=[derive(k,g) for k in keys];checks=controls(ms,g);old=compare_old(ms,keys,g,root)
 assert len({m["tuple_sha256"] for m in ms})==8
 put(out/"generated/KEY_TABLES.json",ms);put(out/"generated/CONTROLS.json",checks);put(out/"generated/OLD_COMPARISON.json",old)
 raw=Path(__file__).read_bytes();assert b"\r" not in raw
 (out/"generated/EXECUTED_SOURCE.py").write_bytes(raw);(out/"generated/GUARDED_DEFS.py").write_text(defs,encoding="utf-8",newline="\n")
 pins={r:pin(root/r,r) for r in DOCS+list(SOURCES)+[KEY]+OLD}
 commands=["python -X utf8 scripts/tier1_letter_crc_xgak.py --root . --out results/tier1_letter_crc_xgak_20261011 --stage "+s for s in ["prepare","run"]]
 commands+=["python -X utf8 scripts/tier1_letter_crc_xgak.py --out results/tier1_letter_crc_xgak_20261011 --stage read --start 0 --stop 4",
 "After reading use --stage mark --start 0 --stop 4; repeat --start 4 --stop 8 and --stage finalize. Manual reading is not automated."]
 inp={"date":"2026-10-11","tier":1,"status":"pre-Eye controls passed","family":FAMILY,"rule":RULE,
 "owned_paths":["scripts/tier1_letter_crc_xgak.py","results/tier1_letter_crc_xgak_20261011/**"],
 "root_exact_read_allowlist":list(pins)+[EYE],"input_manifest":pins,"source_AST_pins":aps,
 "execution_source":pin(Path(__file__),"scripts/tier1_letter_crc_xgak.py"),"controls":checks,"old_comparison":old,
 "literal_rows":[{"id":k["id"],"literal":k["literal"],"normalized":k["normalized"]} for k in keys],
 "distinct_D_P_Q":8,"derived_aliases":[],"duplicate_check":"Exact root IDEAS/map preflight: prior continuously sampled rows differ; no exact per-character K+NUL+p reset rule found.",
 "regenerate":commands,"dependencies":"Python stdlib; only pinned guarded crc_bzip2/draw/removal_shuffle/encrypt_positions AST defs",
 "limits":["All nine public already exposed; no blindness.","Per-letter CRC linkage, metadata swap and October sampler identity unverified; no authored Eye claim.","Eight keys/one setting only; no family exclusion, score/corpus/null/p-value or fitting."]}
 put(out/"INPUTS.json",inp)
 print("PREFLIGHT",json.dumps({"controls":checks,"distinct":8,"old_D_matches":len(old["same_initial_D"]),"old_Q_matches":len(old["same_all_Q1_to_Q30"]),"old_character_action_matches":len(old["same_D_FI30_character_actions"])}))
def run(root,out):
 inp=json.loads((out/"INPUTS.json").read_text());assert sha(Path(__file__).read_bytes())==inp["execution_source"]["sha256"]
 g,_,_=helpers(root);ms=json.loads((out/"generated/KEY_TABLES.json").read_text())
 for m in ms:m["Q"]={int(k):v for k,v in m["Q"].items()}
 eyes=json.loads(check(root/EYE,EYEPIN));messages=list(eyes["messages"].items())
 assert [k for k,v in messages]==["east1","west1","east2","west2","east3","west3","east4","west4","east5"]
 ts=[]
 for m in ms:
  items=[]
  for ident,msg in messages:
   values=msg["values"]
   assert isinstance(values,list) and all(isinstance(v,int) for v in values),list(msg)
   x=dec(values,m);checks=verify(values,m,x,g);items.append({"message":ident,"observed_slots":len(values),**x,**checks})
  assert len(items)==9;ts.append({"key_id":m["id"],"literal":m["literal"],"tuple_sha256":m["tuple_sha256"],"messages":items})
 put(out/"generated/TRANSCRIPTS.json",ts);put(out/"generated/INSPECTION.json",{"read_key_indices":[],"batches":[],"coherent_passages":0})
 fs=[x for t in ts for x in t["messages"]]
 r={"date":"2026-10-11","tier":1,"family":FAMILY,"status":"computed; inspection pending","literal_keys":8,"settings_per_key":1,"new_pairs":8,"message_executions":72,
 "distinct_D_P_Q":8,"ordinary_all_valid_full":sum(x["ordinary_full"] for x in fs),
 "ordinary_all_valid_body":sum(x["ordinary_body_full"] is True for x in fs),
 "ordinary_supported_prefix_terminal_checks":sum(x["valid_prefix_ordinary_reencrypt"] and x["prefix_terminal_deck_exact"] for x in fs),
 "ordinary_carried_body_prefix_checks":sum(x["ordinary_body_prefix"] is True for x in fs),
 "invalid_events":sum(x["first_invalid"] is not None for x in fs),
 "invalid_rank0":sum(x["first_invalid"] is not None and x["first_invalid"]["rank"]==0 for x in fs),
 "invalid_rank_above30":sum(x["first_invalid"] is not None and x["first_invalid"]["rank"]>30 for x in fs),
 "header_failures":sum(x["first_invalid"] is not None and x["first_invalid"]["location"]=="header" for x in fs),
 "body_failures":sum(x["first_invalid"] is not None and x["first_invalid"]["location"]=="body" for x in fs),
 "retained_full_plaintext_slots":sum(len(x["FULL"]) for x in fs),"retained_header15_slots":sum(len(x["HEADER15"]) for x in fs),
 "retained_body_slots":sum(len(x["BODY"]) for x in fs),"c0_metadata_values":72,
 "supported_prefix_slots":sum(len(x["valid_prefix"]) for x in fs),
 "INVALID_RANK_slots":sum(x["slot_status"].count("INVALID_RANK") for x in fs),
 "STATE_UNKNOWN_slots":sum(x["slot_status"].count("STATE_UNKNOWN") for x in fs),
 "longest_supported_prefix":max(len(x["valid_prefix"]) for x in fs),
 "Eye_pin":pin(root/EYE,EYE),"execution_source":inp["execution_source"],"rule":RULE,"generated_manifest":manifest(out),"regenerate":inp["regenerate"],"limits":inp["limits"]}
 put(out/"RESULT.json",r);print(json.dumps({k:v for k,v in r.items() if isinstance(v,(int,str))}))
def read(out,start,stop):
 assert 0<=start<stop<=8;ts=json.loads((out/"generated/TRANSCRIPTS.json").read_text())
 for i,t in enumerate(ts[start:stop],start):
  print("\nKEY",i,t["key_id"],repr(t["literal"]))
  for m in t["messages"]:
   print(m["message"],"c0-METADATA",m["c0_metadata"],"FULL = HEADER15|BODY:");print(m["HEADER15"]+"|"+m["BODY"])
   print("PREFIX",repr(m["valid_prefix"]),"FIRST_BAD",m["first_invalid"],"STATE_UNKNOWN",m["slot_status"].count("STATE_UNKNOWN"),
   "ORDINARY_FULL",m["ordinary_full"],"ORDINARY_BODY",m["ordinary_body_full"])
 print("END COMPLETE RANGE",start,stop)
def mark(out,start,stop):
 assert 0<=start<stop<=8;p=out/"generated/INSPECTION.json";x=json.loads(p.read_text())
 assert not set(range(start,stop))&set(x["read_key_indices"])
 x["read_key_indices"]=sorted(x["read_key_indices"]+list(range(start,stop)))
 x["batches"].append({"start":start,"stop":stop,"full_c0_header15_body_diagnostics":9*(stop-start),"assessment":"All retained full strings/metadata/header15/body/prefix diagnostics read;0 sustained coherent FI/EN."})
 put(p,x);print("READ",len(x["read_key_indices"])*9)
def finalize(out):
 r=json.loads((out/"RESULT.json").read_text());ins=json.loads((out/"generated/INSPECTION.json").read_text());assert ins["read_key_indices"]==list(range(8))
 ts=json.loads((out/"generated/TRANSCRIPTS.json").read_text());rows=[]
 for t in ts:
  fs=t["messages"];rows.append({"family":FAMILY,"key_id":t["key_id"],"literal":t["literal"],"independent_keywords":1,"settings":1,
  "status":"NOTHING within inspected literal rule","full_diagnostics_read":9,"first_bad_observed_indices":[x["first_invalid"]["observed_index"] if x["first_invalid"] else None for x in fs],
  "supported_prefix_slots":sum(len(x["valid_prefix"]) for x in fs),"all_valid_full":sum(x["ordinary_full"] for x in fs),
  "supported_prefix_terminal_deck_checks":9,"all_valid_body":sum(x["ordinary_body_full"] is True for x in fs)})
 r.update({"status":"NOTHING - all72 retained FULL/prefix diagnostics read","read_keys":8,"read_full_metadata_header15_body_outputs":72,"coherent_passages":0,"key_rows":rows,"generated_manifest":manifest(out)})
 put(out/"RESULT.json",r)
 lines=["# Per-letter CRC XGAK: eight supplied literal rows","","One invented fixed rule per word. All72 retained FULL/c0-metadata/header15/carried-BODY/prefix diagnostics read;0 coherent. No scorer/null/p-value or family exclusion.","",
 "| Key | Literal | Settings | Outputs read | Supported prefix slots | All-valid full | All-valid body | Result |","|---|---|---:|---:|---:|---:|---:|---|"]
 for x in rows:lines.append(f"| {x['key_id']} | {x['literal']} | 1 | 9 | {x['supported_prefix_slots']} | {x['all_valid_full']} | {x['all_valid_body']} | NOTHING within inspected scope |")
 (out/"KEY_TRIAL_ROWS.md").write_text("\n".join(lines)+"\n",encoding="utf-8",newline="\n")
 print(json.dumps({k:r[k] for k in ["status","ordinary_all_valid_full","ordinary_all_valid_body","invalid_events","header_failures","body_failures","supported_prefix_slots","STATE_UNKNOWN_slots","read_full_metadata_header15_body_outputs","coherent_passages"]}))
def main():
 a=argparse.ArgumentParser();a.add_argument("--root",type=Path,default=Path("."));a.add_argument("--out",type=Path,required=True)
 a.add_argument("--stage",choices=["prepare","run","read","mark","finalize"],required=True);a.add_argument("--start",type=int,default=0);a.add_argument("--stop",type=int,default=8);x=a.parse_args()
 if x.stage=="prepare":prepare(x.root,x.out)
 elif x.stage=="run":run(x.root,x.out)
 elif x.stage=="read":read(x.out,x.start,x.stop)
 elif x.stage=="mark":mark(x.out,x.start,x.stop)
 else:finalize(x.out)
if __name__=="__main__":main()

