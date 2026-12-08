# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2026 Zuhal Karadavut

"""The sampler keeps an instance only when every shortcut scores 0 and the reference scores 1."""

from __future__ import annotations

from typing import Any

import pytest
from mailgen.grade import grade
from mailgen.policies import SHORTCUTS, reference
from mailgen.sampler import broken_guarantees, sample_instance
from mailgen.truth import build_truth


def test_a_kept_instance_has_shortcut_reward_0_and_reference_reward_1() -> None:
    instance = sample_instance(1, 1)
    truth = build_truth(instance.emails)
    assert grade(reference(instance), truth)["reward"] == 1
    for shortcut in SHORTCUTS.values():
        assert grade(shortcut(instance), truth)["reward"] == 0
    assert broken_guarantees(instance) == []


def test_a_shortcut_that_scores_above_zero_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    instance = sample_instance(1, 1)

    def half(_instance: Any) -> dict[str, bool]:
        return {"reward_probe": True}

    def grade_half(answer: Any, truth: dict[str, Any]) -> dict[str, Any]:
        if isinstance(answer, dict) and answer.get("reward_probe"):
            return {"reward": 0.5, "reason": "probe"}
        return grade(answer, truth)

    monkeypatch.setattr("mailgen.sampler.grade", grade_half)
    monkeypatch.setitem(SHORTCUTS, "no_op", half)
    problems = broken_guarantees(instance)
    assert any(problem == "the shortcut no_op scores above 0" for problem in problems)


def test_a_reference_that_does_not_score_one_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    instance = sample_instance(1, 1)
    monkeypatch.setattr(
        "mailgen.sampler.reference",
        lambda _instance: {"processes": [], "noise": ["m0001"]},
    )
    problems = broken_guarantees(instance)
    assert "the reference answer does not earn reward 1" in problems
