"""Recreate only the manifest-named public books, factory closure and fixtures."""
import hashlib,itertools,json,pathlib,shutil
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';lane=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle');base=lane/'results/repeat_map_delay_tension_20261030';src=base/'reused611';dst=G/'deps'
files=['constructions599.cjs','machines599.cjs','vendor/results/lf4_k0_fresh_replication_20261030/encoders.cjs','vendor/results/marathon31_delayed_commit_20261030/block_null.cjs','vendor/results/marathon31_delayed_commit_20261030/encoders.cjs','vendor/results/marathon31_delayed_commit_20261030/core.cjs','vendor/results/marathon31_delayed_commit_20261030/detector.cjs','vendor/results/fingerprint_catalogue_20261029/PROTOCOL.json']
for f in files:
    a=src/f;b=dst/f;b.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(a,b)
protocol=json.loads((src/files[-1]).read_text())
for entry in protocol['source']['books']:
    a=base/'generated/public'/entry['path'];b=G/'public'/entry['path'];b.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(a,b);assert hashlib.sha256(b.read_bytes()).hexdigest()==entry['sha256']
with (base/'generated/main/packets.jsonl').open() as f,(G/'replay661.jsonl').open('w') as o:
    for line in itertools.islice(f,80):o.write(line)
