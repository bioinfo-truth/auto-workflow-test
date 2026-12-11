# Native GitHub integration control fixture

This isolated test verifies the signed pull-request webhook path between GitHub
and the Multica test workspace.

Expected transitions:

1. An unassigned Multica issue is Ready for Work.
2. A pull request containing its issue identifier is opened and linked.
3. Work validates and merges the same pull request.
4. The linked Multica issue becomes Done without a manual status update.

This fixture does not start an agent or use the fallback status synchronizer.
