"""One unchanged complete82 shared-B decoder, pinned Kalevala opening keys.

Scores select bounded manual reading only; unselected readability is UNCLEAR.
All old/source helpers are loaded by pinned pure AST definitions, never their CLI.
"""
from __future__ import annotations
import argparse
import ast
from collections import Counter
import hashlib
import itertools
import json
import math
from pathlib import Path
import re
import time
import unicodedata

ROOT = Path(r"C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle")
OUT_NAME = "tier1_shared_swap_kalevala_keys_20261011"
KEY_PACKET = "results/tier1_kalevala_opening_keys_20261010/generated/KEYS.json"
KEY_SHA = "fe5fd552a2f4598adac0d55f72d9f4951c13c004460541d3d0f3b2ed6c96162d"
ORIGINAL = "results/tier1_keyword_autokey_20261010/generated/KEYS.json"
ORIGINAL_SHA = "40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835"
LOCALIZED = "results/tier1_tablet_localization_keys_20261011/generated/KEYS.json"
LOCALIZED_SHA = "ffd5e7b43bba238b6be5bafed8fdb6073f3add7921cdbcefde0dcea8dc61693a"
ALPHABET_SCRIPT = "scripts/tier1_keyword_autokey.py"
ALPHABET_SHA = "67d838c37ec81dbc1e86c01e87e97c9c311d3eaa3131d3b908954d20768e5817"
SHARED_SCRIPT = "scripts/tier1_keyword_shared_swap_deck.py"
SHARED_LF = "6df3a684f7e9572775e4d213ab1fd71fdbb6e5016a56468967669a11c82a52b4"
OLD = [("tier1_shared_swap_complete82_20261011", "scripts/tier1_shared_swap_complete82.py",
        "4183f88d76e33a82e55288551ca34f0a82de24a8b9cf4c4256c36362b59c08af"),
       ("tier1_shared_swap_localized_tablets_20261011", "scripts/tier1_shared_swap_localized_tablets.py",
        "c30d23ad91522c2fffdb2549ab5ace292a70f809681012e2d448d9d116a263e4")]
LANG_SCRIPT = "scripts/tier1_game_autokey_language_inspection.py"
LANG_SHA = "a0d58118eac99354633c17edd9f4cc79e89dd37ec7978ffdcd7dcf846a038bef"
LANG_DIR = "results/tier1_game_autokey_language_inspection_20261010"
EYE = "data/derived/messages.json"
EYE_SHA = "b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08"
NAMES = ["east1","west1","east2","west2","east3","west3","east4","west4","east5"]
CORPORA = {
 "FI": ("data/reference_texts/kalevala_finnish_pg7000.txt",658382,"23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631"),
 "EN": ("data/reference_texts/kalevala_english_pg5186.txt",870311,"e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017")}
FIRST = ["KV0001","KV0103"]
METHOD = {
 "family":"EXACT completed complete82 shared-B held-card swap deck; supplied Kalevala opening keys only",
 "independent_keys":1,"settings_per_key":1,
 "D":"numeric_mixed83: dedup normalized Unicode ord(c)%83 then remaining0..82",
 "P82":"dedup ALL normalized keyword chars then remaining Unicode-sorted previous complete82 inventory; unsupported chars cause zero-execution skip",
 "B":"[0]+sorted(1..82,key=(ord(K[(i-1)%len(K)]),i)); same gather each event",
 "update":"Find observed card rank r; read P82[r-1] at1..82, rank0 UNKNOWN; swap0/r then gather swapped[B[i]]. Update every event.",
 "framing":"c0 IS decoded card; canonical full forward; identical reset per original message; all16 decoded header moves carry into body. No body reset or IV convention.",
 "alias":"Exact(D,P82,B) compared with40 actually executed prior models and within233; aliases add zero new executions. Original1176 membership alone is not a duplicate.",
 "selection":"New distinct eligible models only: top12 shared nine-message carried-BODY means for each unchanged FI/EN model, sourceID ties; union plus KV0001/KV0103 first whole runo1 lines if new eligible. No backfill for old aliases.",
 "score_use":"UNCHANGED add-one 1/2 bigram+1/2 trigram language model, invalid-slot floor and context reset, per-original-message terminal space; scores select human reading, no null/p-value or significance.",
 "success":"Substantive coherent FI/EN under the one supplied-key rule plus exact ordinary plaintext reencryption; score, printable validity and chance fragments are not SIGNAL.",
 "scope":"All9 already exposed; no heldout/blinding, fitted solver, optimizer, statistical test, review or family/key exclusion. Unselected outputs stay linguistically UNCLEAR."}
COMMANDS = ["python scripts/tier1_shared_swap_kalevala_keys.py prepare --root . --out <new-output-directory>",
 "python scripts/tier1_shared_swap_kalevala_keys.py run --root . --out <new-output-directory>",
 "python scripts/tier1_shared_swap_kalevala_keys.py finalize --out <new-output-directory> --manual <pinned-manual-inspection.json>"]


def sha(b): return hashlib.sha256(b).hexdigest()
def lf(b): return b.replace(b"\r\n",b"\n")  # Preserve historical UTF-8 BOM.
def pin(p):
 b=p.read_bytes();return {"path":str(p.resolve()),"bytes":len(b),"sha256":sha(b),"canonical_LF_sha256":sha(lf(b))}
def save(p,j):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(j,ensure_ascii=True,indent=2)+"\n",encoding="utf-8",newline="\n")
def fingerprint(D,P,B):return sha(json.dumps([D,P,B],ensure_ascii=True,separators=(",",":")).encode())
def guarded(root,path,expected,names,env):
 p=root/path;b=p.read_bytes();assert sha(lf(b))==expected
 s=lf(b).decode("utf-8-sig");tree=ast.parse(s)
 ns=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names]
 assert {n.name for n in ns}==set(names)
 for n in ns:
  assert not n.decorator_list
  for x in ast.walk(n):
   assert not isinstance(x,(ast.Import,ast.ImportFrom))
   if isinstance(x,ast.Call):
    name=x.func.id if isinstance(x.func,ast.Name) else x.func.attr if isinstance(x.func,ast.Attribute) else ""
    assert name not in {"open","eval","exec","compile","__import__","read_bytes","read_text"}
 nsenv=dict(env);exec(compile(ast.fix_missing_locations(ast.Module(body=ns,type_ignores=[])),str(p)+":pure","exec"),nsenv)
 source="\n\n".join(ast.get_source_segment(s,n) for n in ns)+"\n"
 return nsenv,{"source":pin(p),"definitions":names,"AST_sha256":{n.name:sha(ast.dump(n,include_attributes=False).encode()) for n in ns},"full_module_or_CLI_executed":False,"transitive_reads":False},source

def derive_one(row,helper,core,base):
 k=row["normalized"];adapter=dict(row);adapter["normalization_sha256"]=sha(k.encode());old=core["derive"](adapter,helper)
 front="".join(dict.fromkeys(k));P=front+"".join(c for c in base if c not in front)
 D,B=old["D"],old["B"]
 assert len(P)==len(set(P))==82 and set(P)==set(base)
 assert D==helper["alphabet"](k,"numeric_mixed")
 assert B==[0]+sorted(range(1,83),key=lambda i:(ord(k[(i-1)%len(k)]),i))
 assert sorted(D)==sorted(B)==list(range(83)) and B[0]==0
 return {"D":D,"P":P,"B":B,"fingerprint":fingerprint(D,P,B)}

def load(root):
 helper,hp,hs=guarded(root,ALPHABET_SCRIPT,ALPHABET_SHA,["normalize","alphabet","invert"],{"unicodedata":unicodedata})
 core,cp,cs=guarded(root,SHARED_SCRIPT,SHARED_LF,["derive","cycles","reachable","step","oracle_step","encode_ranks","encode_text","decode","render"],{"sha":sha,"ALPHABET":"ABCDEFGHIJKLMNOPQRSTUVWXYZ \u00c5\u00c4\u00d6"})
 import_path=root/"results/tier1_keyword_shared_swap_deck_20261011/IMPORT_NOTE.md"
 assert SHARED_LF in import_path.read_text(encoding="utf-8-sig")
 old_inputs=[];old_pins={};prior={};seen={};base=None
 for folder,script,expected in OLD:
  p=root/script;assert sha(lf(p.read_bytes()))==expected
  d=root/"results"/folder
  inp=json.loads((d/"INPUTS.json").read_bytes());res=json.loads((d/"RESULT.json").read_bytes())
  assert res["status"]=="NOTHING_ALL_EXECUTED_FULL_OUTPUTS_INSPECTED"
  inv=inp["guarded_sources"]["inventory"];b=inv["exact_inventory"]
  assert len(b)==len(set(b))==82 and sha(b.encode())==inv["inventory_sha256"]
  if base is None:base=b
  else:assert b==base
  pref_path=d/"generated/SOURCE_PREFLIGHT.json";pr=pref_path.read_bytes()
  snapshot=d/"generated/EXECUTED_SCRIPT.py";sb=snapshot.read_bytes()
  for receipt in [inp,res]:
   m=receipt["generated_manifest"]["generated/SOURCE_PREFLIGHT.json"]
   assert len(pr)==m["bytes"] and sha(pr)==m["sha256"]
   m=receipt["generated_manifest"]["generated/EXECUTED_SCRIPT.py"]
   assert len(sb)==m["bytes"] and sha(sb)==m["sha256"]
  assert sha(lf(sb))==expected
  src=json.loads(pr)
  for row in res["rows"]:
   if row.get("new_rules",0)!=1:continue
   cfg=src["models"][row["key_id"]]
   assert cfg["fingerprint"]==fingerprint(cfg["D"],cfg["P"],cfg["B"])
   assert cfg["fingerprint"] not in seen
   prior[row["key_id"]]=cfg;seen[cfg["fingerprint"]]=row["key_id"]
  old_inputs.append(inp)
  old_pins[folder]={"script":pin(p),"INPUTS":pin(d/"INPUTS.json"),"RESULT":pin(d/"RESULT.json"),"IMPORT_NOTE":pin(d/"IMPORT_NOTE.md"),"SOURCE_PREFLIGHT":pin(pref_path),"EXECUTED_SCRIPT":pin(snapshot)}
 assert len(prior)==len(seen)==40
 original_b=(root/ORIGINAL).read_bytes();assert len(original_b)==765762 and sha(original_b)==ORIGINAL_SHA
 original=json.loads(original_b)["keys"];assert len(original)==1176
 local_b=(root/LOCALIZED).read_bytes();assert len(local_b)==57905 and sha(local_b)==LOCALIZED_SHA
 local=json.loads(local_b)["keys"];assert len(local)==25
 key_lookup={x["id"]:x for x in original+local}
 for kid,cfg in prior.items():assert derive_one(key_lookup[kid],helper,core,base)==cfg
 kb=(root/KEY_PACKET).read_bytes();assert len(kb)==294340 and sha(kb)==KEY_SHA
 packet=json.loads(kb);keys=packet["keys"]
 assert len(keys)==packet["unique_normalized_keys"]==233 and not packet["source_selected_by_Eyes"]
 assert [x["id"] for x in keys]==[f"KV{i:04d}" for i in range(1,234)]
 old_norm={x["normalized"] for x in original}
 assert sum(x["normalized"] in old_norm for x in keys)==25
 for row in keys:
  assert helper["normalize"](row["literal"])==row["normalized"]
  assert sha(row["normalized"].encode())==row["normalized_utf8_sha256"]
 assert [(x["id"],o["edition"]) for x in keys for o in x["origins"] if o["kind"]=="complete_runo_opening_line" and o["runo"]==1]==[("KV0001","finnish_pg7000"),("KV0103","english_pg5186")]
 # Known-key fixture function only from the completed source, not its context/CLI.
 fixture,fp,fs=guarded(root,OLD[0][1],OLD[0][2],["fixtures"],{"Counter":Counter,"itertools":itertools})
 alpha=" abcdefghijklmnopqrstuvwxyz\u00e5\u00e4\u00f6"
 lang,lp,ls=guarded(root,LANG_SCRIPT,LANG_SHA,["corpus_body","train","score_codes","codes_from_text","literal_oracle"],{"Counter":Counter,"math":math,"re":re,"unicodedata":unicodedata,"hashlib":hashlib,"json":json,"ALPHABET":alpha,"V":len(alpha)})
 source_tree=ast.parse(lf((root/LANG_SCRIPT).read_bytes()).decode("utf-8-sig"))
 alpha_node=next(n for n in source_tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="ALPHABET" for t in n.targets))
 assert ast.literal_eval(alpha_node.value)==alpha
 lreceipt=json.loads((root/LANG_DIR/"INPUTS.json").read_bytes())
 lresult=json.loads((root/LANG_DIR/"RESULT.json").read_bytes())
 manifest=json.loads((root/"data/reference_texts/kalevala_manifest.json").read_bytes());models=[];corpus_pins={}
 for language,(path,size,digest) in CORPORA.items():
  raw=(root/path).read_bytes();assert len(raw)==size and sha(raw)==digest
  m=next(x for x in manifest if x["path"]==path);assert m["sha256"]==digest and m["size_bytes"]==size
  model=lang["train"](lang["corpus_body"](raw.decode("utf-8-sig")))
  assert model["summary"]==lreceipt["model_summaries"][language]==lresult["model_summaries"][language]
  models.append(model);corpus_pins[language]=pin(root/path)
 guarded_pins={"alphabet":hp,"shared_B":cp,"prior40":old_pins,"fixtures":fp,"language":lp,"inventory_receipt":old_inputs[0]["guarded_sources"]["inventory"],"corpora":corpus_pins,"model_summaries":{k:m["summary"] for k,m in zip(CORPORA,models)}}
 sources={"GUARDED_ALPHABET.py":hs,"GUARDED_SHARED_SWAP.py":cs,"GUARDED_FIXTURES.py":fs,"GUARDED_LANGUAGE.py":ls}
 return helper,core,base,keys,prior,fixture,lang,models,guarded_pins,sources

def preflight(keys,helper,core,base,prior):
 models={};rows=[];seen={cfg["fingerprint"]:kid for kid,cfg in prior.items()};old=set(seen)
 for x in keys:
  unsupported=sorted(set(x["normalized"])-set(base))
  row={"key_id":x["id"],"literal_preview":x["literal"][:64],"normalized_sha256":x["normalized_utf8_sha256"],"normalized_length":len(x["normalized"]),"source_capacity_eligible":not unsupported,"unsupported_characters":unsupported,"prior1176_overlap":False,"origins_summary":[{k:o[k] for k in ["kind","edition","runo"]} for o in x["origins"]]}
  if unsupported:row.update(status="UNCLEAR_UNSUPPORTED_ZERO_EXECUTION",derived_alias=False,representative=None);rows.append(row);continue
  cfg=derive_one(x,helper,core,base);fp=cfg["fingerprint"];rep=seen.setdefault(fp,x["id"])
  alias=rep!=x["id"];row.update(fingerprint=fp,representative=rep,derived_alias=alias,alias_prior40=fp in old,status="UNCLEAR_ALIAS_ZERO_NEW_EXECUTION" if alias else "PREPARED_NOT_EXECUTED")
  if alias:
   target=prior[rep] if fp in old else models[rep]
   assert all(cfg[k]==target[k] for k in ["D","P","B"])
  else:models[x["id"]]=cfg
  rows.append(row)
 return models,rows

def score_plain(plain,lang,models):
 codes=[]
 for c in plain:
  if c is None:codes.append(-1)
  else:
   cs=lang["codes_from_text"](c);assert len(cs)==1;codes+=cs
 return lang["score_codes"](codes,models)

def score_checks(lang,models):
 samples=["", "A", "T\u00e4m\u00e4 on koe.", "This is a test!", " aa  \u00f6!0", "\u00c5\u00c4\u00d6\u00e5\u00e4\u00f6-", "a?b"]
 n=0
 for text in samples:
  scores,_=score_plain(list(text),lang,models)
  for j,m in enumerate(models):assert abs(scores[j]-lang["literal_oracle"](text,m))<1e-12;n+=1
 unknown,_=score_plain([None],lang,models)
 for j,m in enumerate(models):
  assert unknown[j]==(m["floor"]+0.5*(m["bigram"][0]+m["trigram"][0]))/2
 return {"status":"PASS","literal_oracle_checks":n,"single_UNKNOWN_one_floor_slot_context_reset":True,"models_exact_previous_summary":True}

def manifest(out):
 names=["SOURCE_PREFLIGHT.json","FIXTURES.json","EXECUTED_SCRIPT.py","GUARDED_ALPHABET.py","GUARDED_SHARED_SWAP.py","GUARDED_FIXTURES.py","GUARDED_LANGUAGE.py","CASE_COUNTS.json","SELECTION.json","SELECTED_TRANSCRIPTS.json","SELECTED_TRANSCRIPTS.txt","MANUAL_INSPECTION.json"]
 return {"generated/"+n:pin(out/"generated"/n) for n in names if (out/"generated"/n).exists()}

def prepare(root,out):
 assert not (out/"RESULT.json").exists()
 helper,core,base,keys,prior,fix,lang,lmodels,gpins,sources=load(root)
 models,rows=preflight(keys,helper,core,base,prior)
 orig=json.loads((root/ORIGINAL).read_bytes())["keys"];oldnorm={x["normalized"] for x in orig};lookup={x["id"]:x for x in keys}
 for r in rows:r["prior1176_overlap"]=lookup[r["key_id"]]["normalized"] in oldnorm
 gate=fix["fixtures"](models,core);sgate=score_checks(lang,lmodels)
 paths=["AGENTS.md","notes/SOLVE_GOAL.md","notes/IDEAS.md","data/research-map.json",ALPHABET_SCRIPT,SHARED_SCRIPT,"results/tier1_keyword_shared_swap_deck_20261011/IMPORT_NOTE.md",ORIGINAL,LOCALIZED,KEY_PACKET,"results/tier1_kalevala_opening_keys_20261010/INPUTS.json","results/tier1_kalevala_opening_keys_20261010/RESULT.json",LANG_SCRIPT,LANG_DIR+"/INPUTS.json",LANG_DIR+"/RESULT.json","data/reference_texts/kalevala_manifest.json"]+[v[0] for v in CORPORA.values()]
 for folder,script,_ in OLD:paths += [script,"results/"+folder+"/INPUTS.json","results/"+folder+"/RESULT.json","results/"+folder+"/IMPORT_NOTE.md","results/"+folder+"/generated/SOURCE_PREFLIGHT.json","results/"+folder+"/generated/EXECUTED_SCRIPT.py"]
 counts={"literal_candidate_keys":len(rows),"original1176_overlap_not_blanket_skipped":sum(r["prior1176_overlap"] for r in rows),"source_capacity_only_skips":sum(not r["source_capacity_eligible"] for r in rows),"prior40_aliases":sum(r.get("alias_prior40",False) for r in rows),"within233_aliases":sum(r.get("derived_alias",False) and not r.get("alias_prior40",False) for r in rows),"new_executed_models_if_run":len(models)}
 gen=out/"generated";gen.mkdir(parents=True,exist_ok=True)
 (gen/"EXECUTED_SCRIPT.py").write_bytes(Path(__file__).read_bytes())
 for n,s in sources.items():(gen/n).write_text(s,encoding="utf-8",newline="\n")
 save(gen/"SOURCE_PREFLIGHT.json",{"models":models,"rows":rows})
 save(gen/"FIXTURES.json",{"cipher":gate,"scorer":sgate,"before_Eye":True,"prior40_literal_recipe_exact_rederivations":40})
 inputs={"date":"2026-10-11","tier":1,"phase":"SOURCE/CONTROLS before Eye input","Eye_input_accessed":False,"method":METHOD,"counts_before_Eye":counts,"source_pins":{n:pin(root/n) for n in paths},"exact_read_allowlist":[str(root/n) for n in paths]+[str(root/EYE)+" ONLY after persisted gates"],"owned_paths":[str(Path(__file__).resolve()),str(out.resolve())],"guarded_sources":gpins,"controls":{"cipher":gate,"scorer":sgate},"executed_script":pin(Path(__file__)),"duplicate_check":"Root IDEAS/map contain the20 starter/draft+20 localized complete82 shared-B models but no this opening-key pool for this update. Previous signed-autokey/endpoint opening trials differ. Exact old40/within233 tuples checked before input, not blanket original1176 skip.","regeneration":COMMANDS,"dependencies":"Python3.12 standard library","random_seeds":None,"preparation_corrections":"Before any Eye read/output, source-only load exposed PowerShell stdin replacing literal accented code constants with question marks; replaced intended constants with Unicode escapes. Adapted the pinned KV normalized_utf8_sha256 metadata field to existing helper normalization_sha256 after verification; no key spelling, rule or settings change.","limits":["One independently supplied word/line, unchanged decoder and source-defined pool","Model is not source-authored Noita rule; sourcebooks not developer-selected","Model scores are diagnostics to select reading, no significance/solver/family exclusion","Unselected computed key readability and all unsupported/alias new-input status remain UNCLEAR","All9 exposed; no holdout/blinding","Heldrank0 UNKNOWN receives literal state update; wire rank replay distinct from ordinary plaintext validation","Carried-body validation does not explain unsupported header plaintext"],"generated_manifest":manifest(out)}
 save(out/"INPUTS.json",inputs);print(json.dumps({"phase":"PRE_EYE","counts":counts,"controls":inputs["controls"]}))

def row_table(out,rows):
 lines=["# Kalevala opening keys, unchanged complete82 shared-B deck","","One independently supplied literal word/line per row; one rule, full reset, c0 decoded, header16 state carried.","Scores only select bounded human reading; computed/unselected and skipped rows stay UNCLEAR.","","| ID | Literal preview | Prior1176 | Capacity/alias | New rules / messages | Valid full/body | Read full/header/body | Status |","| --- | --- | --- | --- | ---: | ---: | ---: | --- |"]
 for r in rows:
  preview=r["literal_preview"].replace("|","\\|").replace("\n"," ")
  cap="unsupported "+repr(r["unsupported_characters"]) if not r["source_capacity_eligible"] else "alias "+r["representative"] if r["derived_alias"] else "eligible"
  lines.append(f"| {r['key_id']} | {preview} | {int(r['prior1176_overlap'])} | {cap} | {r.get('new_rules',0)} / {r.get('messages',0)} | {r.get('valid_full',0)} / {r.get('valid_body',0)} | {r.get('read_full',0)} / {r.get('read_header',0)} / {r.get('read_body',0)} | {r['status']} |")
 lines += ["","Expected: sustained coherent Finnish/English plus ordinary plaintext reencryption. Printable validity/diagnostic score/chance words do not signal. No key/family exclusion."]
 (out/"KEY_TRIAL_ROWS.md").write_text("\n".join(lines)+"\n",encoding="utf-8",newline="\n")

def run(root,out):
 began=time.monotonic();assert not (out/"RESULT.json").exists()
 inputs=json.loads((out/"INPUTS.json").read_bytes());assert not inputs["Eye_input_accessed"]
 assert inputs["controls"]["cipher"]["status"]==inputs["controls"]["scorer"]["status"]=="PASS"
 assert pin(Path(__file__))["sha256"]==inputs["executed_script"]["sha256"]
 helper,core,base,keys,prior,fix,lang,lmodels,gpins,sources=load(root)
 models,rows=preflight(keys,helper,core,base,prior)
 original=json.loads((root/ORIGINAL).read_bytes())["keys"];oldnorm={x["normalized"] for x in original};lookup={x["id"]:x for x in keys}
 for r in rows:r["prior1176_overlap"]=lookup[r["key_id"]]["normalized"] in oldnorm
 pref=json.loads((out/"generated/SOURCE_PREFLIGHT.json").read_bytes());assert models==pref["models"] and rows==pref["rows"]
 raw=(root/EYE).read_bytes();assert sha(raw)==EYE_SHA
 messages=json.loads(raw)["messages"];assert list(messages)==NAMES
 assert all(len(m["values"])>=16 and all(type(c)is int and 0<=c<83 for c in m["values"]) for m in messages.values())
 inputs.update(Eye_input_accessed=True,phase="One unchanged rule; bounded inspection pending",Eye=pin(root/EYE));save(out/"INPUTS.json",inputs)
 cache={};totals=Counter()
 for row in rows:
  if row["key_id"] not in models:continue
  cfg=models[row["key_id"]];D,P,B=cfg["D"],cfg["P"],cfg["B"]
  records=[];local=Counter();scores=[[],[]]
  for name in NAMES:
   wire=messages[name]["values"];dec=core["decode"](wire,D,P,B);plain=dec["plain"];state=dec["after_header16"]
   assert len(plain)==len(wire) and state is not None
   carried=core["decode"](wire[16:],state,P,B);assert carried["plain"]==plain[16:] and carried["final_deck"]==dec["final_deck"]
   assert core["encode_ranks"](dec["ranks"],D,B)==(wire,dec["final_deck"])
   assert core["encode_ranks"](dec["ranks"][16:],state,B)==(wire[16:],dec["final_deck"])
   full_ok=all(c is not None for c in plain);body_ok=all(c is not None for c in plain[16:])
   if full_ok:assert core["encode_text"]("".join(plain),D,P,B)[0]==wire
   if body_ok:assert core["encode_text"]("".join(plain[16:]),state,P,B)[0]==wire[16:]
   unknown=[t for t,c in enumerate(plain) if c is None]
   vals,bad=score_plain(plain[16:],lang,lmodels)
   for j,v in enumerate(vals):scores[j].append(v)
   counts={"messages":1,"full_slots":len(plain),"header_slots":16,"body_slots":len(plain)-16,"UNKNOWN_full":len(unknown),"UNKNOWN_header":sum(t<16 for t in unknown),"UNKNOWN_body":sum(t>=16 for t in unknown),"initial_hold_UNKNOWN":int(0 in unknown),"later_hold_UNKNOWN":sum(t>0 for t in unknown),"valid_full":int(full_ok),"valid_body":int(body_ok),"numeric_full_rank_replays":1,"numeric_carried_body_rank_replays":1,"ordinary_full_plaintext_reencryptions":int(full_ok),"ordinary_carried_body_plaintext_reencryptions":int(body_ok),"language_out_of_model_body_slots":bad}
   local.update(counts);records.append({"case_id":row["key_id"]+"/"+name,"key_id":row["key_id"],"message":name,"full":core["render"](plain),"header16":core["render"](plain[:16]),"body":core["render"](plain[16:]),"UNKNOWN_indices":unknown,"counts":counts,"body_scores":{"FI":vals[0],"EN":vals[1]},"ordinary_full_plaintext_reencrypt_exact":True if full_ok else None,"ordinary_carried_body_plaintext_reencrypt_exact":True if body_ok else None})
  row.update(dict(local),new_rules=1,body_score_means={k:sum(v)/9 for k,v in zip(CORPORA,scores)},status="UNCLEAR_COMPUTED_NOT_SELECTED_FOR_FULL_INSPECTION")
  cache[row["key_id"]]=records;totals.update(local)
 executed=[r for r in rows if r.get("new_rules")==1]
 lists={langname:[r["key_id"] for r in sorted(executed,key=lambda r:(-r["body_score_means"][langname],r["key_id"]))[:12]] for langname in CORPORA}
 selected=set(lists["FI"]+lists["EN"]);first_log=[]
 for kid in FIRST:
  row=next(r for r in rows if r["key_id"]==kid)
  eligible=kid in models
  first_log.append({"key_id":kid,"new_eligible":eligible,"alias":row.get("derived_alias"),"representative":row.get("representative"),"added":eligible and kid not in selected,"no_backfill":True})
  if eligible:selected.add(kid)
 ordered=sorted(selected);readouts=[r for kid in ordered for r in cache[kid]]
 assert len(ordered)<=26 and len(readouts)==len(ordered)*9
 sel={"declaration":METHOD["selection"],"top12":lists,"first_line_log":first_log,"selected_key_ids":ordered,"selected_message_frames":len(readouts),"unselected_new_models":len(executed)-len(ordered),"score_models":gpins["model_summaries"],"not_statistical_or_success_test":True}
 save(out/"generated/SELECTION.json",sel);save(out/"generated/CASE_COUNTS.json",{"rows":rows,"totals":dict(totals)})
 save(out/"generated/SELECTED_TRANSCRIPTS.json",{"method":METHOD,"selection":sel,"readouts":readouts})
 lines=["Selected FULL strings, c0 decoded; full=HEADER16+BODY. [UNKNOWN] is retained heldrank0, not literal printable '?'.",""]
 for r in readouts:lines += ["=== "+r["case_id"]+" ===","HEADER16: "+r["header16"],"FULL: "+r["full"],"BODY: "+r["body"],""]
 (out/"generated/SELECTED_TRANSCRIPTS.txt").write_text("\n".join(lines),encoding="utf-8",newline="\n")
 row_table(out,rows)
 result={"date":"2026-10-11","tier":1,"status":"UNCLEAR_SELECTED_OUTPUTS_AWAIT_MANUAL_INSPECTION","method":METHOD,"source_counts":inputs["counts_before_Eye"],"new_actual_literal_family_key_pairs":len(executed),"settings_per_key":1,"totals":dict(totals),"selection":sel,"controls":inputs["controls"],"executed_script":inputs["executed_script"],"Eye":inputs["Eye"],"elapsed_decoder_seconds":round(time.monotonic()-began,4),"limitations":inputs["limits"],"regeneration":COMMANDS,"all233_key_rows":"KEY_TRIAL_ROWS.md; exact per-key counts in ignored generated/CASE_COUNTS.json","generated_manifest":manifest(out)}
 save(out/"RESULT.json",result);print(json.dumps({"new_pairs":len(executed),"totals":dict(totals),"selection":{k:v for k,v in sel.items() if k not in ["score_models","declaration"]}}))

def finalize(out,manual):
 inp=json.loads((out/"INPUTS.json").read_bytes());res=json.loads((out/"RESULT.json").read_bytes())
 ts=json.loads((out/"generated/SELECTED_TRANSCRIPTS.json").read_bytes())["readouts"]
 m=json.loads(manual.read_bytes());assert m["transcripts_sha256"]==pin(out/"generated/SELECTED_TRANSCRIPTS.json")["sha256"]
 read={x["case_id"]:x for x in m["assessments"]};assert len(read)==len(ts) and set(read)=={r["case_id"] for r in ts}
 assert all(read[r["case_id"]]["key_id"]==r["key_id"] and all(read[r["case_id"]][k] for k in ["full_read","header_read","body_read"]) for r in ts)
 data=json.loads((out/"generated/CASE_COUNTS.json").read_bytes());rows=data["rows"]
 coherent=sum(x["coherent_passage"] for x in read.values());inspected={x["key_id"] for x in read.values()}
 for row in rows:
  rs=[x for x in read.values() if x["key_id"]==row["key_id"]]
  row.update(read_full=len(rs),read_header=len(rs),read_body=len(rs))
  if rs:row["status"]="SIGNAL" if any(x["coherent_passage"] for x in rs) else "NOTHING_SELECTED_ALL9_FULL_HEADER_BODY_INSPECTED"
 save(out/"generated/CASE_COUNTS.json",data);row_table(out,rows)
 res.update(status="SIGNAL" if coherent else "NOTHING_IN_BOUNDED_INSPECTION_UNSELECTED_UNCLEAR",inspection={"full_read":len(read),"header_read":len(read),"body_read":len(read),"distinct_keys_read":len(inspected),"uninspected_executed_keys":res["new_actual_literal_family_key_pairs"]-len(inspected),"full_slots_read":sum(r["counts"]["full_slots"] for r in ts),"header_slots_read":sum(r["counts"]["header_slots"] for r in ts),"body_slots_read":sum(r["counts"]["body_slots"] for r in ts),"coherent_passages":coherent,"ALL_selected_read":True,"manual_record":pin(manual),"summary":m["summary"]},generated_manifest=manifest(out))
 save(out/"RESULT.json",res);inp.update(phase="One declared trial complete; selected outputs fully read, unselected UNCLEAR",final_script=pin(Path(__file__)),generated_manifest=manifest(out));save(out/"INPUTS.json",inp)
 print(json.dumps({"status":res["status"],"inspection":res["inspection"]}))

if __name__=="__main__":
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("mode",choices=["prepare","run","finalize"]);p.add_argument("--root",type=Path,default=ROOT);p.add_argument("--out",type=Path,default=Path(__file__).resolve().parents[1]/"results"/OUT_NAME);p.add_argument("--manual",type=Path);a=p.parse_args()
 if a.mode=="prepare":prepare(a.root.resolve(),a.out.resolve())
 elif a.mode=="run":run(a.root.resolve(),a.out.resolve())
 else:assert a.manual is not None;finalize(a.out.resolve(),a.manual.resolve())
