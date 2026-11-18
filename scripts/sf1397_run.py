"""SPARSE83 practice stages and independently checked puzzle receipts."""
import ast
from contextlib import closing
import ctypes
from datetime import datetime, timezone
import difflib
import hashlib
from itertools import permutations
import json
import os
from pathlib import Path
import random
import re
import select
import signal
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
REPLAY = os.environ.get("SF1397_REPLAY")
if REPLAY and not re.fullmatch(r"[A-Za-z0-9_-]+", REPLAY):
    raise ValueError("invalid SF1397_REPLAY tag")
WORK = ROOT/"generated/sf1397"
BULK = WORK/"replays"/REPLAY if REPLAY else WORK
FREQ = ROOT/"generated/fq1395"
RECEIPTS = BULK/"receipts" if REPLAY else ROOT/"results/sparse83_1397_20261118"
PRIOR = ROOT/"results/freq83_1395_20261118"
HIST = ROOT/"results/engladder_1378_20261117"
FAIR = ROOT/"results/fairgate_1386_20261117"
FLOOR = -2.46
TOTAL = 1027
HARD = 10800
STAGE0 = 2400
GRACE = 10
RESERVE = 60
RSS_CAP = 4 << 30


def read(path):
    return json.loads(path.read_text())


def save(name, record):
    path = RECEIPTS/(name+".json")
    tmp = BULK/"tmp"/path.name
    tmp.write_text(json.dumps(record, indent=2, sort_keys=True, allow_nan=False)+"\n")
    tmp.replace(path)


def utc():
    return datetime.now(timezone.utc).isoformat()


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def age():
    return awake()-read(RECEIPTS/"START.json")["start_awake"]


def log(event, **fields):
    with (RECEIPTS/"CLOCK.jsonl").open("a") as f:
        f.write(json.dumps(dict(utc=utc(), awake_seconds=age(), event=event, **fields))+"\n")


def clock(event, limit=HARD, reserve=0):
    elapsed = age()
    log(event, remaining_seconds=limit-elapsed, reserved_seconds=reserve)
    if elapsed+reserve>=limit:
        raise TimeoutError(f"{event}: {max(0, limit-elapsed):.2f}s remaining, {reserve}s required")


def checkpoint(name, **detail):
    save(name, dict(utc=utc(), awake_seconds=age(), **detail))
    log(name+"_checkpoint", status=detail.get("status"))


def pin(path):
    with path.open("rb") as f:
        sha = hashlib.file_digest(f, "sha256").hexdigest()
    return dict(path=str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path),
                bytes=path.stat().st_size, sha256=sha)


def verify_pin(path, record):
    actual = pin(path)
    assert all(actual[k]==record[k] for k in ("bytes", "sha256")), (actual, record)
    return actual


def setup():
    for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
                 "NUMEXPR_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
        os.environ[name]="1"
    os.environ.update(TMPDIR=str(BULK/"tmp"), TMP=str(BULK/"tmp"), TEMP=str(BULK/"tmp"),
                      XDG_CACHE_HOME=str(BULK/"cache"),
                      CLANG_MODULE_CACHE_PATH=str(BULK/"cache/clang"), PYTHONDONTWRITEBYTECODE="1")
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    # Only these pure functions are needed from the historical drivers.
    for file, names in (("tq1283_common.py", {"readers", "inverse", "defect", "legal", "encrypt", "decrypt"}),
                        ("mc1383_run.py", {"applyrule"})):
        path = ROOT/"scripts"/file
        defs = [n for n in ast.parse(path.read_text()).body
                if isinstance(n, ast.FunctionDef) and n.name in names]
        assert {n.name for n in defs} == names
        exec(compile(ast.Module(body=defs, type_ignores=[]), str(path), "exec"), globals())


def init_replay():
    assert REPLAY and not BULK.exists(), "choose an unused SF1397_REPLAY tag"
    WORK.mkdir(parents=True, exist_ok=True)
    (WORK/".gitignore").write_text("*\n")
    for directory in (BULK/"tmp", BULK/"cache", BULK/"inputs", BULK/"outputs", RECEIPTS):
        directory.mkdir(parents=True)
    save("START", dict(start_utc=utc(), start_awake=awake(), awake_cap=HARD,
                       stage0_awake_cap=STAGE0, workers=1, synthetic_only=True))


class ProcessUsage(ctypes.Structure):
    # Darwin rusage_info_v0 from sys/resource.h.
    _fields_ = [("uuid", ctypes.c_uint8*16)] + [(field, ctypes.c_uint64) for field in
        ("user", "system", "package_idle", "interrupts", "pageins", "wired", "resident",
         "physical", "start", "exit")]


def resident_bytes(pid):
    usage = ProcessUsage()
    proc_pid_rusage = ctypes.CDLL(None).proc_pid_rusage
    if proc_pid_rusage(pid, 0, ctypes.byref(usage)) == 0:
        return usage.resident
    return 0


def run_child(args, tag, cap, limit, memory_limit=True):
    clock("launch_"+tag, limit, cap+GRACE)
    start = awake()
    logfile = BULK/"tmp"/(tag+".log")
    with logfile.open("w") as f, subprocess.Popen(
            [str(arg) for arg in args], cwd=ROOT, stdout=f, stderr=subprocess.STDOUT) as child:
        log("child_started", tag=tag, pid=child.pid, cap_seconds=cap,
            resident_memory_cap_bytes=RSS_CAP if memory_limit else None)
        expired = memory_exceeded = False
        try:
            with closing(select.kqueue()) as queue:
                event = select.kevent(child.pid, filter=select.KQ_FILTER_PROC,
                                      flags=select.KQ_EV_ADD|select.KQ_EV_ONESHOT,
                                      fflags=select.KQ_NOTE_EXIT)
                try:
                    events = queue.control([event], 1, 0)
                    while not events:
                        remaining = cap+GRACE-(awake()-start)
                        expired = remaining <= 0
                        memory_exceeded = memory_limit and resident_bytes(child.pid) >= RSS_CAP
                        if expired or memory_exceeded:
                            break
                        events = queue.control([], 1, min(2, remaining))
                except ProcessLookupError:
                    expired = False
            if expired or memory_exceeded:
                try:
                    os.kill(child.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
            _, status, usage = os.wait4(child.pid, 0)
            child.returncode = os.waitstatus_to_exitcode(status)
        finally:
            if child.returncode is None:
                if child.poll() is None:
                    child.kill()
                child.wait()
            log("child_reaped", tag=tag, pid=child.pid, returncode=child.returncode)
    detail = dict(awake_seconds=awake()-start, returncode=child.returncode,
                  watchdog_timeout=expired, peak_rss_bytes=usage.ru_maxrss,
                  memory_exceeded=memory_exceeded)
    assert not memory_exceeded and (not memory_limit or usage.ru_maxrss <= RSS_CAP), detail
    if child.returncode and not expired:
        raise RuntimeError((tag, child.returncode, logfile.read_text()[-2000:]))
    return detail


def build():
    clock("before_build", STAGE0, 100)
    baseline = read(PRIOR/"BUILD.json")
    original = verify_pin(FREQ/"fq1395_decode.cpp", baseline["resized_source"])
    verify_pin(FREQ/"decode", baseline["resized"])
    verify_pin(ROOT/baseline["evaluation_dependency"]["path"], baseline["evaluation_dependency"])
    modern = ROOT/"scripts/sf1397_decode.cpp"
    header = ROOT/"scripts/sf1397_index.h"
    options = ["clang++", "-O3", "-std=c++17", "-Wno-deprecated-declarations", "-I", "scripts"]
    run_child([*options, modern, "-o", BULK/"decode"], "build_sparse", 60, STAGE0, memory_limit=False)
    source = Path(ROOT/original["path"]).read_text()
    dense = make_dense_audit(source)
    dense_path = BULK/"sf1397_dense_audit.cpp"
    dense_path.write_text(dense)
    run_child([*options, dense_path, "-o", BULK/"dense"], "build_dense", 60, STAGE0, memory_limit=False)
    diff = RECEIPTS/"FILTER.diff"
    diff.write_text("".join(difflib.unified_diff(source.splitlines(True),
                                               modern.read_text().splitlines(True),
                                               fromfile=original["path"], tofile=str(modern.relative_to(ROOT)), n=0))
                    +"".join(difflib.unified_diff([], header.read_text().splitlines(True),
                                                 fromfile="/dev/null", tofile=str(header.relative_to(ROOT)), n=0)))
    checkpoint("BUILD", status="PASS", baseline_source=original, baseline_binary=baseline["resized"],
               sparse_source=pin(modern), sparse_index=pin(header), sparse_binary=pin(BULK/"decode"),
               dense_audit_source=pin(dense_path), dense_audit_binary=pin(BULK/"dense"),
               source_diff=pin(diff), flags=options,
               compiler=subprocess.check_output(["clang++", "--version"], text=True).splitlines()[0])


def make_dense_audit(source):
    """1395's original dense filter. For BANK2, read the legal subset directly."""
    source = source.replace(" bool legalfilter(int p){", """ bool audit_bank=false;
 void read_audit_bank(const string& path){
  ifstream bank(path);int nn,aa;bank>>nn>>aa;
  if(!bank||nn!=n||aa!=a)throw runtime_error("bad audit bank");
  catalogue.resize(a);
  for(int x=0;x<a;++x){
   int count;bank>>count;
   for(int k=0;k<count;++k){
    vector<int> row(n);for(int&v:row)bank>>v;
    if constexpr(is_same_v<Row,PackedRow>){
     int changed[4],length=0;unsigned code=0;
     for(int r=0;r<n;++r)if(row[r]!=r){
      if(length==4)throw runtime_error("oversized audit row");
      changed[length]=r;code|=unsigned(r)<<(7*length++);
     }
     bool found=false;
     for(unsigned kind=0;kind<=5;++kind){
      PackedRow candidate{code|(kind<<28)};bool equal=true;
      for(int r=0;r<n;++r)equal&=candidate[r]==row[r];
      if(equal){catalogue[x].push_back(candidate);found=true;break;}
     }
     if(!found)throw runtime_error("unpacked audit row");
    }else catalogue[x].push_back(row);
   }
  }
  if(!bank)throw runtime_error("truncated audit bank");
 }
 void audit_rows(){
  ofstream f(out+".rows");
  for(int x=0;x<a;++x){
   for(const auto&row:catalogue[x]){
    bool keep=true;
    for(int r=0;r<n;++r)keep&=bool(d[ix(x,r)]&(Mask(1)<<((row[r]+1)%n)));
    if(keep){
     for(int r=0;r<n;++r){if(r)f<<' ';f<<row[r];}
     f<<'\\n';
    }
   }
   f<<'\\n';
  }
 }
 bool legalfilter(int p){""")
    old = "rootdomains.push_back(d[ix(p,r)]);"
    source = source.replace(old, old+'\n   if(rootok)audit_rows();status=rootok?"ROOT_COMPLETE":"UNSAT";output();return;')
    source = source.replace("3*x:n*x/a;makecatalogue();", "3*x:n*x/a;if(!audit_bank)makecatalogue();")
    source = source.replace("if(in>>bankpath)allowlist(bankpath);",
                            "if(in>>bankpath){if(audit_bank)read_audit_bank(bankpath);else allowlist(bankpath);}")
    source = source.replace("s.out=argv[2];", 's.out=argv[2];s.audit_bank=argc==4&&string(argv[3])=="audit-bank";')
    return source


def bindings():
    frozen = read(PRIOR/"FREEZE.json")
    fair = read(FAIR/"GATE_FREEZE.json")
    table_pins = {Path(r["path"]).name:r for r in fair["tables"]}
    for name, row in frozen["corpus_tables"].items():
        assert row["sha256"]==table_pins[name]["sha256"]
    tables = {name:verify_pin(BULK/"tables"/name, row)
              for name,row in frozen["corpus_tables"].items()}
    pins = {}
    deck = read(ROOT/"results/deck83_1366_20261117/STAGE0.json")
    for case in deck["plants"]:
        lang = case["language"]
        for name, field in ((lang+"75", "input"), (lang+"_answer", "answer")):
            pins[name] = verify_pin(FREQ/"inputs"/(name+".json"), case[field])
    pins["null75"] = verify_pin(FREQ/"inputs/null75.json", deck["null"]["input"])
    freeze1378 = read(HIST/"STAGE3_FREEZE.json")
    assert freeze1378["mode"] == "frequent" and freeze1378["frontier_width"]==20000
    assert freeze1378["frontier_bytes"]==256<<20
    rule = verify_pin(ROOT/fair["rule"]["path"], fair["rule"])
    checkpoint("FREEZE", status="PASS", model="L1249", cards=83, names="unknown",
               readers=readers(83,27), lengths=frozen["lengths"], mode="frequent",
               frontier_width=20000, frontier_bytes=256<<20, child_memory_cap_bytes=RSS_CAP,
               tables=tables, inputs=pins, rule=rule, readability_floor=FLOOR,
               budgets=dict(replay=300, pilot=1200, full=[600,1800], partial=2400),
               teacher_rows_in_solver=False, exposed_practice=True, fresh_gate=False)
    return tables


def retarget(tag, tables, cap):
    manifest = read(PRIOR/"BULK_MANIFEST.json")["files"]
    path = FREQ/"inputs"/(tag+".txt")
    frozen = next(r for r in manifest if r["path"]==str(path.relative_to(ROOT)))
    verify_pin(path, frozen)
    lines = path.read_text().splitlines()
    header = lines[0].split()
    header[3] = str(cap)
    lines[0] = " ".join(header)
    for i,line in enumerate(lines):
        base = Path(line).name
        if base in tables:
            lines[i] = str(ROOT/tables[base]["path"])
    inp = BULK/"inputs"/(tag+"_"+str(cap)+".txt")
    inp.write_text("\n".join(lines)+"\n")
    return inp


def serialize(packet, tag, cap, tables, key=None, bank=None):
    n, a = packet["n"], packet["a"]
    ids = {():0}
    edges, obs = [], []
    for crib, cipher in zip(packet["crib"], packet["ciphertext"]):
        prefix = ()
        known = next((i for i,x in enumerate(crib) if x is None), len(crib))
        assert all(x is None for x in crib[known:])
        for i in range(known):
            x = crib[i]
            obs.append((ids[prefix], packet["readers"][x], cipher[i]))
            if i+1<known:
                following = prefix+(x,)
                if following not in ids:
                    ids[following] = len(ids)
                    edges.append((ids[prefix], ids[following], x))
                prefix = following
    supplied = key or dict(q=[-1]*n, T=[[-1]*n]*a)
    lines = [[n,a,4,cap,int(key is not None),1350,0], supplied["q"], *supplied["T"],
             [len(ids),len(edges),len(obs)], *edges, *obs, [0], [len(packet["ciphertext"])]]
    for crib,cipher in zip(packet["crib"], packet["ciphertext"]):
        lines.append([len(cipher),*cipher,*(-1 if x is None else x for x in crib)])
    lang = packet["language"]
    options = [ROOT/tables[f"lm_{lang}.bin"]["path"], 0, bank or "-",
               ROOT/tables[f"S_{lang}.bin"]["path"], 20000, "- 0 frequent"]
    path = BULK/"inputs"/(tag+".txt")
    path.write_text("\n".join(" ".join(map(str,row)) for row in lines)
                    +"\n"+"\n".join(map(str,options))+"\n")
    return path


def lines(path):
    if path.is_file():
        with path.open() as f:
            for line in f:
                yield json.loads(line)


def native(tag, inp, cap, limit=HARD-RESERVE, mode=None, dense=False):
    out = BULK/"outputs"/(tag+".json")
    assert not out.exists(), out.name
    args = [BULK/("dense" if dense else "decode"), inp, out]
    if mode:
        args.append(mode)
    child = run_child(args, tag, cap, limit)
    raw = read(out) if out.is_file() else {}
    metrics = {k:v for k,v in raw.items() if not isinstance(v,list)}
    files = [pin(inp)]+[pin(p) for p in sorted(out.parent.glob(out.name+"*")) if p.is_file()]
    root = Path(str(out)+".root.json")
    receipt = dict(status=metrics.get("status", "WATCHDOG_CAPPED"), native=metrics,
                   child=child, files=files, root=read(root) if root.is_file() else None,
                   cap_seconds=cap)
    if child["watchdog_timeout"]:
        receipt["status"] = "WATCHDOG_CAPPED"
    elapsed = metrics.get("elapsed_seconds", child["awake_seconds"])
    receipt["nodes_per_second"] = metrics.get("nodes",0)/elapsed if elapsed else 0
    save("SEAL_"+tag, receipt)
    print(json.dumps(dict(tag=tag, status=receipt["status"], seconds=elapsed,
                          nodes=metrics.get("nodes"), root_seconds=metrics.get("root_seconds"),
                          certificates=metrics.get("distinct_texts"))), flush=True)
    return receipt, out


def load_packet(tag):
    lang = tag[:2]
    packet = read(FREQ/"inputs"/(("null75" if tag.startswith("null") else lang+"75")+".json"))
    if "100" in tag:
        packet["crib"] = read(FREQ/"inputs"/(lang+"_answer.json"))["plaintext"]
    elif "round" in tag:
        packet["crib"] = [[None]*len(row) for row in packet["ciphertext"]]
    return packet


def physical(packet, key, text):
    n, a = packet["n"],packet["a"]
    assert legal(key,n,a) and list(map(len,text))==list(map(len,packet["ciphertext"]))
    assert encrypt(text,key,n,a)==packet["ciphertext"]
    assert decrypt(packet["ciphertext"],key,n,a)==text
    assert all(g is None or g==x for crib,msg in zip(packet["crib"],text) for g,x in zip(crib,msg))


def score(text, packet, table, order):
    import numpy as np
    model = np.memmap(ROOT/table["path"], dtype="<f8", mode="r")
    total = count = 0
    for body,crib in zip(text,packet["crib"]):
        for t,g in enumerate(crib):
            if g is not None:
                continue
            width = min(order,t+1)
            offset = sum(27**k for k in range(1,width))
            code = 0
            for x in body[t-width+1:t+1]:
                code = 27*code+x
            total += float(model[offset+code])
            count += 1
    return total/max(1,count)


def grade(tag, receipt, out, tables, partial=False):
    for file in receipt["files"]:
        verify_pin(ROOT/file["path"], file)
    packet = load_packet(tag)
    truth = None if tag.startswith("null") else read(FREQ/"inputs"/(tag[:2]+"_answer.json"))
    if truth:
        physical(packet,truth["key"],truth["plaintext"])
    metas = {row["rank"]:row for row in lines(Path(str(out)+".certificates.jsonl"))}
    comparisons, texts = [], []
    lang = packet["language"]
    for row in lines(Path(str(out)+".texts.jsonl")):
        witness = row["witness"]
        text = witness["plaintext"]
        physical(packet,dict(q=witness["q"],T=witness["T"]),text)
        blob = bytes(sum(text,[]))
        digest = hashlib.sha256(blob).hexdigest()
        meta = metas[row["rank"]]
        assert digest==meta["text_sha256"]
        s5 = score(text,packet,tables[f"S_{lang}.bin"],5)
        old4 = score(text,packet,tables[f"lm_{lang}.bin"],4)
        assert abs(s5-meta["S"])<1e-10 and abs(old4-meta["old4"])<1e-10
        differences = None if truth is None else [[b+1,t+1] for b,(msg,ref) in
                       enumerate(zip(text,truth["plaintext"])) for t,(x,y) in enumerate(zip(msg,ref)) if x!=y]
        texts.append(list(blob))
        comparisons.append(dict(rank=row["rank"],S=s5,old4=old4,differences=differences,
                                correct=TOTAL-len(differences) if truth else None,
                                all_nine_exact=True,text_sha256=digest))
    assert len(metas)==receipt["native"].get("distinct_texts",0)
    assert len(comparisons)==min(1000,len(metas))
    best = max(comparisons,key=lambda row:(row["correct"],row["S"])) if truth and comparisons else None
    selected = None
    if partial and texts:
        import numpy as np
        index = applyrule("R2",np.asarray(texts,dtype=np.uint8),
                          [r["S"] for r in comparisons],[r["old4"] for r in comparisons])
        if index is not None:
            selected = comparisons[index]
    readable = sum(row["old4"]>=FLOOR for row in metas.values()) if partial else None
    result = dict(status=receipt["status"], cap_seconds=receipt["cap_seconds"],
                  native=receipt["native"], child=receipt["child"], best=best,
                  distinct_certificates=len(metas), verified_witnesses=len(comparisons),
                  known=sum(g is not None for row in packet["crib"] for g in row),
                  nodes_per_second=receipt["nodes_per_second"],
                  peak_rss_bytes=max(receipt["child"]["peak_rss_bytes"],receipt["native"].get("peak_rss_bytes",0)),
                  root_rows=receipt["root"]["rows"] if receipt["root"] else None,
                  at_readability_floor=readable, null_clean=readable==0 if truth is None else None,
                  r2_selected=selected, r2_verdict=("return" if selected else "abstain") if partial else None,
                  pass_rule=bool(best and best["correct"]>=(1007 if partial else TOTAL)),
                  equivalence_proof="independently legal planted and recovered keys emit identical ciphertext" if best else None)
    save("GRADE_"+tag,result)
    return result


def branch_replay(tables):
    # Step 1395 already verified these 6,951 records against 1378. Use only
    # that sealed fixed prefix from the allowed input directory.
    record = read(PRIOR/"REPLAY29.json")
    expected = record["branch_records"]
    historical = FREQ/"outputs/replay29.json.expansions.jsonl"
    assert pin(historical)["sha256"]==record["branch_prefix_sha256"]
    inp = retarget("replay29",tables,300)
    receipt,out = native("replay29",inp,300,STAGE0)
    compared = 0
    digest = hashlib.sha256()
    with Path(str(out)+".expansions.jsonl").open("rb") as new, historical.open("rb") as old:
        for reference in old:
            observed = new.readline()
            if not observed:
                break
            compared += 1
            if observed!=reference:
                save("REPLAY_MISMATCH",dict(record=compared,new=observed.decode(),historical=reference.decode()))
                raise AssertionError(f"branch record {compared} differs")
            digest.update(observed)
    assert compared==expected, (compared,expected)
    assert receipt["status"]=="CAPPED"
    detail = dict(status="PASS", fixed_prefix_records=compared, prefix_sha256=digest.hexdigest(),
                  current_nodes=receipt["native"]["nodes"], nodes_per_second=receipt["nodes_per_second"],
                  nodes_per_second_1395=record["nodes_per_second"],
                  nodes_per_second_1378=record["historical_nodes_per_second"],
                  historical_prefix=pin(historical), history_receipt=pin(PRIOR/"REPLAY29.json"))
    checkpoint("REPLAY29",**detail)
    return detail


def row_sets(path, a):
    groups = [set()]
    for line in Path(str(path)+".rows").read_text().splitlines():
        if line:
            groups[-1].add(tuple(map(int,line.split())))
        else:
            groups.append(set())
    assert len(groups)==a+1 and not groups[-1]
    return groups[:-1]


def root_pair(tag, inp, a, bank=False):
    sparse, sout = native(tag+"_sparse", inp, 180, STAGE0, "root-rows")
    dense, dout = native(tag+"_dense", inp, 180, STAGE0, "audit-bank" if bank else None, dense=True)
    assert sparse["status"]==dense["status"]=="ROOT_COMPLETE"
    srows, drows = row_sets(sout,a),row_sets(dout,a)
    if srows!=drows or read(sout)["root_domains"]!=read(dout)["root_domains"]:
        save("ROOT_MISMATCH",dict(tag=tag, sparse_rows=list(map(len,srows)), dense_rows=list(map(len,drows)),
                                 first_different_letter=next((i for i,(x,y) in enumerate(zip(srows,drows)) if x!=y),None)))
        raise AssertionError(f"{tag}: dense and sparse root states differ")
    return srows, dict(root_domains_equal=True, row_sets_equal=True, rows=list(map(len,srows)),
                      sparse_seconds=sparse["native"]["root_seconds"],
                      dense_seconds=dense["native"]["root_seconds"])


def toy(tables):
    n,a = 7,2
    ident = list(range(n))
    key = dict(q=[2,4,0,6,1,3,5],T=[ident,[0,2,5,3,4,1,6]])
    rng = random.Random(1397007)
    truth = [[rng.randrange(a) for _ in range(30)] for _ in range(4)]
    cipher = encrypt(truth,key,n,a)
    packet = dict(n=n,a=a,readers=readers(n,a),language="en",crib=truth,ciphertext=cipher)
    assert legal(key,n,a)
    oracle = [{tuple(ident)},set()]
    legal_rows = 0
    for row in permutations(range(n)):
        test = dict(q=key["q"],T=[ident,row])
        if legal(test,n,a):
            legal_rows += 1
            if encrypt(truth,test,n,a)==cipher:
                oracle[1].add(row)
    inp = serialize(packet,"toy",180,tables,dict(q=key["q"],T=[[-1]*n]*a))
    rows,detail = root_pair("toy",inp,a)
    assert rows==oracle, (list(map(len,rows)),list(map(len,oracle)))
    detail.update(brute_force_equal=True, enumerated=5040, legal_move_rows=legal_rows, cards=n)
    checkpoint("TOY", status="PASS", **detail)
    return detail


def restricted(tables):
    tag = "restricted83"
    packet = load_packet("en100")
    answer = read(FREQ/"inputs/en_answer.json")
    n,a = packet["n"],packet["a"]
    planted = answer["key"]["T"]
    rng = random.Random(1397083)
    banks = [{tuple(row)} for row in planted]
    for x in range(1,a):
        while len(banks[x])<65:
            u,v,w,z = rng.sample(range(n),4)
            row = list(range(n))
            if rng.randrange(2):
                row[u],row[v],row[w] = v,w,u
            else:
                row[u],row[v],row[w],row[z] = v,u,z,w
            if all((row[r]+1)%n!=packet["readers"][x] for r in packet["readers"]):
                banks[x].add(tuple(row))
    bank = BULK/"inputs"/(tag+".bank")
    with bank.open("w") as f:
        print(n,a,file=f)
        for rows in banks:
            print(len(rows),file=f)
            for row in sorted(rows):
                print(*row,file=f)
    inp = serialize(packet,tag,180,tables,bank=bank)
    rows,detail = root_pair(tag,inp,a,bank=True)
    assert all(tuple(row) in survivors for row,survivors in zip(planted,rows))
    detail.update(cards=n,initial_rows=list(map(len,banks)),planted_rows_retained=a,bank=pin(bank))
    checkpoint("RESTRICTED83",status="PASS",**detail)
    return detail


def roundtrips(tables):
    summaries = {}
    for lang in ("en","fi"):
        tag = lang+"_round"
        inp = retarget(tag,tables,300)
        seal,out = native(tag,inp,300,STAGE0)
        summary = grade(tag,seal,out,tables)
        assert summary["pass_rule"]
        summaries[lang] = summary
    return summaries


def stage0():
    clock("before_stage0_validation", STAGE0)
    tables = bindings()
    a = toy(tables)
    b = branch_replay(tables)
    c = restricted(tables)
    d = roundtrips(tables)
    checkpoint("STAGE0",status="PASS",toy=a,replay=b,restricted=c,roundtrips=d)


def stage1(tables):
    clock("before_stage1", reserve=1200+GRACE+RESERVE)
    tag = "en100_root"
    seal,out = native(tag,retarget("en100",tables,1200),1200,mode="root")
    root = seal["root"]
    assert root is not None, "missing native root checkpoint"
    domains = read(out)["root_domains"]
    key = read(FREQ/"inputs/en_answer.json")["key"]
    physical(load_packet(tag),key,load_packet(tag)["crib"])
    check = [all(domains[x*83+r] & (1<<((row[r]+1)%83))
                 for r in range(83)) for x,row in enumerate(key["T"])] if len(domains)>=27*83 else []
    if not check or not all(check):
        checkpoint("STAGE1",status="FAIL",planted_rows_survived=check,root=root)
        raise AssertionError("planted row excluded, or root domains unavailable")
    if not root["complete"]:
        # A native 1,200s cap with propagation still pending establishes
        # a lower bound without guessing at unobserved propagation passes.
        projection = seal["native"]["root_seconds"]
        checkpoint("STAGE1",status="CAPPED_IN_ROOT",root=root,planted_rows_survived=check,
                   root_time_is_greater_than_seconds=projection)
        return False
    assert root["consistent"]
    checkpoint("STAGE1",status="PASS",root=root,planted_rows_survived=check,
               total_root_seconds=seal["native"]["root_seconds"],
               peak_rss_bytes=seal["child"]["peak_rss_bytes"])
    return True


def attempt(tag, cap, tables, partial=False):
    inp = serialize(load_packet(tag),tag,cap,tables) if partial else retarget(tag[:2]+"100",tables,cap)
    seal,out = native(tag,inp,cap)
    return grade(tag,seal,out,tables,partial=partial)


def stage2(tables):
    clock("before_stage2",reserve=2*(600+GRACE)+RESERVE)
    initial, retries = {}, {}
    for lang in ("en","fi"):
        initial[lang] = attempt(lang+"100_600",600,tables)
    for lang in ("en","fi"):
        if initial[lang]["native"].get("root_complete") and not initial[lang]["pass_rule"]:
            retries[lang] = attempt(lang+"100_1800",1800,tables)
    qualified = [lang for lang in initial if initial[lang]["pass_rule"] or retries.get(lang,{}).get("pass_rule")]
    checkpoint("STAGE2",status="CERTIFIED" if qualified else "NO_CERTIFICATES",
               initial=initial, retries=retries, qualified_languages=qualified)
    return qualified


def stage3(tables, languages):
    clock("before_stage3",reserve=RESERVE)
    remaining = HARD-RESERVE-age()
    tags = [lang+"75" for lang in languages]+["null75"]
    skipped = {}
    if len(tags)*(2400+GRACE)>remaining and "fi75" in tags and "en75" in tags:
        tags.remove("fi75")
        skipped["fi75"] = "remaining awake time reserved for the English and matched null runs"
    outcomes = {}
    for tag in tags:
        try:
            clock("before_"+tag,reserve=2400+GRACE+RESERVE)
        except TimeoutError as error:
            skipped[tag] = str(error)
            continue
        outcomes[tag] = attempt(tag,2400,tables,partial=True)
    both = all(outcomes.get(tag,{}).get("pass_rule") for tag in ("en75","fi75"))
    clean = outcomes.get("null75",{}).get("null_clean",False)
    checkpoint("STAGE3",status="BILINGUAL_PASS" if both and clean else "PARTIAL_RUNG",
               outcomes=outcomes, skipped=skipped, qualified_languages=languages)
    if both and clean:
        checkpoint("HANDOFF",status="RECOMMEND_FRESH_SEALED_83_CARD_GATE",known_percent=75,
                   case_budget_seconds=2400,correct_minimum=1007,required_successes=3,total_plants=4,
                   matched_null=True, exact_reencryption=True, residual_equivalence=True,
                   no_long_job=True, eye_run_authorized=False)


def stages():
    assert read(RECEIPTS/"STAGE0.json")["status"]=="PASS"
    tables = read(RECEIPTS/"FREEZE.json")["tables"]
    if stage1(tables):
        qualified = stage2(tables)
        if qualified:
            stage3(tables,qualified)
            return
        reason = "neither full-text language certified"
    else:
        reason = "pilot exceeded the native root time budget"
        checkpoint("STAGE2",status="SKIPPED_RULE",reason=reason)
    checkpoint("STAGE3",status="SKIPPED_RULE",reason=reason)


def main():
    setup()
    commands = {"init":init_replay, "build":build, "validate":stage0, "stages":stages}
    try:
        commands[sys.argv[1]]()
    except Exception as error:
        checkpoint("STOP",status="STOPPED",error=type(error).__name__,detail=str(error))
        raise


if __name__ == "__main__":
    main()
