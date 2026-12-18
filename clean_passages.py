"""Clean baseline passages from the RAGUnderPressure extractor.

Usage:
  python clean_passages.py --input generated/task03-baseline.jsonl \
                           --output generated/task03-improved.jsonl
Only the `text` field changes. passage_id, document_id,
physical_page_number and source_page_ids are copied unchanged.
"""
import argparse
import collections
import json
import re

FOOTER = "Reprint 2026-27"
PAGE_NUM = re.compile(r"^\d{1,3}$")


# Problem 1: repeated footer on the last line
def remove_footer(text):
    lines = text.rstrip().split("\n")
    if lines and lines[-1].strip() == FOOTER:
        lines.pop()
    return "\n".join(lines)


# Problem 2: running header at the top of the page
def header_offset_sample(text, physical):
    """Return printed_page - physical_page if the full header is present."""
    lines = text.lstrip("\n").split("\n")
    if len(lines) >= 2:
        a, b = lines[0].strip(), lines[1].strip()
        if len(a) > 3 and a.isupper() and PAGE_NUM.match(b):
            return int(b) - physical
        if PAGE_NUM.match(a) and b == "BIOLOGY":
            return int(a) - physical
    return None


def remove_running_header(text, physical=None, offset=None):
    lines = text.lstrip("\n").split("\n")
    if len(lines) >= 2:
        a, b = lines[0].strip(), lines[1].strip()
        if len(a) > 3 and a.isupper() and PAGE_NUM.match(b):
            return "\n".join(lines[2:])          # CHAPTER TITLE + page number
        if PAGE_NUM.match(a) and b == "BIOLOGY":
            return "\n".join(lines[2:])          # page number + BIOLOGY
    # header that is only a page number: remove it only if it is the
    # printed number this page is expected to have
    if (offset is not None and lines and PAGE_NUM.match(lines[0].strip())
            and int(lines[0]) == physical + offset):
        return "\n".join(lines[1:])
    return "\n".join(lines)


# Problem 3: hard line wraps, hyphenated line ends, double spaces
def join_wrapped_lines(text):
    text = re.sub(r"(?<=[a-z])-[ \t]*\n(?=[a-z])", "", text)
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    if not lines:
        return ""
    width = max(len(l) for l in lines)
    paragraphs, current = [], ""
    for line in lines:
        current = f"{current} {line}" if current else line
        if len(line) < 0.75 * width:      # short line = end of paragraph/heading
            paragraphs.append(current)
            current = ""
    if current:
        paragraphs.append(current)
    return "\n".join(re.sub(r"[ \t]{2,}", " ", p) for p in paragraphs)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--output", required=True)
    args = ap.parse_args()

    with open(args.input, encoding="utf-8") as f:
        rows = [json.loads(l) for l in f]

    # pass 1: printed-page offset per document, from full headers
    samples = collections.defaultdict(collections.Counter)
    for r in rows:
        o = header_offset_sample(remove_footer(r["text"]), r["physical_page_number"])
        if o is not None:
            samples[r["document_id"]][o] += 1
    offsets = {d: c.most_common(1)[0][0] for d, c in samples.items()}

    # pass 2: clean
    footer = header = joined = 0
    with open(args.output, "w", encoding="utf-8", newline="\n") as fout:
        for r in rows:
            t0 = r["text"]
            t1 = remove_footer(t0)
            t2 = remove_running_header(t1, r["physical_page_number"],
                                       offsets.get(r["document_id"]))
            t3 = join_wrapped_lines(t2)
            footer += t1 != t0.rstrip()
            header += t2 != t1.lstrip("\n")
            joined += t3 != t2
            r["text"] = t3 if t3.strip() else t0
            fout.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"passages: {len(rows)}, footers removed: {footer}, "
          f"headers removed: {header}, passages re-flowed: {joined}")


if __name__ == "__main__":
    main()