# Protecting the `main` branch

Branch protection is a repository setting, not a normal source file. The GitHub connector available to this project can inspect repository content and pull requests, but does not expose the branch-protection/ruleset write operation. Apply this once in the GitHub web UI.

## Recommended setup for this repository

1. Open the repository on GitHub.
2. Select **Settings → Rules → Rulesets** (or **Settings → Branches → Add branch protection rule**).
3. Create a branch ruleset named **Protect main**.
4. Set enforcement status to **Active**.
5. Add target branch pattern: `main`.
6. Enable **Require a pull request before merging**.
7. Set required approvals to **0** for a single-maintainer repository. If trusted collaborators review PRs, change this to **1**.
8. Enable **Require status checks to pass** and add the check reported by CI: **CI / test**. If GitHub shows a different exact check name in the branch's status list, select the exact name displayed there.
9. Enable **Block force pushes** and **Restrict deletions**.
10. Optionally enable **Require conversation resolution** and **Require linear history**.
11. Do not enable a required merge queue until it is deliberately configured.
12. Save the ruleset.

### Why zero approvals initially?

Requiring one approval when you are the only maintainer can make your own pull requests impossible to merge. Required CI plus mandatory pull requests protects the branch without locking out the repository owner. Increase approvals when another trusted maintainer is available.

### Suggested stricter team policy

For a team with independent reviewers, require one approval, dismiss stale approvals after new commits, require CODEOWNER review where applicable, and keep administrators subject to the ruleset.

### Verify

Open **Settings → Rules → Rulesets**, confirm the ruleset is active and targets `main`, then create a small test branch and PR. Confirm direct pushes to `main` are blocked and that merging is blocked until **CI / test** passes.

## Forks

A ruleset on the upstream Cloudexify repository does not automatically protect a user's fork. Each fork owner should enable an equivalent ruleset on their own `main` branch if they want the same safeguards.
