"""Reserve disjoint public books before sampling any synthetic candidates."""
from sj1042_common import *
import gzip,csv,io,urllib.request
CHOICES={
 27:{'calibration':{'narrative':[79092,79126,79129], 'dialogue':[79091,79159,79216],
       'instructions':[78804,53139,72482], 'poetry':[79344,79363,79403], 'aphorisms':[74916,69632,33670]},
     'heldout':{'narrative':[79160,79206,79210], 'dialogue':[79825,79218,79740],
       'instructions':[71395,69519,69812], 'poetry':[79380,79606,79709], 'aphorisms':[73661,69855,56504]}},
 30:{'calibration':{'narrative':[78863,78591], 'dialogue':[78868,78144],
       'instructions':[75715], 'poetry':[78271,78487], 'aphorisms':[20021]},
     'heldout':{'narrative':[78867,78331], 'dialogue':[78042,78447],
       'instructions':[76326], 'poetry':[77381,78385], 'aphorisms':[26179,15085]}}
}
def strip_pg(raw):
    s=raw.decode('utf-8-sig')
    s=re.split(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^\n]*\n',s,maxsplit=1,flags=re.I)[-1]
    return re.split(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK',s,maxsplit=1,flags=re.I)[0]
def main():
    clock('stage0_reservations_before_sampling')
    f=read(R/'FRESHNESS1042.json');used=set(f['ids'])|{11,84,2956,4300,13745,11967}
    catalog=list(csv.DictReader(io.StringIO(gzip.decompress((G/'pg_catalog.csv.gz').read_bytes()).decode('utf-8-sig'))))
    cat={int(x['Text#']):x for x in catalog};books=[];unavailable=[]
    for A,arms in CHOICES.items():
        for role,registers in arms.items():
            for register,opts in registers.items():
                fresh=[b for b in opts if b not in used]
                if not fresh:unavailable.append(dict(A=A,role=role,register=register,reason='all named candidates already reserved/used'));continue
                b=fresh[0];used.add(b)
                books.append(dict(A=A,role=role,register=register,book=b,title=cat[b]['Title'],
                   language=cat[b]['Language'],url=f'https://www.gutenberg.org/cache/epub/{b}/pg{b}.txt',status='RESERVED_UNSAMPLED'))
    assert len([b for b in books if b['A']==27 and b['role']=='calibration'])>=4
    assert len([b for b in books if b['A']==27 and b['role']=='heldout'])>=4
    write(R/'RESERVATIONS1042.json',dict(books=books,reserved_ids=[b['book'] for b in books],
       calibration_training_fraction=.60,pilot_fraction=.20,reference_fraction=.20,
       heldout_books_unscored=True,unavailable_registers=unavailable,
       split='First60% calibration for judge training, next20% salad references, last20% pilot; heldout books never train judge. Exact boundaries persisted after normalization.',
       register_assignment='Catalog title/subject intended register, not inferred from candidate scores; front matter retained inside Gutenberg book wrapper unless exactly documented.',
       freshness=pin(R/'FRESHNESS1042.json'),excluded_FI=[64477,60577,53293,70141],excluded_EN=[56900,56902,56903,56904]))
    # Download only the chosen, now-reserved book IDs. Heldout contents are sealed without scoring.
    inventory=read(G/'reservation_inventory.json');knownhash=set(inventory['hashes'])
    for row in books:
        p=G/'books'/f'pg{row["book"]}.txt'
        if not p.exists():p.write_bytes(urllib.request.urlopen(row['url'],timeout=45).read())
        raw=p.read_bytes();body=strip_pg(raw);text=normalise(body,row['A'])
        assert len(text)>7000,(row['book'],len(text))
        q=G/'books'/f'A{row["A"]}_{row["book"]}.txt';q.write_text(text)
        # Keep sentence boundaries only for construction of S7, never as a judge input.
        sent=[normalise(s,row['A']) for s in re.split(r'(?<=[.!?])\s+|\n\s*\n',body)]
        sent=[s for s in sent if s];write(G/'books'/f'sentences{row["book"]}.json',sent)
        assert sha(p) not in knownhash and sha(q) not in knownhash,('book hash collision',row['book'])
        row.update(raw=pin(p),normalized=pin(q),characters=len(text),
            train_end=int(.60*len(text)),reference_end=int(.80*len(text)),
            status='SEALED_UNSCORED' if row['role']=='heldout' else 'CALIBRATION_UNSAMPLED')
        print(row['A'],row['role'],row['register'],row['book'],len(text),flush=True)
    x=read(R/'RESERVATIONS1042.json');x['books']=books;write(R/'RESERVATIONS1042.json',x)
    clock('stage0_complete',books=len(books),heldout_scored=False)
if __name__=='__main__':main()
