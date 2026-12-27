"""Replace personal data with tokens, call the LLM, then restore the values."""
import re
from collections import Counter

from .detect import detect


class PrivacyGateway:
    def __init__(self, llm):
        self.llm = llm            # any function: prompt -> reply
        self.audit_log = []       # counts only, never the values

    def redact(self, text):
        tokens, by_value, counts, parts, last = {}, {}, Counter(), [], 0
        for start, end, kind in detect(text):
            value = text[start:end]
            if value not in by_value:
                counts[kind] += 1
                token = f"[{kind}_{counts[kind]}]"
                while token in text:   # never clash with text the person typed
                    counts[kind] += 1
                    token = f"[{kind}_{counts[kind]}]"
                by_value[value] = token
                tokens[token] = value
            parts += [text[last:start], by_value[value]]
            last = end
        return "".join(parts) + text[last:], tokens

    def ask(self, prompt):
        safe, tokens = self.redact(prompt)
        self.audit_log.append(dict(Counter(t[1:].rsplit("_", 1)[0] for t in tokens)))
        reply = self.llm(safe)
        if not tokens:
            return reply
        pattern = re.compile("|".join(re.escape(t) for t in tokens))
        return pattern.sub(lambda m: tokens[m.group()], reply)
