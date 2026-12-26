# Subtask 4 test notes (26 December 2026)
Objective: check completeness, duplicate rejection, image views and missing or unknown values.
Environment: Linux, Streamlit 1.69.0, unittest (9 tests passed) and Playwright Chromium. Record: ELE-SIM-001.

| Test | Expected result | Actual result | Status |
|---|---|---|---|
| Complete record saved and reopened | All fields match | All stored fields matched (automated) | PASS |
| Duplicate ID, including case and spaces | Rejected, original unchanged | As expected | PASS |
| Left, Right, Front upload to display | Each file in its own slot | Bytes matched at 1440, 768, 390 px | PASS |
| Each image missing in turn | Other two unaffected | As expected in database | PASS |
| Unknown values | Kept as Unknown | All seven saved as Unknown in browser | PASS |
| Not visible values | Kept and shown | Checked for both ear-cut fields and scars only | PASS (those fields) |
| Narrow-screen order, 390 px | Fields 1 to 7 top to bottom | As expected, no horizontal overflow on Add and View | PASS |
| Cancel and confirmed delete | Delete only after confirmation | As expected (Streamlit AppTest) | PASS |
| Ring animation | Rotates | Confirmed on Home | PASS |
| Blink, scan, glow, reduced motion | Behave as styled | Not measured | MANUAL VERIFICATION REQUIRED |
| Windows run and real phone | Same behaviour | Not tried | NOT RUN |
| Teammate review | Views and fields are clear | Not yet done | NOT RUN |

Fixes: added image upload with content checks (views were previously untestable); replaced alternating columns
with two ordered groups (1-4, 5-7); invalid image text is now rejected.

Limits: not every value combination tested; future dates accepted; no editing or sign-in.

Teammate checklist: Are Left, Right, Front distinct? Are fields easy to identify? Are Unknown and Not visible
distinct? Is the phone reading order logical? Is SIMULATED DATA prominent?

## Design update (27 December 2026)
| Test | Result | Status |
|---|---|---|
| Automated tests (9 before the change, 11 after) | All passed | PASS |
| Save and duplicate rejection in browser | Both shown | PASS |
| 1920x1080, 1536x864, 1366x768, four pages | No horizontal overflow | PASS |
| Opening absent after page navigation; hidden under reduced motion | As expected | PASS |
| Smoothness of pulse, sweep and transitions | Still frames only | MANUAL VERIFICATION REQUIRED |
| 1440x900, keyboard use, Windows 11, teammate review | Not tried | NOT RUN |

The narrow-screen result above is from the previous design and was not rerun.
