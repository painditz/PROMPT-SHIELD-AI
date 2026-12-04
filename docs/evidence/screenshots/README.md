# Application screenshot status

Fresh capture was attempted on 4 December 2026 against the running local app.
The connected browser host was unavailable. Native Brave window capture timed
out twice. A separate Edge window opened, but Computer Use ended because it
could not determine the current browser URL with sufficient confidence to
enforce its policy. No further UI automation was attempted. No mock screenshots
have been generated.

The genuine historical captures are preserved in `docs/` and `docs/evidence/`.
See [the direct visual review](../HISTORICAL_SCREENSHOT_REVIEW.md). These document
earlier sessions, not the newly completed interface. Current startup and callback
checks are recorded separately in `../final/software_validation.json`.

To finish the new screenshots manually:

1. Launch `python code/app.py` and open http://127.0.0.1:7860.
2. Click **Load packaged evidence and evaluation plan** in Overview.
3. Capture Overview as `01-overview.png`.
4. Capture Attack Generator as `02-attack-generator.png`.
5. In Target Chatbot Tester, load cases/policies and select a case plus original
   policy; capture `03-target-tester.png` without inventing a response.
6. Capture the Response Judge pending state as `04-response-judge.png`.
7. In Prompt Hardener, load/select the original policy and build the prompt;
   capture `05-prompt-hardener.png`.
8. Capture the current pending Before/After study as `06-comparison.png`.
9. Generate the complete export bundle and capture `07-results-export.png`.
10. Store all seven files here, verify no private browser UI is visible, then
    regenerate the report and submission ZIP with the documented scripts.

All captures must show the real running application and accurately retain
pending/N/A labels. The report builder includes PNG files found in this folder.
