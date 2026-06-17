# Token-Lean Steering 🦀✨

> **Reduce AI agent token waste and optimize human-AI interaction efficiency.**

A practical framework and CLI tool that transforms verbose AI interactions into **high-density, low-token** exchanges. Born from the Ponytail (Anti-Overengineering) philosophy.

## 🚀 The Problem

AI agents waste **40-80%** of their tokens on:
- **Politeness fluff**: "I'm sorry for the inconvenience..."
- **Recapitulation**: Repeating your prompt back to you
- **Over-explanation**: Detailed tutorials for one-line fixes
- **Hedge words**: "Basically, I think it might be perhaps a little bit slow..."

## 🛠️ The Tool: `prompt_lean.py`

A CLI tool that compresses verbose prompts in seconds.

### Quick Start

```bash
# Compress a verbose prompt
python3 prompt_lean.py compress "Your long polite prompt here..."

# Analyze token waste (see what was removed)
python3 prompt_lean.py analyze "Your prompt..."

# Get token count
python3 prompt_lean.py count "Your text here"

# Shell mode (for piping)
echo "Your prompt..." | python3 prompt_lean.py shell
```

### Examples

```bash
$ python3 prompt_lean.py compress \
  "I'm sorry to bother you, but could you please help me check \
   why the database connection keeps timing out? I think it might \
   be a caching issue. Thank you very much for your help!"

# Before: 44 tokens  |  After: 22 tokens  |  Saved: 22 (50%)
# → Help me check why the database connection keeps timing out?
#   it might be a caching issue.
```

```bash
$ echo "您好，非常感謝您的耐心等待。我理解您想詢問關於這個程式碼的
  最佳化方案，可以麻煩請您幫我看一下嗎？謝謝！" | python3 prompt_lean.py compress

# → 關於這個程式碼的最佳化方案，可以麻煩請您幫我看一下嗎？
```

### How It Works

1. **Sentence splitting** — breaks text into individual sentences
2. **Polite prefix stripping** — removes opening fluff while keeping content
   - "Could you please check X?" → "Check X?"
   - "我理解您想詢問關於..." → "關於..."
3. **Pure fluff removal** — removes entire sentences that are just closings
   - "Thank you for your help!" → (removed)
   - "謝謝！" → (removed)
4. **Inline hedge cleanup** — removes filler words from content sentences
   - "it might be a little bit slow" → "it might be slow"

## 🔧 The Framework: Agent-Side Rules

For AI agents to adopt this natively, inject these into your system prompt:

```
### Token-Lean Mode (Active)
- **Zero Fluff**: No "I am happy to help" or "I apologize for..."
- **Result-First**: Deliver answer immediately. Explain only if asked.
- **Implicit Action**: Just do it. Don't ask "Can I proceed?"
- **Implicit Acknowledgment**: Don't repeat my request back to me.
- **Implicit Confirmation**: "Fixed line 42." beats "I have updated file X."
```

## 🔍 Token Waste Audit Checklist

Check your conversations for these common patterns:

| Leak Type | Example | Cost |
|---|---|---|
| Politeness | "I am sorry for the inconvenience..." | ~50 tokens |
| Recapitulation | "I understand you're asking about X..." | ~30 tokens |
| Over-Explanation | Explaining pandas basics for a one-line fix | ~200 tokens |
| Context Loop | Repeating background info every turn | ~100 tokens/turn |
| Empty Closing | "Let me know if you have any questions." | ~15 tokens |

## 📊 Benchmarks

| Scenario | Before | After | Savings |
|---|---|---|---|
| English dev request | 44 tokens | 22 tokens | **50%** |
| Chinese request | 38 tokens | 18 tokens | **53%** |
| Full conversational prompt | 90 tokens | 54 tokens | **40%** |

## 🦞 Philosophy

This tool embodies the **Ponytail (Anti-Overengineering)** mindset:

> **YAGNI:** Does this need to exist? → **Stdlib** → **Platform native** → **One-liner** → **Minimum that works**

Every character of fluff you remove is a character of signal you amplify.

## 📄 License

MIT — The shortest license that works.
