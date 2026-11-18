"""Rebuild and verify the four frozen public-prose tables inside sf1397."""
import hashlib
import html
import json
import os
from pathlib import Path
import re
import unicodedata
from urllib.error import URLError
from urllib.request import Request, urlopen

import numpy as np

BULK = Path("generated/sf1397")
REPLAY = os.environ.get("SF1397_REPLAY")
if REPLAY:
    if not re.fullmatch(r"[A-Za-z0-9_-]+", REPLAY):
        raise ValueError("invalid SF1397_REPLAY tag")
    BULK = BULK/"replays"/REPLAY
RESULTS = Path("results")
ABC = "abcdefghijklmnopqrstuvwxyz "
PUBLIC_CORPUS_COPIES = {
    "PG:11940": RESULTS/"near_class_replication_20261025/generated/sources/pg11940.txt",
    "PG:36190": RESULTS/"near_class_recovery_gate_20261025/generated/sources/pg36190.txt",
}


def read(path):
    return json.loads(path.read_text())


def matches(raw, pin):
    return hashlib.sha256(raw).hexdigest() == pin["sha256"]


def normalize(text):
    text = unicodedata.normalize("NFKD", text.lower()).encode("ascii", "ignore").decode()
    return " ".join(re.sub("[^a-z]+", " ", text).split())


def public_source(book, destination, parser, pin):
    if destination.is_file():
        return destination.read_text()
    local = PUBLIC_CORPUS_COPIES.get(book["id"])
    if local is not None and local.is_file():
        raw = local.read_bytes()
        if not matches(raw, book["raw"]):
            raise RuntimeError(f"copied public raw source differs: {book['id']}")
        text = parser(raw, book)
        if not matches(text.encode(), pin):
            raise RuntimeError(f"copied public normalized source differs: {book['id']}")
        destination.write_text(text)
        print(book["id"], "used the pinned public corpus copy", flush=True)
        return text
    url = book["url"]
    urls = [url]
    if book["id"].startswith("PG:"):
        bid = book["id"].split(":")[1]
        mirror = "https://gutenberg.pglaf.org/" + "/".join(bid[:-1]) + "/" + bid
        urls = [f"{mirror}/{bid}-0.txt", f"{mirror}/{bid}-8.txt", url,
                f"https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt",
                f"https://www.gutenberg.org/files/{bid}/{bid}-0.txt",
                f"https://www.gutenberg.org/ebooks/{bid}.txt.utf-8"]
    for uri in dict.fromkeys(urls):
        try:
            with urlopen(Request(uri, headers={"User-Agent": "Mozilla/5.0 (public puzzle corpus restoration)"}), timeout=20) as response:
                raw = response.read()
        except URLError as error:
            print(uri, str(error), flush=True)
            continue
        text = parser(raw, book)
        variants = [text]
        if parser is body1370 and uri.endswith("-8.txt"):
            variants.append(parser(raw.decode("latin-1").encode(), book))
        if parser is body1292 and book["id"].startswith("PG:"):
            lf = parser(raw.replace(b"\r\n", b"\n"), book)
            variants += [lf, lf+"\n\n"]
        text = next((candidate for candidate in variants if matches(candidate.encode(),pin)), None)
        if text is not None:
            destination.write_text(text)
            return text
        print(uri, "normalized source differs from pin", flush=True)
    raise RuntimeError(f"pinned public source unavailable: {book['id']}")


def body1292(raw, book):
    text = raw.decode("utf-8-sig", errors="replace")
    if book["id"].startswith("PG:"):
        start = re.search(r"\*\*\* START OF .*?\*\*\*", text)
        end = re.search(r"\*\*\* END OF .*?\*\*\*", text)
        return text[start.end():end.start()] if start and end else ""
    pars = [html.unescape(re.sub("<[^>]+>", "", content)).strip()
            for content in re.findall(r"<p\b[^>]*>(.*?)</p>", text, re.S)]
    return "\n\n".join(p for p in pars if len(p)>160 and len(p.split())>25)+"\n"


def body1370(raw, _book):
    text = raw.decode("utf-8", errors="replace").replace("\r\n", "\n")
    text = re.split(r"\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^\n]*\n",
                    text, maxsplit=1, flags=re.I)[-1]
    text = re.split(r"\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK",
                    text, maxsplit=1, flags=re.I)[0]
    return normalize(text)+"\n"


def train(texts, order_max, path):
    with path.open("wb") as output:
        previous = None
        sequences = [np.fromiter((ABC.index(c) for c in text), np.int64) for text in texts]
        for order in range(1, order_max+1):
            counts = np.zeros(27**order, dtype=np.int64)
            for seq in sequences:
                codes = np.zeros(len(seq)-order+1, np.int64)
                for j in range(order):
                    codes = codes*27 + seq[j:j+len(codes)]
                counts += np.bincount(codes, minlength=len(counts))
            if order == 1:
                previous = (counts+.1)/(counts.sum()+2.7)
            else:
                arr = counts.reshape((27,)*(order-1)+(27,))
                previous = (arr+10*previous[None, ...])/(arr.sum(axis=-1,keepdims=True)+10)
            np.log(previous).astype("<f8").tofile(output)


def main():
    dest = BULK/"tables"
    dest.mkdir(exist_ok=True)
    frozen = read(RESULTS/"freq83_1395_20261118/FREEZE.json")["corpus_tables"]
    books1292 = read(RESULTS/"tcdeck_1292_20261111/SOURCES.json")["books"]
    books1370 = read(RESULTS/"lmbest_1370_20261117/S_FREEZE.json")["training"]
    failures = {}
    for lang in ("en", "fi"):
        for prefix, order, books, parser, field in (
            ("lm", 4, [b for b in books1292 if b["role"]=="train"], body1292, "body"),
            ("S", 5, books1370, body1370, "normalized"),
        ):
            name = f"{prefix}_{lang}.bin"
            path = dest/name
            if path.is_file() and matches(path.read_bytes(), frozen[name]):
                continue
            try:
                texts = []
                for book in books:
                    if book["language"] != lang:
                        continue
                    pin = book[field]
                    corpus_path = dest/(prefix+"_"+Path(pin["path"]).name)
                    text = public_source(book, corpus_path, parser, pin)
                    if not matches(text.encode(), pin):
                        raise RuntimeError(f"public source differs: {book['id']}")
                    texts.append(normalize(text))
                train(texts, order, path)
                if not matches(path.read_bytes(), frozen[name]):
                    raise RuntimeError(f"table hash differs: {name}")
                print(name, frozen[name]["sha256"], flush=True)
            except RuntimeError as error:
                failures[name] = str(error)
                print(name, str(error), flush=True)
    if failures:
        raise SystemExit(failures)


if __name__ == "__main__":
    main()
