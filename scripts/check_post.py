#!/usr/bin/env python3
"""Deterministic pre-publish hygiene checker for JaehaSS.github.io posts.

Checks:
1. Filename & Jekyll frontmatter contract (layout, title, date, description, tags)
2. Sensitive data / anonymization leaks (client names, internal repos, local paths, IPs)
3. Wiki leftovers (relative .md links, unrendered [[wikilinks]])
4. Korean AI-tell & typography rules (absolute errors + frequency-conditioned warnings)
"""

from __future__ import annotations

import argparse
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
    (
        r"따뜻한\s*온기|사전에\s*미리|다시\s*재(?:실행|시도|시작|검토|확인|생성|요청)|기존의?\s*레거시|가장\s*최(?:고|대|소|선|적|근)|함께\s*공동(?:으로)?|직접\s*스스로|반드시\s*필수(?:로|적)|서로\s*상호|역전\s*앞|처갓집|생일날",
        "겹말(같은 뜻 중복) 감지",
    ),
    (
        r"되어지[고면다었는]|에\s*의해\s",
        "이중 피동 또는 번역 피동('~에 의해') 감지",
    ),
    (
        r"(?:개선|적용|처리|검토|진행|수행|반영|발생|제공|구성|관리|효율성?)(?:이|가)\s*(?:이루어[지졌진질]|진행\s*중|진행[되됐된될]|증대[되됐된될]|향상[되됐된될])",
        "명사화 피동('~이 이루어지다/진행 중이다/증대된다') 감지 (행위자 주어 능동문 권장)",
    ),
    (
        r"기인하[는여였는고다]|도모하[는여였는고다]|제고하[는여였는고다]|의\s*부재(?:로|에|가|는)",
        "관료적 한자어 감지 (쉬운 우리말 동사 권장)",
    ),
    (
        r"[가-힣]+의\s+[가-힣]+의\s+[가-힣]+의|(?:을|를)\s*통한\s+[가-힣]+의\s+[가-힣]+",
        "명사구 연쇄('~의' 반복 또는 '~을 통한 ~의') 감지 (동사 중심 풀기 권장)",
    ),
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


def check_file(path: Path, prose_only: bool = False) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    text = path.read_text(encoding="utf-8")
    meta, body = parse_frontmatter(text)

    if not prose_only:
        if not FILENAME_RE.match(path.name):
            errors.append(f"파일명 규칙 불일치: {path.name} (YYYY-MM-DD-slug.md 필요)")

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

    if not prose_only:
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
            warnings.append(f"[문체] {label} ({len(matches)}건, 예: '{matches[0]}')")

    for pattern, threshold, label in FREQUENCY_RULES:
        count = len(re.findall(pattern, prose))
        if count >= threshold:
            warnings.append(f"[문체 빈도] {label}: {count}회 (기준 {threshold}회 미만)")

    tilde_ranges = re.findall(r"\d+~\d+", prose)
    if tilde_ranges:
        warnings.append(f"[표기] 물결표 수치 범위 {len(tilde_ranges)}건: {tilde_ranges[0]} (en dash '–' 권장)")

    return errors, warnings


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        description="Deterministic pre-publish hygiene and Korean prose style checker."
    )
    parser.add_argument(
        "--prose-only",
        action="store_true",
        help="Check Korean prose style and typography rules only (skip filename, frontmatter, sensitive patterns, and wiki links).",
    )
    parser.add_argument("files", nargs="+", help="Markdown file paths to inspect.")
    args = parser.parse_args(argv[1:])

    total_errors = 0
    total_warnings = 0

    for arg in args.files:
        path = Path(arg)
        if not path.is_file():
            print(f"[ERROR] 파일 없음: {path}")
            total_errors += 1
            continue

        errors, warnings = check_file(path, prose_only=args.prose_only)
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
