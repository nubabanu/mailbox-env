# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2026 Zuhal Karadavut

"""Writes subject and body of every mail from the templates.

The templates are a data file. The sampler has already decided what each mail
is; here only the wording is chosen and the slots are filled.
"""

import functools
import random
import tomllib
from collections.abc import Iterable
from pathlib import Path
from typing import Any

from mailgen.model import Email

TEMPLATES = Path(__file__).parent / "templates" / "templates.toml"


@functools.cache
def load_templates(path: Path = TEMPLATES) -> dict[str, Any]:
    with path.open("rb") as file:
        return tomllib.load(file)


def render(emails: Iterable[Email], rng: random.Random, templates: dict[str, Any] | None = None) -> None:
    """Fills in subject, text and body. Older mails first, because an answer quotes the mail before it."""
    loaded = templates or load_templates()
    for mail in sorted(emails, key=lambda mail: mail.sent):
        slots = slots_of(mail)
        mail.subject = subject_of(mail, loaded, slots, rng)
        mail.text = text_of(mail, loaded, slots, rng)
        mail.body = mail.text + quote_of(mail, loaded, slots)


def slots_of(mail: Email) -> dict[str, str]:
    old = mail.answers or mail.forwards
    return {
        "sender": mail.sender.name,
        "recipient": mail.recipient.name,
        "sender_first": mail.sender.first_name,
        "recipient_first": mail.recipient.first_name,
        "item": mail.case.item if mail.case else "",
        "ref": mail.case.reference if mail.case else "",
        "subject": old.subject if old else "",
        "date": old.sent.strftime("%d.%m.%Y %H:%M") if old else "",
    }


def subject_of(mail: Email, templates: dict[str, Any], slots: dict[str, str], rng: random.Random) -> str:
    layout = templates["layout"]
    if mail.noise is not None:
        return str(rng.choice(templates["noise"][mail.noise]["subjects"])).format(**slots)
    if mail.forwards:
        return str(layout["forward_subject"]).format(**slots)
    if not mail.names_step:
        # The subject says nothing about this step: it repeats the old one or is a stock phrase.
        if mail.answers:
            return str(layout["reply_subject"]).format(**slots)
        return str(rng.choice(layout["generic_subjects"])).format(**slots)
    assert mail.step is not None
    own = str(templates["step"][mail.step]["subject"])
    if mail.shows_reference:
        return str(layout["subject_with_reference"]).format(**{**slots, "subject": own})
    return own


def text_of(mail: Email, templates: dict[str, Any], slots: dict[str, str], rng: random.Random) -> str:
    layout = templates["layout"]
    if mail.noise is not None:
        return str(rng.choice(templates["noise"][mail.noise]["texts"])).format(**slots)
    assert mail.step is not None
    wordings = templates["step"][mail.step]["with_keyword" if mail.uses_keyword else "without_keyword"]
    lines = [str(rng.choice(layout["greetings"])), "", str(rng.choice(wordings))]
    if mail.shows_reference:
        lines.append(str(layout["reference_line"]))
    lines += ["", str(rng.choice(layout["closings"]))]
    return "\n".join(lines).format(**slots)


def quote_of(mail: Email, templates: dict[str, Any], slots: dict[str, str]) -> str:
    """The answered or forwarded mail, repeated below the new text as mail programs do."""
    layout = templates["layout"]
    old = mail.answers or mail.forwards
    if not old:
        return ""
    # In the line above the quote, the sender is the one who wrote the old mail.
    writer = {"sender": old.sender.name, "sender_first": old.sender.first_name}
    header = str(layout["forward_header" if mail.forwards else "quote_header"]).format(**{**slots, **writer})
    lines = old.text.splitlines()
    if mail.answers:
        lines = ["> " + line for line in lines]
    return "\n\n" + header + "\n" + "\n".join(lines)
