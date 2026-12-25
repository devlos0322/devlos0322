#!/usr/bin/env python3
"""프로필 요약 카드(0-profile-details.svg)에서 그래프와 겹치는 긴 항목을 두 줄로 나눈다.

카드 왼쪽 항목(소속 등)이 길면 오른쪽 기여 그래프와 겹친다. 마지막 항목이면 아래 빈 공간으로
줄바꿈하고, 중간 항목이면 말줄임표로 자른다. 카드 구조가 바뀌어 패턴이 맞지 않으면 아무것도 하지 않는다.

사용: wrap_long_items.py <profile-summary-card-output 폴더>
"""
import pathlib
import re
import sys

MAX_CHARS = 30  # 14px 글자 기준, 이보다 길면 그래프 영역에 닿는다
LINE_GAP = 18
ITEM = re.compile(
    r'<text x="(?P<x>[\d.]+)" y="(?P<y>[\d.]+)" class="gpsc-item"(?P<rest>[^>]*font-size: 14px[^>]*)>'
    r"(?P<body>[^<]*)</text>"
)
ENTITY = re.compile(r"&[a-zA-Z#0-9]+;")


def visible_len(text):
    return len(ENTITY.sub("&", text))


def split_balanced(text):
    words = text.split(" ")
    best = None
    for i in range(1, len(words)):
        a, b = " ".join(words[:i]), " ".join(words[i:])
        if visible_len(a) <= MAX_CHARS and visible_len(b) <= MAX_CHARS:
            score = abs(visible_len(a) - visible_len(b))
            if best is None or score < best[0]:
                best = (score, a, b)
    return (best[1], best[2]) if best else None


def truncate(text):
    out = text
    while visible_len(out) > MAX_CHARS - 1 and " " in out:
        out = out.rsplit(" ", 1)[0]
    return out[: MAX_CHARS - 1] + "…" if visible_len(out) > MAX_CHARS - 1 else out + "…"


def process(svg):
    items = list(ITEM.finditer(svg))
    if not items:
        return svg
    last_y = max(float(m.group("y")) for m in items)

    def repl(m):
        text = m.group("body").strip()
        if visible_len(text) <= MAX_CHARS:
            return m.group(0)
        head = f'<text x="{m.group("x")}" y="{m.group("y")}" class="gpsc-item"{m.group("rest")}>'
        parts = split_balanced(text) if float(m.group("y")) == last_y else None
        if parts:
            x = m.group("x")
            return f'{head}<tspan x="{x}">{parts[0]}</tspan><tspan x="{x}" dy="{LINE_GAP}">{parts[1]}</tspan></text>'
        return f"{head}{truncate(text)}</text>"

    return ITEM.sub(repl, svg)


def main():
    root = pathlib.Path(sys.argv[1])
    changed = 0
    for path in sorted(root.glob("*/0-profile-details.svg")):
        before = path.read_text(encoding="utf-8")
        after = process(before)
        if after != before:
            path.write_text(after, encoding="utf-8")
            changed += 1
            print(f"wrapped: {path}")
    print(f"done: {changed} file(s) changed")


if __name__ == "__main__":
    main()
