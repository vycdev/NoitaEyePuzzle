"""Accurate CPU audio checks of the step-1349 candidate windows, after the main worker."""
import as1349_cpu as a  # Sets CPU and cache environment before speech imports.
import argparse
import gc
import json
import time


def stamp(value):
    hours=int(value//3600)
    minutes=int(value//60)%60
    seconds=value%60
    return '%d:%02d:%05.2f'%(hours,minutes,seconds)


def render(obj):
    with (a.R/'quoted_windows.md').open('w') as f:
        f.write('# Accurate-model context windows\n\nASR, not human-verified. These are direct audio recognition/translation outputs. Timestamps are approximate model timestamps; wording is unedited.\n')
        for w in obj['windows']:
            f.write('\n## %s — %s–%s\n\nTrigger: %s\n'%(w['id'],stamp(w['start']),stamp(w['end']),w['trigger']))
            for lang,name in [('finnish','Finnish'),('english','English translation')]:
                if lang not in w:
                    f.write('\n%s: INCOMPLETE — %s\n'%(name,w.get('blocker','not run')))
                    continue
                row=json.loads(a.Path(w[lang]['path']).read_text())
                f.write('\n%s — %s — **ASR, not human-verified**\n\n'%(name,row['model']))
                for s in row['segments']:
                    f.write('> [%s–%s] %s\n>\n'%(stamp(s['start']),stamp(s['end']),s['text']))


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--render-only',action='store_true')
    parser.add_argument('--stop-utc',type=float,default=a.START+12600-300)
    args=parser.parse_args()
    path=a.R/'candidate_windows.json'
    obj=json.loads(path.read_text())
    if args.render_only:
        render(obj)
        return
    windows=obj['windows']
    cutoff=args.stop_utc  # Reserve five minutes for metadata, commit and push.
    a.checkpoint('accurate_windows_start',windows=len(windows),cutoff=cutoff)
    if time.time()+900>=cutoff:
        obj['blocker']='Hard awake-time limit: insufficient time to start accurate checks and close out.'
        a.write(path,obj)
        return
    a.download('large-v3')
    model=a.load('large-v3-turbo')
    for w in windows:
        if time.time()+240>=cutoff:
            w['blocker']='Hard awake-time limit before Finnish accurate window'
            continue
        label='accurate_%s_fi'%w['id']
        row=a.run(model,'large-v3-turbo',w['start'],w['end'],'transcribe',label)
        w['finnish']={k:row[k] for k in ('model','seconds','real_time_factor')}
        w['finnish']['path']=str(a.B/'transcripts'/(label+'.json'))
        w['status']='finnish_done'
        a.write(path,obj)
    del model
    gc.collect()
    model=a.load('large-v3')
    factors=[]
    for w in windows:
        if 'finnish' not in w:
            continue
        forecast=max(factors[-2:],default=12)*60*1.1
        if time.time()+forecast>=cutoff:
            w['blocker']='Hard awake-time limit: projected English accurate window would consume final closeout reserve'
            a.write(path,obj)
            continue
        label='accurate_%s_en'%w['id']
        row=a.run(model,'large-v3',w['start'],w['end'],'translate',label)
        factors.append(row['real_time_factor'])
        w['english']={k:row[k] for k in ('model','seconds','real_time_factor')}
        w['english']['path']=str(a.B/'transcripts'/(label+'.json'))
        w['status']='bilingual_done_pending_context_review'
        a.write(path,obj)
    del model
    gc.collect()
    render(obj)
    a.checkpoint('accurate_windows_done',complete=sum('english' in w and 'finnish' in w for w in windows),total=len(windows))


if __name__=='__main__':
    main()
