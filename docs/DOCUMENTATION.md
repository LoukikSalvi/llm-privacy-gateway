# LLM Privacy Gateway: technical documentation

## Problem

Staff paste customer details into LLM prompts. Hiding every long number breaks useful prompts, because order numbers look like ID numbers.

## Method

1. Search the text with one pattern for each type of data.
2. Confirm Aadhaar numbers with the Verhoeff checksum and cards with Luhn.
3. Replace each value with a token such as `[EMAIL_1]`. The same value always gets the same token within a prompt.
4. Send the safe prompt to the LLM.
5. Restore the values in the reply and log only the counts.

## Design decisions

| Decision | Reason | Trade-off |
| --- | --- | --- |
| Checksums | Separate IDs from look-alike numbers | A mistyped ID is not hidden |
| Tokens, not deletion | The LLM can still refer to each item | The LLM may alter a token, which then stays in the reply |
| Values kept in memory only | Nothing sensitive is stored | Tokens do not carry across prompts |
| Patterns, not a model | Fast and explainable | Cannot find names |

## Evaluation

A detection is correct only if the full value and its type both match. Precision is the share of detections that are correct. Recall is the share of personal data found. About 10% of email and phone examples use unusual spellings on purpose.

## How to extend it

- **New type:** add a pattern to `PATTERNS` and, if it has one, a checksum to `CHECKS`.
- **Names:** add a named-entity model that returns the same `(start, end, type)` form.
- **Stricter mode:** call `detect(text, checksums=False)` if a false alarm is cheaper than a miss.

## Reproduce the results

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m pytest
python -m privacy_gateway.evaluate --chart
```

Random seeds are fixed. Small differences are possible with other library versions.
