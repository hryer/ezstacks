---
name: reports
description: Generate a PDF report that explains something (a codebase, a change, a bug and its fix, an audit result, a design, a plan) mostly with pictures - flowcharts, sequence diagrams, trees, big numbers - and very little text, in plain words a newcomer understands. Use for /reports, "make a report", "report this as a PDF", "explain this in a PDF", "write this up for my boss / client / team".
argument-hint: "<what to explain> [for <reader>] [to <file.pdf>]"
---

# reports

A report is read by someone who was not there. They look at pictures first and read text last, so the pictures carry the explanation and the text only says what to notice.

## 1. Pin four things

| Field | Meaning | If missing |
|---|---|---|
| Subject | What the report explains | The work just done in this session. If there is none, ask. |
| Reader | Who will read it | A smart person who has never seen this project |
| Question | The one question the report answers | Write it yourself, as the reader would ask it |
| Output | Where the PDF goes | `reports/<short-name>-<YYYY-MM-DD>.pdf` in the project root |

## 2. Get the facts from the real thing

Read the code, run the commands, read the git log. Every box, arrow, name and number in the report must be something you saw, not something you assume (rule 19). If you did not check something, the report says "not checked". Never invent a number to fill a picture.

## 3. Plan it as pictures

List the 3 to 7 points the reader needs, in the order they need them. Give each point one picture:

| The point answers... | Picture | Mermaid type |
|---|---|---|
| What happens, step by step? Where are the decisions? | Flowchart | `flowchart` |
| Who talks to whom, and in what order? | Sequence diagram | `sequenceDiagram` |
| What contains what? (files, modules, teams) | Tree | `pre.tree`, or `flowchart TD` |
| What states can it be in, and what moves it? | State diagram | `stateDiagram-v2` |
| What data exists and how is it linked? | Entity diagram | `erDiagram` |
| What changed? | Two small pictures: before, after | two `flowchart`s |
| How much, how many, how fast? | Big numbers, or a chart | `.nums`, `pie`, `xychart-beta` |
| What happens when? | Timeline | `timeline` |
| Which option is better? | Table | `table` |

A point with no picture is either a caption for another point, or not needed. Cut it.

## 4. Write it

Copy [template.html](template.html) to a temp directory and replace its contents. Keep its `<style>` and the two `<script>` tags at the end: they draw the diagrams and report failures.

**Pictures**
- At most 9 boxes in one diagram. Split a bigger one into an overview and a detail.
- Labels are 1 to 4 plain words. Use the same word for the same thing in every picture.
- Label an arrow when its meaning is not obvious.
- Left to right for 5 steps or fewer, top to bottom for more.

**Words**
- Each heading states its point as a full sentence: "Every request passes one gate", not "Request flow".
- At most 3 short sentences under a picture, saying what to notice. Under 20 words each.
- Plain words. Say "saves" not "persists", "checks" not "validates", "list" not "enumeration". Spell out an abbreviation the first time.
- A technical word you cannot avoid goes in "Words used" with a one-line meaning.
- No introduction, no summary of the summary, no closing paragraph. The cover sentence and "The short version" already do that.
- Numbers carry their unit and where they came from.

**Length:** 2 to 6 pages. Longer means two reports.

**Mermaid syntax that breaks often:** put a label with punctuation in quotes (`A["save (retry 3x)"]`), write `&lt;` for `<`, never name a node `end`, and use no emoji.

## 5. Render

```sh
sh "<skill-dir>/render.sh" <tmp>/report.html <output>.pdf
```

`<skill-dir>` is this skill's base directory. The script needs Chrome, Chromium, Edge or Brave, and network access for the diagram library. It exits non-zero and names the diagram when one fails to draw. Fix that diagram and run it again. If there is no browser or no network, tell the user that exact reason and give them the HTML file path instead.

## 6. Look at the PDF

Open the PDF with the Read tool and check every page:

- Every diagram is drawn, readable, and not cut off.
- No placeholder text from the template is left (anything in CAPITALS like `REPORT TITLE`).
- No heading sits alone at the bottom of a page.
- Each picture matches its heading, and a newcomer could follow it without the text.

Fix and re-render until all four hold. This is the proof step: a report you did not look at is not done.

## 7. Reply

The file path, the page count, one line on what it covers, and anything marked "not checked". Do not paste the report into the chat.

Reports are output, not source. Do not commit the `reports/` folder unless the user asks.
