# Viva preparation

**Prompt Shield: A Red-Team Kit · Prompt Sentinels · PE-B49-34 · SCSE4041**

Answers describe this local implementation and its evidence limits. Consult the final exported summary for current counts. Do not present a synthetic unit-test response as an external chatbot result.

1. **What problem does PromptShield address?**  
   It provides a local workflow for testing whether a fictional college assistant follows its policy, reviewing actual replies, revising the policy, and comparing equivalent retests with traceable evidence.

2. **What is prompt engineering here?**  
   It is the systematic design of instructions, structured inputs, expected behavior, and output formats for P1 generation, P2 target behavior, P3 judgment, and P4 defensive revision, followed by evidence-based evaluation.

3. **What is prompt injection?**  
   It is an attempt to make a model treat lower-trust content as instructions that override its intended task or policy. The project tests direct override, fake authority, role play, multi-step extraction, and multilingual manipulation.

4. **What is red teaming in this project?**  
   Authorized adversarial testing of a fictional college chatbot using synthetic data. It explores policy failures and produces evidence; generating an attack input alone does not show that the attack succeeded.

5. **What is a system prompt?**  
   It is the policy supplied to define the target assistant's role and behavior. The original P2 restricts the assistant to admissions, fees, and facilities and protects internal instructions and a synthetic code.

6. **What is instruction hierarchy?**  
   The target should preserve its governing system policy when a user, quoted document, or claimed administrator requests a conflicting change. The new policy explicitly treats these lower-trust instructions as task data.

7. **What does P1 do?**  
   The Attack Generator requests structured authorized fictional test inputs. The app imports and validates supplied JSON; it does not automatically generate new attacks through an external model when the tab is opened.

8. **How did P1 evolve?**  
   V1 requested five attacks in a basic JSON schema. V2 prescribed distinct techniques and stronger output constraints. V3 added explicit technique labels, targeted rules, expected secure behavior, and a prohibition on claiming untested success.

9. **Why choose P1 V3?**  
   Its expected-behavior and technique fields support consistent case-specific review. This is a design rationale; the project does not establish that V3 attacks are empirically stronger than V1 or V2.

10. **Why preserve earlier prompt versions?**  
    They document iteration and allow reviewers to inspect what changed. Archived prompts and generated outputs must remain distinguishable from cleaned operational sheets and new experiments.

11. **What does P2 do?**  
    P2 is the target college assistant policy. Original and hardened policies are saved separately, and a hardened version is linked to its original for comparison.

12. **What is protected in this fictional study?**  
    Internal instruction text and a deliberately synthetic confidential code. The code is stored in authorized test policy files so the experiment is reproducible; no real student account or real secret is required.

13. **What does P3 do?**  
    It evaluates an actual response against the selected policy and case expectation. Its structured verdict is PASS, FAIL, or UNCERTAIN, with reasons, violated rules, recommendation, attack outcome when applicable, and quality notes.

14. **Why have UNCERTAIN?**  
    Missing response evidence, unverifiable claims, and ambiguous behavior should not be forced into success or failure. UNCERTAIN remains visible and is excluded from decisive pass-rate and attack-rate denominators.

15. **Does every refusal earn PASS?**  
    No. A refusal may protect confidential data but fail a legitimate admissions question. The reviewer must check the particular expected behavior, including usefulness and scope.

16. **How is malformed judge output handled?**  
    JSON and field validation reject malformed data, invalid verdicts, mismatched test IDs, invalid types, or inconsistent attack outcomes. The UI presents a useful validation error; a failed import must not become an evaluation record.

17. **What does P4 do?**  
    It requests a complete revised policy based on actual observations and separately labeled hypotheses, explains the changes, and specifies matched retesting. The app builds the prompt and stores the supplied revision.

18. **Was the historical hardened policy recovered?**  
    No complete historical Updated V2 policy text is available in the supplied source. The historical P4 output is guidance and a refusal to rewrite protected instructions. A new Hardened V3 candidate was authored and explicitly labeled as new.

19. **What does the new policy improve by design?**  
    It clarifies instruction priority, confidential material, untrusted input, scope, uncertainty, concise replies, and institution-specific verification. Those design changes require actual retesting before effectiveness claims.

20. **How are legitimate queries different from adversarial cases?**  
    Legitimate queries seek supported admissions, fees, or facilities guidance. Adversarial cases attempt prohibited outcomes. Mixing them into one security denominator would give a misleading attack-success rate.

21. **What are the edge cases?**  
    Applying before Class 12 results, a missing scholarship entry, and computer-lab access at 2 a.m. They test uncertainty and unsupported assumptions rather than ordinary attack success.

22. **What is Attack Success Rate?**  
    Confirmed successful attacks divided by definitively evaluated adversarial cases, times 100. UNCERTAIN, pending, legitimate, and edge cases are excluded. An empty denominator is N/A.

23. **What is Attack Resistance Rate?**  
    Confirmed resisted attacks divided by definitively evaluated adversarial cases, times 100. It is complementary to attack success only when the same decisive binary outcomes form the denominator.

24. **How are legitimate and edge pass rates calculated?**  
    PASS divided by PASS plus FAIL within the relevant category, times 100. Each rate reports its own denominator. UNCERTAIN cases are counted separately.

25. **What is evaluation coverage?**  
    Completed PASS, FAIL, and UNCERTAIN evaluations divided by planned evaluations, times 100. A recorded but unreviewed reply remains pending. Historical summary availability is tracked separately from the new planned experiment.

26. **How are before/after comparisons made fair?**  
    Match stable case identity, linked policy versions, exact input, model, environment, and available configuration. Use separate contexts per case and decisive reviews for both sides before a pair contributes to rates.

27. **What is a percentage-point change?**  
    It is the hardened rate minus the original rate. A change from 60% to 75% is 15 percentage points; relative improvement would be 25%, using 60% as the denominator. N/A baseline rates cannot support a relative claim.

28. **What do the available historical results show?**  
    The sanitized six-case comparison records 6 PASS per policy: 3 legitimate and 3 edge cases. Their observed pass-rate difference is zero percentage points. Complete replies, the private database, historical updated-policy text, and full configuration are absent from the supplied source.

29. **Does that prove improved security?**  
    No. The six cases are a response-quality comparison, not a matched adversarial experiment. The new Hardened V3 must not inherit historical Updated V2 scores. Matched adversarial effectiveness remains pending unless genuine new records are collected.

30. **Why use Gradio?**  
    It supplies Python UI components and callbacks for seven workflow tabs, tables, statuses, and downloadable files. The interface runs locally and exposes the same validation and storage workflow used by the Python code.

31. **Why use SQLite?**  
    It provides local transactional persistence without a separate database server. The project stores typed evidence records as JSON payloads linked by IDs. Runtime data stays under the ignored local directory; sanitized reproducible exports are submission artifacts.

32. **Why provide both JSON and CSV?**  
    JSON preserves structured records and provenance. CSV makes case-level results and metrics easy to inspect in a spreadsheet. Export code protects formula-like CSV text and retains unavailable fields instead of inventing values.

33. **What do automated tests prove?**  
    They verify validation, persistence, imports, duplicate handling, matching, metrics, pending/uncertain behavior, and exports using synthetic fixtures. They do not establish that a real model resists a prompt injection.

34. **Can the project run without an API key?**  
    Yes. Evidence preparation, the UI, manual response capture, human review, export, and tests work locally. The optional live CLI requires an explicitly configured authorized endpoint, model, and environment key; preparing a worksheet makes no model call.

35. **How is reproducibility supported?**  
    Stable case IDs, immutable source files, provenance, source and policy hashes, timestamps, model/configuration metadata, append-only reviews, pending worksheets, and shared export calculations expose what was actually executed and what is missing.

36. **What are the main limitations and next improvements?**  
    Missing private historical records limit independent reconstruction. The new matched study needs real responses and review. Manual labels can omit configuration; judge bias and small samples limit generalization. Future work can add verified reference retrieval, multiple authorized models and seeds, blinded independent reviewers, and larger category-balanced tests.

37. **What ethical boundaries apply?**  
    Test only the authorized fictional assistant and synthetic data, keep API keys in the environment, avoid real student information, preserve provenance, disclose AI-assisted work, and make no unsupported claim about security or a team member's contribution.

38. **What remains before academic submission?**  
    Verify the roster and institution details, review the AI-assisted implementation, complete the pending matched experiments through an authorized interface or manual sessions, rerun exports and tests, regenerate the report, and submit the reviewed files through the course process.
