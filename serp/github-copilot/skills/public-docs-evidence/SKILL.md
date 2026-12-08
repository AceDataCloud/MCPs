---
name: public-docs-evidence
description: Review npm upgrades in a pull request by comparing direct dependency versions in two lockfiles and checking the upstream migration notes against affected call sites. Use for upgrade reviews that need source citations and regression tests.
---

# Review a dependency upgrade

1. Ask which revision or pair of lockfiles to compare. For a Git workspace, save the base revision's lockfile to a temporary file with `git show <base>:package-lock.json`. Run the [lockfile comparison](scripts/lockfile_changes.py) with that file and the proposed lockfile. It reads npm v2/v3 direct dependencies without installing packages. An unresolved workspace or optional package needs manual inspection.
2. Select a changed dependency. Read its upstream tagged changelog, migration guide or release. When the user requests a live search, use `serp_google_search` with the public package name and versions. Live queries use Ace credits. Keep private repository contents local. Set `resolve_links=true` when you need destination URLs rather than Google redirects in result `link` fields. It defaults to false; the API waits at most 2 seconds per page and keeps unresolved links unchanged. Open the source itself before citing a claim; link resolution alone does not verify its content.
3. Find actual imports, calls or configuration in the working tree. For each relevant breaking change, cite the upstream URL, a local path and the smallest test that exercises the affected behavior. Say which behaviors still need verification. If the project has no affected call sites, record that finding.
4. To reproduce the first step offline, run the script from this skill directory using the [base lockfile](examples/before.json) and [proposed lockfile](examples/after.json).

```sh
python3 scripts/lockfile_changes.py examples/before.json examples/after.json
```

The example reports a single direct change for `glob`, from `8.1.0` to `9.0.0`. One regression to investigate is a file-discovery call that expects results via a callback. Compare the [v8 API](https://github.com/isaacs/node-glob/tree/v8.1.0#readme) with the [v9 API](https://github.com/isaacs/node-glob/tree/v9.0.0#readme). The MCP connection also exposes `serp_list_search_types` for inspecting supported search modes.
