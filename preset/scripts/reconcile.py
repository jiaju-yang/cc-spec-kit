"""Resolve reconciliation scope without printing patches, messages or file contents."""

import argparse
import json
import os
import re
import subprocess
import sys


def git(*args):
    result = subprocess.run(["git", "--no-optional-locks", "--no-replace-objects", "--literal-pathspecs",
                             "-c", "core.fsmonitor=false", *args], capture_output=True,
                            env={**os.environ, "GIT_NO_LAZY_FETCH": "1"})
    if result.returncode or (args[0] == "rev-parse" and result.stderr):
        raise ValueError(f"git {args[0]} failed; check repository, references and history")
    return result.stdout.decode("utf-8", "surrogateescape")


def commit(ref):
    if not re.fullmatch(r"[\w][\w./-]*", ref) or ".." in ref:
        raise ValueError("expected a commit ID, HEAD or simple ref")
    return git("rev-parse", "--verify", "--end-of-options", ref + "^{commit}").strip()


def branch(name):
    if not name or name.startswith("-"):
        raise ValueError("expected a branch name")
    refs = [name] if name.startswith("refs/") else ["refs/heads/" + name, "refs/remotes/" + name]
    available = git("for-each-ref", "--format=%(refname)", "refs/heads", "refs/remotes").splitlines()
    matches = [ref for ref in refs if ref in available]
    if len(matches) != 1:
        raise ValueError("missing or ambiguous base branch; specify its full branch ref")
    return commit(matches[0])


def changes(*args, head=None):
    # Exact renames only: similarity detection would load arbitrary blob contents.
    fields = iter(git(*args, "--no-ext-diff", "--no-textconv", "--raw", "--no-abbrev", "-z",
                      "--ignore-submodules=dirty", "--").split("\0")[:-1])
    rows = []
    for header in fields:
        old_mode, mode, old, new, status = header.split()
        row = {"status": status, "path": next(fields)}
        if status.startswith("R"):
            row["from"], row["path"] = row["path"], next(fields)
        if head:
            row["before"] = (old_mode[1:], old)
            row["after"] = (mode, new)
        rows.append(row)
    if head:
        compare_head(rows, head)
    return rows


def compare_head(rows, head):
    paths = [row[key] for row in rows for key in ("path", "from") if key in row]
    current = {}
    for offset in range(0, len(paths), 100):
        entries = git("ls-tree", "-z", head, "--", *paths[offset:offset + 100])
        for entry in entries.split("\0")[:-1]:
            metadata, path = entry.split("\t", 1)
            mode, _, oid = metadata.split()
            current[path] = (mode, oid)
    for row in rows:
        before, after = row.pop("before"), row.pop("after")
        absent = ("000000", "0" * len(head))
        now = current.get(row["path"], absent)
        if "from" in row:
            now = (current.get(row["from"], absent), now)
            before, after = (before, absent), (absent, after)
        row["at_head"] = "same" if now == after else "preimage" if now == before else "different"


def workspace():
    if git("ls-files", "-u", "-z"):
        raise ValueError("unmerged index; resolve conflicts before reconciliation")
    return {
        "staged": changes("diff", "--cached", "-M100%"),
        "unstaged": changes("diff-files", "--no-renames"),
        "untracked": [{"status": "?", "path": path} for path in
                      git("ls-files", "--others", "--exclude-standard", "-z").split("\0")[:-1]],
    }


def inventory(args):
    if args.refs and (args.base is not None or args.working_tree):
        raise ValueError("choose commits, one range, --base or --working-tree")
    if (git("rev-parse", "--show-prefix") != "\n" or
            git("rev-parse", "--is-inside-work-tree").strip() != "true"):
        raise ValueError("run at the project worktree root")
    result = {"dry_run": args.dry_run}
    if args.base is None and not args.refs:
        work = workspace()
        if not any(work.values()):
            raise ValueError("clean working tree; specify commits, a range or --base")
        return dict(result, scope="working-tree", changes=work)

    head = commit("HEAD")
    if git("rev-parse", "--is-shallow-repository").strip() == "true":
        raise ValueError("historical analysis requires complete history")
    if args.base is not None:
        bases = git("merge-base", "--all", branch(args.base), head).splitlines()
        if len(bases) != 1:
            raise ValueError("expected one merge base")
        start, end = bases[0], head
        result.update(scope="base", base=args.base,
                      net=changes("diff-tree", "-r", "--no-commit-id", "-M100%", start, end))
    elif any(".." in ref for ref in args.refs):
        if len(args.refs) != 1 or args.refs[0].count("..") != 1 or "..." in args.refs[0]:
            raise ValueError("expected one A..B range")
        start, end = map(commit, args.refs[0].split(".."))
        result.update(scope="range")
    else:
        result.update(scope="commits")
        selected = list(dict.fromkeys(commit(ref) for ref in args.refs))
    if result["scope"] != "commits":
        result.update(start=start, end=end)
        selected = git("rev-list", "--reverse", "--topo-order", start + ".." + end).splitlines()
    records = []
    for sha in selected:
        parents = git("rev-list", "--parents", "-1", sha).split()[1:]
        delta = changes("diff-tree", "-r", "--no-commit-id", "--root", "-M100%",
                        *parents[:1], sha, head=head)
        records.append({"sha": sha, "parents": parents, "files": delta})
    return dict(result, head=head, commits=records, excluded_workspace=workspace())


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--dry-run", action="store_true")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--working-tree", action="store_true")
    group.add_argument("--base")
    parser.add_argument("refs", nargs="*")
    try:
        if "--" in sys.argv[1:]:
            raise ValueError("pass selectors only; keep context in the agent")
        if any(sum(arg.split("=", 1)[0] == flag for arg in sys.argv[1:]) > 1
               for flag in ("--working-tree", "--dry-run", "--base")):
            raise ValueError("duplicate option")
        print(json.dumps(inventory(parser.parse_args()), indent=2))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
