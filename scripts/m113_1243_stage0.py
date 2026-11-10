"""Committed-token reservations, public prose sources and metadata-only pins."""
from m113_1243_common import *
import urllib.request, urllib.parse
from html.parser import HTMLParser
class Paragraphs(HTMLParser):
    def __init__(self):super().__init__();self.depth=0;self.skip=0;self.out=[]
    def handle_starttag(self,t,a):
        d=dict(a)
        if t=='div' and ('mw-parser-output'in d.get('class','')or self.depth):self.depth+=1
        if self.depth and t in('script','style'):self.skip+=1
        if self.depth and t in('p','li','tr','h1','h2','h3'):self.out.append('\n\n')
        if self.depth and t=='br':self.out.append(' ')
    def handle_endtag(self,t):
        if self.depth and t in('script','style'):self.skip=max(0,self.skip-1)
        if self.depth and t=='div':self.depth-=1
    def handle_data(self,s):
        if self.depth and not self.skip:self.out.append(s.replace('\n',' '))
def fetch(url,p):
    if not p.exists():p.write_bytes(urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'NoitaEyePuzzle/1.0 public-domain narrative research step1243'}),timeout=20).read())
    return p.read_bytes().decode('utf-8-sig')
def paragraphs(s):
    return [textnorm(x)for x in re.split(r'\n[ \t]*\n',s.replace('\r\n','\n').replace('\r','\n'))if len(textnorm(x))>=200]
def audit(suffix=''):
    rev=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip()
    names=subprocess.check_output(['git','ls-tree','-r','--name-only',rev],text=True).splitlines()
    ids=set();titles=set();meta=[]
    def walk(x,k=''):
        if isinstance(x,dict):
            for a,b in x.items():walk(b,a)
        elif isinstance(x,list):
            for v in x:walk(v,k)
        elif type(x)==int and 0<x<100000:ids.add('PG:'+str(x))
        elif isinstance(x,str):
            if 'title'in k.lower():titles.add(norm(x))
            for m in re.finditer(r'(?<![A-Za-z0-9])PG[: ]?(\d{1,6})(?!\d)',x,re.I):ids.add('PG:'+str(int(m[1])))
            for m in re.finditer(r'gutenberg.org/(?:cache/epub/|ebooks/|files/|etext/)(\d+)',x):ids.add('PG:'+str(int(m[1])))
            for m in re.finditer(r'(?<![A-Za-z0-9])RB:([A-Za-z0-9_./-]+)',x):ids.add('RB:'+m[1].rstrip('/.'))
            for m in re.finditer(r'https?://fi.wikisource.org/wiki/([^\s"<>]+)',x):ids.add('WS:'+urllib.parse.unquote(m[1]).replace('_',' '))
            if x.startswith('WS:'):ids.add('WS:'+urllib.parse.unquote(re.sub(r'^WS:(?:fi:)?','',x)).replace('_',' '))
    for p in names:
        if 'RESERVATIONS'not in Path(p).name.upper():continue
        if p.startswith('results/marathon113_1243_20261110/'):continue
        raw=gitbytes(rev,p)
        try:walk(json.loads(raw))
        except (json.JSONDecodeError,UnicodeDecodeError):walk(raw.decode('utf-8'))
        meta.append(dict(path=p,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
    out=dict(commit=rev,metadata=meta,ids=sorted(ids),titles=sorted(titles),rule='Every committed filename containing RESERVATIONS on newest fetched origin/main; no numeric step cutoff. Exact PG/RB/decoded WS tokens and whole normalized titles. All small positive integers conservatively reserved, never substring membership.')
    write(G/('reservation_audit'+suffix+'.json'),out);dump('RESERVATION_AUDIT1243'+suffix,out)
    return ids,titles,names,rev
def main():
    setup();clock('stage0_start');disk('stage0_start');ids,titles,names,rev=audit();books=[];attempts=[]
    fi=['Sokea soittaja','Rautatie','Pikku Pietarin piha','Salaperäinen saari','Köyhälistöä','Kaksi rakkautta','Juutalaiskuningas','Papin rouva','Papin tytär','Hanna','Työmiehen vaimo','Kultaa','Kaksoisihminen','Molokki','Murha mustetehtaassa','Amerikalaisen perijättären häät','Keltaiset kasvot','Kolme ylioppilasta','Sininen karbunkkeli','Viimeinen tapaus','Tanssivat miehet','Tyhjä talo','Myrskyn jälkeen','Kahtalainen onni','Kaksi veljestä','Ensimmäiset ystäväni','Kultainen kovakuoriainen','Esimerkin vuoksi','Suurin totuus','Elämän kasvojen edessä','Ensimmäiset markkinat','Hienoa sukua']
    for title in fi:
        if sum(b['language']=='FI'for b in books)==4:break
        if 'WS:'+title in ids or norm(title)in titles:continue
        try:
            url='https://fi.wikisource.org/wiki/'+urllib.parse.quote(title.replace(' ','_'));rp=G/'books'/('WS_'+hashlib.sha256(title.encode()).hexdigest()[:12]+'.html');raw=fetch(url,rp)
            refs={int(v)for v in re.findall(r'gutenberg\.org/(?:ebooks/|files/|cache/epub/|etext/)(\d+)',raw)}
            assert not any('PG:'+str(v)in ids for v in refs),'RESERVED_PG_CROSS_REFERENCE'
            p=Paragraphs();p.feed(raw);body=html.unescape(''.join(p.out));ct=collections.Counter(re.findall('[a-zåäö]+',body.lower()));ps=paragraphs(body)
            assert len(body)>10000 and ct['ja']>=10 and ct['että']>=3 and ct['oli']+ct['hän']>=10 and ct['ja']>4*(ct['och']+1),'NOT_FINNISH_NARRATIVE'
            assert sum(len(s)>=1100 for s in ps)>=2,'INSUFFICIENT_LONG_PROSE_PARAGRAPHS'
            bp=rp.with_suffix('.body.txt');bp.write_text(body);books.append(dict(book='WS:'+title,title=title,language='FI',url=url,raw=pin(rp),body=pin(bp),long_paragraphs=sum(len(s)>=1100 for s in ps),content_counts={x:ct[x]for x in('ja','että','oli','hän','och','det')}));print('SOURCE',books[-1]['book'],len(body),flush=True)
        except Exception as e:attempts.append(dict(book='WS:'+title,error=repr(e)));print('SOURCE_REJECT',title,repr(e),flush=True)
        assert clock('source_selection')<1450,'STAGE0_25_MIN_LIMIT'
    for bid in range(75720,78000):
        if sum(b['language']=='EN'for b in books)==4:break
        if 'PG:'+str(bid)in ids:continue
        try:
            url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';rp=G/'books'/f'PG{bid}.txt';raw=fetch(url,rp);a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);z=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert a and z
            h=raw[:a.start()];assert re.search(r'^Language:\s*(.+)',h,re.M)[1].strip()=='English';title=re.search(r'^Title:\s*(.+)',h,re.M)[1].strip();assert norm(title)not in titles
            assert not re.search(r'poems|poetry|verse|hymns|songs|dictionary|catalogue|manual|journal|magazine',title,re.I),'NON_NARRATIVE_TITLE'
            body=raw[a.end():z.start()];ps=paragraphs(body);assert len(body)>30000 and sum(len(s)>=1100 for s in ps)>=10,'INSUFFICIENT_LONG_PROSE'
            bp=G/'books'/f'PG{bid}.body.txt';bp.write_text(body);books.append(dict(book='PG:'+str(bid),title=title,language='EN',url=url,raw=pin(rp),body=pin(bp),long_paragraphs=sum(len(s)>=1100 for s in ps)));titles.add(norm(title));print('SOURCE',bid,title,len(body),flush=True)
        except Exception as e:attempts.append(dict(book='PG:'+str(bid),error=repr(e)));print('SOURCE_REJECT',bid,repr(e),flush=True)
        assert clock('source_selection')<1450,'STAGE0_25_MIN_LIMIT'
    assert len(books)==8,'EIGHT_REQUIRED_PUBLIC_BOOKS'
    for lang in('EN','FI'):
        for j,b in enumerate([b for b in books if b['language']==lang]):b['role']='development'if j<2 else'held_back_gate'
    pins=[]
    for commit,path in [('02816852c','results/coreskel3_1225_20261109/SKELETON1225.json'),('55d68d544','results/s3cont_1230_20261109/PINS1230.json'),(rev,'results/marathon111_1233_20261109/CORRECTED_PINS1233.json'),(rev,'results/marathon111_1233_20261109/GEOMETRY_AUDIT1233.json'),(rev,'results/marathon112_1239_20261110/FINAL1239.json'),(rev,'results/marathon112_1239_20261110/NOVELTY_CORRECTION1239.json')]:
        q=G/'pins'/Path(path).name;q.write_bytes(gitbytes(commit,path));pins.append(dict(commit=commit,source=path,local=pin(q)))
    cr=[p for p in names if re.match(r'results/cleanroom_1242_',p)and p.endswith('.json')and ('STAGE1'in p.upper()or'VERDICT'in p.upper())]
    clean=[]
    for p in cr:
        raw=gitbytes(rev,p);obj=json.loads(raw);q=G/'pins'/('cleanroom_'+Path(p).name);q.write_bytes(raw);clean.append(dict(source=p,local=pin(q),data=obj))
    dump('PINS1243',dict(utc=utc(),pins=pins,origin=rev,S3_commit='02816852c',parent_commit='55d68d544',A27_v3_SHA='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69',cleanroom_stage1=clean,skeleton_rule='Use S3 unless committed CLEANROOM Stage1 verdict DIFFERENT exists in this fetched origin. No such receipt at pin time.'if not clean else'Inspect committed verdict before design freeze.',start=START.isoformat(),deadline=END.isoformat(),own_paths=['scripts/m113_1243_*','generated/m113_1243','results/marathon113_1243_20261110','notes/MARATHON113_20261110.md','notes/pending/step1243_IDEAS_ROWS.md'],Eye_parent_bytes_read=0))
    dump('SOURCES1243',dict(utc=utc(),books=books,attempts=attempts,framing='A27 NFKD ASCII letter/space normalization, unedited samples inside long prose paragraphs; four Finnish Wikisource works. Paragraph and title genre checks explicitly recorded. No held-back bytes used for language scoring.'))
    dump('RESERVATIONS1243',dict(utc=utc(),books=books,seeds=[1243000000000,1243009999999],tail_seeds=[1243100000000,1243199999999],audit=pin(R/'RESERVATION_AUDIT1243.json'),before_any_plant=True))
    dump('STAGE0_1243',dict(utc=utc(),elapsed=clock('stage0_complete'),free_bytes=disk('stage0_complete'),plants=0,Eye_parent_bytes=0));checkpoint('stage0 pins and newest-origin exact reservations before plants')
if __name__=='__main__':main()
