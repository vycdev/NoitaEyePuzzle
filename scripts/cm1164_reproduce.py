"""Materialize public sources and reproduce synthetic packets in a new folder."""
from cm1164_common import *
import argparse,urllib.request,unicodedata
def main():
    (G/'.gitignore').write_text('*\n')
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);a=p.parse_args();out=(ROOT/a.output).resolve();assert out.is_relative_to(G) and out!=G
    for b in read(R/'SOURCES1164.json')['books']:
        rp=ROOT/b['raw']['path'];np=ROOT/b['normalized']['path']
        if not rp.exists():rp.parent.mkdir(parents=True,exist_ok=True);rp.write_bytes(urllib.request.urlopen(b['url'],timeout=15).read())
        assert pin(rp)['sha256']==b['raw']['sha256']
        if not np.exists():
            raw=rp.read_text(encoding='utf-8-sig');lo=re.search(r'\*\*\* START OF .*?\*\*\*',raw,re.I);hi=re.search(r'\*\*\* END OF .*?\*\*\*',raw,re.I);assert lo and hi
            text=unicodedata.normalize('NFKD',raw[lo.end():hi.start()].lower()).encode('ascii','ignore').decode();np.write_text(re.sub('[^a-z]+',' ',text).strip())
        assert pin(np)['sha256']==b['normalized']['sha256']
    out.mkdir(parents=True,exist_ok=True)
    import cm1164_measure as meter
    meter.G=out;meter.build()
    from cm1164_cohort import packet
    checks=[]
    for row in read(R/'COMMUTENULL1164.json')['rows']:
        x=packet(row['family'],row['index']);ms,detail=meter.measure(x['ciphertext']);dst=out/f'{row["family"]}_{row["index"]}.json';write(dst,x|dict(measures=ms,detector=detail));assert pin(dst)['sha256']==row['artifact']['sha256'];checks.append(pin(dst))
    write(out/'REPRODUCTION.json',dict(status='PASS',packets=32,files=checks,Eye_content_reads=0))
    print('PASS:32fresh-destination syntheticpacket hashes;noEyeaccess',flush=True)
if __name__=='__main__':main()
