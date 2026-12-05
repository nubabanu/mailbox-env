# mailbox-env

[![ci](https://github.com/zuhalsicim/mailbox-env/actions/workflows/ci.yml/badge.svg)](https://github.com/zuhalsicim/mailbox-env/actions/workflows/ci.yml)

Can you generate a mailbox task for an agent that no cheap shortcut can solve? In CI the audit generates 60 instances (11,922 emails): the reference answer earns reward 1 on all 60, and each of eight shortcut policies (by subject, by thread, by sender pair, by keyword and four more) earns 0 on all 60, with no agent-visible file giving the truth away. The sampler throws away any sample a shortcut solves; of the 6 it threw away, none was for that reason. In real containers through the Harbor starter, the reference earns 1 and an agent that does nothing earns 0 on levels 1, 2 and 3 ([CI run 43751027250](https://github.com/zuhalsicim/mailbox-env/actions/runs/43751027250)).

To reproduce: `uv run python -m mailgen audit --n 60` after `uv sync` (Python 3.13; a few seconds on a GitHub-hosted runner).

A generator that writes the mailbox of an invented company from hidden process graphs.
Each generated instance is a task folder: an agent has to find the processes in the mail.
A grader checks the agent's answer against the truth the generator knows.

```sh
uv sync
uv run python -m mailgen generate --level 2 --seed 7 --out tasks
uv run python -m mailgen audit --n 300
uv run pytest
```

## Licence

MIT, see [LICENSE](LICENSE).

**Author:** [Zuhal Karadavut (Zuhal Sicim · @zuhalsicim)](https://zuhalsicimkaradavut.com)
