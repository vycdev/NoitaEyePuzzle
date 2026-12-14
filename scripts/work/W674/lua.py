"""Line-locator only. Inspect the returned sites manually in context."""
import collections,re,json,time
from sources import R,G
TAGS={
 'target':r'234899046|0[xX]%x'%234899046,
 'pm':r'\b(16807|2147483647|0x41[aA]7|0x7[fF]{7})\b',
 'shuffle':r'\b(?:[a-zA-Z0-9_]*[Ss]huffl\w*)\s*\(',
 'alias':r'=\s*(?:Random|Randomf|ProceduralRandom[if]?)\s*$',
 'descending':r'\bfor\s+\w+\s*=\s*[^,]+,\s*[^,]+,\s*-\s*1\s*do',
 'while':r'\bwhile\s+\(?\s*\w+\s*>[=]?\s*[012]\s*\)?\s*do',
 'swap':r'\w+\s*\[[^\]]+\]\s*,\s*\w+\s*\[[^\]]+\]\s*=',
 'index':r'\b(?:rand|Random)\s*\(\s*(?:[01]\s*,\s*)?i\s*\)',
 'variable':r'\bRandom\s*\(\s*[01]\s*,\s*[a-zA-Z_#]',
 'unit':r'\bRandom\s*\(\s*\)',
 'procedural':r'\bProceduralRandom[fi]?\s*\(',
 'rounded':r'(?i)\b(?:floor|ceil|round)\s*\([^\n]*(?:rand|rnd)|(?:random|rand|rnd)\w*\s*\([^\n]*(?:\+\s*0?\.5|\*\s*2\s*[-+]\s*1)',
 'literal':r'\bSetRandomSeed\s*\(\s*(-?\d+)\s*,\s*(-?\d+)\s*\)',
}
def strip(text):
    # No execution or full Lua parser. Keep raw searches separately.
    text=re.sub(r'--\[(=*)\[.*?\]\1\]',lambda m:'\n'*m.group().count('\n'),text,flags=re.S)
    return re.sub(r'--[^\n]*','',text)
def main():
    start=time.monotonic()
    out={};pairs=set()
    for corpus in ['early','release','later']:
        files=[p for p in (G/corpus).rglob('*.lua') if p.stat().st_size<=65536]
        assert files
        rows={};totals=collections.Counter();raw=collections.Counter()
        for p in sorted(files):
            b=p.read_text(errors='replace')
            c=strip(b)
            for tag,pat in TAGS.items():
                flags=re.M
                raw[tag]+=len(re.findall(pat,b,flags))
                matches=list(re.finditer(pat,c,flags))
                if not matches:continue
                if tag=='literal':
                    pairs.update(tuple(map(int,m.groups())) for m in matches)
                totals[tag]+=len(matches)
                rows.setdefault(str(p.relative_to(G/corpus)),{})[tag]=[1+c.count('\n',0,m.start()) for m in matches]
        print(corpus,len(files),dict(totals))
        out[corpus]=dict(file_count=len(files),raw=raw,stripped=totals,sites=rows)
    out.update(pairs=sorted(pairs),seconds=time.monotonic()-start)
    (R/'lua.json').write_text(json.dumps(out,indent=1)+'\n')
if __name__=='__main__':main()
