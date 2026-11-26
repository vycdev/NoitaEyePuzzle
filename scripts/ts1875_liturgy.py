"""Extract printed prayer and lection blocks from the historical FPEC HTML."""

from bs4 import BeautifulSoup, NavigableString, Tag


def prayer_blocks(payload):
    article = BeautifulSoup(payload, "html.parser").find("article")
    assert article is not None
    for rubric in article.select(".bcp-rubric"):
        rubric.extract()
    chunks = []
    pending = []

    def flush():
        text = " ".join(" ".join(pending).split())
        if text:
            chunks.append(text)
        pending.clear()

    for child in article.children:
        if isinstance(child, NavigableString):
            pending.append(str(child))
        elif isinstance(child, Tag):
            if child.name in {"div", "hr", "p"}:
                flush()
                if child.name == "p":
                    pending.append(child.get_text(" ", strip=True))
                    flush()
            elif child.name != "br":
                pending.append(child.get_text(" ", strip=True))
    flush()
    return chunks


def correctness():
    toy = (b'<article><div class="bcp-centered">Heading</div>'
           b'<strong>ALMIGHTY</strong> God, do hear us. </p>'
           b'<div class="bcp-centered">Second heading</div>'
           b'<p><span class="bcp-rubric">Rubric</span>We give thanks.</p>'
           b'<strong>Grant</strong> this prayer, we ask.</article>')
    assert prayer_blocks(toy) == ["ALMIGHTY God, do hear us.",
                                  "We give thanks.", "Grant this prayer, we ask."]
    return 1
