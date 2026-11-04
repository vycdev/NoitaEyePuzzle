"""Compact receipts and lane1 ledger upkeep; no additional puzzle search."""
from m70_990_common import *

def main():
    clock('5 housekeeping before');recount=read(R/'RECOUNT990.json');assert recount['passed']
    assert read(R/'FRESHNESS_CLOSE990.json')['credited']
    config=read(R/'PROPOSALS990.json');proposals=[p for p in config['proposals']if p['kind']=='B']
    ex=read(R/'EXTRACT990.json')
    write(R/'EXTRACT990_COUNTS.json',dict(frozen_extract_sha256=sha(R/'EXTRACT990.json'),builds={b:dict(archive_members=v['format']['entries'],selected_members=v['selected_count'],english_values=v['language_counts'].get('en',0),finnish_values=v['language_counts'].get('fi',0),font_tables=v['font_tables'],font_char_ids=v['font_char_ids'])for b,v in ex['builds'].items()},native_catalog_counts=read(R/'MENUS990.json')['native_catalog_counts'],note='Explicit zero-language-count supplement; original frozen extraction receipt is unchanged.'))
    leftovers=[]
    prices={'984 CL SW':1.051812,'982 B3 SE':409.1903937156894/6200,'982 H2 SE':548.4980106477742/6200}
    for p in config['proposals']:
        if p['kind']!='A':continue
        mu=prices[p['consumer']]
        leftovers.append(dict(id=p['id'],status='BLOCKED_UNSUBMITTED',blocker=p['reason'],proposed_real_entries_if_inputs_become_available=200,decoys=20,shape=[24,24,24,5,9,5,40,40,40]if'984'in p['consumer']else[48,48,48,5,9,5,20,20,20],letters=211 if'984'in p['consumer']else 223,conditional_planted_entry_calls=42,conditional_eye_and_null_calls=1020,inherited_wrong_entry_seconds=mu,conditional_gate_seconds=120+40*mu,conditional_eye_seconds=1020*mu,forecast_limit='Rough inherited cost only, not a runnable freeze. Missing natural translations prevent defining or hashing menus, testing forced equalities, planted-entry checks or authorizing Eye calls. No shape/mask impossibility inferred.'))
    write(R/'REQUEST_DRAFT_990.json',dict(submitted=False,actual_unrun_B_proposals=[],leftovers=leftovers,forced_equalities='No value strings exist in the supplied copies, so no A grammar was instantiated. There is no measured failure of the shared opening equalities or the ciphertext E1/W1 mask24=,4!=,4=,4!=,13=. The obstruction is missing English/Finnish string values, before the shape test.',forecast_source='984 report100 wrong-entry sample mean and982 frozen pilot Eye forecast/6200 calls; content-dependent extrapolation, not a success claim.'))
    pending=sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md'));folded=[];blocks=[]
    for p in pending:
        rel=str(p.relative_to(ROOT));raw=p.read_bytes()
        committed=subprocess.check_output(['git','show','HEAD:'+rel]);assert raw==committed,('Do not fold running/uncommitted handoff',rel)
        blob=subprocess.check_output(['git','rev-parse','HEAD:'+rel],text=True).strip();text=raw.decode()
        target=G/'ledger_handoffs'/p.name;target.parent.mkdir(exist_ok=True);target.write_bytes(raw)
        # Pending handoffs are one directory below IDEAS; normalize local links.
        def link(match):
            value=match[1]
            if '://'in value or value.startswith('#'):return match[0]
            path,sep,fragment=value.partition('#');resolved=(p.parent/path).resolve()
            return ']('+os.path.relpath(resolved,ROOT/'notes')+(sep+fragment if sep else '')+')'
        normalized=re.sub(r'\]\(([^)]+)\)',link,text)
        blocks.append(normalized);folded.append(dict(path=rel,sha256=hashlib.sha256(raw).hexdigest(),git_blob=blob,archived_ignored=str(target.relative_to(ROOT)),commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),action='Committed ready handoff folded under explicit lane1 housekeeping, links normalized, pending file removed. No producer research output changed.'))
    write(R/'LEDGER_FOLD990.json',dict(files=folded,count=len(folded)))
    summary='''## Daily summary — November 4, 2026 (UTC), step 990

We checked two supplied Noita archives and found that both lacked the English and Finnish translation tables needed for natural text guesses.
We extracted 316 available source files and built eight small sets of complete puzzle keys from spell names, text references, rune assets and material names.
All eight sets recovered their four new test puzzles exactly, and the matching shuffled controls produced no complete decoding.
We then tried each set once on the Eye Messages, covering 4,930 distinct proposed real keys and 496 decoys, and found no readable text.
The records and independent checks are complete, and the next task is to test complete keys built from the native order of the same game tables.

## Step 990 — Marathon70 Noita-native whole-key menus

|Date / tier / ID|Hypothesis and expected observation|Test|Outcome and numbers|Limits|
|---|---|---|---|---|
'''
    for p in proposals:
        summary+=f'|2026-11-04 / Tier1 / M70-{p["id"]}|Native {p["source"]} labels determine a complete {p["mechanism"]}/A{p["A"]} key and yield readable complete messages.|Frozen full domain;2 pilot+4 fresh-book gate plants;8 gate nulls;4 Eye-parent nulls before one Eye call.|NOTHING / EYE_EMPTY;pilot2/2,gate4/4 exact;Eye{p["real_keys"]}real+{p["decoy_keys"]}decoy entries;0 keys/caps.|NEW finite source/complete-key recipe using old CL/B3 rules; no free naming or fitted parameters. [Report](MARATHON70_NOITA_NATIVE_20261104.md).|\n'
    for p in leftovers:
        summary+=f'|2026-11-04 / Tier1 / M70-{p["id"]}|Natural game strings fill an unchanged gated {p["letters"]}-letter crib menu.|Complete archive indices and owner-copy loose-data check.|UNCLEAR / EXTERNAL_INPUT_BLOCKED;0 natural EN/FI values,0 menus,0 planted-entry checks,0 Eye calls.|Missing translation/font files; no forced-equality or shape exclusion. Unsubmitted conditional forecast in REQUEST_DRAFT_990.json.|\n'
    summary+='\nIndependent recount:152 exhaustive whole-menu sweeps+48 unchanged-consumer calls=200 calls;103132 candidate checks;48 exact witnesses/49296 characters;96 nulls empty;3 posthoc physical fault checks pass. The5428 dictionary entries represent5426 distinct complete keys, including4930 real keys; repeated entries earn no extra unique coverage. No readable Eye text, cipher SIGNAL or Tier2 promotion.\n\nNEXT: Build complete83-card naming recipes from native declaration order and test the resulting finite whole-key menus on fresh plants.\n\n'
    ledger=ROOT/'notes/IDEAS.md';old=ledger.read_text()
    assert '## Step 990 — Marathon70'not in old,'Already folded990'
    ledger.write_text(summary+'\n\n'.join(blocks)+ ('\n\n'if blocks else '')+old)
    for p in pending:p.unlink()
    mpath=ROOT/'data/research-map.json';m=read(mpath);ident='noita-native-whole-key-menu-990';assert not any(n['id']==ident for n in m['nodes'])
    m['nodes'].append(dict(id=ident,parent='stateful',title='Eight native-table whole-key menus exhaust empty',kind='test',status='excluded',entryCondition='Exact M70 native-label dictionaries, CL/A27 or B3/A30 rules, SHA256 priority naming and fixed label-derived action keywords; no other free parameter, nine original reset bodies.',description='Owner-requested Tier1 finite key-menu record, not a cipher-family exclusion or Tier2 promotion.',rule='Freeze all native source, menus, decoys, complete-key expansion, books, solver,1200s caps and selection; pass fresh2/2 pilot and3/4 owner recovery gates before four certified Eye-parent nulls and exactly one whole-menu Eye sweep per proposal.',observed='Eight menus pass2/2 pilots and4/4 exact owner gates,32/32 gate texts and16/16 pilot texts;64 gate nulls and32 Eye-parent nulls empty. Eight Eye sweeps exhaust4932 real entries plus496 decoys, representing4930 distinct real+496 distinct decoy keys;0 keys,0 readable text,0 caps. Independent200-call/103132-candidate recount and49296-character replay pass. Both pinned WAK archives lack translation/font tables, so four natural-crib proposals are externally blocked.',limits='Excludes only the frozen finite dictionaries and complete-key recipes. Existing CL/B3 families, free glyph naming, native declaration-order recipes and missing natural translation menus remain open. Hash expansion is an experimental recipe, not an identified game routine; all-nine geometry is known calibration. Procedural same-executor sealing; exact residual differences are zero.',next='Test completely paid naming/action recipes derived from native declaration order on fresh synthetic plants before any new Eye call.',revisitWhen='A new source-derived whole-key recipe changes the finite domain, missing natural translation values become available within authorization, or an independent audit finds a frozen implementation error.',evidence=[dict(path='notes/MARATHON70_NOITA_NATIVE_20261104.md',label='Run scope, missing-input limit and outcomes'),dict(path='results/marathon70_990_20261104/PROPOSALS990.json',label='Preplant proposals, dictionary hashes and nearest prior rows'),dict(path='results/marathon70_990_20261104/GATE990.md',label='Eight exact synthetic gates before Eye access'),dict(path='results/marathon70_990_20261104/RECOUNT990.json',label='Separate complete physical and accounting recount')]))
    m['updated']='2026-11-04';m['history'].insert(0,dict(date='2026-11-04',summary='Step990 Marathon70:316 owner-WAK source assets; no translation/font tables. Eight completely paid native-label CL/B3 menus pass16/16 pilot+32/32 gate plants exactly;64 gate and32 Eye nulls empty. Eight frozen Eye sweeps empty,5428 entries/5426 distinct complete keys,0 caps/readable text. Separate200-call recount passes. Four natural menus externally blocked; committed988 handoff folded. Owner requested finite Tier1 map entry; no family exclusion or Tier2 promotion.'))
    write(mpath,m)
    clock('5 ledger and map edit checkpoint',folded=len(folded))

if __name__=='__main__':main()
