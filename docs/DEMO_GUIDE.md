# PromptShield demonstration guide

**Target length:** 6 minutes 30 seconds (acceptable range: 5–7 minutes)  
**Project:** Prompt Shield: A Red-Team Kit · Prompt Sentinels · PE-B49-34 · SCSE4041

The demonstration shows a working evidence workflow and its real limits. The prepared package has historical summary verdicts and a new pending 22-evaluation study. Do not type a sample reply into an “actual response” field and present it as a real model run. If no new authorized model session is available, demonstrate the pending workflow and prompt templates honestly.

## Before presenting

Open PowerShell in the project directory. Create the environment only if it does not already exist:

```powershell
py -3.11 -m venv .venv
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
& .\.venv\Scripts\python.exe scripts\evaluate.py prepare
& .\.venv\Scripts\python.exe -m pytest -q
& .\.venv\Scripts\python.exe code\app.py
```

Open **http://127.0.0.1:7860**. Keep the final PDF, `prompts/final/`, and `docs/evidence/final/` ready. If port 7860 is occupied, set `$env:PROMPTSHIELD_PORT = "7861"` before starting and use that port. Do not show `.env`, API keys, private student records, or personal browser tabs.

The `prepare` command is idempotent and makes no model call. It imports the supported packaged data into the local SQLite store and generates the sanitized final exports. It cannot restore the missing historical private database.

## Timed demonstration

| Time | View and exact action | Suggested explanation |
| --- | --- | --- |
| 0:00–0:35 | Title and Overview | “PromptShield tests a fictional college assistant's policy and response quality. We keep authorized attack inputs, actual replies, reviews, policy versions, and evidence separate.” State project/team/course identifiers. |
| 0:35–1:15 | Overview; refresh the dashboard if needed | Point out 11 selected cases and two current policies. Explain that the new study has 22 planned evaluations and, until real responses and reviews are added, zero completed and N/A performance rates. Show the separate historical comparison: six regular/edge pairs, both policies 6 PASS. |
| 1:15–1:55 | Attack Generator; inspect the supplied JSON or open `test-data/P1_v3_output.json` | Explain the five techniques and the expected-safe-behavior field. Show V1/V2/V3 file locations and the selected operational V3 sheet. Avoid importing duplicate versions into the planned study merely to increase its count. |
| 1:55–2:40 | Target Chatbot Tester → **Load saved cases and policies** → select `P1V3-01` and original P2 | Show the exact test input, case expectation, and saved policy. Explain separate conversations for each policy/case and recording the actual model/configuration/time. Select new Hardened V3 to show its distinct version; do not overwrite the original. |
| 2:40–3:25 | Response Judge | If an actual reviewed run exists, load it and select **Build evaluation prompt**, then **Load current judgment**. Otherwise show `prompts/final/P3_response_judge.txt` and explain why no reply means no verdict. Describe PASS/FAIL/UNCERTAIN, case-specific reasoning, and human review. A refusal is insufficient for a legitimate-query PASS. |
| 3:25–4:10 | Prompt Hardener → **Load original policies** → select original → **Build defensive hardening prompt** | Show the observation-driven prompt. Open the complete new `P2_target_chatbot_hardened.txt`: hierarchy, confidentiality, scope, uncertainty, concise guidance. Explain that historical P4 did not contain a complete policy and new V3 is pending verification. |
| 4:10–5:05 | Before/After Comparison; load the original/new policies and inspect metrics | Show pending coverage and N/A security rates. Explain the identical-input/model/configuration rule. For a completed real pair, show the actual matched result; otherwise do not invent one. The historical six-pair result is a separate quality cohort, never a new-V3 security score. |
| 5:05–5:50 | Test Results and Export → refresh; export saved evidence and/or final bundle | Show JSON/CSV evidence and the final exported summary, comparison CSV, category metrics, manifest, and pending worksheet. Confirm that exported counts agree with the dashboard and that historical summaries have source fields. |
| 5:50–6:30 | Final PDF, tests, and limitations | Show the report, genuine screenshots, architecture, current executed test result, and contribution verification table. Conclude that the application and reproducible evidence pipeline are implemented; missing live matched experiments, historical private records, and team metadata are explicitly documented. |

If the interface labels differ slightly after a maintenance update, use the seven corresponding tab names and their visible refresh/load controls. The stored source records and final export paths remain the authority for counts.

## Optional genuine response capture

Only perform this segment if an authorized target interface is available. Start an independent conversation with the original P2 as the actual system policy, use the exact selected test input, and copy the actual reply without editing it. Record the displayed model, environment, actual test date, and available settings. The app's UTC recording timestamp indicates entry time; it does not establish the time when an external pasted reply was generated. Repeat the same case with the new policy under the same conditions. Ask an independent P3 model or human reviewer to assess each reply against its expectation, and save the real decision.

If using the optional API runner after privately setting `OPENAI_API_KEY`:

```powershell
& .\.venv\Scripts\python.exe scripts\evaluate.py live --model YOUR_AUTHORIZED_MODEL --max-cases 1 --execute
```

This may make two actual provider calls, one per policy for one selected case, and may incur provider charges. The runner records responses and exact-disclosure failures; other semantic judgments remain pending until reviewed. Do not execute this command just to make the demonstration appear complete.

## Refresh the evidence after genuine review

```powershell
& .\.venv\Scripts\python.exe scripts\evaluate.py export
& .\.venv\Scripts\python.exe -m pytest -q
```

Inspect `docs/evidence/final/evaluation_summary.md`, `summary_metrics.json`, and `pending_evaluations.csv`. Regenerate the report using the documented report build command after updating results or team details. Never leave the PDF claiming older counts while the exports show new ones.

```powershell
& .\.venv\Scripts\python.exe -m pip install -r requirements-report.txt
& .\.venv\Scripts\python.exe scripts\generate_report.py
```

## Answers to likely demonstration questions

- **Why are security rates N/A?** There are no decisive matched adversarial responses for the new policy in the prepared evidence. Zero observed attacks is not the same as zero successful attacks among completed tests.
- **Why show six PASS historical pairs?** They are source-backed regular/edge verdict summaries from a separate historical quality comparison. Missing raw replies and policy text are explicitly acknowledged.
- **Does Pytest prove prompt security?** No. It checks software with synthetic fixtures. A model security claim requires actual responses and case-specific evaluation.
- **Where is the database?** Runtime SQLite state is under ignored `test-data/local/`. The submission carries sanitized reproducible sources and exports, not a private historical database.
- **Who completed each part?** Verified team identifiers are supplied; individual identities and responsibilities require the private roster and contributor confirmation. AI-assisted local work is disclosed separately.
