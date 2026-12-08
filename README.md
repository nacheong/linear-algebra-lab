# Linear Algebra Lab

A local MATH 1ZC3 practice app with a Windows launcher and source setup for Windows and macOS. Questions are generated from seeded templates. SymPy grades supported entries exactly, KaTeX renders the math, FSRS schedules reviews, and SQLite saves study progress.

## Start studying

1. Double-click `dist/Linear Algebra Lab.exe`. It opens the interface in your default browser.
2. Keep the launcher window open while studying. If the browser does not open, use the local address printed in the window.
3. Set your final date and available minutes in **Settings**. Use **Smart Review** for mixed practice.
4. Close the launcher window to quit. Your progress is saved under `%LOCALAPPDATA%\Linear Algebra Lab\progress.sqlite`. Use **Settings → Export progress** to make a portable JSON backup.

The executable includes its runtime and math fonts. It serves the HTML over a loopback connection and works offline. Reported questions are saved locally with the skill, difficulty, and reproducible seed.

## Review workflow

- Enter an answer or solve in scratch work. Pick **Confident**, **Unsure**, or **Unable to solve** before revealing the answer.
- For ordinary practice, request equations and any of the three hints individually. The app records which aids you used. After reveal, correct the suggested outcome if appropriate and grade each part.
- Independent success on an integrated problem can add decaying evidence for an exercised prerequisite. The mastery view keeps that evidence separate from direct reviews. When a part goes wrong, select the prerequisite where you got stuck to prioritize it in Weakness Review.
- Use **Concept Checks** to catch up on lecture definitions with short, single-choice questions. These cards also appear in Rapid Review and occasionally in Smart Review. Each concept has its own review history.
- Use **Method Practice** to choose the next step in common exam problems or diagnose a mistake. The explanations show why that step works. Full calculations are available in Topic Practice.
- Use **Assignment Practice** for the 61 academic problems from F26 Assignments 1–6. Choose an assignment or a specific problem in the selector. The original numerical data are retained; some multiple-choice tasks use exact free answers instead, complex answers use one expression such as `1/2+3i`, and scantron-formatting questions are omitted. Worked solutions accompany every problem. Review records use the underlying mathematical skill.
- The expanded bank has **99 skill categories**: 68 main practice families, 20 Concept Checks, and 11 Method Practice categories. New families include rectangular systems with several free parameters, complete inverse calculations, basis extraction and extension, repeated-eigenvalue eigenspaces, full three- and four-vector Gram–Schmidt, and subspace projections with orthogonal residuals. Use Topic Practice to select these directly; they also participate in Smart Review.
- Use **Topic Practice** to choose a chapter, topic, or individual skill. **Mastery** shows direct reviews, inferred evidence, memory estimates, dates, and links to each skill’s prerequisites and dependents.
- **Exam Simulation** offers 33- and 44-question cumulative forms. Feedback appears after submission. A running exam is saved locally, and the timer continues from the original start time if you resume it.

Answer-entry examples include `1/2`, `sqrt(3)`, `2-3i`, `exp(i*pi/4)`, and `(x-1)*(x+2)`. Separate vector entries with commas and matrix rows or basis vectors with semicolons. Use `t`, `u`, and `v` for free parameters. Basis and eigenvector checks accept other valid coordinates or scalings. For a line, supply a point and a direction. For a plane, supply the four coefficients of its equation.

## Move to another computer

Copy the Git bundle to the other computer and clone it with:

```bash
git clone linear-algebra-lab.bundle linear-algebra-lab
cd linear-algebra-lab
```

Follow the setup for your operating system below. To move your study history, use **Settings → Export progress** on the original computer and copy the JSON file separately. On the destination, use **Settings → Import progress**. Import replaces the current progress on that computer.

## Run from source

### macOS

In Terminal, with Python 3.12 and Node.js 22.12 or later installed:

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
npm ci
.venv/bin/python app.py
```

After setup, you can also double-click `Start Linear Algebra Lab.command` to launch on macOS. Keep its Terminal window open during study.

Run the generator, assignment-answer, and workflow checks with:

```bash
.venv/bin/python -m unittest test_questions test_workflow test_expanded -v
```

### Windows

From this directory in PowerShell with Python 3.12 and Node.js 22.12 or later installed:

```powershell
python -m venv .venv
./.venv/Scripts/python -m pip install -r requirements.txt
npm ci
./.venv/Scripts/python app.py
```

Source-mode progress is stored in `instance/progress.sqlite`. Set `LINEAR_ALGEBRA_DB` to choose a different SQLite path. Optional flags are `--port 8765` and `--no-browser`.

```powershell
./.venv/Scripts/python -m unittest test_questions test_workflow test_expanded -v
./.venv/Scripts/python -m pip install pyinstaller
./.venv/Scripts/python -m PyInstaller --noconfirm --onefile --name "Linear Algebra Lab" --add-data "web;web" --add-data "syllabus.tsv;." --add-data "node_modules/katex/dist;katex" app.py
```

## Scope and limitations

[Course analysis](COVERAGE.md) summarizes the assessment archetypes and edition crosswalk. [The coverage manifest](syllabus.tsv) maps each skill to sources, estimated emphasis, difficulty, prerequisites, and its generator dispatch key.

The app covers the identified course sections with original practice templates. It does not reproduce every assigned exercise or every multiple-statement permutation. The supplied standard-edition textbook lacks the Applications §10.13 exercise text, so Hill-cipher coverage is based on the sample final and standard modular-matrix methods. Proof prose is self-graded against a worked justification. Numerical verification accepts the documented expression grammar. Full point recovery for the 33-question sample’s half-credit distractors is not modeled. The 44-question sample does not print a duration, so the app uses 120 minutes for that form. Difficulty changes most substantially on the matrix-size and integrated eigenvalue/dynamics families. Mastery and readiness are study estimates, not predicted exam grades.

Assignment Practice preserves the supplied academic problem data in `assignment_bank.py`; account details, marks, submission history, and downloaded HTML scripts are not included. `expanded.py` contains independently generated variants for broader practice. New skills have separate review records; existing seeds and study history keep their previous meanings. The learning modes provide explanations and practice, rather than a complete textbook replacement.
