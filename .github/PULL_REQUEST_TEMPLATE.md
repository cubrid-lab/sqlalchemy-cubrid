<!-- Lessons from prior development: for a claimed gap, state the existing alternative/counterexample tested; for a material public contract/dependency/support change, link the local product decision and justify user need. For fixes, give a reproduction/regression or explain why unavailable. For temporary tooling, state purpose, owner, and removal/review trigger. Include only applicable evidence; no new required CI check. -->

<!-- PR preparation: target the actual default branch (main) unless a maintainer-approved exception is documented. Keep dependent work draft until the prerequisite merges and the final diff/checks are verified. Follow the local title convention; explain the concrete before/after behavior, motivation, scope, issue/dependencies and actual test results (including skips/failures and limitations). Use closing keywords only for completed acceptance criteria. Do not claim unperformed checks or approvals. -->

<!--
Title: `type: description` or `type(scope): description`; add `!` before the colon
for a breaking change. Types: feat, fix, docs, test, perf, refactor, ci, build,
chore, style, revert. English, lowercase start unless the first word is an API
name, acronym, or proper noun. No trailing period, no issue numbers (put
"Closes #123" in Related Issues). The title becomes the squash commit title.
See CONTRIBUTING.md#pull-request-and-commit-titles.
-->
## Summary

<!-- Brief description of changes -->

## Changes

<!-- List the specific changes made -->

-

## Type of Change

<!-- Check the relevant option -->

- [ ] Bug fix (non-breaking change that fixes an issue)
- [ ] New feature (non-breaking change that adds functionality)
- [ ] Breaking change (fix or feature that would cause existing functionality to change; add `!` to the title)
- [ ] Documentation update
- [ ] Refactoring (no functional changes)
- [ ] Chore (maintenance, dependencies, CI, etc.)

## Checklist

- [ ] I checked existing Assignees, claims and PRs; autonomous agents did not claim, alter, implement or bypass any `good first issue` work; no exception. Human-led outside contributors need no preapproval or Assignee rights.
- [ ] The linked issue has current scope, verifiable completion criteria and validation instructions; completed dependencies are not still blockers
- [ ] I checked related open PRs and newer merged changes for overlapping scope; any superseded, parallel, or blocked work is named below (or None)

- [ ] My code follows the project's code style
- [ ] I have linked required GitHub CI and reported recommended local checks actually run or omitted
- [ ] I have added tests for new functionality (if applicable)
- [ ] I have updated matching behavior/API/version/config documentation, or provided a populated standalone physical source line `Docs: not needed - <reason>` when none is required
- [ ] I have recorded known warnings, limitations and follow-up work

## Review and Final Disposition

<!-- All human/AI contributions follow identical review standards. -->
- Required GitHub CI results at final head: **pending**.
- Recommended local checks performed and results, or reasons not run.
- Optional Oracle/Copilot/agent-review findings: links and dispositions or N/A.
- Findings: fixed + test / rejected with reason / deferred issue.
- Unresolved review threads: details or "none" after final verification.
- Maintainer merge decision: **pending** after final code, required CI and security assessment.
<!-- Maintain independent review for protected compiler/dialect/Alembic,
     CI permissions, and release/publishing changes. AI is advisory. -->

<!-- Optional: if this PR adds a temporary script, probe, or repair tool, note its purpose,
     local owner/issue, removal trigger, evidence location and next review point
     (see CONTRIBUTING.md#temporary-scripts-and-repair-tools). Otherwise ignore. -->

## Validation

<!-- Commands actually executed, results, and checks not run with reasons. -->

Live CUBRID/Alembic evidence (dialect, SQL, reflection or migration changes; CUBRID version and command, or "not applicable"):

<!-- Optional additional AI review: scope/tool/result; advisory only, not test evidence. -->

<!-- If documentation is not required, explain why or request the maintainer-managed `docs-not-needed` label.
     The literal placeholder above and examples inside comments/code/quotes are not valid reasons. -->

<!-- Translation help: name languages and reason. This is a request, not a bypass;
     maintainers explicitly approve the existing translations-deferred label and own follow-up. -->

## Related Issues

<!-- Use Closes #N for a completed LOCAL issue (or N/A and a reason).
     Cite sibling dependencies as Refs owner/repo#N, not closing keywords.
     Each repo manages its own work and closure; the PR title check enforces
     no direct auto-closing references to a foreign repository. -->

<!-- For this repository, use Supersedes #N / Depends on #N /
     Parallel to #N (brief reason), or None. Recheck before merge and
     reconcile displaced open PRs when the canonical PR merges. -->
Related PRs and precedence: None
Unresolved decision or dependency: None

## Agent involvement (if material)

- Agent role and scope of human verification:
- For an authorized autonomous task, local non-reserved issue and accountable operator:
