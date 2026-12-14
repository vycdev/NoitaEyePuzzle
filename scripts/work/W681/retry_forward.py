"""Generate the complete retry transcript. Keep only the compact summary in git."""
import subprocess
from common import BULK, save, sha
from tables import seeds

if __name__ == '__main__':
    source = seeds().astype('<u4').tobytes()
    run = subprocess.run([BULK/'retry'],input=source,capture_output=True,check=True)
    total, maximum, seconds = run.stderr.split()
    assert len(run.stdout) == len(source)*60*2
    path = BULK/'retry.u32'
    path.write_bytes(run.stdout)
    result = dict(path=str(path),bytes=len(run.stdout),sha256=sha(run.stdout),
                  advances=int(total),max_per_row=int(maximum),seconds=float(seconds))
    save('forward.json',result)
    print(result)
