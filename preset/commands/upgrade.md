---
description: Check or upgrade Spec Kit and installed cc-spec-kit packages while preserving project customizations
---

# Upgrade Spec Kit

Input: $ARGUMENTS

Run from the initialized consumer project root. With no arguments or `--check`, perform
only the read-only assessment and report. Only `--apply` requests changes, including
the shared CLI. Reject conflicting or unknown arguments. Never execute input as shell code.
Keep these instructions available throughout preset replacement. Never commit, push,
switch branches, stash, reset, or initialize over the project.

## Assess before writing

1. Inspect `git status --short --untracked-files=all`, `specify version`,
   `specify bundle list`, `specify self check`, `specify integration list` and installed manifests under
   `.specify/`. Identify the active integration, other installed integrations, sources,
   preset priorities, enabled state, versions and local overrides. Include ignored files
   under managed paths. Keep unrelated integrations and packages unchanged.
2. Compare stable releases and migration notes from github/spec-kit and
   jiaju-yang/cc-spec-kit. Check the target manifests' Spec Kit and runtime requirements,
   package dependencies and command support via --help. Distinguish tested versions
   from declared compatibility. Use one compatible cc release for installed
   cc-architecture, component-centric and component-feature packages. Never downgrade,
   mix releases or silently replace a development checkout with a release.
   Preview a pending CLI change with `specify self upgrade --dry-run --tag <tag>`.
3. Compare managed files against pristine copies of the installed versions, including
   generated commands. A clean Git tree alone cannot rule out committed customizations.
   Run the architecture checks below for a baseline. Report proposed versions, affected
   paths, shared CLI impact, conflicts and migration steps. Stop here for check mode,
   a verified no-op, or unresolved source, compatibility or overwrite risks. Treat
   unavailable release data as unknown, never as up to date.

## Apply the reviewed plan

- Before writes, save restorable copies of affected directories (including ignored
  files), configuration, manifests and original CLI installation details outside the
  project. Preserve unrelated edits. Stage the matching release assets first. Verify
  downloaded ZIPs against the release SHA256SUMS and inspect package code before use.
  Rehearse replacements in a disposable project with the same integration and packages.
  Never remove a package without a verified replacement and recovery path.
- If needed, run `specify self upgrade --tag <tag>` and verify the actual version.
  If unsupported or unchanged unexpectedly, stop and report the installation-specific
  remedy. Do not silently switch installers.
- For a CLI or integration refresh, run `specify integration upgrade <key>` for the
  active integration. CLI 1.4.8 may flag preset-generated skills as modified. Never
  retry blindly with --force. Only allow that retry if **every** overwritten resource
  matches a clean reproduction of the old installation byte for byte, the backup is
  complete and the same retry plus preset reapplication passed in rehearsal.
  Otherwise stop and report the conflicting paths. Never use `init --force`.
- For a registered cc-spec-kit bundle, inspect its recorded ownership first.
  Prefer `specify bundle update cc-spec-kit` only when an install-allowed catalog
  resolves the target and rehearsal confirms all three packages actually update.
  Skip individual updates on success. A local ZIP registers preinstalled dependencies.
  For those, stage the verified target bundle ZIP and use its extracted extension,
  preset (already includes principles) and workflow directories with the local
  --dev forms of the commands below. After aligning versions, run
  `specify bundle install <zip-path> --offline` to refresh registration. Check
  `specify bundle list` and all three installed versions. Never assume removing
  the bundle removes preinstalled dependencies.
- Update only installed packages. For catalog installations use targeted updates
  (`specify extension update cc-architecture`, `specify workflow update component-feature`)
  only if they resolve to the selected release. For GitHub ZIP installations, obtain extension.zip,
  preset.zip and workflow.zip as applicable from
  https://github.com/jiaju-yang/cc-spec-kit/releases/download/<tag>/.
  Use `specify extension add cc-architecture --from <extension-url>`,
  `specify preset add --from <preset-url>` and
  `specify workflow add component-feature --from <workflow-url>` for fresh adds. Where replacement
  requires removal, remove the old workflow and preset before their dependency,
  preserve extension configuration with `specify extension remove cc-architecture --keep-config`,
  then add extension, preset and workflow in that order. Preserve preset priority.
  Do not interrupt active workflow runs. For preset-only replacement or recomposition
  after integration refresh, use `specify preset update component-centric --from <preset-url>`
  with the original --priority, or --dev with the packaged development directory
  including principles. Reapply even an unchanged preset if its overrides were lost.
  Verify installed contents against the staged inputs.

## Verify and report

Compare versions, Git diff and file inventories with the baseline. Verify that specs,
architecture records, constitution, custom configuration and unrelated files are
unchanged. Check that the generated change and upgrade skills resolve and, for targets
providing speckit.reconcile, that the short reconcile skill and both referenced preset
Python helpers match the staged package. Check that the plan retains
the Architecture Review Gate, `specify preset resolve plan-template` selects component-centric
and `specify workflow info component-feature` retains review gates when installed.

For each existing specs/*/impact.json run
`python3 .specify/extensions/cc-architecture/scripts/check.py --root . --impact <path> --phase <phase>`
at the same applicable phase before and after (architecture, plan, tasks or verify for
completed work). Report missing inputs as unverified. Separate existing failures from
regressions. Never edit feature evidence, approvals or requirements to make checks pass.

On failure stop further writes, identify partial changes and provide exact recovery
steps using the backup and previous CLI version. Report before/after versions, paths
changed, checks run, skipped checks, remaining risks and backup location. Never claim
success for a partial upgrade.
