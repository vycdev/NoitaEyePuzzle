"""Final exact-source audit, individual ledger rows and requested prior map entries."""
from mk1239_models import *
def source_audit():
    import urllib.parse
    setup();clock('exact_source_token_recheck');a=read(R/'RESERVED_SET1239.json');ws=set();titles=set()
    def walk(x,k=''):
        if isinstance(x,dict):
            for n,v in x.items():walk(v,n)
        elif isinstance(x,list):
            for v in x:walk(v,k)
        elif isinstance(x,str):
            if 'title' in k.lower():titles.add(norm(x))
            if x.startswith('WS:'):ws.add(norm(urllib.parse.unquote(x[3:]).replace('_',' ')))
            for m in re.finditer(r'https?://fi\.wikisource\.org/wiki/([^\s"<>]+)',x):ws.add(norm(urllib.parse.unquote(m[1].split('#')[0]).replace('_',' ')))
    for m in a['files']:
        raw=subprocess.check_output(['git','show',a['through_commit']+':'+m['path']]);assert len(raw)==m['bytes'] and hashlib.sha256(raw).hexdigest()==m['sha256']
        try:walk(json.loads(raw))
        except ValueError:walk(raw.decode())
    checks=[]
    for b in read(R/'SOURCES1239.json')['books']:
        if b['language']!='FI':continue
        token=norm(b['book'][3:]);bad=token in ws or norm(b['title']) in titles or norm(b['title'])+' finnish' in titles;checks.append(dict(book=b['book'],exact_reserved_match=bad));assert not bad,b['book']
    dump('EXACT_SOURCE_RECHECK1239',dict(utc=utc(),status='PASS',checks=checks,committed_reservation_files=len(a['files']),scope='Recheck complete WS string IDs including spaces and decoded canonical /wiki/ URLs, plus whole normalized titles, against the same frozen through1238snapshot. No substring filtering or new source selection. No actual input read.'))
def map_and_rows():
    setup();clock('final_individual_rows_and_prior_map');s=(ROOT/'notes/IDEAS.md').read_text();ad=read(R/'ADMISSION1239.json');ga=read(R/'PROSE_GATES1239.json')['primary'];tail=read(R/'TAIL_SUMMARY1239.json')['rows'];rr=[]
    for d in designs():
        a=next(x for x in ad['rows'] if x['name']==d['name']);g=next(x for x in ga['rows'] if x['name']==d['name']);new=d['new'] and d['name'] not in ('MORSE_REVERSE','RATIONAL_GRAINS')
        rr.append('|'+d['name']+' — '+('new composition' if new else 'extension')+'|'+d['description'].replace('|','/')+' A correct prior should yield a full readable decode.|NOTHING: '+str(a['key_census']['distinct_namings'])+'distinct namings; fresh prose '+','.join(str(c['correct']) for c in g['plants'])+'/1027; complete Eye0legal, four parents0. Scope: this finite prior.|')
    for t in tail:rr.append('|FACTORADIC_BASE'+str(t['round'])+' — extension|Fixed public base plus '+str(t['keys'])+'paid integer ranks could name the copied-action host;200positive/400fault checks and a four-prose gate precede the cell census.|NOTHING readable: gate '+','.join(map(str,t['correct']))+'/1027; Eye '+str(t['Eye_legal'])+'legal. '+str(t['keys'])+'distinct namings before cross-design overlap. Corrected prose source applies; see chronology.|')
    block='<!-- BEGIN_SMALLKEY_INDIVIDUAL1239 -->\n### MARATHON112 individual Tier1trials\n\nThe original mixed-source cohorts and corrected prose revalidation are separate in [the report](MARATHON112_20261110.md); completed Eye calls were never repeated. These are finite key-set outcomes, not independent mechanism evidence.\n\n|Tier1idea|Hypothesis, expected observation and test|Outcome and numeric scope|\n|---|---|---|\n'+'\n'.join(rr)+'\n<!-- END_SMALLKEY_INDIVIDUAL1239 -->'
    if '<!-- BEGIN_SMALLKEY_INDIVIDUAL1239 -->' in s:s=re.sub(r'<!-- BEGIN_SMALLKEY_INDIVIDUAL1239 -->.*?<!-- END_SMALLKEY_INDIVIDUAL1239 -->',block,s,flags=re.S)
    else:s+='\n\n'+block+'\n'
    (ROOT/'notes/IDEAS.md').write_text(s);data=read(ROOT/'data/research-map.json');nodes=data['nodes'];by={n['id']:n for n in nodes}
    def put(n):
        n.setdefault('description',n['title'])
        if n['id'] in by:by[n['id']].update(n)
        else:nodes.append(n)
    evidence=[dict(label='1233corrected geometry, broad roots and source-template certificates',path='notes/MARATHON111_20261109.md')]
    put(dict(id='copied-action-origin-1233',parent='stateful',title='Corrected copied-action-word host and geometry / 1233',kind='test',status='open',entryCondition='Actual18S3windows;109opening+17mask+252latentcopyties, one literal entry and general prefix-product bridge.',rule='Emit H[z], then H composed with A[z]. Repeated inner action words yield output isomorphs under different entrance states; three fixed ending/backread readings retain arbitrary83!naming.',observed='All18actualS3windows are isomorphic and nonliteral;17/18entry comparisons differ, literal(5,54)/(7,58). Three broad late Klein readings survive both necessary roots on Eye and all8exact1230parents. Two stronger neutral-tail source templates die with parents.',limits='Root survival is necessary only, not full SAT or plaintext recovery. Old aligned34cellwindows are unsupported. Unknown naming is413.899301bits; the original pilots remain unpowered. 1239closes restricted naming sets only.',next='Test a naming based on the eye glyphs with a fresh recovery gate and complete key census.',revisitWhen='A distinct motivated naming prior, stronger powered recovery method, or a full legal witness.',evidence=evidence))
    for key,title,rule,observed in [('canonical-neutral-1233','Fixed neutral-tail source template / 1233','Require the canonical palindrome+XYZ/YXZtail immediately before54/58, with the broad host bridge.','Eye and8/8parents die: forced equality(5,52)/(7,56), observed glyphs28/75.'),('order-neutral-1233','Order-flexible neutral-tail source template / 1233','Allow all36pairs of orders of the three distinct Klein letters; retain the broad prefix-product bridge.','Eye and8/8parents die: every allowed triple emits H[82]last, forcing(5,53)/(7,57), observed glyphs41/26.')]:
        put(dict(id=key,parent='copied-action-origin-1233',title=title,kind='test',status='excluded',entryCondition='The stated neutral-tail source restriction in addition to the corrected broad copied-action host.',rule=rule,observed=observed,limits='Exact source-subfamily rejection with parents, no Eye-specific contrast and no broad mechanism exclusion.',next='Keep this source restriction closed; investigate the broader host under distinct motivated naming priors.',revisitWhen='A changed source restriction or physical law invalidates the stated emission equality.',evidence=evidence))
    put(dict(id='tc-k0-unpowered-1234',parent='stateful',title='TC/K0key-recovery prerequisite remains unpowered / 1234',kind='test',status='open',entryCondition='The fixed TC/K0family and full-size known-plaintext controls of1234; no new TCwork is performed here.',rule='Unknown-action key search even with full text, contrasted with text-and-actions-supplied naming recovery.',observed='Full-text unknown-action recovery0/4; text plus actions supplied4/4naming solutions. Both TC/K0decoder arms remain0/4. The decoder line rests.',limits='Capped searches are UNKNOWN for family exclusion. Supplied components are stronger controls, not owner-gate or actual-decoding credit.',next='Keep the TC/K0decoder line rested; test motivated short naming priors on corrected copy-making hosts.',revisitWhen='New owner direction for a materially stronger solver first demonstrated on fresh full-size synthetic controls.',evidence=[dict(label='TCKEY1234',path='notes/TCKEY_20261109.md')]))
    write(ROOT/'data/research-map.json',data);subprocess.run([PY,'-B','scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True)
if __name__=='__main__':globals()[sys.argv[1]]()
