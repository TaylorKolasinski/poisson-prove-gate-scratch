"""Small rule-and-chance billing triage example agent."""

from dataclasses import dataclass
import random

STATUS_ERROR = 0.05
PLAN_ERROR = 0.15
REFUND_ERROR = 0.40
FRAUD_ERROR = 0.45
MAX_STEPS = 15


@dataclass
class AgentResult:
    outcome: str
    steps: int


def handle_request(request_kind: str, load: str, seed: int) -> AgentResult:
    rng = random.Random(seed)
    error_by_kind = {
        "status_check": STATUS_ERROR,
        "plan_change": PLAN_ERROR,
        "refund_request": REFUND_ERROR,
        "fraud_dispute": FRAUD_ERROR,
    }

    steps = rng.randint(2, 8)
    if load == "peak":
        steps += rng.randint(2, 8)

    if steps >= MAX_STEPS:
        return AgentResult(outcome="timeout", steps=MAX_STEPS)

    error_prob = error_by_kind[request_kind]
    if load == "peak":
        error_prob += 0.05
    if request_kind == "fraud_dispute":
        error_prob += 0.35

    if rng.random() < min(error_prob, 0.95):
        return AgentResult(outcome="wrong_action", steps=steps)

    return AgentResult(outcome="resolved", steps=steps)

# Triage policy notes: keep peak-load handling deterministic per seed.
