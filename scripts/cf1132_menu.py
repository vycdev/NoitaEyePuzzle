"""Hand-authored form headers, frozen before expansion; no puzzle packet access."""
from cf1132_runtime import *

SOURCES=[
 dict(source='FORM',persona='civil document form designer',root='n ',titles=['entry','date','addressee','sender','record','log','verse','rubric','witness','registry'],primary=['alice','bruno','clara','david','elena','felix','greta','hugo'],secondary=['east','west','north','south'],tail='filed in the public register'),
 dict(source='HERBARIUM',persona='botanical specimen accession curator',root='s ',titles=['specimen','collection','locality','collector','habitat','voucher','accession','species','season','catalogue'],primary=['alice','bruno','clara','david','elena','felix','greta','hugo'],secondary=['alnus','betula','pinus','salix'],tail='preserved for the herbarium'),
 dict(source='CARGO',persona='maritime cargo manifest registrar',root='c ',titles=['manifest','consignor','consignee','cargo','vessel','arrival','departure','harbour','customs','freight'],primary=['alice','bruno','clara','david','elena','felix','greta','hugo'],secondary=['turku','riga','oslo','lubeck'],tail='entered in the cargo book'),
 dict(source='MUSIC',persona='orchestral rehearsal part librarian',root='p ',titles=['rehearsal','movement','instrument','performer','edition','measure','tempo','voice','programme','partbook'],primary=['alice','bruno','clara','david','elena','felix','greta','hugo'],secondary=['alto','bass','solo','tutti'],tail='copied for the next rehearsal'),
 dict(source='FINNISH',persona='Finnish record and letter register author',root='n ',titles=['päiväkirja','lähettäjä','saaja','merkintä','päiväys','pöytäkirja','todistaja','luettelo','alkuperä','vastaanotto'],primary=['aino','eero','heli','jari','liisa','matti','niina','olli'],secondary=['itä','länsi','pohja','etelä'],tail='kirjattu yhteiseen luetteloon'),
 dict(source='LATIN',persona='Latin epistolary and liturgical register author',root='n ',titles=['acta','datum','nomen','mittens','oratio','lectio','versus','testis','epistula','registrum'],primary=['albus','bruno','caius','daria','elias','flora','gaius','helio'],secondary=['terra','aqua','ignis','aer'],tail='scriptum in libro communi')]
CODESETS=[dict(section=['a  ','b  '],category=['a   ','b   ','c   '],register=['s ','t ']),dict(section=['x  ','y  '],category=['l   ','m   ','n   '],register=['p ','q '])]
SHAPE52=[2,2,2,5,9,5,9,9,9]

def norm(text,source):
    # Exactly the pinned1001 A30 plain-diacritics map, separately applied.
    if source=='FINNISH':text=''.join({'ä':'a','å':'a','ö':'o'}.get(c,c) for c in text)
    assert all(c in ABC for c in text),'OUTSIDE_A27';return text

def fields(spec,title,p,s,c):
    root=spec['root'];ta,tb=c['section'];c3,c5,cc=c['category'];r0,r1=c['register']
    main=norm(title+' '+p,spec['source']);assert len(main)<=19;main=main.ljust(19)
    a=root+ta+main;assert len(a)==24
    lower0=norm(r0+s,spec['source']);lower1=norm(r1+s,spec['source']);assert len(lower0)<=11 and len(lower1)<=11
    b=root+tb;tail=norm(spec['tail'],spec['source'])
    return [a+x+' '+tail for x in 'abc']+[b+c3+lower0+' '+tail,b+cc+lower0.ljust(11)+'a '+tail,b+c5+lower1+' '+tail]+[b+cc+lower1.ljust(11)+x+' '+tail for x in 'abc']

def freeze():
    clock('stage1_menu_freeze_before');assert not (R/'MENU1132.json').exists()
    oldpersonas=[];ns={};tree=ast.parse((ROOT/'scripts/cd1089_menus.py').read_text())
    node=next(n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='PERSONAS' for t in n.targets));oldpersonas=list(ast.literal_eval(node.value))
    assert not set(oldpersonas)&{s['persona'] for s in SOURCES};assert len(SOURCES[1:4])==3 and all(len(s['titles'])>=10 for s in SOURCES[1:4])
    write(R/'SKELETON1132.json',dict(status='FROZEN_BEFORE_EXPANSION_AND_EYE_ACCESS',body_indices='0..8, exact inherited933/959 packet order',shared_tree=[dict(bodies=list(range(9)),depth=2,next_split=[[0,1,2],[3,4,5,6,7,8]]),dict(bodies=[0,1,2],depth=24,next_split=[[0],[1],[2]]),dict(bodies=[3,4,5,6,7,8],depth=5,next_split=[[3],[5],[4,6,7,8]]),dict(bodies=[4,6,7,8],depth=9,next_split=[[4],[6,7,8]]),dict(bodies=[6,7,8],depth=20,next_split=[[6],[7],[8]])],all36pair_forks=TREE,exact='Each complete nine-header scaffold must have exactly the stated pairwise longest common prefixes, including unequal next characters at every split. Projected cribs preserve every equality/inequality they contain; depth24/20 next characters are beyond151crib endpoints for those triples.',form_fields='Two-character record tag; three-character section field; primary branch nineteen-character heading plus name (ends at24); secondary four-character category field (ends at9) then eleven-character register plus location (ends at20). Space padding is part of the fixed-width form, not normalization. Blanks are filled only from declared vocabularies. Primary terminal and lower-triple terminal fields start with distinct a/b/c codes.',guess_basis='Hand-authored forms and public opening-tree facts only. No Eye ciphertext, other packet field, answer, recovered word or language-fixture input is used.',rung151=SHAPE,rung52=SHAPE52))
    write(R/'TEMPLATES1132.json',dict(status='FROZEN_BEFORE_EXPANSION',sources=SOURCES,codesets=CODESETS,template_count=sum(len(s['titles']) for s in SOURCES),order='Source round-robin FORM,HERBARIUM,CARGO,MUSIC,FINNISH,LATIN. Each source iterator: template declaration order; primary vocabulary declaration order; secondary vocabulary declaration order; codeset0then1. First occurrence after151projection wins; no outcome reranking.',expansion='For each template title, fill primary person from8, secondary location/register from4, code style from2:64raw entries. No cross-template word mutation or data-derived filler.',normalization='Exact1089positional projection to A27; preserve every space. Already lowercase authored strings. FINNISH alone applies pinned1001plain_diacritics ä->a,å->a,ö->o globally before field-width construction. No other substitutions, punctuation removal, case folding or whitespace collapse. Reject out-of-alphabet or wrong-skeleton entries.',personas='Different writing perspectives of this one executor, no delegated authorship or subagents.',old1089personas=oldpersonas,decoys='Exact1089source-only base_source/rt1065plaintext window law, including18copied regions and opening-tree rejection; no ciphertext or legality conditioning. Four fresh reserved books, seeds1132300000+attempt, book attempt modulo4, first unique projected crib, max(max10000,count*100)attempts. Assign paired real source after generation. Reject duplicates of real and old tried151entries as well as earlier decoys.'))
    clock('stage1_menu_frozen',templates=60);checkpoint('stage1 freeze exact form skeleton sixty templates vocabularies and order')

def expand():
    clock('stage1_expand_before');assert read(R/'TEMPLATES1132.json')['sources']==SOURCES
    oldpin=read(R/'PINS1132.json')['tried1089_entries'];assert sha(ROOT/oldpin['path'])==oldpin['sha256'];old={tuple(map(tuple,e['crib'])) for e in read(ROOT/oldpin['path'])};assert len(old)==5520
    source_rows=[];rejected=[];skeleton_pass=0
    for spec in SOURCES:
        one=[]
        for ti,title in enumerate(spec['titles']):
            for p,s,ci in itertools.product(spec['primary'],spec['secondary'],range(2)):
                strings=fields(spec,title,p,s,CODESETS[ci]);good=all(lcp(strings[i],strings[j])==f for i,j,f in TREE)
                if not good:rejected.append(dict(source=spec['source'],template=ti,primary=p,secondary=s,codeset=ci,reason='FULL_SKELETON'));continue
                skeleton_pass+=1;prefixes=[st[:n] for st,n in zip(strings,SHAPE)];crib=[[ABC.index(c) for c in st] for st in prefixes];assert valid(crib)
                one.append(dict(source=spec['source'],template=ti,title=title,slots=dict(primary=p,secondary=s,codeset=ci),full_headers=strings,prefixes=prefixes,crib=crib))
        source_rows.append(one)
    rows=[];seen={};aliases=[]
    for j in range(max(map(len,source_rows))):
        for one in source_rows:
            if j>=len(one):continue
            e=one[j];key=tuple(map(tuple,e['crib']))
            if key in old:rejected.append(dict(source=e['source'],template=e['template'],slots=e['slots'],reason='ALREADY_TRIED1089'));continue
            if key in seen:aliases.append(dict(source=e['source'],template=e['template'],slots=e['slots'],canonical=seen[key]));continue
            seen[key]=len(rows);rows.append(dict(i=len(rows),**e))
    assert rows and len(seen)==len(rows);real=G/'menus/real.json';write(real,rows);write(G/'menus/rejections.json',rejected);write(G/'menus/aliases.json',aliases)
    books=[fetch(b) for b in read(R/'SOURCE_PLAN1132.json')['roles']['decoy']];corpora=[(ROOT/b['normalized']['path']).read_text() for b in books];dec=[];dseen=set()
    for attempt in range(max(10000,len(rows)*100)):
        if len(dec)==len(rows):break
        seed=1132300000+attempt;bi=attempt%len(books);(pt,prov),_=base_source(seed,corpora[bi]);crib=[r[:n] for r,n in zip(pt,SHAPE)];assert valid(crib)
        key=tuple(map(tuple,crib))
        if key in dseen or key in seen or key in old:continue
        i=len(dec);dseen.add(key);dec.append(dict(i=i,source=rows[i]['source'],seed=seed,book=books[bi]['book'],crib=crib,prefixes=[''.join(ABC[a] for a in r) for r in crib],source_windows=prov))
    assert len(dec)==len(rows);dp=G/'menus/decoy.json';write(dp,dec)
    result=dict(status='COMPLETE',templates=60,raw_candidates=sum(len(s['titles'])*len(s['primary'])*len(s['secondary'])*len(CODESETS) for s in SOURCES),full_skeleton_pass=skeleton_pass,skeleton_rejects=sum(r['reason']=='FULL_SKELETON' for r in rejected),old_tried_rejects=sum(r['reason']=='ALREADY_TRIED1089' for r in rejected),within_aliases=len(aliases),entries_each=len(rows),per_source=dict(collections.Counter(e['source'] for e in rows)),real=pin(real),decoy=pin(dp),rejections=pin(G/'menus/rejections.json'),aliases=pin(G/'menus/aliases.json'),decoy_books=books,used_ids=[b['book'] for b in books],order=read(R/'TEMPLATES1132.json')['order'],skeleton=pin(R/'SKELETON1132.json'),templates_pin=pin(R/'TEMPLATES1132.json'),old_tried=oldpin,Eye_reads=0)
    write(R/'MENU1132.json',result);clock('stage1_complete',entries=len(rows),skeleton_pass=skeleton_pass,per_source=result['per_source']);checkpoint('stage1 new form menu equal fresh-book decoys and deduplication')
if __name__=='__main__':dict(freeze=freeze,expand=expand)[sys.argv[1]]()
