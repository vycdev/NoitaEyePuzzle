# Public developer-audio continuation - October 16, 2026

Status: COMPLETE ACCESS / UNVERIFIED SPEECH. Source access/transcription locator only; no new verified
quote, Eye authorship claim, cipher screen or SIGNAL.

Root owns this note, scripts/developer_audio_locator.py and
results/developer_audio_20261016/. The read-only long_crib_preflight helper
located publisher text links only; it made no edits or media requests.
Input allowlist: notes/DEV_STATEMENTS.md, notes/UNCLEAR_TRIAGE.md,
notes/Yle-caption-access-20261012.md, notes/IDEAS.md; the public publisher
episode page/feed and their declared episode enclosure; official faster-whisper
documentation, PyPI dependencies and the public tiny.en model repository.
No ciphertext, private fixture, scratch, truth or historical answer access.

New method, after checking the source register: retrieve the public audio of
[Into the Depths: Noita - Part 5](https://eggplant.show/into-the-depths-noita-part-5),
whose publisher names Petri Purho and Olli Harjola. Earlier work located only
metadata. The publisher page declares an MP3, and its RSS declares the same
episode enclosure. Publication is May 29, 2020, 22:22:09 UTC; the advertised
duration is 02:01:21. This does not establish its recording date.

Bound: approximately one hour, ending by 2026-10-16 09:04 UTC; the overall
October 17 05:46:59 UTC deadline is unchanged. Download only the declared
public episode and a pinned small ASR model. Use a repository-local ignored
venv; no account, cookies, external transcription upload, posting or Steam.
Keep audio, model, package environment and full transcript ignored in generated/.
Commit compact acquisition hashes, dependencies, coverage and timestamp locators.

Use faster-whisper 1.2.1, tiny.en on CPU/int8, four threads, English, beam5,
no VAD, previous-text conditioning off. Pin the Hugging Face model revision
and hash its exact files. This is a first-pass speech locator, not a faithful
edition: speaker attribution, exact wording and any candidate quote require
audio/context verification. Keyword misses do not establish absence. No new
cipher test will be justified by a speculative or uncertain ASR phrase.

## Outcome

Anonymous publisher page/feed and declared audio retrieval succeeded. The audio
is87,721,737 bytes, SHA256
`18e04bfde9f49211e8b42f5dd323ed08f2ded038d233ca04ca2b296c68b68b88`.
Measured duration7280.363422 seconds differs slightly from the advertised7281.
The sole completed ASR pass took210.234 seconds, writing1,848 segments; its
last segment ends7277.72 seconds. Completion describes the decoder run, not
word accuracy or verified full speech coverage. Transcript349,053 bytes,
SHA256`8349af55440f3e6b33d2f58112dcd48440e7eb9eac90cbeb2b7c7cbdf0ff2d98`.
Model revision`0d3d19a32d3338f10357c0889762bd8d64bbdeba` is pinned.

The automatic index stores38 topic matches without transcript excerpts.
Its literal eye/cipher matches are zero, but its patterns omit the full
encryption stem: the manually inspected late discussion below demonstrates why
these counts cannot establish absence. No probability or null test is implied.
The helper read the stable0..1000-second prefix and1000..3800 except root's
1190..1665/2030..2210 intervals. Root inspected those intervals, keyword contexts
and the late6410..end discussion. This is topic-directed text inspection, not
complete audio listening, diarization or independent review.

Two retained audio-verification targets (ASR paraphrases, not quotations):

| Audio time | Provisional content and limit |
| --- | --- |
|19:55--27:05 | A guest discusses Juan Tamariz's magic/false-solution framework, then uses assumptions about level transitions and world boundaries as examples. General design context; no specified cipher or Eye key. |
|1:51:17--1:53:35 | A guest describes an image congratulating early archive decryptors, a voluntary leaderboard/disclosure arrangement, and a patch to make the image discoverable when its archive position had obscured it. This is a concrete secret-design anecdote to verify, not an identified Eye encoder or proven individual authorship. |

No new verified spoken quote, usable key, decoded Eye text or Tier2 SIGNAL.
The source register's lack of a verified preferred cipher style is unchanged.
Recording date, exact words, individual voices and the referenced image's
identity/content are not established by this pass. No contact or posting.

## Reproduction and preservation

Within an authorized time window and a fresh output directory, the commands used
were:

```powershell
python -m venv results/developer_audio_20261016/generated/venv
results/developer_audio_20261016/generated/venv/Scripts/python.exe -m pip install -r results/developer_audio_20261016/REQUIREMENTS.txt
python scripts/developer_audio_locator.py acquire
results/developer_audio_20261016/generated/venv/Scripts/python.exe scripts/developer_audio_locator.py transcribe
python scripts/developer_audio_topic_index.py
```

The driver intentionally retains this phase's clock caps and refuses to overwrite
acquisitions/transcripts; after the cap, a newly authorized run needs a separately
named driver/output with its new window, preserving these original bytes. The
manifest pins both executed scripts and compact receipts; acquisition metadata
pins the ignored publisher text, audio and model files, and the ASR receipt pins
the ignored transcript. Public feeds/CDN files can change, so compare hashes.
The manifest's requirements are the complete retained environment.

Setup correction: default sandbox venv ensurepip failed, then creation succeeded
with the approved filesystem access. The first ASR start used PyAV19.0.1, whose
removed metadata_errors argument failed before transcript creation. Pinning
PyAV16.1.0 fixed it; no scientific result was lost or tuned. No package/model,
audio, full transcript or large source feed is committed. All downloads were
ordinary public research inputs; no Steam login or external ASR service.
