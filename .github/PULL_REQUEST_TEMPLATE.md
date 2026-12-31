<!--
Check the actual default branch and assignee. Document approved target exceptions.
Keep dependent work in draft until the prerequisite merges. Recheck the diff,
commit, CI and review after updating the base.
Follow the local title convention. Explain the problem, before/after behavior,
scope, risks, dependencies and actual verification, including failures and skips.
Use closing keywords only for completed work. For a reported gap, show which
existing alternative you tested. For a fix, give a reproduction and regression
test or explain the limitation. For temporary tools, give an owner and exit plan.
For maintainer-directed API, dependency or support changes, link the product
decision. Human-led proposals may describe a pending decision under local rules.
-->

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
