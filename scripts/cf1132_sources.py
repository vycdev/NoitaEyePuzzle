"""Pre-content public genre qualification and disjoint role reservations."""
from cf1132_runtime import *
import xml.etree.ElementTree as ET

def main():
    clock('stage1_metadata_before');res=read(R/'RESERVATIONS1132.json');qualified=[];attempts=[]
    for book in res['reserved_ids']:
        p=G/f'metadata/PG{book}.rdf';p.parent.mkdir(parents=True,exist_ok=True);url=f'https://www.gutenberg.org/ebooks/{book}.rdf'
        try:
            if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=25).read())
            root=ET.fromstring(p.read_bytes());ns={'d':'http://purl.org/dc/terms/','r':'http://www.w3.org/1999/02/22-rdf-syntax-ns#','p':'http://www.gutenberg.org/2009/pgterms/'}
            title=root.find('.//d:title',ns).text;subjects=[' '.join(e.itertext()).strip() for e in root.findall('.//d:subject',ns)]
            sizes=[int(f.find('d:extent',ns).text) for f in root.findall('.//p:file',ns) if '.txt' in f.attrib.get('{'+ns['r']+'}about','') and f.find('d:extent',ns) is not None]
            good=bool(sizes) and min(sizes)>=100000 and any(re.search('fiction|short stories',s,re.I) for s in subjects) and not re.search('poem|poetr|verse|songs|lyrics|ballads|sonnet|comedy|traged|shakespeare|milton|homer|dante|virgil|plays|drama|beowulf',' '.join([title,*subjects]),re.I)
            row=dict(book=book,title=title,subjects=subjects,qualifies=good,text_file_sizes=sizes,metadata=pin(p),url=url);attempts.append(row)
            if good:qualified.append(row);print('QUALIFIED',book,title,flush=True)
        except Exception as ex:attempts.append(dict(book=book,error=repr(ex)))
        if len(qualified)==12:break
    assert len(qualified)==12,'Need twelve distinct prose-qualified reserved books before content'
    ids=[r['book'] for r in qualified]
    write(R/'SOURCE_PLAN1132.json',dict(status='FROZEN_BEFORE_SOURCE_CONTENT',qualified_ids=ids,metadata=qualified,roles=dict(decoy=ids[:4],pilot=ids[4:8],gate=ids[8:12]),attempts=attempts,selection='First12ascending reserved IDs whose public subjects identify fiction/short stories and whose title/subjects pass explicit nonverse/nondrama filter and every published text-file size is at least100000bytes. No source content or solver output consulted. Each role uses four distinct books. No role replacement after plant generation.',source_builder=pin(ROOT/'scripts/ks1119_sources.py'),decoy_builder=pin(ROOT/'scripts/rt1065_controls.py')))
    clock('stage1_metadata_complete',books=ids);checkpoint('stage1 freeze twelve genre-qualified disjoint source books before content')
if __name__=='__main__':main()
