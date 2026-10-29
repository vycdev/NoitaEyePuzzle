"""Preserve updated handoffs arriving during authorized publication rebase."""
from common import *
def main():
    clock('Stage5 before publication-arrival editorial update')
    first=read('LEDGER_FOLD.json');arrival=read('POST_REBASE_FOLD.json');versions=len(first['entries'])+len(arrival['entries']);nrows=first['new_rows']+arrival['new_rows'];distinct=len({e['step'] for z in [first,arrival] for e in z['entries']})
    p=ROOT/'notes/FORK_RELATIVE_SOURCE_KERNEL_20261029.md';t=p.read_text();marker='Publication rebase preserved'
    if marker not in t:
        paragraph=f'Publication rebase preserved a newer step247 handoff rather than deleting it, then folded{len(arrival["entries"])} arriving handoffs /{arrival["new_rows"]} additional rows. Total:{versions} handoff versions from{distinct} steps /{nrows} new rows. The later247 record completes256 physical packets and reports zero multiple-offset floor hits; it supersedes its earlier preparation-only handoff, which remains historical in the first receipt. The other arriving limitations and incomplete stages are preserved unchanged. [Arrival receipt](../results/fork_relative_source_kernel_20261029/POST_REBASE_FOLD.json). Git integration transported concurrent commits without analyzing step256 outputs.\n\n'
        t=t.replace('NEXT: Validate a source-only return kernel',paragraph+'NEXT: Validate a source-only return kernel');p.write_text(t)
    p=ROOT/'README.md';t=p.read_text().replace('Lane1 folded8 pending handoffs /12 research rows','Lane1 folded16 handoff versions from15 steps /25 research rows')
    if '[arrival receipt]' not in t:t=t.replace('and [research map](research-map.html)','[arrival receipt](results/fork_relative_source_kernel_20261029/POST_REBASE_FOLD.json) and [research map](research-map.html)')
    p.write_text(t)
    p=ROOT/'notes/IDEAS.md';t=p.read_text().replace('while eight pending handoffs retained their original caveats in the ledger.','while sixteen handoff versions retained their original caveats in the ledger.');p.write_text(t)
    mp=ROOT/'data/research-map.json';data=json.loads(mp.read_text());node=next(n for n in data['nodes'] if n['id']=='fingerprint-catalogue');target='results/fork_relative_source_kernel_20261029/POST_REBASE_FOLD.json'
    if target not in {e['path'] for e in node['evidence']}:node['evidence'].append(dict(path=target,label='Step260 publication rebase:8 arriving handoffs,13 rows,updated247 retained'))
    mp.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
    for e in arrival['entries']:assert e['integrated_text'] in t and not(ROOT/e['path']).exists()
    save('PUBLICATION.json',dict(status='REBASE_INTEGRATED',handoff_versions=versions,distinct_steps=distinct,new_rows=nrows,initial_science_commit='a16e5fe5',updated247_preserved=True,step256_output_content_not_accessed=True,arrival_editorial_code=pin(Path(__file__)),scientific_freezes_unchanged=True))
    clock('Stage5 publication-arrival editorial checkpoint')
if __name__=='__main__':main()
