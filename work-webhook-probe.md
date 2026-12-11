# GitHub delivery to Work

Post a new top-level PR comment with `MULTICA_READY_FOR_WORK` alone on its
first line. Editing a previous comment does not deliver a new event.

The independent review and test results must cover the full current head
SHA. After a push, review the new commit, rerun the tests and post a fresh
receipt with the source GitHub issue, Multica ticket and evidence.

Work merges only the reviewed commit. It closes the source GitHub issue
after GitHub confirms the merge.
