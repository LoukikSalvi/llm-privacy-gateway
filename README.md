# LLM Privacy Gateway

![Python](https://img.shields.io/badge/Python-3.11%2B-blue) ![Privacy](https://img.shields.io/badge/Privacy-redact%20and%20restore-orange) ![Licence](https://img.shields.io/badge/Licence-MIT-green)

Hides Indian personal data **before a prompt reaches an LLM**, then puts it back in the reply.

> Reference implementation. Test identifiers are random, made at run time and never stored.

**At a glance**

- Detects email, phone, PAN, Aadhaar and card numbers
- Uses checksums to tell real ID formats from order numbers
- Raises precision from **66.2% to 98.7%** with the same recall
- The audit log keeps counts, never values

## How it works

```mermaid
flowchart LR
    P[Prompt] --> R[Replace personal data with tokens]
    R --> L[Any LLM]
    L --> B[Restore the values]
    B --> U[Reply]
    R --> A[Audit log: counts only]
```

## Comparison of results

2,000 generated sentences: 1,209 with personal data, the rest with look-alike order and shipment numbers.

![False alarms and missed data with and without checksums](docs/comparison.png)

| Method | Precision | Recall | False alarms | Missed |
| --- | --- | --- | --- | --- |
| Patterns only | 66.2% | 95.6% | 591 | 53 |
| **Patterns + checksums** | **98.7%** | 95.6% | **15** | 53 |

**What this shows:** checksums remove most false alarms. They do not find more data. The 53 misses are unusual spellings, such as "name at mail dot example". The size of the gain depends on how many look-alike numbers your text contains.

## Run it

```bash
python -m privacy_gateway            # see the full round trip
python -m privacy_gateway.evaluate   # reproduce the table
pip install -r requirements.txt && python -m pytest
```

```python
from privacy_gateway.gateway import PrivacyGateway

gateway = PrivacyGateway(my_llm_function)   # prompt in, reply out
answer = gateway.ask("Email asha@mail.example about the refund")
```

## Project structure

```text
privacy_gateway/
  detect.py      patterns, Verhoeff and Luhn checksums
  gateway.py     redact, call the LLM, restore, log
  evaluate.py    precision and recall test
tests/           automated tests
```

## Limits

- **It misses about 4 in 100 items in this test.** Do not rely on it as your only protection.
- It does not detect names, addresses, dates of birth or free-text health details.
- A card or Aadhaar number typed with a mistake fails its checksum, so it is not hidden.
- Using it does not by itself make a system legally compliant.

## Documentation

Method, design decisions and extension points: [docs/DOCUMENTATION.md](docs/DOCUMENTATION.md)

## Author

**Dr. Loukik Salvi**, AI engineer, researcher and trainer · [LinkedIn](https://www.linkedin.com/in/dr-loukik-salvi-589510164)

MIT License
