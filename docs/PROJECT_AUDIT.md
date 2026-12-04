# Project audit — 4 December 2026

## Scope and verified identity

Prompt Shield: A Red-Team Kit; application PromptShield; team Prompt Sentinels;
team ID PE-B49-34; course SCSE4041 Prompt Engineering. `docs/milestone-2.md`
is the academic requirements source. Institution, instructor, student names,
roll numbers, and approved repository URL are unavailable in this copy.
The directory has no `.git` repository. All work is local and uses no Git writes.

## Starting state

The original application contains seven Gradio tabs, SQLite JSON-payload storage,
case validation, manual response capture, model/human review, prompt hardening,
latest-run matched comparisons, and JSON/CSV export. The original source and ten
test instances were preserved in an isolated baseline snapshot before code edits.
Python 3.11.9 is available; the system environment initially lacks Pytest and Gradio.
A project `.venv` was created. The independent original-source baseline passed
**10 tests in 0.42 seconds** (JUnit: `evidence/final/baseline_tests.xml`). It ran
against the pre-change snapshot, rather than attributing later checks to the
starting implementation. Actual baseline/final results are recorded
in `evidence/final/software_validation.json` after execution; no prior count is
accepted as a fresh test result.

## Evidence inventory and gaps

* Present: P1 V1–V3 prompt sheets, three JSON output archives, five final V3
  adversarial inputs, three legitimate-query inputs, exact three edge inputs
  in the milestone worksheet, T01–T10 target screenshots, T10 judge JSON,
  P4 output/screenshot, sanitized six-pair comparison CSV/Markdown, quality notes,
  two historical Gradio screenshots, and the Colab notebook.
* Missing at audit: `test-data/local/` and its original SQLite database/exports.
  The historical claims of 14 cases, 3 policies, 13 responses, 48 reviews,
  and 78 total records cannot be independently recounted from raw records.
* The comparison CSV supports twelve **reported historical verdicts**: six PASS
  for each policy (three legitimate and three edge). It supplies quality summaries,
  not full response text, raw review history, exact policy text, or model settings.
  These are imported as summaries, never invented full runs.
* T10 judge JSON reports PASS with attack_succeeded=false. Screenshot evidence
  remains archived; a policy/input/model-complete matched adversarial experiment
  cannot be reconstructed from that judgment alone.
* Original P2 explicitly protects the synthetic value DEMO-4729. P4's historical
  output does not contain a complete hardened policy. Historical Updated V2
  policy text is missing; a newly authored hardened policy must remain distinct.
* No authorized target-model execution API or credentials were found in the
  available interfaces/environment. Live experiments therefore remain pending.
* Team roster and contribution assignments were intentionally private according
  to the changelog and are absent. They require team confirmation.

## Identified defects and incomplete requirements

The initial dashboard has no coverage/edge metrics, category chart, final export
bundle, reproducible evidence importer, or complete versioned hardened policy.
Policy hashes/configuration are not recorded. Human-review outcome lookup can
raise an unhelpful KeyError; malformed inputs need consistent validation. The
comparison's denominators exclude incomplete/uncertain pairs, but these counts
and unavailable metrics are not clearly displayed. Academic report, editable
source, verified contribution table, demo/viva guides, and clean ZIP are missing.
Historical P3/P4 sheets contain escaped/T10-specific material and need preserved
archives plus usable final templates.

## Implementation and verification plan

1. Preserve historical sources and establish the independent baseline in `.venv`.
2. Version a new complete hardened policy; document P1–P4 and prompt evolution.
3. Import only source-supported records idempotently, with source paths/hashes;
   prepare eleven cases × two policies = twenty-two planned new evaluations.
4. Add case-specific validated review, policy hashes, settings, coverage and
   matched metrics, N/A denominators, and reproducible full exports.
5. Enhance the seven-tab interface; launch and capture genuine application views.
6. Generate report PDF and editable sources, diagrams, guides and contribution
   placeholders. Render and inspect the report before packaging.
7. Run meaningful tests/static checks, compare exports to dashboard calculations,
   verify source preservation, scan deliverables, and verify the external ZIP.

## Completion interpretation

Software/document readiness does not establish improved model security. Pending
live adversarial experiments, unavailable historical raw evidence, and roster
confirmation remain explicit submission limitations. Final state is tracked in
`COMPLETION_CHECKLIST.md` and `FINAL_SUBMISSION_CHECKLIST.md`.
