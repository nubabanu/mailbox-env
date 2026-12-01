# Decisions

## Rejection sampling against an oracle-labelled shortcut suite

A synthetic process-mining benchmark is easy to solve for the wrong reason if every case sits in its own reply chain, every subject line names the step, or every sender pair belongs to a single process. Instead of hoping the difficulty dials avoid shortcuts, `sampler.broken_guarantees` runs eight cheap policies (`by_subject`, `by_sender_pair`, `by_thread`, `by_keyword`, `neighbouring_ids`, `all_in_one`, `all_noise`, `no_op`) on every candidate instance and rejects any sample on which a shortcut earns reward 1. Each grouping shortcut is given oracle majority-class catalogue IDs (`policies.likeliest_process`), so when it fails, it fails because its clustering or keyword lookup is genuinely insufficient, not because it guessed the wrong label name.

## Standalone verifier container and dual binary/continuous grading

Harbor runs the verifier in a separate container (`environment_mode = "separate"` in `task.toml`) so `expected.json` and `grade.py` never enter `/app` where the agent executes. `mailgen/grade.py` is copied verbatim into `tests/grade.py` of every generated task and is forbidden by an `import-linter` contract from importing anything in `mailgen`: it relies exclusively on the Python standard library and writes `0` to `reward.txt` before parsing the submission so an unexpected crash fails closed. While Harbor's `reward.txt` stays binary (`1` only when every process email set, directly-follows graph, and noise set is exact), `diagnostics.json` records per-process `emails_f1`, `flow_f1`, `noise_f1`, and `mean_f1` alongside shortcut fingerprints so partial progress and failure modes are visible during harness development.

## Hash-seed-independent determinism and statistical order-leak auditing

Every random choice in `sampler` and `render` draws from an explicit `random.Random(f"mailgen-{level}-{seed}-{attempt}")` instance, and sets are sorted before iteration, so generated task bytes do not depend on `PYTHONHASHSEED` or OS platform (`newline="\n"` on write). After generation, mails are shuffled into neutral `m0001..mNNNN` IDs and `audit.order_leaks` verifies that adjacent IDs share a case or process label within `ORDER_LIMIT = 6.0` standard deviations of random permutation expectation.
