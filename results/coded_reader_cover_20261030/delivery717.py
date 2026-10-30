"""Administrative preservation only after the binding third-crash stop."""
from common717 import *
def main():
    clock('binding_stop_delivery_before',delivery=True)
    g=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and '__pycache__' not in p.parts]
    save('GENERATED_MANIFEST.json',dict(files=g,scope='Own717 generated outputs, including705 replay and source audit, prime toy keys, failed raw-loader source, and incomplete physical output. No717 pilot or main rows exist. Hashes are preservation, not a scientific recount.'))
    save('DELIVERY_STATUS.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),verdict='FAILED_CONTROL',research_stopped=True,helpers_remaining=0,allowed_after_stop='Documentation,preservation manifests,staged artifact budget,git commit/push',shared_files_modified=False,other_pending_files_modified=False,owner_gate_changed=False,source_rescale=False,raw_file_reread=False))
    clock('delivery_documentation_checkpoint',delivery=True)
if __name__=='__main__':main()
