"""Demo with a stand-in LLM: python -m privacy_gateway"""
from .gateway import PrivacyGateway


def pretend_llm(prompt):
    print("What the LLM sees:\n ", prompt)
    return f"Draft reply: we will contact you using the details given. ({prompt})"


gateway = PrivacyGateway(pretend_llm)
message = "Customer asha@mail.example, phone +91 9876543210, says card 4111 1111 1111 1111 was charged twice."
print("What the person typed:\n ", message)
print("What the person gets back:\n ", gateway.ask(message))
print("What the audit log keeps:\n ", gateway.audit_log)
