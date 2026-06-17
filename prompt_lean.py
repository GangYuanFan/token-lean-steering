#!/usr/bin/env python3
"""
prompt_lean.py — Token Lean Optimizer
========================================
CLI tool to compress verbose prompts into high-density, low-token equivalents.
Also analyzes text for token waste patterns.

Usage:
    python3 prompt_lean.py compress "Your long prompt here..."
    echo "Long prompt..." | python3 prompt_lean.py compress
    python3 prompt_lean.py analyze conversation.txt
    python3 prompt_lean.py count "text here"
"""

import sys
import re


# ─── Token Estimation ──────────────────────────────────────────────
def estimate_tokens(text: str) -> int:
    cjk = sum(1 for c in text if '\u4e00' <= c <= '\u9fff')
    other = len(text) - cjk
    return round(other / 4 + cjk / 2)


# ─── Sentence Splitting ────────────────────────────────────────────
def split_sentences(text: str) -> list[str]:
    parts = re.split(r'(?<=[。！？.!?])\s*(?=[\u4e00-\u9fffA-Za-z0-9"])', text)
    result = []
    for s in parts:
        for line in s.split('\n'):
            line = line.strip()
            if line:
                result.append(line)
    return result


# ─── Polite Prefixes (strip prefix, keep content after) ────────────
EN_POLITE_PREFIXES = [
    r"(?i)^(i'm|i am)\s+(sorry\s+(for\s+(the\s+)?(trouble|inconvenience|delay|bother)\s*[,;]?\s*|to\s+bother\s+you\s*[,;]?\s*)?)?(but\s+)?(i\s+was\s+wondering\s+(if\s+)?)?",
    r"(?i)^(could you please|could you kindly|could you|can you please|can you|would you please|would you|will you please|will you)\s+",
    r"(?i)^(i\s+would\s+like\s+to|i\s+want\s+to)\s+",
    r"(?i)^i understand (you('re| are) (asking|looking)\s+(about|for|into)\s+)?",
    r"(?i)^(i|we)\s+(am|are|would be)\s+(happy|glad|pleased|delighted)\s+to\s+",
]

ZH_POLITE_PREFIXES = [
    r"^[您好你好，。!！\s]*我理解您(想|要)?(詢問|問|了解)\s*",
    r"^[您好你好，。!！\s]*可以(麻煩)?請?您(幫我)?",
    r"^[您好你好，。!！\s]*麻煩您(幫我|看一下|檢查一下)",
]

ALL_POLITE_PREFIXES = EN_POLITE_PREFIXES + ZH_POLITE_PREFIXES


def strip_polite_prefix(sentence: str) -> str:
    result = sentence
    while True:
        prev = result
        for pattern in ALL_POLITE_PREFIXES:
            result = re.sub(pattern, "", result, count=1)
        if result == prev:
            break
    return result.strip()


# ─── Pure Fluff Sentences (entire sentence has zero content) ────────
EN_PURE_FLUFF = [
    r"^((i\s+)?have\s+to\s+)?thank\s+(you|so much|very much|you very much|you in advance|in advance)",
    r"^((i\s+)?have\s+to\s+)?thanks(\s+(a lot|in advance|so much))?",
    r"^let me know if you have any (other |further )?questions",
    r"^i('ll| will) get back to you",
    r"^feel free to (reach out|ask|contact)",
    r"^i apologize (for|if)",
    r"^at your (earliest )?convenience",
    r"^sorry(\s+(for\s+(the\s+)?(inconvenience|trouble|delay)|about\s+that))?",
    r"^i('m| am)\s+sorry(\s+(for\s+(the\s+)?(inconvenience|trouble|delay)|about\s+that))?",
    r"^thanks for",
    r"^(thank you|thanks)(\s+(for|so|very|in|a)).*",
]

ZH_PURE_FLUFF = [
    r"^[您好你好，。!！\s]*(非常|由衷|在此)?(感謝|謝謝)(您)?(的配合|的理解|的支持|的耐心等待|的關注|的來信)?",
    r"^[您好你好，。!！\s]*很高興能為(您|你)服務",
    r"^[您好你好，。!！\s]*如有[\s\S]*?任何問題[\s\S]*?請隨時(與我聯繫|聯繫我|提出)",
    r"^[您好你好，。!！\s]*如(果|您)有[\s\S]*?任何問題[\s\S]*?請隨時(與我聯繫|聯繫我|提出)",
    r"^[您好你好，。!！\s]*(非常|深表)?抱歉(給您)?(帶來|造成)(不便|困擾)",
    r"^[您好你好，。!！\s]*好的，?我(現在)?(就來)?為您(處理|解決)",
    r"^[您好你好，。!！\s]*收到您的請求",
    r"^[您好你好，。!！\s]*不用擔心",
    r"^[您好你好，。!！\s]*您(可以)?放心",
]

ALL_PURE_FLUFF = EN_PURE_FLUFF + ZH_PURE_FLUFF


def is_pure_fluff(sentence: str) -> bool:
    """Check start-anchored; remove if sentence is short or fluff covers most of it."""
    stripped = sentence.strip().rstrip('.,!?\u3002\uff01\uff1f')
    if not stripped:
        return True
    for pattern in ALL_PURE_FLUFF:
        m = re.match(pattern, stripped, re.IGNORECASE)
        if m:
            covered = m.end() - m.start()
            if covered >= len(stripped) * 0.6 or len(stripped) < 60:
                return True
    return False


# ─── Inline Fluff Words ────────────────────────────────────────────
INLINE_FLUFF = [
    (r"(?i)\b(basically|essentially|literally|actually|simply|quite frankly)\b\s*", ""),
    (r"(?i)\b(i think|i believe|i feel|i guess|it seems|it appears)\b\s*", ""),
    (r"(?i)\b(in my opinion|from my perspective)\b\s*", ""),
    (r"(?i)\b(with that in mind|that being said)\b\s*", ""),
    (r"(?i)\b(a little bit|kind of|sort of|in some ways)\b\s*", ""),
    (r"(?i)\b(possibly|probably|perhaps)\b\s*", ""),
    (r"(?i)\b(i was wondering)\b\s*", ""),
    (r"(?i)\band\s+let me know\s+", " "),
]


def clean_inline(text: str) -> str:
    result = text
    for pat, repl in INLINE_FLUFF:
        result = re.sub(pat, repl, result)
    result = re.sub(r'\s{2,}', ' ', result).strip()
    return result


# ─── Main Compress ─────────────────────────────────────────────────
def compress(text: str) -> str:
    sentences = split_sentences(text)
    cleaned = []
    for s in sentences:
        stripped = strip_polite_prefix(s)
        if not stripped:
            stripped = s
        cleaned_s = clean_inline(stripped)
        if not cleaned_s or is_pure_fluff(cleaned_s):
            continue
        cleaned_s = re.sub(r'^[\s,;:.!?]+', '', cleaned_s).strip()
        cleaned.append(cleaned_s)
    result = " ".join(cleaned)
    result = re.sub(r'\s{2,}', ' ', result)
    if result and result[0].islower() and ord(result[0]) < 128:
        result = result[0].upper() + result[1:]
    return result.strip()


def analyze(text: str) -> dict:
    sentences = split_sentences(text)
    ot = estimate_tokens(text)
    kept, removed = [], []
    for s in sentences:
        stripped = strip_polite_prefix(s)
        if not stripped:
            stripped = s
        cleaned_s = clean_inline(stripped)
        if not cleaned_s or is_pure_fluff(cleaned_s):
            removed.append(s)
        else:
            kept.append(cleaned_s)
    compressed = re.sub(r'\s{2,}', ' ', " ".join(kept)).strip()
    ct = estimate_tokens(compressed)
    savings = ot - ct
    return {
        "total_sentences": len(sentences),
        "fluff_removed": len(removed),
        "original_chars": len(text),
        "original_tokens": ot,
        "compressed_chars": len(compressed),
        "compressed_tokens": ct,
        "tokens_saved": savings,
        "savings_pct": round(savings / ot * 100, 1) if ot else 0,
        "removed_sentences": removed[:10],
        "compressed_text": compressed,
    }


# ─── CLI ─────────────────────────────────────────────────────────────
def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__.strip())
        sys.exit(0)
    cmd, *rest = args
    text = " ".join(rest) if rest else sys.stdin.read().strip()
    if not text:
        print("Error: No input.", file=sys.stderr)
        sys.exit(1)

    if cmd == "compress":
        result = compress(text)
        ot = estimate_tokens(text)
        ct = estimate_tokens(result)
        print(f"--- Token Lean Compression ---")
        print(f"Before: {ot} tokens  |  After: {ct} tokens  |  Saved: {ot-ct} ({int((ot-ct)/ot*100)}%)" if ot else "0")
        print(f"\n{result}")
    elif cmd == "analyze":
        r = analyze(text)
        print(f"Sentences: {r['total_sentences']} total, {r['fluff_removed']} fluff removed")
        print(f"Chars: {r['original_chars']} → {r['compressed_chars']}  |  Tokens: {r['original_tokens']} → {r['compressed_tokens']}  |  Saved: {r['tokens_saved']} ({r['savings_pct']}%)")
        if r['removed_sentences']:
            print("Removed fluff:")
            for s in r['removed_sentences']:
                print(f"  \u2716 \"{s[:60]}{'...' if len(s)>60 else ''}\"")
        print(f"\nOptimized:\n{r['compressed_text']}")
    elif cmd == "count":
        print(f"Chars: {len(text)}  |  Est. Tokens: {estimate_tokens(text)}")
    elif cmd == "shell":
        print(compress(text))
    else:
        print(f"Unknown: {cmd}\nTry: compress | analyze | count | shell", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
