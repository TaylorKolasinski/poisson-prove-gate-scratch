import json
import math
import os
import sys
from pathlib import Path


def name(cell):
    return " · ".join(f"{axis} {value}" for axis, value in cell["config"].items())


def could_miss(events):
    """The change for the worse a pass would have caught 4 times in 5, in points, and where it catches none."""
    points, blind = set(), []
    for event, e in events.items():
        key = "mde_fall" if e["kind"] == "success" else "mde_rise"
        for cell in e["cells"]:
            size = cell.get(f"{key}_verdict", cell[key])
            if size is not None:
                points.add(math.ceil(round(size * 100, 6)))
            elif cell.get(f"{key}_note") != "no room":  # where every episode failed already, nothing can get worse
                blind.append(f"{event} in {name(cell)}")
    if points:
        size = f"{min(points)} to {max(points)}" if len(points) > 1 else f"{min(points)}"
        which = ", depending on the condition," if len(points) > 1 else ""
        yield f"This check would catch one condition failing {size} percentage points more often{which} 4 times in 5. A smaller change can pass."
    if blind:
        yield f"No change for the worse, however large, is caught 4 times in 5 for: {'; '.join(blind)}."


path = sys.argv[1]
steps = json.loads(os.environ.get("STEPS", "{}"))
ended = {step: result["outcome"] for step, result in steps.items()}
main = "main at " + steps.get("base", {}).get("outputs", {}).get("sha", "")[:7]
if ended.get("baseline") == "failure":
    print(f"**Prove: nothing was compared**\n\nThe run of {main}, which this pull request is compared with, is not stored. "
          "If that commit's `prove-baseline` job is still running, wait for it; if not, re-run it. Then re-run this job.")
elif ended.get("sweep") == "failure":
    print("**Prove: nothing was compared**\n\nThe sweep stopped. The usual cause is a change that makes the agent raise an error "
          "in every run. On your machine `poisson-prove sweep --yes` stops the same way, and its last line is the command that shows the error.")
elif ended.get("check") == "skipped":
    print("**Prove: nothing was compared**\n\nThe job stopped before the sweep.")
elif not (text := Path(path).read_text(encoding="utf-8")).strip():
    print(f"**Prove: refused**\n\nThe check compared nothing, so {path} is empty. The job's log says why.")
else:
    result = json.loads(text)
    print(f"**Prove: {result['verdict']}**\n")
    if result["passed"] and result["fail_on"] in ("worse", "any"):
        print("No condition counted as worse.", *could_miss(result["by_event"]), end="\n\n")
    print(result["sentence"].rsplit(" (", 1)[0] + (f"; compared with {main}" if steps else ""))
    counted = [(event, cell) for event, e in result["by_event"].items() for cell in e["cells"] if cell.get("holm_one_sided", cell["holm"])]
    if counted:
        print("\n| event | condition | before | after | change |\n|---|---|---|---|---|")
    for event, cell in counted:
        # The shares the test compared, so the change is their difference.
        before, after = ("–" if s is None else f"{s['value']:.0%}" for s in (cell["share_a"], cell["share_b"]))
        print(f"| {event} | {name(cell)} | {before} | {after} | {cell['verdict']} |")
if "LOG" in os.environ:
    print(f"\n[The job's log]({os.environ['LOG']})")
