"""Corpus opening bank: natural sentence/paragraph starts, S3 equalities only."""
from cb1236_common import *
from cb1236_stage0 import norm
from cb1236_public import finnish,FI_CANDIDATES
import unicodedata,urllib.request
from urllib.parse import unquote
defs(ROOT/'scripts/m104_1193_bank.py',{'errors','history_collisions','segment_shuffle'},globals())

def normalize(s):return ' '.join(re.sub('[^a-z]+',' ',unicodedata.normalize('NFKD',s.lower()).encode('ascii','ignore').decode()).split())

def corpus():
    setup();clock('stage3a_corpus');pushed('RESERVATIONS1236');au=read(G/'reservation_audit.json')
    for b in read(R/'SOURCES1236.json')['books']:
        au['exact_strings'] += [str(b['book']),b['url']];au['normalized_titles'].append(norm(b['title']))
        if type(b['book'])==int:au['numeric_IDs'].append(b['book'])
    books=[];attempts=[];target=R/'BANK_SOURCES1236.json'
    if target.exists():books=read(target)['books'];attempts=read(target)['attempts']
    books=[b for b in books if b['title']!='Etusivu' and not re.match(r'^\d\d(?:[ .]|$)',b['title'])]
    deadline=START+dt.timedelta(minutes=48)
    candidates=list(FI_CANDIDATES)
    s=(G/'books/87246.html').read_text()
    for slug in re.findall(r'<a href="/wiki/([^"]+)"',s):
        title=unquote(slug).replace('_',' ')
        if title=='Etusivu' or re.match(r'^\d\d(?:[ .]|$)',title) or ':'in title or re.match(r'^\d+\s+[A-ZÄÖÅa-zäöå]',title) and 'Luku'not in title:continue
        candidates.append(title)
    done={b['title']for b in books}
    for i,title in enumerate(dict.fromkeys(candidates)):
        if sum(b['language']=='FI'for b in books)>=20:break
        if title in done:continue
        assert dt.datetime.now(dt.timezone.utc)<deadline,'STAGE3A45MIN'
        try:
            b=finnish(title,au,f'bankFI{i}',short=True);books.append(b);done.add(title);print('FI',len([b for b in books if b['language']=='FI']),title,b['body']['bytes'],flush=True)
        except Exception as e:attempts.append(dict(title=title,error=repr(e)))
        dump('BANK_SOURCES1236',dict(utc=utc(),books=books,attempts=attempts,no_plants=True))
    for bid in range(75460,75900):
        if sum(b['language']=='EN'for b in books)>=20:break
        if bid in au['numeric_IDs']or any(b['book']==bid for b in books):continue
        assert dt.datetime.now(dt.timezone.utc)<deadline,'STAGE3A45MIN'
        try:
            rp=G/f'books/bankPG{bid}.raw.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
            if not rp.exists():rp.write_bytes(urllib.request.urlopen(url,timeout=15).read())
            text=rp.read_text(encoding='utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',text);z=re.search(r'\*\*\* END OF .*?\*\*\*',text);assert a and z
            head=text[:a.start()];assert re.search(r'^Language:\s*(.+)',head,re.M)[1].strip()=='English';title=re.search(r'^Title:\s*(.+)',head,re.M)[1].strip();assert norm(title)not in au['normalized_titles']
            body=text[a.end():z.start()];cnt=collections.Counter(re.findall('[a-z]+',body.lower()));assert len(body)>30000 and cnt['the']>30 and cnt['and']>30
            bp=G/f'books/bankPG{bid}.body.txt';bp.write_text(body);books.append(dict(book=bid,language='EN',title=title,url=url,raw=pin(rp),body=pin(bp)));print('EN',bid,title,flush=True)
        except Exception as e:attempts.append(dict(book=bid,error=repr(e)))
        dump('BANK_SOURCES1236',dict(utc=utc(),books=books,attempts=attempts,no_plants=True))
    assert all(sum(b['language']==l for b in books)>=20 for l in('EN','FI')),'20_PUBLIC_TEXTS_PER_LANGUAGE'
    dump('BANK_SOURCE_RESERVATIONS1236',dict(utc=utc(),books=books,bank_only=True,disjoint_pilot_sources=True,disjoint_inherited_IDs_titles=True,no_plants=True))

@lru_cache(None)
def tie_classes():
    opening=read(ROOT/'results/skelr_1205_20261108/SKELETON1205.json')['levels']['S1']
    mask=[x['cells']for x in read(ROOT/'results/copyspan_1221_20261109/TIE_PROVENANCE1221.json')['classes']if x['source']=='E1/W1mask']
    return dict(opening=opening,mask=mask)

def tie_filter(texts,full=False):
    failures={}
    for kind,classes in tie_classes().items():
        bad=[]
        for j,cl in enumerate(classes):
            values={texts[b][t] for b,t in cl if t<len(texts[b])}
            if len(values)>1:bad.append(j)
        failures[kind]=bad
    return dict(kept=not any(failures.values()),violations=failures,scope='Exact existential projection of S3opening/mask equalities onto supplied positions. Unknown suffix letters are unconstrained variables, never guessed; C12 has no mask-only cells beyond its opening overlap.')

from html.parser import HTMLParser
from cb1236_public import Text
class ParagraphText(Text):
    def handle_starttag(self,tag,attrs):
        super().handle_starttag(tag,attrs)
        if self.depth and self.out and self.out[-1]=='\n':
            self.out[-1]='\n\n' if tag in ('p','li','tr','h1','h2','h3') else ' '
    def handle_data(self,s):
        if self.depth and not self.skip:self.out.append(s.replace('\n',' '))

def pools(books):
    out={l:{}for l in('EN','FI')};training={l:collections.Counter()for l in out};counts=collections.Counter()
    for b in books:
        raw=(ROOT/b['body']['path']).read_text();lang=b['language']
        if lang=='FI':
            parser=ParagraphText();parser.feed((ROOT/b['raw']['path']).read_text());raw=''.join(parser.out)
        normalized=normalize(raw);training[lang].update(normalized[i:i+3]for i in range(len(normalized)-2))
        starts={0:'document'}
        for m in re.finditer(r'\n[ \t]*\n[ \t\n]*',raw):starts[m.end()]='paragraph'
        for m in re.finditer(r'[.!?][\s\"”»]+',raw):starts[m.end()]='sentence'
        for off,kind in starts.items():
            text=normalize(raw[off:off+200])[:12]
            if len(text)!=12:continue
            counts[lang+'_'+kind]+=1;out[lang].setdefault(text,dict(book=b['book'],offset=off,kind=kind))
    formulas={'EN':['dear friend','dear brother','dear sister','dear sir','dear madam','to the reader','to the king','to the queen','my dear friend','my dear brother','my dear sister','in the beginning','on the first day','on the second day','dear miss','dear missus','dear father','delighted to hear','chapter one','chapter two','the first day','the second day'], 'FI':['terve teille','tervehdys sinulle','terveisin teille','terveisini sinulle','teille terveytta','hyva ystava','hyva lukija','hyva veli','hyva sisar','rakas ystava','rakas veli','rakas sisar','ensimmainen paiva','toinen paiva','kolmas paiva','tammikuun ensimmainen','helmikuun ensimmainen','maaliskuun ensimmainen','herra puheenjohtaja','arvoisa lukija','arvoisa vastaanottaja']}
    for lang,ss in formulas.items():
        for base in ss:
            for suffix in (' hello and welcome',' greetings to you',' this is a message')if lang=='EN'else(' tervetuloa tahan',' tassa on sana',' tervehdys sinulle'):
                t=normalize(base+suffix)[:12];out[lang].setdefault(t,dict(kind='formulaic',base=base,suffix=suffix))
    return out,training,dict(counts)

def build():
    setup();clock('stage3a_build');books=read(R/'BANK_SOURCES1236.json')['books'];assert all(sum(b['language']==l for b in books)>=20 for l in('EN','FI'))
    pp,train,counts=pools(books);stats=collections.Counter();entries=[];seen=set();old={tuple(json.loads(s)['letters'])for s in(ROOT/'results/marathon104_1193_20261108/BANK1193.jsonl').read_text().splitlines()}
    # Independent prefix joins retain complete natural 12-character strings;
    # no literal BANK1193 forms or planted opening text enter this menu.
    for lang,pool in pp.items():
        by2=collections.defaultdict(list);by5=collections.defaultdict(list);by9=collections.defaultdict(list)
        for s in sorted(pool):by2[s[:2]].append(s);by5[s[:5]].append(s);by9[s[:9]].append(s)
        total=sum(train[lang].values());den=total+27**3
        def score(s):return sum(math.log((train[lang][s[i:i+3]]+1)/den)for i in range(10))/10
        ordered=sorted(pool,key=lambda s:(-score(s),s));rank={s:i for i,s in enumerate(ordered)}
        proposals=[]
        print('pool',lang,len(pool),'C9groups',len(by9),flush=True)
        def candidate_tuples():
            for prefix9,ce in sorted(by9.items()):
                if len({s[9]for s in ce})<2:continue
                branch=sorted(by5[prefix9[:5]],key=lambda s:rank[s])[:80]
                aa=sorted(by2[prefix9[:2]],key=lambda s:rank[s])[:160]
                pairs=[(c,e)for c in sorted(ce,key=lambda s:rank[s])[:4]for e in sorted(ce,key=lambda s:rank[s])[:4]if c[9]!=e[9]]
                for c,e in pairs:
                    for b in [s for s in branch if s[5]!=c[5]][:4]:
                        for d in [s for s in branch if s[5]not in(c[5],b[5])][:3]:
                            for a in [s for s in aa if s[2]!=b[2]][:3]:yield [a,a,a,b,c,d,e,e,e]
        # The bounded join is fixed independently of any cipher or pilot output.
        for texts in itertools.islice(candidate_tuples(),50000):
            stats['assembled']+=1;tf=tie_filter(texts)
            if not tf['kept']:
                for k,v in tf['violations'].items():stats['tie_'+k]+=bool(v)
                continue
            if errors(texts):stats['framing_or_fork_restriction']+=1;continue
            if history_collisions(texts):stats['repeated_history_restriction']+=1;continue
            sig=tuple(texts)
            if sig in old:stats['BANK1193_duplicate']+=1;continue
            if sig in seen:stats['duplicate']+=1;continue
            seen.add(sig);five=[texts[i]for i in(0,3,4,5,6)];sc=sum(score(t)for t in five)/5;proposals.append(dict(language=lang,letters=texts,score=sc,provenance=[pool[t]for t in five]))
        print('joined',lang,len(proposals),flush=True)
        proposals.sort(key=lambda e:(-e['score'],e['letters']));entries.extend(proposals[:256]);stats[lang+'_joined_survivors']=len(proposals)
    entries.sort(key=lambda e:(-e['score'],e['language'],e['letters']));decoys=[]
    for i,e in enumerate(entries):
        e['id']=f'BANK1236_{i:04}';e['rank']=i;ss,attempts=segment_shuffle(e['letters'],612360200000+i);assert tie_filter(ss)['kept'];assert all(collections.Counter(x)==collections.Counter(y)for x,y in zip(ss,e['letters']))
        decoys.append(dict(id=f'DECOY1236_{i:04}',rank=i,letters=ss,seed=612360200000+i,attempts=attempts,paired_with=e['id']))
    (R/'BANK1236_SP.json').write_text(json.dumps(dict(utc=utc(),entries=entries),separators=(',',':'))+'\n');(R/'DECOYS1236_SP.json').write_text(json.dumps(dict(utc=utc(),entries=decoys),separators=(',',':'))+'\n')
    cls=tie_classes();projection={k:[[(b,t)for b,t in c if t<12]for c in vv]for k,vv in cls.items()}
    dump('BANK_AUDIT1236_SP',dict(utc=utc(),size=len(entries),source_texts=dict(collections.Counter(b['language']for b in books)),raw_openings=counts,distinct_openings={k:len(v)for k,v in pp.items()},rejections=dict(stats),projected_tie_rank={k:sum(max(0,len(c)-1)for c in vv)for k,vv in projection.items()},mask_suffix_unknown=True,no_Eye_calls=True,all_not_in_BANK1193=True,decoys_match_every_body_histogram=True,decoy_rule='Byte-identical1220/1193segment_shuffle with same errors/history conditions; 8tree segments independently shuffled.',construction_limit='First50000joinedtuplesperlanguage in lexical9prefixorder; top4C/E,top4B,top3D,top3A byfrozenscore withinprefixcandidatebounds; retain top256perlanguage.',ranking='Language-specific add-one character trigram log probability trained on the same20publicbanktexts; score=mean of5distinct branch strings; globaldescendingrawmean, thenlanguage, thenletters. Frozen before any Eyecall.'))
    freeze=dict(utc=utc(),status='FROZEN_SOURCE_BOUNDARY_CORRECTION_BEFORE_EYE',original_preserved_freeze=pin(R/'FREEZE_BANK1236.json'),correction='Gutenberg paragraph starts require blank lines. Finnish HTML paragraph starts derive from block tags, with hard source newlines replaced by spaces. Original bank and all pilot scientific settings preserved; noEyecallusedtheoriginalbank.',bank=pin(R/'BANK1236_SP.json'),decoys=pin(R/'DECOYS1236_SP.json'),audit=pin(R/'BANK_AUDIT1236_SP.json'),sources=pin(R/'BANK_SOURCES1236.json'),model=__import__('cb1236_model').config(6),decoder=pin(ROOT/'generated/cd1186/cd1186_solver'),A27_v3_SHA=RULE,C12_framing=True,cap_seconds=120,pilot=dict(plants=8,seeds=list(range(612360000000,612360000008)),source_draw_block=[612360300000,612360399999],decoy_seeds=list(range(612360100000,612360100008)),source='Unchanged1220segmentedpublicsourcepacket from4reservedbooks; noBANK1193literaloverwrites. Deterministic rejection of openingerrors/historycollisions before any encoding, never solver-conditioned.',success='8/8trueopenings passsameopening/maskprefilter and >=6/8exact1027/1027 independentlyreencryptingdecoderrecoveries;0decoyqualifiers. All16outputs sealedbeforeanswers.',max_seconds=1500,workers=1),Eye_menu=dict(order='real thenpaireddecoy frozenrankorder;8parents onfirst8entries andanySATentry',menu_rule='Unchanged1235completeequalprefix;realSAT>=decoySAT+4;capsUNKNOWN',cutoff=(START+dt.timedelta(hours=3,minutes=30)).isoformat(),cap=120),code=[pin(p)for p in sorted((ROOT/'scripts').glob('cb1236_*.py'))])
    dump('FREEZE_BANK1236_SP',freeze);checkpoint('stage3a corrected sentenceparagraph BANK1236 frozen before anyEye')
    print(json.dumps(dict(bank=len(entries),stats=dict(stats))),flush=True)

if __name__=='__main__':{'corpus':corpus,'build':build}[sys.argv[1]]()
