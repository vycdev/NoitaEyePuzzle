"""Verify inspection files and regenerate supplemental null winners."""
from audit import *
from trial import TMP,shuffle,decrypt,render,ARMS


def main():
    trial = json.loads((OUT/"trial.json").read_text())
    audit = json.loads((OUT/"audit.json").read_text())
    lines = (TMP/"read.txt").read_text().splitlines()
    assert len(lines)==960
    seen = set()
    for j in range(0,len(lines),10):
        o,b,s = lines[j].split()
        row = trial["actual"][o][2*int(b)+int(s)]
        x = "\n".join(lines[j+1:j+10])
        assert hashlib.sha256(x.encode()).hexdigest()==row["sha256"]
        seen.add(row["sha256"])
    assert len(seen)==96
    wires = inputs()
    inspected = {}
    for tag in ["N1","prefix"]:
        for col in [0,1]:
            nums = [x[col] for x in audit["nulls"][tag]]
            i = nums.index(max(nums))+1
            r = rng(tag,i)
            h = 0 if tag=="N1" else 23
            packet = []
            for w in wires:
                while True:
                    z = w[h:]
                    r.shuffle(z)
                    if legal(w[:h]+z):
                        packet.append(w[:h]+z)
                        break
            for b,s in ARMS:
                rows = [decrypt(w,"ABCD",b,s) for w in packet]
                if runs(rows,not col)==max(nums):
                    output = "\n".join(map(render,rows))+"\n"
                    if tag=="N1" and col==0:
                        assert output==(TMP/"null.txt").read_text()
                    if output not in inspected:
                        print(tag,col,i,b,s,max(nums))
                        print(output)
                    inspected[output]=(tag,col,i,b,s,max(nums))
                    break
            else:
                raise AssertionError
    manifest = {}
    for name in ["read.txt","null.txt"]:
        data = (TMP/name).read_bytes()
        manifest[name] = dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
    (OUT/"inspection.json").write_text(json.dumps(manifest,indent=1)+"\n")


if __name__=="__main__":
    main()
