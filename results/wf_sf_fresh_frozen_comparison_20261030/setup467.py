"""Reconstitute pinned read-only producer and shared scaffolding into owned storage."""
import hashlib,json,pathlib,shutil
here=pathlib.Path(__file__).resolve().parent
root=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2')
for entry in json.loads((here/'VENDOR_PINS.json').read_text()):
 src=pathlib.Path(entry['path']);data=src.read_bytes()
 assert len(data)==entry['bytes'] and hashlib.sha256(data).hexdigest()==entry['sha256']
 dst=here/'generated/vendor'/src.relative_to(root);dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
