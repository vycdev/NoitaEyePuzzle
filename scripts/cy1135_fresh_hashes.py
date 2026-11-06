"""Content-hash freshness supplement using exact frozen administrative paths."""
from cy1135_common import *
def main():
 clock('fresh_hash_supplement_before');inv=read(G/'freshness_inventory.json');heads={h['lane']:h['head'] for h in inv['heads']};hashes=set();seen=set();count=0
 for row in inv['unique']:
  lane=row['lane'];path=row['path'];assert '1130' not in path and '1134' not in path;root=ROOT.with_name('NoitaEyePuzzle' if lane==1 else f'NoitaEyePuzzle-lane{lane}');blob=subprocess.check_output(['git','show',heads[lane]+':'+path],cwd=root);assert hashlib.sha256(blob).hexdigest()==row['sha256'];hashes.update(re.findall(r'\b[0-9a-f]{64}\b',blob.decode()));count+=1
 books=read(R/'POWER_SOURCES1135.json')['eligible'];rows=[]
 for book in books:
  raw=book['raw']['sha256'];normal=book['normalized']['sha256'];text=(ROOT/book['normalized']['path']).read_text();collapse=hashlib.sha256(''.join(text.split()).encode()).hexdigest();newline=hashlib.sha256((text+'\n').encode()).hexdigest();collisions=set([raw,normal,collapse,newline])&hashes;assert not collisions,(book['book'],collisions);rows.append(dict(book=book['book'],raw=raw,normalized=normal,collapsed=collapse,normalized_newline=newline,prior_hash_collisions=[]))
 write(R/'FRESH_HASH_SUPPLEMENT1135.json',dict(status='PASS',frozen_metadata_blobs=count,prior_hashes=len(hashes),books=rows,qualification='Hash supplement is after sealed software-power grading; it verifies original freshness and does not redraw/regrade any source or output. Same exact frozen administrative allowlist asStage0. Missing/protected namespaces still give no assurance.'))
 clock('fresh_hash_supplement_complete',blobs=count);checkpoint('stage2 exact frozen metadata content-hash freshness supplement')
if __name__=='__main__':main()
