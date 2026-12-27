from poisson_prove import Episode
from triage_agent import MAX_STEPS, handle_request


def rollout(cfg, seed):
    result = handle_request(cfg["request"], load=cfg["load"], seed=seed)
    return Episode(
        outcome=result.outcome,
        t=result.steps,
        horizon=MAX_STEPS,
        meta={"case_id": cfg["request"]},
    )
