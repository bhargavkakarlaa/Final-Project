# Growth Explorer — Grades 3–5


An offline interactive mathematics simulation for students in Grades 3–5. The original group plan covered K–2, 3–5, and 6–8; this individual submission delivers the author's Grades 3–5 assignment only. The menu labels the other two levels unavailable. 

## Run on Windows
Download/extract the **entire** repository. Install Python 3.11 or 3.12 (including pip) if needed, then double-click `Start-GrowthExplorer.cmd`. First run creates a virtual environment and installs dependencies over the internet. Later runs work offline. No compilation is necessary. Select **Grades 3–5**. If the application is already built under `dist/GrowthExplorer/`, the launcher uses the executable instead.

For teachers using the prebuilt Windows version, extract the full `GrowthExplorer-Windows` artifact and double-click `GrowthExplorer.exe`. Keep its `_internal` directory beside it. Python is not required for this build. The artifact is generated only after the GitHub Actions workflow succeeds; it is not included in this source ZIP.

Developer commands (from repository root):
```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```
macOS/Linux (source option): `python3 -m venv .venv`, `.venv/bin/python -m pip install -r requirements.txt`, `.venv/bin/python main.py`. Only Windows is the intended release target; actual GUI behavior has not been verified here.

## Activities
- Select y = 2x, x², 2ˣ, 6x, x³ or 3ˣ. Choose the largest input (1–6; inputs start at zero).
- Begin with **1 Block stacks**; read the exact values and block key. A partial block represents the remainder.
- Open **2 Graphs**, check **Compare rules**, select additional presets, and observe the points and intersections. Use **Reset graph view** after zooming/panning.
- Select **Build my own rule** to set multiplier 1–12, power 2–4 or exponential base 2–6.
- Open **3 Quiz**. Answer eight questions, use hints and retries, and inspect first-try score and overall solved count. Next is available after an answer is attempted, even if incorrect; Start over clears scores. No accounts or persistent student records.
- Use Hear instructions, Hear block help, Hear graph help, Hear question, Hear feedback and Stop audio. The included WAV files work offline subject to device audio support. Read the on-screen text if sound is unavailable.

## Documentation and files
- `Design_Document_SRS.docx` — requirements, design, UML, journey, personas, wireframes, testing.
- `Teachers_User_Guide.docx` — installation and classroom use.
- `main.py` — grade selector and host window.
- `simulations/grades_3_5.py` — existing simulation widget, calculation, quiz and audio logic.
- `simulations/audio/` — 30 bundled synthesized English WAV prompts.
- `tests/` — math, GUI and menu tests; `test_results.txt` — actual current execution results.

## Build and publish
Run `Build-Windows.cmd` on Windows to generate `dist/GrowthExplorer/GrowthExplorer.exe` and supporting files. Distribute the entire folder, not the EXE alone. Or push this repository to GitHub, open Actions > Windows build and tests, wait for a successful run, and download the GrowthExplorer-Windows artifact. Test it on a Windows PC; then zip its contents and attach the ZIP to a GitHub Release so the instructor can download it without needing Python. The workflow is provided but has not run in this environment.

## Verification status
Source compilation passed. Eight math tests passed; three GUI tests (two activity tests and one navigation test) skipped because PySide6 and PyQtGraph were unavailable. Windows launcher, executable, audio playback and classroom usability still need local verification. No Windows executable is included here. The application does not collect student names or send data to a server. Scores are held only in memory during the session.

## Developer integration
Import `Grades35Widget` or `create_widget()` from `simulations.grades_3_5`. Instantiate only after a QApplication exists and add the widget to a layout or QStackedWidget. Stop audio before hiding it. Add future grade modules to the menu and enable their buttons only once implemented and tested.
