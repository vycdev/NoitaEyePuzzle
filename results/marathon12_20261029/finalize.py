from common import *
def main():
 verify();clock('Closeout before manifests');files=[]
 for f in sorted(GEN.rglob('*')):
  if f.is_file():files.append(pin(f))
 save('GENERATED_MANIFEST.json',dict(files=files,scope='Own ignored generated files only, no research input scan.'))
 ios=[]
 for f in sorted(GEN.glob('*_packets.jsonl.IO.json')):ios+=read(str(f))['files']
 save('PROVENANCE.json',dict(protocol_sha256=pin(OUT/'protocol.json')['sha256'],research_reads=[pin(x) for x in sorted(set(ios))],source='Fresh public-source synthetic plants only; no actual ciphertext or plaintext recovery.'))
 clock('Closeout manifest checkpoint')
if __name__=='__main__':main()
