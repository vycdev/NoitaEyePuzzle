"""Unchanged Solitaire83 cyclic rule, keyword-mixed complete82 lookup only.

Eight original starters, one numeric-mixed label rule each. Old project pure
functions/official vectors are guarded; no old CLI or external code runs.
"""
from __future__ import annotations
import argparse
import ast
from collections import Counter
import hashlib
import json
from pathlib import Path
import time
import unicodedata

ROOT=Path(r"C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle")
OUT_NAME="tier1_solitaire_complete82_20261011"
OLD_SCRIPT="scripts/tier1_solitaire83_cyclic.py"
OLD_SHA="1cbb677ab28b0b36474d832839c0ba2f6ef5e6861f22b40d20c78d62f4921679"
OLD_DIR="results/tier1_solitaire83_cyclic_20261010"
ALPHABET_SCRIPT="scripts/tier1_keyword_autokey.py"
ALPHABET_SHA="67d838c37ec81dbc1e86c01e87e97c9c311d3eaa3131d3b908954d20768e5817"
PACKET="results/tier1_keyword_autokey_20261010/generated/KEYS.json"
PACKET_SHA="40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835"
P82_RECEIPT="results/tier1_shared_swap_complete82_20261011/INPUTS.json"
P82_SHA="51288e2cbf6c233b17bfad0a191f1a779f1bfecfac24282d8d4d54c5f97a7edd"
EYE="data/derived/messages.json"
EYE_SHA="b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08"
NAMES=["east1","west1","east2","west2","east3","west3","east4","west4","east5"]
ROUND_CAP=1000
KEY_ALPHABET="ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6"
OLD_INVENTORY="ABCDEFGHIJKLMNOPQRSTUVWXYZ \u00c5\u00c4\u00d6"
METHOD={
 "hypothesis":"The exact earlier Solitaire83 cyclic mask rule carries complete82 printable text rather than only FI30",
 "independent_keys_per_word":1,"settings_per_word":1,
 "generator":"Unchanged81 ordinary1..81+two jokers82/83; both joker counts82; old joker moves/triplecut/bottom-countcut/output; rejected jokers;1000-round cap",
 "passphrase":"Unchanged method3 ordered1..83; standard round without output then extra bottom-preserving count cut A1..Z26,\u00c527,\u00c428,\u00d629 per normalized starter letter; no final joker placement",
 "sigma":"ONLY existing numeric_mixed83 label order from same normalized word",
 "plaintext_inventory":"Only change: dedup ALL normalized keyword characters, append remaining Unicode-sorted existing complete82 printable inventory; no strip/substitute",
 "encode":"R(c_t)=(R(c_prev)+1+(p_t+keystream_card)%82)mod83, p0..81",
 "decode":"q=(R(c)-R(previous))mod83; p=(q-1-k)%82 when q!=0, otherwise UNKNOWN; observed previous always advances",
 "c0":"c0 IS decoded event against old virtual previous rank0; not observed seed. First q0 remains explicit unsupported header metadata",
 "header_phase":"Reset same keyed generator per original message; generate one accepted output for EVERY full slot including c0 and all16 header events. Body=full[16:], predecessor R(c15), keystream[16:], no body reset",
 "inspection":"ALL executed full strings including headers and bodies, no score/ranking/null/p-value",
 "success":"Substantive coherent FI/EN plus exact ordinary valid full/carried-body plaintext reencryption; validity/isolated words insufficient; any unsupported header still needs explanation",
 "limits":"Invented83-card/cyclic/P82 adaptations, not historical Solitaire plaintext or authored Noita cipher. Translation-isomorphism only when keystream phase matches; actual isomorphs not automatically explained. No flatness/mod101/random-reset claim, family exclusion, heldout test or solver."}
COMMANDS=["python scripts/tier1_solitaire_complete82.py prepare --root . --out <new-output-directory>",
 "python scripts/tier1_solitaire_complete82.py run --root . --out <new-output-directory>",
 "python scripts/tier1_solitaire_complete82.py finalize --out <new-output-directory> --manual <pinned-manual-inspection.json>"]

def sha(b):return hashlib.sha256(b).hexdigest()
def lf(b):return b.replace(b"\r\n",b"\n")
def pin(p):
 b=p.read_bytes();return {"path":str(p.resolve()),"bytes":len(b),"sha256":sha(b),"canonical_LF_sha256":sha(lf(b))}
def save(p,j):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(j,ensure_ascii=True,indent=2)+"\n",encoding="utf-8",newline="\n")
def guard(root,path,digest,names,env):
 p=root/path;raw=p.read_bytes();assert sha(lf(raw))==digest
 text=lf(raw).decode("utf-8-sig");tree=ast.parse(text)
 ns=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
 assert {n.name for n in ns}==set(names)
 for n in ns:
  assert not n.decorator_list
  for a in ast.walk(n):
   assert not isinstance(a,(ast.Import,ast.ImportFrom))
   if isinstance(a,ast.Call):
    c=a.func.id if isinstance(a.func,ast.Name) else a.func.attr if isinstance(a.func,ast.Attribute) else ""
    assert c not in {"open","read_text","read_bytes","exec","eval","compile","__import__"}
 scope=dict(env);exec(compile(ast.fix_missing_locations(ast.Module(body=ns,type_ignores=[])),str(p)+":pure","exec"),scope)
 source="\n\n".join(ast.get_source_segment(text,n) for n in ns)+"\n"
 return scope,{"source":pin(p),"names":names,"AST_sha256":{n.name:sha(ast.dump(n,include_attributes=False).encode()) for n in ns},"whole_module_CLI_executed":False,"transitive_reads":False},source

def load(root):
 h,hp,hs=guard(root,ALPHABET_SCRIPT,ALPHABET_SHA,["normalize","alphabet","invert"],{"unicodedata":unicodedata})
 core,cp,cs=guard(root,OLD_SCRIPT,OLD_SHA,["GeneratorCap","Solitaire","stream","encode_numeric","decode_numeric","synthetic"],{"Counter":Counter,"json":json,"sha":sha,"ROUND_CAP":ROUND_CAP,"KEY_ALPHABET":KEY_ALPHABET,"INVENTORY":OLD_INVENTORY,"LABEL_ORDERS":("identity","numeric_mixed")})
 old_inp=json.loads((root/OLD_DIR/"INPUTS.json").read_bytes());old_res=json.loads((root/OLD_DIR/"RESULT.json").read_bytes());source=json.loads((root/OLD_DIR/"SOURCE_AND_FIXTURES.json").read_bytes())
 old_recipe=old_inp["declared_before_Eyes"]
 assert old_recipe["inventory"]==OLD_INVENTORY and old_res["computed_cases"]==16
 assert old_res["rules_per_key"]==2 and source["official54_vectors"]==old_inp["implementation_fixtures"]["official54"]
 assert "Virtualpreviousrank0" in old_recipe["first_header"] and "every full-stream symbol including all16" in old_recipe["reset"]
 pb=(root/P82_RECEIPT).read_bytes();assert sha(lf(pb))==P82_SHA
 inv=json.loads(pb)["guarded_sources"]["inventory"];base=inv["exact_inventory"]
 assert len(base)==len(set(base))==82 and base=="".join(sorted(base)) and sha(base.encode())==inv["inventory_sha256"]
 kb=(root/PACKET).read_bytes();assert len(kb)==765762 and sha(kb)==PACKET_SHA
 keys=json.loads(kb)["keys"][:8]
 assert [x["id"] for x in keys]==[f"K{i:04d}" for i in range(1,9)]
 assert all(x["origins"]==[{"kind":"explicit_user_starter","ordinal":i}] for i,x in enumerate(keys))
 models={};rows=[];seen={}
 for row in keys:
  word=row["normalized"];assert h["normalize"](row["literal"])==word and sha(word.encode())==row["normalization_sha256"]
  unsupported=sorted(set(word)-set(base));keying_unsupported=sorted(set(word)-set(KEY_ALPHABET))
  entry={"key_id":row["id"],"literal":row["literal"],"normalized_sha256":row["normalization_sha256"],"source_capacity_eligible":not unsupported and not keying_unsupported,"unsupported_inventory":unsupported,"unsupported_method3_key_letters":keying_unsupported}
  if not entry["source_capacity_eligible"]:entry.update(status="UNCLEAR_SOURCE_CAPACITY_ZERO_EXECUTION",derived_alias=False);rows.append(entry);continue
  sigma=h["alphabet"](word,"numeric_mixed");rank=h["invert"](sigma)
  front="".join(dict.fromkeys(word));P=front+"".join(c for c in base if c not in front)
  assert len(P)==len(set(P))==82 and set(P)==set(base)
  initial=core["Solitaire"](83).key(word).deck
  fp=sha(json.dumps([initial,sigma,P],ensure_ascii=True,separators=(",",":")).encode());rep=seen.setdefault(fp,row["id"])
  entry.update(derived_alias=rep!=row["id"],representative=rep,model_sha256=fp,status="UNCLEAR_ALIAS_ZERO_EXECUTION" if rep!=row["id"] else "PREPARED_NOT_EXECUTED")
  if rep==row["id"]:models[row["id"]]={"word":word,"sigma":sigma,"rank":rank,"P":P,"initial_keyed_deck":initial,"model_sha256":fp}
  rows.append(entry)
 return h,core,keys,models,rows,{"alphabet":hp,"Solitaire":cp,"inventory_receipt":inv,"old_recipe":old_recipe,"source_and_vectors":source}, {"GUARDED_ALPHABET.py":hs,"GUARDED_SOLITAIRE.py":cs}

def fixtures(keys,h,core,models):
 # Run EXACT old primary54 controls and known-key controls before new inventory fixtures.
 old=core["synthetic"](keys,h);assert old["status"]=="PASS"
 counts=Counter();header="Header text! 01A";assert len(header)==16
 for cfg in models.values():
  word,sigma,rank,P=cfg["word"],cfg["sigma"],cfg["rank"],cfg["P"]
  assert core["stream"](word,0)[0]==[]
  for body in ["This is a test. Same word, same rule.","T\u00e4m\u00e4 on koe. \u00c4\u00e4 \u00d6\u00f6 \u00c5\u00e5 0123!",P]:
   text=header+body;num=[P.index(c) for c in text];ks,_=core["stream"](word,len(text))
   cards=core["encode_numeric"](num,ks,sigma);got,invalid=core["decode_numeric"](cards,ks,rank)
   assert not invalid and got==num and "".join(P[p] for p in got)==text
   assert core["encode_numeric"]([P.index(c) for c in text],ks,sigma)==cards
   suffix,bad=core["decode_numeric"](cards[16:],ks[16:],rank,rank[cards[15]])
   assert not bad and suffix==num[16:]
   assert core["encode_numeric"]([P.index(c) for c in body],ks[16:],sigma,rank[cards[15]])==cards[16:]
   assert core["stream"](word,len(text))[0]==ks and all(a!=b for a,b in zip([sigma[0]]+cards,cards))
   translated=core["encode_numeric"](num,ks,sigma,23);pi={sigma[r]:sigma[(r+23)%83] for r in range(83)}
   assert translated==[pi[c] for c in cards]
   counts["known_FI_EN_inventory_literal_full_carried_body_roundtrips"]+=1
   counts["same_phase_translation_isomorph_checks"]+=1
  assert core["decode_numeric"]([sigma[0]],[1],rank)==([None],[0])
  # Invalid first event still sets observed predecessor; preserve one UNKNOWN.
  second=core["encode_numeric"]([81],[2],sigma,0)[0]
  got,invalid=core["decode_numeric"]([sigma[0],second],[1,2],rank)
  assert got==[None,81] and invalid==[0]
  for p in [0,81]:
   c=core["encode_numeric"]([p],[81],sigma)[0]
   assert core["decode_numeric"]([c],[81],rank)==([p],[])
   assert P[p] in P
  counts["explicit_first_q0_unconditional_state_and_boundary_checks"]+=1
  counts["empty_and_shared_generator_reset_checks"]+=1
 return {"status":"PASS","official54":old["official54"],"old_unchanged_generator_controls":old,"P82_counts":dict(counts),"before_Eye_access":True,"synthetics_not_fresh_solver_recoveries":True}

def manifest(out):
 names=["MODEL_PREFLIGHT.json","FIXTURES.json","EXECUTED_SCRIPT.py","GUARDED_ALPHABET.py","GUARDED_SOLITAIRE.py","CASE_COUNTS.json","TRANSCRIPTS.json","TRANSCRIPTS.txt","MANUAL_INSPECTION.json"]
 return {"generated/"+n:pin(out/"generated"/n) for n in names if (out/"generated"/n).exists()}

def prepare(root,out):
 assert not (out/"RESULT.json").exists()
 h,core,keys,models,rows,gpins,sources=load(root);gate=fixtures(keys,h,core,models)
 assert gate["status"]=="PASS"
 paths=["AGENTS.md","notes/SOLVE_GOAL.md","notes/IDEAS.md","data/research-map.json",OLD_SCRIPT,OLD_DIR+"/INPUTS.json",OLD_DIR+"/RESULT.json",OLD_DIR+"/SOURCE_AND_FIXTURES.json",PACKET,ALPHABET_SCRIPT,P82_RECEIPT]
 gen=out/"generated";gen.mkdir(parents=True,exist_ok=True)
 (gen/"EXECUTED_SCRIPT.py").write_bytes(Path(__file__).read_bytes())
 for n,s in sources.items():(gen/n).write_text(s,encoding="utf-8",newline="\n")
 save(gen/"MODEL_PREFLIGHT.json",{"models":models,"rows":rows});save(gen/"FIXTURES.json",gate)
 save(out/"SOURCE_AND_FIXTURES.json",{"source":gpins["source_and_vectors"],"official54_reproduced_before_Eyes":gate["official54"],"P82_counts":gate["P82_counts"],"new_source_fetches":0,"only_project_guarded_pure_code":True})
 counts={"literal_candidate_keys":len(keys),"source_capacity_only_skips":sum(not x["source_capacity_eligible"] for x in rows),"derived_aliases":sum(x["derived_alias"] for x in rows),"new_models_if_run":len(models)}
 inp={"date":"2026-10-11","tier":1,"phase":"Source/controls passed BEFORE Eye access","Eye_input_accessed":False,"method":METHOD,"source_counts":counts,"controls":gate,"guarded_sources":gpins,"source_pins":{n:pin(root/n) for n in paths},"exact_read_allowlist":[str(root/n) for n in paths]+[str(root/EYE)+" ONLY after persisted controls"],"owned_paths":[str(Path(__file__).resolve()),str(out.resolve())],"executed_source":pin(Path(__file__)),"duplicate_check":"Root IDEAS/map plus exact old code/receipt contain only FI30 with identity/numeric_mixed label orders. No complete82 lookup Solitaire trial found. Only new inventory lookup and the predeclared numeric_mixed subset, no changed keying/generator/header convention.","regeneration":COMMANDS,"dependencies":"Python3.12 standard library","random_seeds":None,"generated_manifest":manifest(out)}
 save(out/"INPUTS.json",inp);print(json.dumps({"phase":"PRE_EYE","counts":counts,"controls":gate["P82_counts"],"official54":gate["official54"]}))

def row_table(out,rows):
 lines=["# Solitaire83 complete82 lookup, eight starter words","","One supplied word derives method3 generator, numeric_mixed labels and keyword-mixed P82; exactly one rule per word.","c0 decoded against virtual previous rank0; first q0 UNKNOWN; all16 header keystream events carry into body.","","| ID | Literal word | Capacity/alias | New rules/messages | Valid full/body | Read full/header/body | Status |","| --- | --- | --- | ---: | ---: | ---: | --- |"]
 for x in rows:
  c="source unsupported" if not x["source_capacity_eligible"] else "alias "+x["representative"] if x["derived_alias"] else "eligible"
  lines.append(f"| {x['key_id']} | {x['literal']} | {c} | {x.get('new_rules',0)}/{x.get('messages',0)} | {x.get('valid_full',0)}/{x.get('valid_body',0)} | {x.get('read_full',0)}/{x.get('read_header',0)}/{x.get('read_body',0)} | {x['status']} |")
 lines += ["","Expected: sustained coherent English/Finnish plus ordinary plaintext reencryption. Printable validity or isolated chance words are insufficient; any unsupported header needs explanation."]
 (out/"KEY_TRIAL_ROWS.md").write_text("\n".join(lines)+"\n",encoding="utf-8",newline="\n")

def run(root,out):
 began=time.monotonic();assert not (out/"RESULT.json").exists()
 inp=json.loads((out/"INPUTS.json").read_bytes());assert not inp["Eye_input_accessed"] and inp["controls"]["status"]=="PASS"
 assert pin(Path(__file__))["sha256"]==inp["executed_source"]["sha256"]
 h,core,keys,models,rows,gpins,sources=load(root)
 pref=json.loads((out/"generated/MODEL_PREFLIGHT.json").read_bytes());assert models==pref["models"] and rows==pref["rows"]
 raw=(root/EYE).read_bytes();assert sha(raw)==EYE_SHA
 messages=json.loads(raw)["messages"];assert list(messages)==NAMES
 assert all(len(m["values"])>=16 and all(type(c)is int and 0<=c<83 for c in m["values"]) for m in messages.values())
 inp.update(Eye_input_accessed=True,phase="Unchanged generator/P82 lookup executed; ALL reading pending",Eye=pin(root/EYE));save(out/"INPUTS.json",inp)
 records=[];totals=Counter();max_rounds=0
 for row in rows:
  if row["key_id"] not in models:continue
  cfg=models[row["key_id"]];word,sigma,rank,P=cfg["word"],cfg["sigma"],cfg["rank"],cfg["P"];local=Counter()
  for name in NAMES:
   wire=messages[name]["values"]
   try:ks,gstats=core["stream"](word,len(wire))
   except core["GeneratorCap"] as exc:
    save(out/"RESULT.json",{"status":"UNCLEAR_GENERATOR_CAP","reason":str(exc),"key_id":row["key_id"],"message":name,"no_retry_or_menu_expansion":True,"generated_manifest":manifest(out)});return
   num,invalid=core["decode_numeric"](wire,ks,rank)
   assert all(t==0 for t in invalid)
   body,bad=core["decode_numeric"](wire[16:],ks[16:],rank,rank[wire[15]])
   assert body==num[16:] and not bad
   plain=[None if p is None else P[p] for p in num]
   full_ok=not invalid;body_ok=not bad
   if full_ok:
    assert core["encode_numeric"]([P.index(c) for c in plain],ks,sigma)==wire
   assert core["encode_numeric"]([P.index(c) for c in plain[16:]],ks[16:],sigma,rank[wire[15]])==wire[16:]
   counts={"messages":1,"full_slots":len(num),"header_slots":16,"body_slots":len(num)-16,"UNKNOWN_full":len(invalid),"UNKNOWN_header":len(invalid),"UNKNOWN_body":len(bad),"unsupported_initial_q0":int(bool(invalid)),"valid_full":int(full_ok),"valid_body":int(body_ok),"ordinary_full_plaintext_reencryptions":int(full_ok),"ordinary_carried_body_plaintext_reencryptions":int(body_ok),"numeric_body_reencryptions":1}
   local.update(counts);max_rounds=max(max_rounds,gstats["maximum_rounds_per_output"])
   render=lambda ps:"".join("[UNKNOWN]" if p is None else p for p in ps)
   records.append({"case_id":row["key_id"]+"/"+name,"key_id":row["key_id"],"message":name,"full":render(plain),"header16":render(plain[:16]),"body":render(plain[16:]),"UNKNOWN_indices":invalid,"counts":counts,"generator":gstats,"ordinary_full_plaintext_reencrypt_exact":True if full_ok else None,"ordinary_carried_body_plaintext_reencrypt_exact":True})
  row.update(dict(local),new_rules=1,status="UNCLEAR_ALL9_INSPECTION_PENDING");totals.update(local)
 save(out/"generated/CASE_COUNTS.json",{"rows":rows,"totals":dict(totals)})
 save(out/"generated/TRANSCRIPTS.json",{"method":METHOD,"readouts":records})
 lines=["ALL outputs; FULL=HEADER16+BODY, c0 IS decoded, first q0 remains [UNKNOWN].",""]
 for r in records:lines += ["=== "+r["case_id"]+" ===","HEADER16: "+r["header16"],"FULL: "+r["full"],"BODY: "+r["body"],""]
 (out/"generated/TRANSCRIPTS.txt").write_text("\n".join(lines),encoding="utf-8",newline="\n")
 row_table(out,rows)
 res={"date":"2026-10-11","tier":1,"status":"UNCLEAR_ALL_EXECUTED_FULL_OUTPUTS_AWAIT_INSPECTION","method":METHOD,"source_counts":inp["source_counts"],"new_actual_literal_family_key_pairs":len(models),"rules_per_key":1,"totals":dict(totals),"rows":rows,"generator_cap_events":0,"maximum_rounds_per_output":max_rounds,"controls":inp["controls"],"executed_source":inp["executed_source"],"Eye":inp["Eye"],"regeneration":COMMANDS,"elapsed_decoder_seconds":round(time.monotonic()-began,4),"generated_manifest":manifest(out)}
 save(out/"RESULT.json",res);print(json.dumps({"new_pairs":len(models),"totals":dict(totals),"maximum_rounds_per_output":max_rounds,"ALL_outputs_to_read":len(records)}))

def finalize(out,manual):
 inp=json.loads((out/"INPUTS.json").read_bytes());res=json.loads((out/"RESULT.json").read_bytes())
 ts=json.loads((out/"generated/TRANSCRIPTS.json").read_bytes())["readouts"];m=json.loads(manual.read_bytes())
 assert m["transcripts_sha256"]==pin(out/"generated/TRANSCRIPTS.json")["sha256"]
 read={x["case_id"]:x for x in m["assessments"]};assert len(read)==len(ts) and set(read)=={x["case_id"] for x in ts}
 assert all(read[x["case_id"]]["key_id"]==x["key_id"] and all(read[x["case_id"]][k] for k in ["full_read","header_read","body_read"]) for x in ts)
 coherent=sum(x["coherent_passage"] for x in read.values())
 for row in res["rows"]:
  rr=[x for x in read.values() if x["key_id"]==row["key_id"]]
  row.update(read_full=len(rr),read_header=len(rr),read_body=len(rr))
  if rr:row["status"]="SIGNAL" if any(x["coherent_passage"] for x in rr) else "NOTHING_ALL9_FULL_HEADER_BODY_READ"
 row_table(out,res["rows"])
 res.update(status="SIGNAL" if coherent else "NOTHING_ALL_EXECUTED_FULL_OUTPUTS_INSPECTED",inspection={"full_read":len(read),"header_read":len(read),"body_read":len(read),"distinct_keys_read":len({x["key_id"] for x in read.values()}),"coherent_passages":coherent,"full_slots_read":sum(x["counts"]["full_slots"] for x in ts),"header_slots_read":sum(x["counts"]["header_slots"] for x in ts),"body_slots_read":sum(x["counts"]["body_slots"] for x in ts),"ALL_executed_read":True,"manual_receipt":pin(manual),"summary":m["summary"]},generated_manifest=manifest(out))
 save(out/"RESULT.json",res);inp.update(phase="Completed one inventory lookup adaptation and ALL-output inspection",final_script=pin(Path(__file__)),generated_manifest=manifest(out));save(out/"INPUTS.json",inp)
 print(json.dumps({"status":res["status"],"inspection":res["inspection"]}))

if __name__=="__main__":
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("mode",choices=["prepare","run","finalize"]);p.add_argument("--root",type=Path,default=ROOT);p.add_argument("--out",type=Path,default=Path(__file__).resolve().parents[1]/"results"/OUT_NAME);p.add_argument("--manual",type=Path);a=p.parse_args()
 if a.mode=="prepare":prepare(a.root.resolve(),a.out.resolve())
 elif a.mode=="run":run(a.root.resolve(),a.out.resolve())
 else:assert a.manual is not None;finalize(a.out.resolve(),a.manual.resolve())
