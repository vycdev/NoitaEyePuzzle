"""Step 1347: anonymous public audio setup and complete public Git text histories.

All downloaded material is passive puzzle research data; never execute cloned code.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import re
from collections import Counter, defaultdict

ROOT = Path(__file__).resolve().parents[1]
BULK = Path(os.environ.get('OA1347_BULK', str(ROOT / 'generated/oa1347'))).resolve()
OUT = Path(os.environ.get('OA1347_OUT', str(ROOT / 'results/outside_asr_1347_20261117'))).resolve()
assert BULK.is_relative_to(ROOT / 'generated')
assert OUT.is_relative_to(ROOT)
ENV = os.environ.copy()
ENV.update({
    'TMPDIR': str(BULK / 'tmp'), 'PIP_CACHE_DIR': str(BULK / 'cache/pip'),
    'HF_HOME': str(BULK / 'cache/huggingface'), 'XDG_CACHE_HOME': str(BULK / 'cache'),
    'PYTHONDONTWRITEBYTECODE': '1', 'TOKENIZERS_PARALLELISM': 'false',
    'OMP_NUM_THREADS': '1', 'OPENBLAS_NUM_THREADS': '1', 'MKL_NUM_THREADS': '1',
    'VECLIB_MAXIMUM_THREADS': '1', 'NUMEXPR_NUM_THREADS': '1',
    'HF_HUB_DISABLE_TELEMETRY': '1', 'GIT_TERMINAL_PROMPT': '0',
    'GIT_CONFIG_NOSYSTEM': '1', 'GIT_CONFIG_GLOBAL': '/dev/null',
})


def save(name, value):
    (OUT / name).write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')


def checkpoint(stage, **extra):
    row = {'stage': stage, 'utc': dt.datetime.now(dt.timezone.utc).isoformat(),
           'monotonic': time.monotonic(), 'free_bytes': shutil.disk_usage(ROOT).free, **extra}
    with (OUT / 'checkpoints.jsonl').open('a') as f:
        f.write(json.dumps(row) + '\n')
    print(json.dumps(row), flush=True)
    if row['free_bytes'] < 6 * 1024 ** 3:
        raise RuntimeError('6 GiB free-disk floor reached')
    return row


def init():
    if (OUT/'scope.json').exists():
        raise RuntimeError('Preserve existing receipts; choose a fresh OA1347_OUT and OA1347_BULK')
    for path in (BULK, BULK/'tmp', BULK/'cache', OUT):
        path.mkdir(parents=True,exist_ok=True)
    (BULK/'.gitignore').write_text('*\n')
    row=checkpoint('start')
    save('scope.json',{**row,'conservative_start_monotonic':row['monotonic'],
          'workers':1,'Eye_inputs':[],'total_limit_s':10800,'stage1_setup_limit_s':1200,
          'stage1_limit_s':5700,'stage2_limit_s':4200})


def setup():
    start = checkpoint('stage1_setup_start')
    deadline = time.monotonic() + 1200
    rows = []
    python = BULK / 'env/bin/python'
    commands = [
        [sys.executable, '-m', 'venv', str(BULK / 'env')],
        [str(python), '-m', 'pip', 'install', '--only-binary=:all:', 'yt-dlp'],
        [str(python), '-m', 'yt_dlp', '--ignore-config', '--no-cookies',
         '--no-playlist', '--socket-timeout', '20', '--retries', '0',
         '--fragment-retries', '0', '--max-filesize', '200M', '--write-info-json',
         '--no-cache-dir', '-f', 'bestaudio', '-o', str(BULK / 'audio.%(ext)s'),
         'https://www.youtube.com/watch?v=-g7ecK9L7_c'],
        [str(python), '-m', 'pip', 'install', '--only-binary=:all:', 'mlx-whisper', 'imageio-ffmpeg'],
        [str(python), '-c',
         "from huggingface_hub import snapshot_download; snapshot_download('mlx-community/whisper-large-v3-turbo', max_workers=1)"],
    ]
    status = 'PASS'
    with (BULK / 'setup_full.log').open('w') as log:
        for cmd in commands:
            checkpoint('setup_command_start', command=cmd)
            t = time.monotonic()
            try:
                run = subprocess.run(cmd, env=ENV, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT,
                                     timeout=max(1, deadline - time.monotonic()))
                rows.append({'command': cmd, 'returncode': run.returncode, 'elapsed_s': time.monotonic()-t})
                if run.returncode:
                    status = 'SKIPPED_SETUP_FAILURE'
                    break
            except subprocess.TimeoutExpired:
                rows.append({'command': cmd, 'error': '20 minute setup deadline', 'elapsed_s': time.monotonic()-t})
                status = 'SKIPPED_SETUP_TIMEOUT'
                break
            log.flush()
    body = (BULK / 'setup_full.log').read_text(errors='replace')
    (OUT / 'setup_log.txt').write_text(body[-24000:])
    save('setup.json', {'start': start, 'status': status, 'commands': rows,
                        'log_sha256': hashlib.sha256(body.encode()).hexdigest(),
                        'audio_files': [{'path': str(p.relative_to(ROOT)), 'bytes': p.stat().st_size}
                                        for p in BULK.glob('audio.*')],
                        'no_auth_browser_cookies_or_retry_workarounds': True})
    checkpoint('stage1_setup_end', status=status)


def transcribe(part):
    """GPU speech pass; serial decoding, one CPU thread, chunk-level durable receipts."""
    os.environ.update(ENV)
    import imageio_ffmpeg
    import numpy as np
    import torch
    import mlx.core as mx
    import mlx_whisper
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    mx.set_default_device(mx.gpu)
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    stage1 = next(json.loads(x) for x in (OUT/'checkpoints.jsonl').read_text().splitlines()
                  if json.loads(x)['stage'] == 'stage1_setup_start')
    deadline = stage1['monotonic'] + 5700
    chunks = [(0, 1404)] if part == 'control' else [(s, min(600,6963-s)) for s in range(1404,6963,600)]
    all_segments = []
    checkpoint('asr_'+part+'_start', chunks=chunks, model='mlx-community/whisper-large-v3-turbo')
    for offset, length in chunks:
        if time.monotonic() >= deadline:
            raise RuntimeError('95 minute Stage1 deadline')
        checkpoint('asr_chunk_start', part=part, offset=offset, duration=length)
        raw = subprocess.check_output([ffmpeg, '-v', 'error', '-threads', '1', '-ss', str(offset),
              '-i', str(BULK/'audio.webm'), '-t', str(length), '-threads', '1', '-ac', '1',
              '-ar', '16000', '-f', 'f32le', 'pipe:1'], env=ENV, timeout=120)
        audio = np.frombuffer(raw, dtype=np.float32).copy()
        output = mlx_whisper.transcribe(audio, path_or_hf_repo='mlx-community/whisper-large-v3-turbo',
                 language='fi', task='transcribe', temperature=0.0, condition_on_previous_text=False,
                 verbose=False, fp16=True)
        for row in output['segments']:
            row['start'] += offset
            row['end'] += offset
        all_segments.extend(output['segments'])
        (BULK/f'{part}_{offset:04d}.json').write_text(json.dumps(output, ensure_ascii=False, indent=2)+'\n')
        (BULK/f'{part}.json').write_text(json.dumps(all_segments, ensure_ascii=False, indent=2)+'\n')
        checkpoint('asr_chunk_end', part=part, offset=offset, segments=len(output['segments']))
    checkpoint('asr_'+part+'_end', segments=len(all_segments), duration_s=sum(x[1] for x in chunks))


PATTERNS = {
    'eye_glyph': re.compile(r'\b(?:eyes?|glyph\w*|noita|silmä\w*|salakirj\w*|salaviesti\w*)\b', re.I),
    'cipher_secret_message': re.compile(r'\b(?:cipher\w*|crypt\w*|encrypt\w*|decrypt\w*|secret\w*|messages?|arvoitus\w*|salaisuu\w*)\b', re.I),
    'card_deck_permutation': re.compile(r'card|deck|shuffl|permut|kortti|korttien|pakka|pakan', re.I),
    'alphabet': re.compile(r'\b(?:alphabet\w*|aakkos\w*)\b', re.I),
    'number83': re.compile(r'(?<![\w.])83(?![\w.])'),
}
PATH_PATTERN = re.compile(r'eye|glyph|cipher|secret|message|crypt', re.I)
LEX = re.compile(r'//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|[{}\[\],;]', re.S)
CONTROL_NAMES = {'MemoBinTester','CardCreator','CardBackGenerator','qr_test','poro','CombinatorialsAbstractGame'}
CUTOFF = int(dt.datetime(2020,11,1,tzinfo=dt.timezone.utc).timestamp())


def decode_text(raw):
    if raw.startswith((b'\xff\xfe', b'\xfe\xff')):
        try:
            return raw.decode('utf-16'), 'utf16'
        except UnicodeError:
            return None, 'binary'
    if b'\0' in raw:
        return None, 'binary'
    try:
        text = raw.decode('utf-8-sig')
        encoding = 'utf8'
    except UnicodeError:
        text = raw.decode('cp1252', errors='replace')
        encoding = 'cp1252'
    if text and sum(c.isprintable() or c.isspace() for c in text)/len(text) < .95:
        return None, 'binary'
    return text, encoding


def text_hits(text, paths):
    hits = []
    for lineno, line in enumerate(text.splitlines(),1):
        # Variable and class names such as CCard, m_deck and EyeEncoder count too.
        lexical = re.sub(r'(?<=[A-Z])(?=[A-Z][a-z])|(?<=[a-z0-9])(?=[A-Z])', ' ', line).replace('_',' ')
        for category, pattern in PATTERNS.items():
            if pattern.search(line) or pattern.search(lexical):
                hits.append({'category':category,'line':lineno,'text':line[:1200]})
    for path in paths:
        if PATH_PATTERN.search(path):
            hits.append({'category':'filename','line':0,'text':path})
    stack = []
    for token in LEX.finditer(text):
        value = token.group()
        if value.startswith(('//','/*')):
            continue
        if value[0] in '\"\'':
            content = value[1:-1]
            if len(content) in (26,27,83) and len(set(content)) == len(content):
                hits.append({'category':'literal_alphabet_'+str(len(content)),
                             'line':text.count('\n',0,token.start())+1,'text':value[:500]})
        elif value in ('{','['):
            stack.append([value,token.start(),0,False])
        elif value == ',' and stack:
            stack[-1][2] += 1
        elif value == ';' and stack:
            stack[-1][3] = True
        elif value in ('}',']') and stack:
            opening, begin, commas, semicolon = stack.pop()
            if (opening,value) not in (('{','}'),('[',']')):
                stack.clear()
                continue
            body = text[begin+1:token.start()].strip()
            entries = commas + (0 if body.endswith(',') else 1)
            if entries in (26,27,83) and not semicolon:
                hits.append({'category':'table_'+str(entries), 'line':text.count('\n',0,begin)+1,
                             'text':text[max(0,begin-100):min(len(text),token.end()+30)][:1500],
                             'begin':begin,'end':token.end()})
    # Explicit line-based tables, including plain-text card/letter inventories.
    for match in re.finditer(r'(?m)(?:^[^\n]*\S[^\n]*\n)+',text):
        lines = match.group().splitlines()
        if len(lines) in (26,27,83):
            hits.append({'category':'line_block_'+str(len(lines)),
                         'line':text.count('\n',0,match.start())+1,'text':match.group()[:1500]})
    # Long prose paragraphs and block comments are candidates, never automatic cribs.
    for match in re.finditer(r'(?s)/\*.*?\*/|(?:[^\n]+\n?)+',text):
        block = match.group()
        words = re.findall(r'[A-Za-zÅÄÖåäö]{2,}',block)
        if len(words) >= 50 and sum(c.isalpha() or c.isspace() for c in block)/max(1,len(block)) >= .72:
            hits.append({'category':'long_prose','line':text.count('\n',0,match.start())+1,
                         'words':len(words),'text':block[:1800]})
    return hits


def git(directory, args, timeout=120, data=None):
    command = ['git','-c','credential.helper=','-c','pack.threads=1','-c','fetch.parallel=1',
               '-c','gc.auto=0']
    if directory:
        command += ['-C',str(directory)]
    run = subprocess.run(command+args,input=data,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                         cwd=ROOT,env=ENV,timeout=timeout)
    if run.returncode:
        raise RuntimeError(run.stderr.decode(errors='replace')[-4000:])
    return run.stdout


class Objects:
    def __init__(self, directory):
        self.process = subprocess.Popen(['git','-C',str(directory),'cat-file','--batch'],
                          stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=ENV)
    def read(self, oid):
        self.process.stdin.write(oid.encode()+b'\n')
        self.process.stdin.flush()
        header = self.process.stdout.readline().split()
        if len(header) != 3 or header[0].decode() != oid:
            raise RuntimeError('missing or malformed Git object '+oid)
        raw = self.process.stdout.read(int(header[2]))
        if self.process.stdout.read(1) != b'\n':
            raise RuntimeError('Git batch framing error')
        kind = header[1].decode()
        assert hashlib.sha1(kind.encode()+b' '+str(len(raw)).encode()+b'\0'+raw).hexdigest() == oid
        return kind,raw
    def close(self):
        self.process.stdin.close()
        self.process.wait(timeout=20)
        self.process.stdout.close()
        self.process.stderr.close()


def scan_repository(directory, row, deadline):
    name = row['repo'].split('/')[1]
    destination = BULK/'history'/name
    destination.mkdir(parents=True,exist_ok=True)
    metadata = git(directory,['log','--all','--format=%H%x09%ct%x09%at%x09%T'])
    (destination/'commits.tsv').write_bytes(metadata)
    commits = [line.decode().split('\t') for line in metadata.splitlines()]
    selected = [x for x in commits if int(x[1]) < CUTOFF]
    row.update(all_commits=len(commits),selected_commits=len(selected))
    objects = Objects(directory)
    versions, first, seen, trees = defaultdict(set), {}, set(), 0
    try:
        for commit,committer,author,root_tree in selected:
            pending = [(root_tree,'')]
            while pending:
                if time.monotonic() >= deadline:
                    raise TimeoutError('70 minute Stage2 deadline')
                oid,prefix = pending.pop()
                if (oid,prefix) in seen:
                    continue
                seen.add((oid,prefix))
                kind,raw = objects.read(oid)
                assert kind == 'tree'
                trees += 1
                pos = 0
                while pos < len(raw):
                    end = raw.index(b'\0',pos)
                    mode,base = raw[pos:end].split(b' ',1)
                    child = raw[end+1:end+21].hex()
                    path = prefix+base.decode('utf8',errors='surrogateescape')
                    pos = end+21
                    if mode in (b'40000',b'040000'):
                        pending.append((child,path+'/'))
                    elif mode != b'160000':
                        versions[child].add(path)
                        first.setdefault(child,commit)
        counts, version_counts, encodings = Counter(),Counter(),Counter()
        manifests, hit_index = [], []
        text_bytes = text_versions = 0
        with (destination/'hits.jsonl').open('w') as hf:
            for ordinal,oid in enumerate(sorted(versions)):
                if time.monotonic() >= deadline:
                    raise TimeoutError('70 minute Stage2 deadline')
                if ordinal%500 == 0:
                    checkpoint('history_blob_progress',repo=row['repo'],done=ordinal,total=len(versions))
                kind,raw = objects.read(oid)
                assert kind == 'blob'
                paths = sorted(versions[oid])
                record = {'blob':oid,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),
                          'paths':paths,'example_commit':first[oid]}
                text,encoding = decode_text(raw)
                record['encoding'] = encoding
                encodings[encoding] += 1
                manifests.append(record)
                if text is None:
                    # Filename search covers historical binary files as well.
                    matches = [{'category':'filename','line':0,'text':p} for p in paths if PATH_PATTERN.search(p)]
                else:
                    text_versions += 1
                    text_bytes += len(raw)
                    matches = text_hits(text,paths)
                if matches:
                    hf.write(json.dumps({**record,'hits':matches},ensure_ascii=True)+'\n')
                    freq = Counter(x['category'] for x in matches)
                    counts.update(freq)
                    version_counts.update(freq.keys())
                    hit_index.append({'blob':oid,'paths':paths,'example_commit':first[oid],'categories':dict(freq)})
        (destination/'blobs.json').write_text(json.dumps(manifests,ensure_ascii=True)+'\n')
        (destination/'hit_index.json').write_text(json.dumps(hit_index,ensure_ascii=True)+'\n')
    finally:
        objects.close()
    # Path events are an audit; complete tree snapshots establish deleted/renamed coverage.
    changes = git(directory,['log','--all','--root','-m','--format=COMMIT %H %ct',
                    '--name-status','--find-renames=50%'], timeout=180)
    (destination/'path_events.txt').write_bytes(changes)
    events,eligible = Counter(),False
    for line in changes.decode(errors='replace').splitlines():
        if line.startswith('COMMIT '):
            eligible = int(line.split()[-1]) < CUTOFF
        elif eligible and re.match(r'^[ADMRCT]\d*\t',line):
            events[line[0]] += 1
    row.update(status='complete',historical_blob_versions=len(versions),text_versions=text_versions,
               text_bytes=text_bytes,tree_path_pairs=trees,encodings=dict(encodings),
               hit_lines=dict(counts),hit_versions=dict(version_counts),path_events=dict(events),
               event_count_scope='per-parent diffs, merges may repeat events',
               historical_paths=len(set().union(*versions.values())) if versions else 0,
               manifest={'path':str((destination/'blobs.json').relative_to(ROOT)),
                         'sha256':hashlib.sha256((destination/'blobs.json').read_bytes()).hexdigest()})


def histories():
    prior = [json.loads(x) for x in (OUT/'checkpoints.jsonl').read_text().splitlines()]
    starts = [x for x in prior if x['stage']=='stage2_start']
    start = starts[0] if starts else checkpoint('stage2_start')
    deadline = start['monotonic']+4200
    survey = json.loads((ROOT/'results/purho_card_magic_20261023/REPOSITORY_SURVEY.json').read_text())
    # New histories first, followed by six identically scanned rate controls.
    survey.sort(key=lambda x:x['repo'].split('/')[1] in CONTROL_NAMES)
    rows=[]
    for old in survey:
        if time.monotonic() >= deadline:
            rows.append({'repo':old['repo'],'status':'not_started_time_limit'})
            continue
        row={'repo':old['repo'],'control':old['repo'].split('/')[1] in CONTROL_NAMES,
             'prior_head':old['head'],'url':'https://github.com/'+old['repo']+'.git'}
        rows.append(row)
        checkpoint('repository_start',repo=row['repo'],control=row['control'])
        directory = BULK/'repos'/(row['repo'].split('/')[1]+'.git')
        directory.parent.mkdir(parents=True,exist_ok=True)
        t=time.monotonic()
        try:
            clone=git(None,['clone','--mirror',row['url'],str(directory)],timeout=min(240,max(1,deadline-time.monotonic())))
            row['clone_seconds']=time.monotonic()-t
            row['head']=git(directory,['rev-parse','HEAD']).decode().strip()
            row['shallow']=git(directory,['rev-parse','--is-shallow-repository']).decode().strip()
            assert row['shallow']=='false'
            row['prior_head_present']=git(directory,['cat-file','-t',old['head']]).decode().strip()=='commit'
            refs=git(directory,['for-each-ref','--format=%(refname) %(objectname)'])
            (directory.parent/(directory.name+'.refs.txt')).write_bytes(refs)
            fsck=git(directory,['fsck','--full','--no-reflogs'],timeout=180)
            row['fsck']='pass'
            row['fsck_output']=fsck.decode(errors='replace')[:1000]
            scan_repository(directory,row,deadline)
        except (RuntimeError,subprocess.TimeoutExpired,TimeoutError) as error:
            row['status']='incomplete'
            row['error']=str(error)
        row['elapsed_s']=time.monotonic()-t
        save('repository_census.json',{'cutoff_exclusive_utc':'2020-11-01T00:00:00Z',
             'cutoff_field':'committer timestamp, all advertised refs','repositories':rows,
             'limits':'Reachable public history only; no erased/unadvertised/private history, submodule fetch, OCR or execution of cloned code.'})
        checkpoint('repository_end',**row)
        time.sleep(2.1)
    checkpoint('stage2_end',complete=sum(x.get('status')=='complete' for x in rows))


def validate():
    tests = []
    for count in (26,27,83):
        source = 'int alphabet[] = {'+','.join(str(x) for x in range(count))+'};\n'
        hits = text_hits(source,['ordinary.cpp'])
        assert any(x['category']=='table_'+str(count) for x in hits)
        tests.append('array_'+str(count))
    assert any(x['category']=='literal_alphabet_26' for x in text_hits('"ABCDEFGHIJKLMNOPQRSTUVWXYZ"',[]))
    assert decode_text('silmät'.encode('utf16'))[0]=='silmät'
    assert decode_text(b'\0\1\2')[0] is None
    assert any(x['category']=='filename' for x in text_hits('', ['deleted/secret.txt']))
    tests += ['alphabet','utf16','binary','deleted_filename']
    directory = BULK/'validation/tiny'
    directory.mkdir(parents=True)
    git(None,['init',str(directory)])
    def commit(message,date):
        git(directory,['add','-A'])
        run=subprocess.run(['git','-C',str(directory),'-c','user.name=Puzzle research control',
            '-c','user.email=control@example.invalid','commit','--quiet','-m',message],
            env={**ENV,'GIT_AUTHOR_DATE':date,'GIT_COMMITTER_DATE':date},capture_output=True)
        assert run.returncode == 0,run.stderr
    (directory/'eye.txt').write_text('old public puzzle control\n')
    commit('root','2020-10-01T00:00:00Z')
    (directory/'eye.txt').rename(directory/'glyph.txt')
    (directory/'array.txt').write_text('int a[]={'+','.join(map(str,range(83)))+'};\n')
    commit('rename and array','2020-10-15T00:00:00Z')
    (directory/'glyph.txt').unlink()
    commit('delete','2020-10-31T23:59:59Z')
    (directory/'late.txt').write_text('excluded post-cutoff secret\n')
    commit('late','2020-11-01T00:00:00Z')
    row={'repo':'validation/tiny'}
    scan_repository(directory,row,time.monotonic()+120)
    manifest=json.loads((BULK/'history/tiny/blobs.json').read_text())
    observed={(p,x['blob']) for x in manifest for p in x['paths']}
    expected=set()
    for line in git(directory,['log','--format=%H %ct']).decode().splitlines():
        oid,date=line.split()
        if int(date)<CUTOFF:
            for entry in git(directory,['ls-tree','-r','-z',oid]).split(b'\0'):
                if entry:
                    meta,path=entry.split(b'\t',1)
                    expected.add((path.decode(),meta.split()[2].decode()))
    assert observed==expected
    assert row['selected_commits']==3 and row['all_commits']==4
    assert {'eye.txt','glyph.txt','array.txt'}=={p for p,oid in observed}
    assert row['path_events']['D']==1 and row['path_events']['R']==1
    tests += ['all_eligible_snapshots_vs_ls_tree','deleted_and_renamed_paths','exclusive_cutoff']
    save('scanner_controls.json',{'pass':True,'tests':tests,'tiny_history':row})
    checkpoint('scanner_controls_end',tests=len(tests))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=['init','setup', 'control', 'main', 'histories','validate'])
    args = parser.parse_args()
    if args.stage in ('control','main'):
        transcribe(args.stage)
    else:
        globals()[args.stage]()
