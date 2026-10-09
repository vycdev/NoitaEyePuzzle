# FuryForged video source audit

**Updated October 9:** the full available English automatic-caption transcript
has now been read by root and an independent reviewer. No new Eye operation,
key or plaintext source is specified. Audio and video images remain uninspected.
The initial written-source audit below predates that access; its failures are
preserved as historical records. The new capture is detailed at the end.

## Scope and capture

Read the existing `notes/AUTHOR_OPERATION_LEADS.md` and `notes/MECHANISM_SOURCES.md` first. Their closed Petri prototype/triangle-order routes and the checksum background route were not rerun. Read the three existing mvelzel raw source inventories for the narrow paper/phrase coverage check. No core files were changed.

The public [watch page](https://www.youtube.com/watch?v=RI9DDwTVcBI) identifies **The Unsolved Mysteries of Noita**, FuryForged, runtime 2429 seconds, published/uploaded `2026-07-14T10:23:43-07:00`. Its accessible description asks whether hermeticism and inner alchemy could bear on the Eyes, cauldron and background art. This is broad framing; it specifies no operation, alphabet, key schedule, plaintext source or parameter configuration.

The description supplies exactly these seven destinations:

- https://ko-fi.com/furyforged
- https://bit.ly/3EYNOrg (labelled Patreon)
- https://www.nexus.gg/furyforged
- https://www.twitch.tv/furyforged
- https://discord.gg/Xq4Nk2W
- http://www.youtube.com/c/furysquared
- http://www.twitter.com/FuryForged

These are support/channel/social destinations, not cited cipher sources. They were extracted but not visited, joined or messaged. No scientific or developer source link appears in the description.

The watch page supplied a public comments continuation. One POST to `https://www.youtube.com/youtubei/v1/next` read that continuation, without authentication. HTTP 200 returned twenty distinct top-level comment entities; all twenty have `author.isCreator=false`. Their text contains no HTTP URL. No pinned badge is present in the captured comment-view renderers. This does **not** establish that no pinned comment or creator reply exists: only the first supplied comments page was read, and additional surface/entity metadata, replies, sorting and pagination were not inspected. The visible comments header reported 2166 comments, so the twenty entries are plainly not an exhaustive discussion audit.

Capture time: `2026-10-02T08:54:35.419212+00:00`.

| Retrieved body or text | Bytes | SHA-256 |
| --- | ---: | --- |
| Watch HTML used for saved extraction | 1391573 | `c45da534de91aeccfef8ee5811e69c9e6e629717684c881e9b006a28cb67d3a9` |
| First public comments response | 632692 | `ad5594f4226a3fd6bffec48ab36b309cab06bcc61d410e5f17b8158576e1b3d5` |
| Description, UTF-8 without added newline | — | `6f032a7aefce6630e2aea49263dcef29c628402b172479d5d9705440595d7889` |

`scratch/video_primary_text_leads_capture.json` preserves selected metadata, description and comment text, with comment IDs/authors. The full HTTP bodies were processed in memory and were not saved. Their recorded hashes are capture provenance, not independently replayable archived body bindings. An earlier exploratory watch request had different dynamic HTML bytes; it is not the saved capture. The fetch helper was subsequently reduced to compact field/output extraction and AST-parsed; it was not rerun after the one comments read.

No caption endpoint was requested in this lane. No transcript, audio/video, thumbnail/image, or other media was fetched. No GUI, installation, game access, Eye scan, large count, outside message or core edit occurred.

## Concrete references checked

1. [Viewer @RYlde's comment](https://www.youtube.com/watch?v=RI9DDwTVcBI&lc=UgxxEGnmPuEHu9GQpON4AaABAg) points to a Daniel Shiu Solitaire paper by name and release timing. This is a viewer's proposed connection; it is not a developer clue or a verified statement from the narration.

   The primary paper is [Analysis of Solitaire, arXiv:1909.06300v1](https://arxiv.org/abs/1909.06300v1), submitted by Daniel Shiu `2019-09-13 15:48:10 UTC`; its [11-page PDF](https://arxiv.org/pdf/1909.06300) was read, especially sections 1 and 4. It analyzes standard Solitaire: 54 cards including two jokers, extraction followed by discarding joker values and reducing to 26 symbols. Section 4 considers applying the existing update U 25 times between extractions, extra dereferencing `S[S[S[1]+1]+1]`, and an additional joker. These are concrete authored modifications with original constants preserved. Neither the paper nor the inspected written video material selects them for Noita, supplies an 83-card/83-symbol configuration, or connects them to a Petri implementation. Publication near a game release does not supply that missing selector. No implementation, variant adaptation or Eye test was made.

2. [Viewer @teleti6052's comment](https://www.youtube.com/watch?v=RI9DDwTVcBI&lc=UgzTAiTf-8vgVpBJmTh4AaABAg) recalls a developer phrase and theorizes about the creation animation and stars. It supplies no original developer record, date, URL or exact quotation. Narrow searches for the recalled wording did not retrieve a primary author statement. The paraphrase is unverified and was not promoted into a clue. No star/egg transformation was proposed or tested.

3. [Dominic Tarason's public post](https://bsky.app/profile/dominictarason.com/post/3mqmyocsr5l2s), timestamp `2026-07-14T20:00:28.769Z`, links this exact video and mentions Hempuli's other puzzle games. It gives no Eye author selection or state operation. This is outside commentary, not a Nolla-authored clue.

## Search limits

Web search was used to locate the exact video/title, the named Shiu paper, and the viewer's recalled wording, including bounded domain searches for `site.kloonigames.com Noita eye/hermetic cipher` and `site.hempuli.com Noita eye puzzle`. Search-result snippets and other FuryForged videos were not treated as the target video's description or narration. No complete social account, Discord, comments, author archive or historical web census was attempted.

The new usable result is access to the actual public description and twenty written comments, plus exact provenance for one named scientific reference. There is **no independently authored Eye selection** in that bounded material. The Shiu operation remains cryptographic background; the viewer timing/phrase theories remain unverified suggestions. The all-nine solve remains open.

## October 8 caption-access follow-up

A later text-only request found an English auto-generated caption track on the
public watch page, but both `json3` and `srv3` requests returned HTTP 200 with
empty bodies. One request using the public Show transcript button returned
HTTP 400 with no transcript segments. No narration, audio/video or images were
obtained. These failures do not establish that the video has no captions.

The local access receipts are
`scratch/video_caption_capture_20261008.json` and
`scratch/video_transcript_button_capture_20261008.json`; they contain request
metadata and response hashes, not a transcript. They are not committed corpus
artifacts. Do not describe this as having watched or read the full video, and
do not repeat these same endpoint attempts without a changed access method.

## October 9: full caption track obtained and reviewed

The pinned yt-dlp reader successfully retrieved the public original-English
automatic caption track for the [supplied video](https://www.youtube.com/watch?v=RI9DDwTVcBI).
Root read all 1,035 nonempty text events, covering 00:00 through 40:27.84 of the
reported 40:29 runtime; an independent reviewer also inspected the transcript.
The 6,931-word transcript contains apparent recognition errors. This is caption
review, not watching the images or independently checking the audio.

At [1:20](https://www.youtube.com/watch?v=RI9DDwTVcBI&t=80s), a clip presented as
a developer interview says the Eyes contain a meaningful message. It does not
specify a cipher, key, language or intended plaintext. The narrator's subsequent
claims about encryption and storage are separate from that statement. The
original interview date and speaker identity were not independently established
from this caption track.

At [8:35](https://www.youtube.com/watch?v=RI9DDwTVcBI&t=515s), the difficulty joke
is followed by an explicit admission of uncertainty. It establishes neither
intentional impossibility nor a mathematical hint. The earlier deck discussion
reports a community hypothesis. Later hermetic and game-world connections are
interpretations; none supplies a concrete Eye encoding or source-selection rule.

Consequently this source closes the transcript-access gap without selecting a
new cipher experiment or supporting another historical-text menu. The general
logical cautions still apply: no adjacent ciphertext repeats does not rule out
repeated plaintext letters in a stateful cipher, and isomorphic passages do not
by themselves prove equal plaintext. No community-first claim follows.

The [capture/review receipt](../results/video_audio_source_v1/REVIEW.json) records
the access method and limits; the [manifest](../results/video_audio_source_v1/GENERATED_MANIFEST.json)
pins the private local copies. No full transcript, caption track or media is
redistributed in Git. No account cookies, GUI, audio download, transcription
model run or new Eye-data test was used. Existing Whisper availability was
checked as a fallback; it was unnecessary once caption retrieval succeeded.

For another public capture, install the hash-pinned requirement and choose a
new ignored output directory. YouTube may revise its captions or metadata;
a future response is not guaranteed to reproduce these bytes.

```powershell
python -m pip --isolated install --disable-pip-version-check --no-deps --require-hashes --target results/video_audio_source_v1/generated/_deps -r results/video_audio_source_v1/requirements.txt
python scripts/fetch_video_captions.py --out results/video_audio_source_v1/generated/replay
```

The helper was written after the successful interactive capture. Its extraction
function reproduced the saved transcript byte-for-byte from the acquired JSON;
the consolidated network entry point was not rerun merely to duplicate the
capture. Original access used the same yt-dlp version, Node runtime and caption
selection without saved configuration or credentials.
