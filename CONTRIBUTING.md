# Contributing to hermes-product

`hermes-product` is a Hermes desktop page over a project's product model, which
[`david`](https://github.com/algoboy-kevin/go-david) owns as files in the repository. Read
[docs/PRD.md](docs/PRD.md) first (what the product is and refuses to be) and
[docs/supporting/DOC10-architecture.md](docs/supporting/DOC10-architecture.md) (how it is put
together). Agents also read [AGENTS.md](AGENTS.md).

## Branches

| Branch | Holds | Who changes it |
|---|---|---|
| `main` | released state: every commit is a tagged release or a patch on one | only by a release PR from `development` |
| `development` | the next release | pull requests only (protection requires `pytest` and `ui (node)`) |
| `wave/<N>-<slug>` | one wave of cards, cut from `development` | card PRs into it; the parent merges the wave as one PR |
| `hp/HP-<n>-<slug>` | one card | its worker; deleted after merge |

Branch protection is on for `main` and `development`: no direct push, no force push, no deletion, and
the two checks must be green. Docs-only changes still go through a PR — it is a cheap one, not an
exception.

## A card, start to finish

1. The card names the goal, the **write roots** (the only files you may change), the gates and the
   acceptance conditions. Read `hermes kanban --board hermes-product show <card>` before you start;
   the card body is the brief and it wins over your instinct about what else needs fixing.
2. Work in that card's worktree on its branch. Record the baseline of every gate before editing.
3. Run the gates (below) and keep their real output — quote it, do not summarise it.
4. Commit with explicit pathspecs (`git add -- <roots>`, never `-A`), message
   `type(scope): summary (HP-<n>)`, push the branch, open the PR **against the wave branch**, with the
   card key, the gate output and what the change does *not* prove in the body.
5. CI runs the full suite on the PR. Red is yours to fix on your branch.
6. The parent reviews the diff, re-runs the gates on the merged tree and squash-merges, so a wave has
   one commit per card. The card closes with the merge.

Types: `feat`, `fix`, `refactor`, `test`, `docs`, `chore`, `ci`, `build`.

## Gates

```sh
david validate                 # every item file against .david/schema — 0 problems
david check                    # refs, ids, cycles, state gates, evidence, agents block — 0 errors
make test-ui                   # node --test tests/ui/*.test.mjs + the render smoke
python3 -m pytest tests -q     # the full Python suite; CI runs it on every PR
make doctor                    # manifest + register(ctx) load
david doctor                   # no unmanaged Markdown under the docs root
```

Run the full Python suite locally only when you are alone in the tree — a wave runs several workers on
one laptop and a concurrent full suite is what gets a run killed. Otherwise run your own test files and
let CI be the full gate.

Never loosen an assertion, skip a test or edit a gate to make it pass. A failing gate is a finding.

## Evidence and state

Product state lives in each item's strict YAML and moves only through `david set`, after its gate. A
`passed` criterion needs evidence of the form `"<exact quoted line>" -- <path>:<line>`, and the quoted
text must equal the cited line (trimmed). `waived` also needs a resolvable line: prose acceptance goes
in a `REV#` decision item whose lines the criteria cite — see
[docs/reviews/REV1-owner-acceptance-desktop-page.md](docs/reviews/REV1-owner-acceptance-desktop-page.md).

## Python conventions

- **Standard library first.** A new dependency is justified in the PR: what it does, its licence, its
  last release, and why the standard library is not enough. The plugin already depends on
  `ruamel.yaml` (round-trip YAML), `fastapi` and `httpx` (dashboard routes).
- **`david` is a subprocess, not a library.** One client module (`david_client.py`) builds the argv,
  captures output and parses the envelope; nothing else shells out to it.
- **No product state in the plugin.** No second schema, no cache held as truth, no write path into
  `docs/`, no reads of the frozen store at `~/.hermes/product/product.db`.
- Pure functions where possible; I/O in the route or command layer; user-facing errors name the file,
  the field and the fix — david's error style is the model.
- Tests are table-driven where the shape allows, and a new test must be proved discriminating: break
  the code under test and watch the test fail.

## JavaScript conventions

- No build step. `desktop/plugin.js` is loaded as-is; `tests/ui/core.test.mjs` runs on `node --test`.
- The page reads only its own read-only routes (`/api/plugins/product/...`). It renders; it never
  writes and never caches product facts.
- Anything the page cannot get from david is a missing `david` verb — raise it on the `go-david` board
  rather than computing it in the browser.

## Product documents

`docs/` is the truth and `david` is its tool: requirements (`docs/requirements/R*.yaml`), features,
specs, reviews and supporting documents, all one item per file. Do not create plan, progress or report
files in the repository — a card's report goes on the card or in the PR body. The only prose about
process at the root is `README.md`, this file and `AGENTS.md`.

## Releases

1. All gates green on `development`, plus `make test-ui` and a fresh `david validate`/`check`.
2. One pull request `development` → `main`; its body is the release notes, the gate output and the list
   of what was not verified.
3. Merge, tag `vX.Y.Z` on `main`, then merge `main` back into `development`.
4. A fix to a released version is a patch: branch from the tag, PR to `main`, tag `vX.Y.(Z+1)`, merge
   back into `development`. Known limitations are written into the release notes, never silently
   dropped.
