"""Unchanged repaired1129 puzzle runner, rebound to task-owned output paths."""
from cf1132_common import *
import shutil,ctypes
import numpy as np

def build():
    f=read(R/'PINS1132.json')
    for key in ['runner','adapter','binary']:assert sha(ROOT/f[key]['path'])==f[key]['sha256']
    shutil.copyfile(ROOT/f['binary']['path'],G/'batch');(G/'batch').chmod(0o755)
    assert sha(G/'batch')==f['binary']['sha256']

defs(ROOT/'scripts/cb1129_runner.py',{'serialize_block','run_blocks','expand','canonical'},globals())
BOUNDS=[0,2,5,9,20,24,28,32,36,49]
# Exact1119 source and1084 null functions; no import side effects in old namespaces.
defs(ROOT/'scripts/ks1119_sources.py',{'fragmented','prepare_nulls','strict_null'},globals())
def valid(crib):
    for i,j,k in TREE:
        upto=min(k,len(crib[i]),len(crib[j]))
        if crib[i][:upto]!=crib[j][:upto]:return False
        if len(crib[i])>k and len(crib[j])>k and crib[i][k]==crib[j][k]:return False
    return True

def base_source(seed,corpus):
    ns=dict(globals());nodes=[n for n in ast.parse((ROOT/'scripts/rt1065_controls.py').read_text()).body if isinstance(n,ast.FunctionDef) and n.name in ['opening','lcp','plaintext'] or isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='COPIES' for t in n.targets)]
    exec(compile(ast.Module(body=nodes,type_ignores=[]),'pinned1089source1132','exec'),ns);return ns['plaintext'](seed,corpus),ns['COPIES']

def fetch(book):
    plan=read(R/'SOURCE_PLAN1132.json');assert book in plan['qualified_ids'] and book in read(R/'RESERVATIONS1132.json')['reserved_ids']
    rawp=G/f'books/PG{book}.raw.txt';rawp.parent.mkdir(parents=True,exist_ok=True);url=f'https://www.gutenberg.org/cache/epub/{book}/pg{book}.txt'
    if not rawp.exists():rawp.write_bytes(urllib.request.urlopen(url,timeout=25).read())
    raw=rawp.read_text(encoding='utf-8-sig');language=re.search(r'^Language:\s*(.+)$',raw,re.M);title=re.search(r'^Title:\s*(.+)$',raw,re.M);assert language and language[1].strip()=='English'
    assert title and not re.search(r'poem|poetr|verse|songs|lyrics|ballads|sonnet|comedy|traged|shakespeare|milton|homer|dante|virgil|plays|drama|beowulf',title[1],re.I)
    lo=re.search(r'\*\*\* START OF .*?\*\*\*',raw);hi=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert lo and hi
    text=''.join(c for c in unicodedata.normalize('NFKD',raw[lo.end():hi.start()].lower()) if not unicodedata.combining(c));text=' '.join(re.sub('[^a-z]+',' ',text).split());assert len(text)>=20000
    p=G/f'books/A27_{book}.txt';p.write_text(text);hashes=[sha(rawp),sha(p),hashlib.sha256(text.replace(' ','').encode()).hexdigest()];prior=read(G/'freshness_inventory.json');assert not set(hashes)&set(prior['hashes']),'SOURCE_HASH_REUSE'
    return dict(book=book,title=title[1].strip(),url=url,characters=len(text),raw=pin(rawp),normalized=pin(p),source_hashes=hashes)
