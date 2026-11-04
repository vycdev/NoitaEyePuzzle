from fs1020_common import *

def main():
    helper=read(LANE3/'results/language_naming_1013_20261104/EYE_HELPERS1013.json')
    paths=[LANE3/'scripts/lg1013_v3.py',LANE3/'results/language_naming_1013_20261104/EYE_HELPERS1013.json']
    wanted=['generated/lm27.npy','generated/books/text11.txt','generated/books/text84.txt']
    for z in helper['pins']:
        if any(z['path'].endswith(w)for w in wanted):
            p=Path(z['path']);assert sha(p)==z['sha256'];paths.append(p)
    rows=[dict(path=str(p),sha256=sha(p),bytes=p.stat().st_size)for p in paths]
    assert rows[0]['sha256']==helper['readability_source_sha256']
    # Check1013 metadata only at its explicitly allowed lane3 paths.
    original=read(R/'FRESHNESS1020.json');checks=[]
    for z in original['metadata']:
        if 1013 in z['steps']:
            p=LANE3/z['path'];checks.append(dict(path=str(p),exists=p.exists(),same_sha256=p.exists()and sha(p)==z['sha256']))
    write(R/'PINS_SUPPLEMENT1020.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files=rows,A27_v3='Exact scorer, language-model and two source-text pins validated against1013 EYE_HELPERS. Initial PINS mistakenly named the A27 cipher adapter as v3; this late supplement corrects that ambiguity before any gate or Eye call.',read_only_lane3_checks=checks,scope_qualification='Initial requested freshness metadata was read from local committed git objects, including1013 reservation provenance. Subsequent1013 data reads use lane3 only. No historical1013 answer or runtime search output was accessed.',coverage_correction='The exact95036-cell table contains19Eye-empty+17incomplete, includingL1/PR gate-incomplete. The prompt19+16 aggregate counts the other incomplete cells.',initial_stage0_preserved=True))
if __name__=='__main__':main()
