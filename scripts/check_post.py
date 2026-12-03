#!/usr/bin/env python3
"""Deterministic pre-publish hygiene checker for JaehaSS.github.io posts.

Checks:
1. Filename & Jekyll frontmatter contract (layout, title, date, description, tags)
2. Sensitive data / anonymization leaks (client names, internal repos, local paths, IPs)
3. Wiki leftovers (relative .md links, unrendered [[wikilinks]])
4. Korean AI-tell & typography rules (absolute errors + frequency-conditioned warnings)
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

SENSITIVE_PATTERNS = [
    (r"/Users/[^\s`\"')]+", "로컬 절대 경로 노출"),
    (r"미래에셋|삼성생명|한화생명|교보생명|신한라이프", "고객사 실명 노출"),
    (r"\b(?:autocapture-back|capturefront|sli-core|shezback|hw-autodit|llmGateway)\b", "사내 비공개 저장소명 노출"),
    (r"\b(?:L03|N02|N05)\b", "내부 고객사 코드 노출"),
    (r"\b112\.151\.\d+\.\d+\b", "사설/개인 서버 IP 노출"),
    (r"tkdgkwogk@|010-\d{4}-\d{4}", "개인 연락처 직접 기재 확인 필요"),
    (r"sops\.yaml|age1[0-9a-z]{20,}|ghp_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{20,}", "비밀/토큰 패턴 감지"),
]

ABSOLUTE_STYLE_PATTERNS = [
    (r"—", "엠대시(—) 사용 (콜론 또는 접속사로 교체 권장)"),
    (r"[§⇒]", "금지 표기 기호(§, ⇒) 사용"),
    (r"시사하는 바가 크다|패러다임을 바꾸|혁신적인|강력한 도구|체계적인 접근|결론적으로 말씀드리면", "AI 상투구 감지"),
]

FREQUENCY_RULES = [
    (r"(?:가|이) 아니라\s", 3, "부정 대조('A가 아니라 B') 반복"),
    (r"(?:을|를) 통해", 5, "'~을/를 통해' 과다 반복"),
]

FILENAME_RE = re.compile(r"^\d{4}-\d{2}-\d{2}-[a-z0-9][a-z0-9-]*\.md$")


def strip_code_blocks(text: str) -> str:
    text = re.sub(r"```[\s\S]*?```", "", text)
    text = re.sub(r"`[^`\n]+`", "", text)
    return text


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    if not text.startswith("---\n"):
        return {}, text
    end = text.find("\n---\n", 4)
    if end == -1:
        return {}, text
    raw_fm = text[4:end]
    body = text[end + 5 :]
    meta: dict[str, str] = {}
    for line in raw_fm.splitlines():
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    return meta, body


def check_file(path: Path) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    if not FILENAME_RE.match(path.name):
        errors.append(f"파일명 규칙 불일치: {path.name} (YYYY-MM-DD-slug.md 필요)")

    text = path.read_text(encoding="utf-8")
    meta, body = parse_frontmatter(text)

    for key in ("layout", "title", "date", "description", "tags"):
        if not meta.get(key):
            errors.append(f"frontmatter 필수 키 누락: {key}")
    if meta.get("layout") and meta["layout"] != "post":
        errors.append(f"layout 값이 'post'가 아님: {meta['layout']}")

    # Check sensitive patterns across the whole file (including code blocks)
    for pattern, label in SENSITIVE_PATTERNS:
        matches = re.findall(pattern, text)
        if matches:
            sample = matches[0]
            errors.append(f"[민감정보] {label}: '{sample}'")

    prose = strip_code_blocks(body)

    # Wiki leftover links
    rel_md = re.findall(r"\[[^\]]+\]\((?!https?://|/|#)[^)]+\.md(?:#[^)]+)?\)", prose)
    if rel_md:
        errors.append(f"[위키 잔여 링크] 상대 .md 링크 {len(rel_md)}건: {rel_md[0]}")

    wikilinks = re.findall(r"\[\[[^\]]+\]\]", prose)
    if wikilinks:
        errors.append(f"[위키 잔여 링크] 위키링크 {len(wikilinks)}건: {wikilinks[0]}")

    # Style checks on prose
    for pattern, label in ABSOLUTE_STYLE_PATTERNS:
        matches = re.findall(pattern, prose)
        if matches:
            warnings.append(f"[문체] {label} ({len(matches)}건)")

    for pattern, threshold, label in FREQUENCY_RULES:
        count = len(re.findall(pattern, prose))
        if count >= threshold:
            warnings.append(f"[문체 빈도] {label}: {count}회 (기준 {threshold}회 미만)")

    tilde_ranges = re.findall(r"\d+~\d+", prose)
    if tilde_ranges:
        warnings.append(f"[표기] 물결표 수치 범위 {len(tilde_ranges)}건: {tilde_ranges[0]} (en dash '–' 권장)")

    return errors, warnings


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print("Usage: python3 scripts/check_post.py <post1.md> [post2.md ...]")
        return 2

    total_errors = 0
    total_warnings = 0

    for arg in argv[1:]:
        path = Path(arg)
        if not path.is_file():
            print(f"[ERROR] 파일 없음: {path}")
            total_errors += 1
            continue

        errors, warnings = check_file(path)
        total_errors += len(errors)
        total_warnings += len(warnings)

        status = "FAIL" if errors else ("WARN" if warnings else "PASS")
        print(f"=== {status}: {path.name} ===")
        for e in errors:
            print(f"  [ERROR] {e}")
        for w in warnings:
            print(f"  [WARN]  {w}")

    print(f"\nSummary: {total_errors} error(s), {total_warnings} warning(s)")
    return 1 if total_errors > 0 else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
