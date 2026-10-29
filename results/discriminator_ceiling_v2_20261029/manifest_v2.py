from common import *

def run():
 clock('Closeout before stable generated manifest')
 files=[pin(q) for q in sorted(G.rglob('*')) if q.is_file()]
 save('GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(q['bytes'] for q in files),scope='All generated synthetic fixtures/streams/features/models/logs; no copied Eye bytes. Run after all generated log writers exit.'))
 clock('Closeout stable generated manifest checkpoint')

if __name__=='__main__':run()
