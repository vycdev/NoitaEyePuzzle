"""Exposed, joined public-book window plants; no Eye or private input access."""
from m78_1038_common import *
def setup():
    old=read(OLD/'SOURCES_USED1032.json')['books'];books=[]
    for bid in [56600,56601]:
        desc=next(b for b in old if b['book']==bid)
        src=OG/f'books/A27_{bid}.txt'
        assert sha(src)==desc['normalized_sha256']
        dst=G/f'books/A27_{bid}.txt';shutil.copy2(src,dst)
        books.append(dict(**desc,local=pin(dst)))
    write(R/'SOURCES1038.json',dict(used_ids=[56600,56601],books=books,gate_books_consumed=[],scope='Exposed English pilot/control books, repeated by design. No fresh gate or independent-book claim.'))
def plant_text(book,a,seed):
    context=dict(random=random,itertools=itertools,collections=collections,GEN=G,LENGTHS=L,SHAPE=SHAPE)
    tree=ast.parse((ROOT/'scripts/rt1023_sources.py').read_text())
    context['COPIES']=next(ast.literal_eval(n.value)for n in tree.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='COPIES'for t in n.targets))
    definitions(ROOT/'scripts/rt1023_sources.py',['target_lcp','lcp','plant_text'],context)
    return context['plant_text'](book,a,seed)
