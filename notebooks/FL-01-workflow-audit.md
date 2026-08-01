# FL-01: AI Workflow Audit
**Abdur-Rahman | Setup Phase**

---

## 1. Recurring Task Audit

| # | Task (real, recurring) | Classification | Rationale (1 line) |
|---|---|---|---|
| 1 | Debugging ESP32 hardware faults (brownout on motor activation, LEDC channel conflicts, camera init hangs) | Collaborate with AI | AI helps generate and rank hypotheses fast, but confirming the real cause needs physical testing on the actual board — it's a back-and-forth, not a handoff. |
| 2 | Writing Firebase RTDB read/write code + App Inventor wiring for hardware projects | Delegate to AI with review | Boilerplate-heavy and pattern-based, but I always re-check pin numbers and auth logic against my actual wiring before flashing. |
| 3 | Studying ESP32 fundamentals for exams (WiFi STA/AP modes, I2C/SPI/UART) | Just me | If AI does the understanding for me, I have nothing left when the exam is closed-book — this has to actually live in my head. |
| 4 | RISC-V assembly translation homework (C-to-assembly, bubble sort, loop constructs) | Collaborate with AI | I need to reason through register conventions myself to actually learn it, but AI is great for checking my translation line-by-line after I attempt it. |
| 5 | Building Streamlit EDA dashboards (app.py, charts.py, filters.py) for coursework | Delegate to AI with review | Chart/filter code is repetitive scaffolding AI writes well, but I verify the numbers against the raw dataset myself before submitting. |
| 6 | Fixing Git/path errors on Windows (repo setup, deployment to Streamlit Cloud) | Delegate to AI with review | These are well-known, googleable error classes — fast to delegate, but I run the fix myself rather than blind-pasting commands. |
| 7 | ML internship exercises — decision tree depth tuning, feature swaps, client-holdout evaluation | Collaborate with AI | The coding is fast with AI, but interpreting *why* deeper trees overfit and deciding what to try next is a judgment call I have to make. |
| 8 | Writing formal academic reports with APA citations | Delegate to AI with review | Drafting structure and prose is a big time-save, but every citation gets checked — fabricated references are a real risk I won't take unverified. |
| 9 | Designing presentation slides (PowerPoint) for coursework | Delegate to AI with review | Visual design AI is genuinely better at than me by default, but I pick the content and reject drafts that feel generic (did this last time). |
| 10 | NumPy / quiz-prep concept review | Just me | Same as #3 — if it's going to be tested on the spot, outsourcing the learning defeats the purpose. |
| 11 | Formatting/commenting code before pushing to GitHub | Fully automate | Mechanical, low-stakes, easy to verify at a glance — no real judgment required. |
| 12 | Setting reminders/deadlines for coursework and project milestones | Fully automate | Purely mechanical scheduling — no reasoning needed, errors are cheap to catch. |
| 13 | Physical wiring/debugging on hardware builds (relay, pump, motor driver connections) | Just me | AI can't see or touch the breadboard — this is hands-on troubleshooting that has to happen in the physical world. |

**Framework used:** Ethan Mollick's task-classification model (just me / delegate with review / collaborate / fully automate) — see [On-boarding your AI Intern](https://www.oneusefulthing.org/p/on-boarding-your-ai-intern).

---

## 2. Toolkit Setup Checklist

- [ ] Claude account (claude.ai) — created
- [ ] ChatGPT account — created
- [ ] Anthropic Academy account (anthropic.skilljar.com) — created
- [ ] Enrolled in **AI Fluency: Framework & Foundations**
- [ ] Completed Module 1

*(Check these off as you go — screenshot of the enrolled course + Module 1 completion is your evidence for this section.)*

---

## 3. Claude Project — Custom Instructions

**Project name suggestion:** `AI Fluency Coursework`

**Suggested custom instructions to paste in:**

> I'm Abdur-Rahman, a university student in computer science/engineering. My coursework spans embedded systems, computer architecture, data science, and machine learning, and I do a lot of hands-on ESP32/IoT hardware projects (RC cars, smart irrigation, camera streaming) alongside Streamlit dashboards for EDA coursework.
>
> **Tone:** Direct and technical — skip generic disclaimers, get to the substance fast. I want to understand *why* something works, not just copy-paste a fix.
>
> **Current goals:** Completing an AI Fluency audit series (FL-01 through FL-04) to build a deliberate, honest workflow for when to use AI vs. do things myself. Also actively building/debugging ESP32-based hardware projects and coursework (RISC-V, EDA, ML).
>
> **How to help:** When debugging hardware or code, ask clarifying questions about my actual setup before assuming. When reviewing my writing or reports, flag anything that looks like it needs a citation check. Don't pad answers — I'd rather have something short and correct than long and hedged.

Take a screenshot of this Project page (with instructions visible) as your evidence for this section.

---

## 4. Three Target Tasks for FL-02 → FL-04

| Target Task | Classification | "Done well" = |
|---|---|---|
| **A. ESP32 hardware debugging session** (e.g. brownout, wiring, LEDC conflicts) | Collaborate with AI | Root cause identified and verified by an actual working test on the board within the same session — not a second guess that also fails; I can explain *why* it broke, not just that the fix worked. |
| **B. Streamlit EDA dashboard build** (chart/filter code for a dataset) | Delegate to AI with review | Every number/chart on the dashboard is manually cross-checked against the raw data and matches; code runs with zero runtime errors; total time from prompt to submission is meaningfully shorter than writing it solo. |
| **C. Academic report/document writing with APA citations** | Delegate to AI with review | 100% of citations are real and verifiable (I checked each one myself); structure matches the rubric; the argument/analysis is substantively mine, not AI's framing. |

These three intentionally span all three "AI involved" categories except full automation, so FL-02–04 can compare collaborate vs. delegate patterns directly across a hardware task, a data task, and a writing task.
