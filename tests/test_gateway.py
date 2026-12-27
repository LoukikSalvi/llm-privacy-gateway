from privacy_gateway.detect import detect, luhn_ok, verhoeff_ok
from privacy_gateway.evaluate import evaluate, make_examples
from privacy_gateway.gateway import PrivacyGateway


def test_known_checksum_examples():
    assert verhoeff_ok("2363") and not verhoeff_ok("2364")
    assert luhn_ok("4111111111111111") and not luhn_ok("4111111111111112")


def test_llm_never_sees_the_values_and_reply_is_restored():
    seen = []
    gateway = PrivacyGateway(lambda p: seen.append(p) or p)
    text = "Mail asha@mail.example or call 9876543210. Again: asha@mail.example"
    assert gateway.ask(text) == text
    assert "asha" not in seen[0] and "9876543210" not in seen[0]
    assert seen[0].count("[EMAIL_1]") == 2


def test_audit_log_has_counts_only():
    gateway = PrivacyGateway(lambda p: "ok")
    gateway.ask("Card 4111 1111 1111 1111")
    assert gateway.audit_log == [{"CARD": 1}]


def test_typed_tokens_are_not_confused_with_ours():
    gateway = PrivacyGateway(lambda p: p)
    text = "Keep [EMAIL_1] as it is, but write to a@b.example"
    assert gateway.ask(text) == text


def test_ordinary_text_is_untouched():
    assert detect("Meet at 10:30 on 12-05-2026 about order 1234") == []


def test_checksums_reduce_false_alarms_and_keep_recall():
    examples = make_examples(400)
    plain, checked = evaluate(examples, False), evaluate(examples, True)
    assert checked["false alarms"] < plain["false alarms"]
    assert checked["recall"] == plain["recall"]
