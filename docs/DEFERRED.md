# Deferred Work Register — Summary

Deferred work discovered across the milestone is classified into a single
register so nothing tracked gets lost between phases. The full register —
one row per item with rationale, unblock condition, candidate milestone,
and provenance — is tracked alongside the milestone plan. This document is
the committed summary: it lists every open item that has a public anchor
(upstream issue or PR, or a `docs/` page) and gives per-class counts for
the rest.

The open items were last checked on 2026-12-25, against plugin `a30478fa0`
and the state of the named issues and pull requests that day.

## Classes

| class | meaning |
|-------|---------|
| `upstream-blocked` | waiting on an upstream merge or decision |
| `upstream-followup` | needs its own upstream PR / follow-up after merges |
| `post-milestone-feature` | feature work scheduled after this milestone |
| `corpus/harness-debt` | test-corpus staleness or harness capability debt |
| `process-debt` | bookkeeping / workflow debt |

## Open items with public anchors

**Upstream-blocked:** none.

**Upstream-followup:**

- Optional `clear`+`expected` compare-and-set complement for the
  getTarget plugin-message API, if upstream wants the race closed
  (follow-up to [Skretzo/shortest-path#531](https://github.com/Skretzo/shortest-path/issues/531)).

**Post-milestone features:**

- Weight requirement in the transport grammar. The Mogre Camp rows
  shipped ([Skretzo/shortest-path#354](https://github.com/Skretzo/shortest-path/issues/354)), but the dive needs under 28 kg carried and the
  row assumes that is met.
- Preferring the achievement cape over the POH when it is carried
  ([Skretzo/shortest-path#543](https://github.com/Skretzo/shortest-path/issues/543)).
- Remaining sailing work, tracked upstream: [Skretzo/shortest-path#1031](https://github.com/Skretzo/shortest-path/issues/1031), [Skretzo/shortest-path#1037](https://github.com/Skretzo/shortest-path/issues/1037),
  [Skretzo/shortest-path#1040](https://github.com/Skretzo/shortest-path/issues/1040), [Skretzo/shortest-path#1046](https://github.com/Skretzo/shortest-path/issues/1046).
- Verdict/`RejectionReason` surfacing in the dashboard report, the panel
  and a plugin-message API; needs an owned-state decision. The local
  debug plugin already shows the reason.
- Harness/UI ideas — POH layout model, tooltip UX for rejected
  transports, path-marker axis, config presets, wiki ground-truth
  coverage, CI scheduling of validation/regeneration.

**Corpus/harness debt:**

- Entrana dungeon wilderness exit ([Skretzo/shortest-path#350](https://github.com/Skretzo/shortest-path/issues/350), closed) — the magic door
  is mapped, but the scenario from inside the dungeon still expects the
  wilderness to be unreachable. Investigate correct game data vs an
  artifact of the collision-map regeneration.
- Members-world state — no account profile sets it, so F2P-only gating
  cannot be verified. League worlds can (see below).
- A handful of deferred probes.

**Process debt:** maintenance-script modularization, and standing routing
policies (new unlock families, speculative dumpers, triage routing).

## Resolved since the milestone

- Teleport-item restrictions and the balloon log basket — both are in the
  plugin; [Skretzo/shortest-path#701](https://github.com/Skretzo/shortest-path/pull/701) itself was closed without merging.
- Planted spirit trees — [Skretzo/shortest-path#633](https://github.com/Skretzo/shortest-path/pull/633) merged and [Skretzo/shortest-path#542](https://github.com/Skretzo/shortest-path/issues/542) closed.
- `UNLOCK_*` hardening — the TSV lint checks unlock names ([Skretzo/shortest-path#819](https://github.com/Skretzo/shortest-path/pull/819)); the
  loader skips a malformed record with a warning instead of aborting
  startup, and only `=1` is accepted ([Skretzo/shortest-path#820](https://github.com/Skretzo/shortest-path/pull/820)).
- Unlock predicates — `isUnlockOnly` and `satisfiedByItems` can no longer
  disagree, because an unlock branch is only built without item ids. The
  null rows from `getStaves()`/`getOffhands()` remain, but in shipped code
  only `toString()` reads those getters.
- Overlay transport filter — `TransportEligibility.satisfiedByPlayer` now
  takes declared unlocks into account.
- Fixed locally, then closed upstream — [Skretzo/shortest-path#601](https://github.com/Skretzo/shortest-path/issues/601) and [Skretzo/shortest-path#602](https://github.com/Skretzo/shortest-path/issues/602).
- Sailing — routes use the player's own boats, moorings, shipwright
  recovery and boat teleports ([Skretzo/shortest-path#351](https://github.com/Skretzo/shortest-path/issues/351), [Skretzo/shortest-path#495](https://github.com/Skretzo/shortest-path/issues/495), [Skretzo/shortest-path#370](https://github.com/Skretzo/shortest-path/issues/370),
  [Skretzo/shortest-path#293](https://github.com/Skretzo/shortest-path/issues/293)).
- Closed without the grammar extensions planned here — [Skretzo/shortest-path#396](https://github.com/Skretzo/shortest-path/issues/396) (Ape
  Atoll jail warp) and [Skretzo/shortest-path#494](https://github.com/Skretzo/shortest-path/issues/494) (thresholds; a bank-visit cost shipped
  instead).
- Respawn and POH — the active respawn point is tracked ([Skretzo/shortest-path#502](https://github.com/Skretzo/shortest-path/issues/502)), and
  the settings cover each part of a maxed house and which portals are
  available ([Skretzo/shortest-path#96](https://github.com/Skretzo/shortest-path/issues/96), [Skretzo/shortest-path#545](https://github.com/Skretzo/shortest-path/issues/545)).
- `leagues/` is its own leaf package.
- Ancient Cavern whirlpool ([Skretzo/shortest-path#374](https://github.com/Skretzo/shortest-path/issues/374)) — the scenario now has a committed
  route length.
- Issue-sync close-path hardening and the lint debt on old issue records.

## Resolved during the seam fold-back

Follow-ups folded into the milestone before close-out rather than left
for a post-merge cleanup pass:

- Provisional seam repairs — the bank-pickup projection moved onto the
  pathfinder config (keyed on an item-state revision counter), the
  spirit-tree patch table moved to a requirement-package leaf with the
  modal-widget read on the player-state source, the transport loader
  emits a local restriction-family row instead of the panel model, the
  debug overlay uses the no-arg `OverlayPanel` constructor, every
  overlay render reads the active search once per pass, and the
  spirit-tree service publishes copy-on-write map snapshots — the
  retired edges dropped out of the dependency-lint census.
- Stack PR bodies #707–#711 — each now carries the
  architecture-boundary reference for the boundary it implements.
- Skretzo/shortest-path#707 — the consumable-rejection delta gained a
  dedicated adversarial test on the PR branch.

## Resolved during the test-suite rework

The milestone's test-suite-rework pass discharged these register items
(kept here for provenance; they are no longer open):

- Dependency-boundary lint promotion — the architecture dependency-rule
  lint is now a blocking tier in the maintenance verify gate and in CI,
  and it lives inside the plugin repo's own test suite so it enforces
  the seams for direct contributors there too — resolved during the
  test-suite rework
- Stale route-dataset expectations — the committed expected lengths were
  recaptured on the merged state with per-row triage; the mass of reds
  traced to one harness defect (dead var-bypass overrides), not to
  routing regressions — resolved during the test-suite rework
- Parallel-worker determinism replay — a sequential vs pooled A/B over
  the full corpus produced identical outcome records — resolved during
  the test-suite rework
- Corpus account-profiles adapter — corpus routes now compile through
  the shared account model — resolved during the test-suite rework
- Wire-vs-harness override-seam unification — superseded by removal: the
  third dispatch seam was deleted outright in the suite migration, and a
  parity test pins the two surviving seams — resolved during the
  test-suite rework
- The test-suite rework itself — the confirmed next-milestone item is
  complete — resolved during the test-suite rework
- League scenario verification — re-deferred during the rework, resolved
  since: the `SEASONAL` profile sets the world type and the
  `seasonal-briefcase-routes` suite runs on it. The F2P half is still open
  (see above)

## Counts

As of the original sweep in October 2026, not recounted since: 68 open
register rows and 43 superseded/resolved marks, swept from 36
deferred-item sources (per-phase deferred lists, deferred-idea blocks in
phase notes, the issue residual ledger, state notes, and the integration
findings ledger). All sources are marked rolled up; this register is the
one open ledger going forward.
