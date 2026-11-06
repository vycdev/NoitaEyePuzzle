"""Resolve failed public prose URLs by authoritative ebook media metadata."""
from nt1113_common import *
def main():
 old=read(R/'NATURAL_SOURCE_FEASIBILITY1113.json');rows=[]
 for q in old['rows']:
  if 'error'not in q:continue
  b=q['book'];url=f'https://www.gutenberg.org/ebooks/{b}';raw=urllib.request.urlopen(url,timeout=20).read();p=G/f'books/PG{b}.metadata.html';p.write_bytes(raw);s=raw.decode();media=re.search(r'datatype="dcterms:DCMIType">(.*?)</td>',s,re.S);kind=media[1].strip()if media else'UNKNOWN'
  rows.append(dict(book=b,url=url,type=kind,metadata=pin(p),plain_text_links=[v for v in re.findall(r'href="([^"]+)"',s)if '.txt'in v and'readme'not in v.lower()],disposition='AUDIO_ONLY_NOT_A_PROSE_TEXT_SOURCE'if kind=='Sound'else'PUBLIC_TYPE_REQUIRES_SEPARATE_SOURCE_REVIEW'))
 write(R/'SOURCE_MEDIA_AUDIT1113.json',dict(rows=rows,used_ids=[q['book']for q in rows],text_content_read=False,qualification='The10initial cache404s are checked against public catalogue media type. Sound-only entries cannot supply verbatim text; no audio is downloaded, transcribed or substituted. No selected plant or frozen search result changes.'))
if __name__=='__main__':main()
