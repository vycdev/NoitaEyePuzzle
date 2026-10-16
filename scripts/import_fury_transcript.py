#!/usr/bin/env python3
"""Preserve one documented browser export; no network, media or cipher access."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
VIDEO = 'https://www.youtube.com/watch?v=RI9DDwTVcBI'


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--export',required=True,type=Path)
    parser.add_argument('--out',default='results/fury_video_20261016')
    args=parser.parse_args()
    assert args.export.name.startswith('youtube-RI9DDwTVcBI-') and args.export.suffix=='.txt'
    out=(ROOT/args.out).resolve(); assert out.is_relative_to(ROOT) and out!=ROOT
    raw=args.export.read_bytes(); text=raw.decode('utf-8-sig')
    assert text.startswith('YouTube transcript\nVideo ID: RI9DDwTVcBI\nLanguage: en\nCaptions: auto-generated\n')
    segments=[]
    for line in text.splitlines():
        match=re.match(r'^\[(\d+):(\d\d)\] (.*)$',line)
        if match: segments.append((int(match[1])*60+int(match[2]),match[3]))
    assert len(segments)>500 and segments[0][0]==0 and segments[-1][0]>=2400
    assert all(a[0]<=b[0] for a,b in zip(segments,segments[1:]))
    generated=out/'generated'; generated.mkdir(parents=True,exist_ok=True)
    dest=generated/'TRANSCRIPT.txt'
    if dest.exists(): assert dest.read_bytes()==raw
    else: dest.write_bytes(raw)
    snapshot=generated/'IMPORT_EXECUTED_SOURCE.py'; assert not snapshot.exists()
    source=Path(__file__).read_bytes(); snapshot.write_bytes(source)
    receipt={'status':'ACQUIRED_FULL_AUTOMATIC_CAPTIONS','timestamp':datetime.now(timezone.utc).isoformat(),
             'URL':VIDEO,'title':'The Unsolved Mysteries of Noita','channel':'FuryForged',
             'channel_URL':'https://www.youtube.com/@FuryForged',
             'publication_DOM':'2026-07-14T10:23:43-07:00','publication_UTC':'2026-07-14T17:23:43Z',
             'duration_DOM':'PT40M29S','duration_player':'40:28',
             'method':'Documented Cua Tab.content.exportYouTubeTranscript() on exact supplied watch URL',
             'raw':{'path':dest.relative_to(ROOT).as_posix(),'bytes':len(raw),'characters':len(text),
                    'lines':len(text.splitlines()),'SHA256':hashlib.sha256(raw).hexdigest()},
             'language':'en','captions':'auto-generated','segments':len(segments),
             'first_segment_seconds':segments[0][0],'last_segment_seconds':segments[-1][0],
             'import_source_SHA256':hashlib.sha256(source).hexdigest(),
             'audio_independently_verified':False,'media_file_downloads':0,'local_ASR_runs':0,
             'logins':0,'posting':False,'Eye_payload_accesses':0,
             'playback_note':'Initially paused; autoplay began after cookie rejection, then manually paused. No claim of listening or watching the whole video.'}
    path=out/'ACQUISITION.json'; assert not path.exists()
    path.write_bytes((json.dumps(receipt,ensure_ascii=False,indent=2)+'\n').encode())
    print(json.dumps(receipt,ensure_ascii=False,indent=2))


if __name__=='__main__': main()
