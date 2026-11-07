"""Exact synthetic packet reconstruction from frozen provenance; never Eye IO."""
from m98_1158_models import *
import argparse
def main():
    p=argparse.ArgumentParser();p.add_argument('--destination',required=True);a=p.parse_args();dst=Path(a.destination).resolve();assert dst.is_relative_to(G.resolve()) and not dst.exists();dst.mkdir()
    rows=[]
    for path in sorted((G/'answers').glob('*.json')):
        z=read(path)
        if not all(k in z for k in ('name','key','plaintext','ciphertext')):continue
        if z.get('grammar')=='G_NAT':
            pt=[[None]*n for n in L]
            for w in z['windows']:
                text=(G/f'books/PG{w["book"]}.txt').read_text();pt[w['body']][w['start']:w['start']+w['length']]=[ABC.index(c) for c in text[w['offset']:w['offset']+w['length']]]
        else:pt=z['plaintext']
        assert pt==z['plaintext'];ct=independent_encode(z['name'],z['key'],pt);assert ct==z['ciphertext']
        out=dst/path.name;write(out,dict(name=z['name'],key=z['key'],plaintext=pt,ciphertext=ct));rows.append(dict(source=str(path.relative_to(ROOT)),reconstructed=pin(out),characters=sum(map(len,pt))))
    write(dst/'REPRODUCTION.json',dict(status='PASS',rows=rows,Eye_imports=0));print(json.dumps(dict(status='PASS',packets=len(rows),characters=sum(r['characters'] for r in rows))))
if __name__=='__main__':main()
