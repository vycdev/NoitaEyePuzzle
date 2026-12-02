# Step 2251 — quoted strings, with the file each was read from and its SHA-256

Fetched artefacts live under the ignored `generated/gather2251/`. Hashes are of the file as
saved (compressed where Wayback served zstd, HTML where saved as HTML). Nothing here is an
Eye input file; no `scratch/` path was touched.

## Artefact hashes

| file | sha256 |
| --- | --- |
| `ko_myst.html` (ko mysteries, Wayback 20260901204837) | 4ecb98803b2902bd765b8956c11418b8bb43d34eec729b4433eb10a7c53dae13 |
| `wgg_en_2026.html` (en eye page, Wayback 20260901204833) | b19dcf453f4dc34fde24802730e08237e833092234840f003b1bb67c83830b08 |
| `wgg_myst.html` (en Mysteries, Wayback 20260901204825) | d062fea921e79db4005a3991728cce21d7372932dbce00ce7b12766731c218e1 |
| `fandom_en.txt` (Fandom en wikitext, lastrev 33102) | 76b8f74ad538281c4ba85415f81f16c0492649147a4b943e691ddbebfa3d5649 |
| `zh_eye.json` | 5734672fc770b02bc8cc42014a7e9c087393f19dc3624508b1c2bfaf7f5f2da0 |
| `ru.txt` (ru wikitext, 2026-07-18) | 3e7de3e7c29f579252e6c9456dc1c5e1310a6b5d6fb64886734e0d9b516ac0a9 |
| `ja_talk_spell.html` (トーク:呪文) | a8c1b769173bb8d72e4694613d89722568c53f1bfb90bc3996cf9025132b4bb3 |
| `ko_talk.html` (토론:Noita Wiki) | 3b445976294606aa3d0f860f3ed0da36dee5ed72ce7fc2cc1fdcd5e757ea1640 |
| `tencent.html` (sheet shell) | 2ad9cb38b8525fc3386a2eeb440baea8f2effe43f1923cfb4d62edacb8058ddb |
| `lumencrypt_RESEARCH.md` (raw, §1–§29) | 222d8d7383743442eee9f3a6ae4dc93c6018aa77dc07ed6f8af52d0f9b414d52 |
| `progress.txt` (Toboter, export) | e756966318ea103236b54ce2026815fda11d9b34f3498121438fcdde32c6da58 |
| `overview.txt` (codewarrior0, export) | 8ba36129b1b17449c1c41c0ee3dc8ed06a1cca2c06793c4ade679b75fb7c1b36 |
| `lymm.txt` (Alignments, export) | 21e785641b67af99674da056f17d2056f7c27d9c35dfeca694d9a56228131385 |
| `capybar.txt` (Capybar journal, repo copy) | 220ead160acd9b3eb0b62796483fdd16084a5fd1a7a33b5042e22658c6b4610d |
| `jachin.txt` (Ghidra post, stripped) | fc439932d7ed389642a6b45fbd263a8fcba07fff1cf3a21c2618efda82af76f2 |

## Quotes used

- **Position-0 chain** (`lumencrypt_RESEARCH.md` §27): "모든 시작 트라이그램은 26보다 크다"
  and "내부 순서에서 W4를 빼면, 각 메시지의 첫 눈은 다음 메시지의 둘째 눈보다 1 크다";
  result line "8/9 (W4→E5만 예외, E5→E1은 성립) … **0.0014** (기준선 최대 평균 5.1)";
  digit triples "E1 200, W1 310, E2 121, W2 301, E3 223, W3 114, E4 102, W4 302, E5 113".
- **§28** "13쌍 … 365칸에서 일치 **0개** … 약 4.4개가 기대"; **§29** "227칸 중 28칸(12.3%)";
  "§28의 … '약 17배 더 불리'라는 문장은 … 철회한다"; "일치 0개는 우연(GAK에서 약 1/20)".
- **§16** "wordprog … 재동기화 모양 + 반복 밀도 + 근거리 반복 + 빈도 평평을 동시에 맞추는
  첫 모델"; **§17** differ→same points "east-1/west-1의 29, 37 / east-4/east-5의 25, 29, 35,
  38, 42".
- **§15.1** "d=4 … 1,036 → 26 / 13.0 (2.00, p 0.0005); 849 → 17/9.0 (0.012); 649 → 10/6.6
  (0.126); 544 → 7/5.2 (0.261)"; "이 신호는 덱 구조의 근거로 쓰면 안 됨".
- **Korean index** (`ko_myst.html`): "가장 잘 알려진 미스터리로는 눈 메시지와 가마솥 방이
  있습니다"; the five earthquake rows "32 / 24 / 20 / 17 / 24"; talk tab
  `class="new" … title="문서의 내용에 대한 토론 문서 (없는 문서)"`.
- **토론:Noita_Wiki**: "마지막 의견: 2025년 3월 30일 (일) (Tensama0415님)"; body is "." only.
- **トーク:呪文**: "日本語訳について … 「正しいっぽい訳 (Noita内英語名 / Noita内日本語名)」 …
  106.185.151.253 2020年1月14日 (火) 09:40 (UTC)".
- **Fandom zh eye page**: "眼睛密文是游戏中唯二的，只有不启用任何mod才能看见的秘密。另一个是
  [[坩埚房间]]"; "问管理员（最好是Harry）加 \"silmä-huone\" (eye-room) channel".
- **Fandom zh cauldron**: "'''坩埚房间'''是游戏中唯二的…"; "一位开发者（Avri）在2021年4月说过".
- **Fandom en**: "Ask a moderator (preferably Slurpps! or Harry) for access to the
  \"silmä-huone\" (eye-room) channel."
- **wiki.gg en (2026-09-01)**: "one of two major secrets"; "Check out the #silmä-introduction
  channel … 'The Eye/Cauldron Puzzles' button"; footer "last edited on 13 May 2026".
- **Opinion echo** (`progress.txt`): "All of the starting trigrams are >26 (User:Työskentely
  Juho)"; "For all messages except West 4, the first eye has a value one greater than the
  second eye of the following message (in internal order) (User: Dr Cats)"; "None of the eye
  message trigram sums has a two digit prime factor. This only has a 0.4% chance of happening".
- **Lymm wiki** `No-Doubles.md`: "1036 characters total, minus 9 because the last letter of
  each message cannot be a double"; `The-Funny‐looking-Obstacle.md`: "4 different, 4 the same,
  4 different, and then 13 the same, with 9 inside this last segment of 13";
  `The-Caboose.md`: "an infix of 2 letters … `active/inactive` or `stable/unstable`";
  `Data.md`: the nine ASCII+32 lines (East 1 begins `Rb%P^-k=8]Jfb^@.q(/n"=-Q!prH_q53 HSa:`).
- **Korean 2021 post** (via GATHER_2248 F2248-3, re-read against Lymm's line): identical to
  Lymm's East-1 line except that `\5` after `AQI` is absent.
- **CptButtocks** plan/experiment lines: "Bin-constrained decoding: covered **86**, correct
  **19**"; "bottom | top: covered **98**, correct **53**"; "top | bottom: covered **110**,
  correct **51**"; "Adaptive scoring: pairs **8**, aligned **147**, covered **114**, correct
  **24**"; "Trigram counts per message: 99, 103, 118, 102, 137, 124, 119, 120, 114"; "Nodes:
  83 … Unique edges: 858 … Total transitions: 1035 … SCCs: 1 … Hub count: 49"; "Total unique
  cells: 411 … 9: 297"; the eight fixed cells list.

## Hand arithmetic performed (all labelled in the note)

- 99 + 103 + 118 + 102 + 137 + 124 + 119 + 120 + 114 = 1,036 (checked by adding the nine
  printed counts in pairs).
- 3 × 1,036 = 3,108 (the eye total the Chinese and Korean bodies print).
- 1,036 − 9 = 1,027 (twice: the community's pair count and the label hypothesis' text
  length; the note flags the collision rather than using it).
- 1,761 = 297 + 354 + 411 + 357 + 342 (the five east counts sum to the Korean census).
