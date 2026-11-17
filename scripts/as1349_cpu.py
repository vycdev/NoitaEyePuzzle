"""Step 1349: resumable, CPU-only museum interview speech transcription.

Only the allowlisted public interview and archived community translation are inputs.
Run from the repository root with generated/as1349/env/bin/python.
"""
import os
for _k in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "MKL_NUM_THREADS",
           "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "2" if _k == "OMP_NUM_THREADS" else "1"
os.environ["HF_HUB_DISABLE_XET"] = "1"
os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
os.environ["TOKENIZERS_PARALLELISM"] = "false"
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"

import argparse
import datetime as dt
import hashlib
import importlib.metadata
import json
from pathlib import Path
import shutil
import time
import urllib.request

B = Path("generated/as1349")
R = Path("results/outside_asr_cpu_1349_20261117")
AUDIO = Path("generated/oa1347/audio.webm")
START = dt.datetime(2026, 11, 17, 0, 35, 15, tzinfo=dt.timezone.utc).timestamp()
MODELS = {"small": "Systran/faster-whisper-small", "large-v3": "Systran/faster-whisper-large-v3",
          "large-v3-turbo": "dropbox-dash/faster-whisper-large-v3-turbo"}
SETTINGS = dict(language="fi", beam_size=1, temperature=0,
                condition_on_previous_text=False, vad_filter=True,
                vad_parameters=dict(min_silence_duration_ms=500, speech_pad_ms=400))

def write(p, obj):
    p.parent.mkdir(parents=True, exist_ok=True)
    temp_dir=B/'tmp'
    temp_dir.mkdir(parents=True,exist_ok=True)
    tmp = temp_dir / (hashlib.sha256(str(p).encode()).hexdigest()+'.json.tmp')
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n")
    tmp.replace(p)

def checkpoint(stage, **extra):
    (B / "worker.pid").write_text(str(os.getpid()))
    now = time.time()
    row = dict(stage=stage, utc=dt.datetime.now(dt.timezone.utc).isoformat(),
               monotonic=time.monotonic(), elapsed_seconds=now-START,
               free_bytes=shutil.disk_usage(B).free, **extra)
    with (R / "checkpoints.jsonl").open("a") as f:
        f.write(json.dumps(row) + "\n")
    print(json.dumps(row), flush=True)
    if row["free_bytes"] < 6 * 1024**3:
        raise RuntimeError("6 GiB free disk floor reached")
    return row

def digest(p):
    h = hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda: f.read(1024*1024), b""):
            h.update(b)
    return dict(path=str(p), bytes=p.stat().st_size, sha256=h.hexdigest())

def download(name):
    dest = B / "models" / name
    if (dest / "receipt.json").exists():
        return
    checkpoint("model_download_start", model=name)
    with urllib.request.urlopen("https://huggingface.co/api/models/" + MODELS[name], timeout=60) as r:
        meta = json.load(r)
    dest.mkdir(parents=True, exist_ok=True)
    files = []
    for item in meta["siblings"]:
        fn = item["rfilename"]
        if fn in ("config.json", "preprocessor_config.json", "model.bin", "tokenizer.json", "vocabulary.json", "vocabulary.txt"):
            url = "https://huggingface.co/" + MODELS[name] + "/resolve/" + meta["sha"] + "/" + fn
            target = dest / fn
            if not target.exists():
                with urllib.request.urlopen(url, timeout=120) as r, target.with_suffix(target.suffix + ".part").open("wb") as f:
                    shutil.copyfileobj(r, f, length=1024*1024)
                target.with_suffix(target.suffix + ".part").replace(target)
            files.append(dict(url=url, **digest(target)))
            checkpoint("model_file", model=name, file=fn, bytes=target.stat().st_size)
    receipt = dict(model=MODELS[name], revision=meta["sha"], files=files, anonymous=True)
    write(dest / "receipt.json", receipt)
    write(R / ("model_" + name + ".json"), receipt)
    checkpoint("model_download_done", model=name)

def prepare():
    checkpoint("stage0_prepare_start")
    row = digest(AUDIO)
    assert row["bytes"] == 77793956
    assert row["sha256"] == "b73bf91a67b7091246b3ff68b0639345565758309752de82c19281152358c9a5"
    ref = Path("generated/oc1342/cache/museum_translation.json")
    rr = digest(ref)
    assert rr["sha256"] == "57fa4eea1d8675b25b2a97348fd04ad974d4f372d9de194ae79de29377ac3867"
    write(R / "input_pins.json", dict(audio=row, reference=rr, eye_inputs=[]))
    import av
    import numpy as np
    if not (B / "audio.npy").exists():
        buf = []
        resampler = av.AudioResampler(format="s16", layout="mono", rate=16000)
        with av.open(str(AUDIO)) as c:
            stream = c.streams.audio[0]
            stream.codec_context.thread_count = 1
            for frame in c.decode(stream):
                for out in resampler.resample(frame):
                    buf.append(out.to_ndarray().reshape(-1))
            for out in resampler.resample(None):
                buf.append(out.to_ndarray().reshape(-1))
        samples = np.concatenate(buf).astype(np.float32) / 32768
        np.save(B / "audio.npy", samples)
        write(R / "audio_decode.json", dict(samples=len(samples), sample_rate=16000,
              duration_seconds=len(samples)/16000, decoder="PyAV", decode_threads=1))
    versions = {x: importlib.metadata.version(x) for x in
                ("faster-whisper", "ctranslate2", "av", "onnxruntime", "numpy", "tokenizers")}
    write(R / "backend.json", dict(versions=versions, device="cpu", compute_type="int8",
          cpu_threads=2, num_workers=1, settings=SETTINGS, environment=str(B/"env")))
    download("small")
    checkpoint("stage0_prepare_done")

def load(name):
    from faster_whisper import WhisperModel
    return WhisperModel(str(B / "models" / name), device="cpu", compute_type="int8",
                        cpu_threads=2, num_workers=1, local_files_only=True)

def run(model, name, start, end, task, label):
    import numpy as np
    output = B / "transcripts" / (label + ".json")
    if output.exists():
        return json.loads(output.read_text())
    checkpoint("transcribe_start", label=label, model=name, start=start, end=end, task=task)
    audio = np.load(B / "audio.npy", mmap_mode="r")[round(start*16000):round(end*16000)]
    t = time.monotonic()
    segments, info = model.transcribe(audio, task=task, **SETTINGS)
    rows = []
    for s in segments:
        rows.append(dict(start=start+s.start, end=start+s.end, text=s.text.strip(),
                         avg_logprob=s.avg_logprob, no_speech_prob=s.no_speech_prob,
                         compression_ratio=s.compression_ratio))
        print(json.dumps(dict(label=label, progress_audio_end=start+s.end,
                              text=s.text.strip()), ensure_ascii=False), flush=True)
    elapsed = time.monotonic()-t
    row = dict(label=label, model=name, start=start, end=end, task=task,
               seconds=elapsed, real_time_factor=elapsed/(end-start), language=info.language,
               language_probability=info.language_probability,
               duration_after_vad=info.duration_after_vad, settings=SETTINGS, segments=rows)
    write(output, row)
    checkpoint("transcribe_done", label=label, model=name, seconds=elapsed,
               real_time_factor=row["real_time_factor"], segments=len(rows))
    return row

def main():
    p = argparse.ArgumentParser()
    p.add_argument("command", choices=["prepare", "download", "run", "main"])
    p.add_argument("--model", default="small", choices=list(MODELS))
    p.add_argument("--start", type=float, default=0)
    p.add_argument("--end", type=float, default=60)
    p.add_argument("--task", default="transcribe", choices=["transcribe", "translate"])
    p.add_argument("--label", default="correctness60")
    p.add_argument("--stop-utc", type=float, default=START+12600-2100)
    p.add_argument("--passes", nargs="+", choices=["transcribe", "translate"], default=["transcribe", "translate"])
    args = p.parse_args()
    if args.command == "prepare":
        prepare()
    elif args.command == "download":
        download(args.model)
    elif args.command == "run":
        model = load(args.model)
        row = run(model, args.model, args.start, args.end, args.task, args.label)
        print(json.dumps(row, ensure_ascii=False), flush=True)
    elif args.command == "main":
        checkpoint("stage2_start")
        model = load(args.model)
        manifest = dict(model=args.model, settings=SETTINGS, range=[1404,6963],
                        stop_utc=args.stop_utc, order="Finnish chronological first; English reverse chronological second, to prioritize speech coverage and spread bilingual coverage", chunks=[])
        if (R / "chunk_manifest.json").exists():
            manifest = json.loads((R / "chunk_manifest.json").read_text())
        chunks = {c['start']:c for c in manifest['chunks']}
        manifest['stop_utc']=args.stop_utc
        for task in args.passes:
            factors=[]
            starts=list(range(1404,6963,300))
            if task=='translate':
                starts.reverse()
            for start in starts:
                end = min(start+300, 6963)
                chunk=chunks.setdefault(start, dict(start=start,end=end))
                # Reserve the final 35 minutes. Do not begin a likely overrun.
                forecast=max(factors[-3:], default=1.2)*(end-start)*1.15
                if time.time()+forecast >= args.stop_utc:
                    break
                label = "main_%04d_%s" % (start, task)
                row = run(model, args.model, start, end, task, label)
                factors.append(row['real_time_factor'])
                chunk[task] = dict(path=str(B/"transcripts"/(label+".json")),
                                   seconds=row["seconds"], segments=len(row["segments"]))
                manifest['chunks']=list(sorted(chunks.values(),key=lambda c:c['start']))
                manifest['coverage_seconds']={k:sum(c['end']-c['start'] for c in chunks.values() if k in c) for k in ('transcribe','translate')}
                manifest['missing_starts']={k:[s for s in range(1404,6963,300) if k not in chunks.get(s,{})] for k in ('transcribe','translate')}
                write(R / "chunk_manifest.json", manifest)
                checkpoint("chunk_done", start=start, end=end, task=task, coverage_seconds=manifest['coverage_seconds'])
        manifest["complete"] = all(manifest.get('coverage_seconds',{}).get(k,0)==5559 for k in ('transcribe','translate'))
        write(R / "chunk_manifest.json", manifest)
        checkpoint("stage2_done", coverage_seconds=manifest.get("coverage_seconds",{}))

if __name__ == "__main__":
    main()
