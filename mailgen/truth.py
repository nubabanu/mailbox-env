# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2026 Zuhal Karadavut

"""What is true about a mailbox: which mail belongs to which case and process, and how each process flows."""

from collections.abc import Iterable, Sequence
from itertools import pairwise
from typing import Any

from mailgen.model import Email


def directly_follows(traces: Iterable[Sequence[str]]) -> list[list[str]]:
    """The directly-follows graph of some traces.

    A trace is the list of step types of one case in the order of time. The
    pair (A, B) is in the graph if B comes directly after A in at least one trace.
    """
    edges = {(a, b) for trace in traces for a, b in pairwise(trace)}
    return [list(edge) for edge in sorted(edges)]


def build_truth(emails: Iterable[Email]) -> dict[str, Any]:
    """Email to case to process, the emails and the flow of every process, and the noise."""
    labels: dict[str, dict[str, str | None]] = {}
    members: dict[str, list[str]] = {}
    cases: dict[str, dict[str, list[Email]]] = {}
    for mail in sorted(emails, key=lambda mail: (mail.sent, mail.id)):
        case = mail.case
        labels[mail.id] = {
            "case": case.id if case else None,
            "process": case.process if case else None,
            "step": mail.step if case else None,
        }
        if case:
            members.setdefault(case.process, []).append(mail.id)
            cases.setdefault(case.process, {}).setdefault(case.id, []).append(mail)
    processes: dict[str, dict[str, Any]] = {}
    for process in sorted(members):
        traces = [trace_of(mails) for mails in cases[process].values()]
        processes[process] = {"emails": sorted(members[process]), "flow": directly_follows(traces)}
    noise = sorted(mail_id for mail_id, label in labels.items() if label["case"] is None)
    return {"processes": processes, "noise": noise, "emails": dict(sorted(labels.items()))}


def trace_of(mails: Sequence[Email]) -> list[str]:
    """The step types of one case in the order of time. Two mails at the same moment would have no order."""
    for earlier, later in pairwise(mails):
        if earlier.sent == later.sent:
            case_id = earlier.case.id if earlier.case else "unknown"
            raise ValueError(f"case {case_id} has two mails at {earlier.sent}")
    return [mail.step for mail in mails if mail.step is not None]
