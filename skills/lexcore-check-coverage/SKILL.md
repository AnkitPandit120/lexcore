---
name: lexcore-check-coverage
description: Check whether a lexcore Lean formalisation's observations account for every exception, proviso and carve-out in the provisions it cites. Use when reviewing a formalisation or a pull request that adds or changes one, when asked whether a model of a regulation handles all its exceptions, or before relying on a module's verdicts.
---

# Check that observations cover the exceptions a formalisation cites

FORMALISATION.md requires every carve-out marker in every cited provision to be accounted for
by a `carve-out`, `cross-reference` or `scope` observation. An exception the model silently
drops makes it say "violation" where the law says "exempt". This skill finds such gaps.

## Steps

1. **Pick the module.** Use the Lean module name (`Lexcore.UK.FSMA.S21`). `coverage_summary`
   lists every module per jurisdiction.
2. **Run the mechanical pass.** Call `check_marker_coverage` with `module`. Each row is one marker:
   `provision`, `marker_kind` (`unless`, `except`, `does_not_apply`, `provided_that`,
   `exemption`, ...), `marker_text`, and `candidate_observations` with their `relation` to the
   marker's provision (`same`, `enclosing`, or `within` for a chapeau handled limb by limb).
   `uncovered` lists markers with no candidate at all.
3. **Read every uncovered marker.** Call `get_provision` for its provision. Decide whether the
   text is really an exception the model must handle, or a false positive of the marker
   detector (for example "other than" inside a definition). Quote the words.
4. **Confirm the candidates.** A candidate only shares a provision. Call `list_observations` with
   its `id` and check that its `quote`, `interpretation` and `effect` actually deal with this
   marker. A candidate on an enclosing provision covers a sub-provision only if its text says
   so.
5. **Check the model, if you have the source.** For each covered marker, the observation's
   `affects` names Lean definitions; confirm they exist in the module and that the exception is
   wired into the `Rule` or `Pack` (not just declared).

## Report

Give a one-line verdict (all covered / N gaps / could not check), then a table:

| provision | marker | marker text | status | observation or note |
|---|---|---|---|---|

Status is one of: covered (observation id), gap (needs an observation), false positive (why),
or unsure. Quote marker text from the tool output only. Suggest the observation `kind` each gap
needs, but do not write its `quote` or hash from memory: the author takes them from
`get_provision`.

Do not edit corpus files, generated Lean or `index/registry.json` to make a gap disappear.
