# QUOTES — the two accepted facts, verbatim

Both are comments on Steam Workshop item pages, public, no login. They were extracted from the paged comment
endpoint and each string was grep-verified against the fetched body before the note was written.

## F2332-1

- Page: <https://steamcommunity.com/sharedfiles/filedetails/?id=2709676484> ("喵体中文（稳定版）", posted
  2022-01-06)
- Comment author: 饿啊
- Comment date as shown: **22 Jan, 2022 @ 2:50am**
- Original:

> @邪王真眼 这个做不到，因为翡翠石板的界面用的是专门的字体，这种字体没法显示中文，打中文进去只会显示成“???????”
> 而且纯翻译语言包没有权限更改翡翠石板的实现方式，所以我干脆把英文原文显示上去了，显示英文总比不显示好。
> 像黑羽大佬做的那种翻译mod才可以做到中文石板，但咱只是个完全不影响游戏的语言包而已。总不能在石板界面打汉语拼音吧（

- Translation (mine): "That can't be done: the Emerald Tablet screen uses a dedicated font, and that font
  cannot display Chinese — typing Chinese in only shows '???????'. And a pure translation language pack has no
  permission to change how the tablet is implemented, so I simply displayed the original English; showing English
  is better than nothing. Only a translation *mod* like 黑羽's can make Chinese tablets, but mine is just a
  language pack that does not touch the game. I can't very well type Hanyu Pinyin on the tablet screen."

## F2332-2

- Page: <https://steamcommunity.com/sharedfiles/filedetails/?id=2921365704> ("Ukrainian Language", posted
  2023-01-21)
- Comment author: Damglador (the item's author)
- Comment date as shown: **4 Feb, 2023 @ 6:01am**
- Original:

> Таблички не перекладаються і мабуть не будуть. З перекладом табличок ще пов'язано те, що на них початково
> показуються руни, а потім вони перетворюються в символі і проблема в тому, що вони зроблені шрифтами і їх
> звісно можна підлаштувати під українську, але українських рун неіснує. + треба залишити в якісь табличці
> англійський алфавіт для того, щоб гравець міг розгадувати загадки, що написані не на табличках.

- Translation (mine): "The tablets are not translated and probably won't be. The tablet translation also
  involves that they initially show runes, then they turn into letters, and the problem is that they are made
  with fonts — they could of course be adapted for Ukrainian, but Ukrainian runes don't exist. Plus one of the
  tablets has to keep the English alphabet so that the player can solve the puzzles that are written not on the
  tablets."

## Supporting, not a fact (recorded so the sentence is on file)

- Developer "Häml" [developer], discussion "CJK font integration" on item `2087910376`, **22 May 2020 @ 8:32am**:
  "BMFont can choose the Font descriptor by xml format from 'Export Options'. You may notice the similarity with
  the exported file and Noita font descriptor of 'Steam/steamapps/common/Noita/data/fonts/font_pixel.xml'. And you
  can see the definition of font path on 'Steam/steamapps/common/Noita/data/translations/en.xml'."
- The Thai translation's `translation.xml` declares five font slots
  (`font_default`, `font_inventory_title`, `font_important_message_title`, `font_world_space_message`, and
  `fonts_utf8`/`fonts_pixel_font` flags), which is the same mechanism seen from the modding side.

## F2332-3 — 黑羽夜风, Bilibili article `cv10245623`, published 2021-03-12 (read 2026-12-09)

Title: 【Noita探秘】彩蛋3-神秘眼睛密码（未破解前持续更新） — "Noita secrets, easter egg 3: the mysterious eye
password (continuously updated until it is cracked)".

Quoted verbatim from the article body (the JSON `data.content` of
`api.bilibili.com/x/article/view?id=10245623&mobi_app=iphone&platform=ios&build=1`):

> 这个由不同朝向眼睛组成的图案在noita的世界各地都能找到 […] 生成位置不固定，常见于平行世界 […] 基础眼睛图案有五
> 种，眼睛分别朝向上下左右中 […] 整体排列模式目前发现9种 […] 开启mod后很可能不会出现

> 为了方便解密，可对图案根据眼睛的朝向不同进行0-4编号

> 每行固定都是39个数字，但结尾存在长度不同的情况

> 图案3个1组是我觉得最有可能的情况，因为3个1组最大有125种可能，可以覆盖英语和芬兰语，如果是127-ASCII码，也仅
> 少了2种。

> 对分割后的字段进行频率分析，可以得到最大125种可能里（5*5*5）总共只有83种情况出现。而且重复率不高，83种情况不太
> 可能直接是字母表一一对应。

> 对分割重组后数字串我尝试过多种自带密钥的密码和一些古典密码，包括但不限于三分密码，培根密码，凯撒密码，栅栏密码
> 等。但都没有得到结果

Per-pattern totals printed by the author: 297, 309, 354, 306, 411, 372, 357, 360, 342.
