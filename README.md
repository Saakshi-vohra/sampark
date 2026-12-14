# ANSA Control Stack v0.5.3
**Spaceborn | Desktop simulation and control software prototype**

The package generates C control code from a component selection, searches for rate PID gains in a synthetic model, and replays pilot and sensor data. It includes a six-motor Hexa H example. No physical drone or board is required. Start with this guide. It supersedes older launch instructions in ENGINE.md.

**Scope.** This is a desktop demonstration. No electrical PWM or DShot signals are sent. The example retains the original 4S compatibility warning. Do not connect that hardware combination or use the simulated gains for flight. There is no firmware target, hardware timing validation, live Studio connection or FSM integration in this submission.

## 1. Run the example on Windows

Extract the entire ZIP. In File Explorer open the ANSA_053 folder containing regression.py. Click the address bar, type powershell and press Enter. Run one command at a time.

~~~powershell
py --version
gcc --version
Test-Path .\hexa\selection.json
~~~

Use Python 3.9 or newer and a desktop C11 compiler on PATH. If GCC is absent, check clang --version instead. Either compiler works with run.py. Python dependencies are all in the standard library. Test-Path should return True.

~~~powershell
py regression.py
py run.py hexa samples.csv
py loop.py hexa
~~~

- regression.py generates a fresh temporary build from the bundled selection, checks the simulation report and replays the six inputs. Look for the final line beginning **PASS Hexa H replay**. Temporary results are discarded.
- run.py compiles the bundled hexa C source, prints six data rows and writes hexa/outputs.csv. Inputs are fixed, so changes to a motor output cannot alter the next sensor reading.
- loop.py runs a separate closed-loop roll demonstration and writes hexa/loop.csv. Its simplified model feeds simulated motion back into the controller. It does not read samples.csv.

Both CSVs are included for review. Repeating the commands replaces those CSVs. Close them in Excel first. No other installation is needed to read the included reports.

## 2. Check the results

Show a compact table in PowerShell, then open the plots' source data.

~~~powershell
Import-Csv .\hexa\outputs.csv | Format-Table us,active,fault,limited,M1_us,M4_us
Invoke-Item .\hexa\loop.csv
Get-Content .\hexa\review.txt
Get-Content .\hexa\tuning.json
~~~

### Replay reference

| Time in microseconds | Active | Fault | Limited | M1–M3 pulse, µs | M4–M6 pulse, µs |
|---:|---:|---:|---:|---:|---:|
| 0 | 0 | 0 | 0 | 1000 | 1000 |
| 5000 | 1 | 0 | 0 | 1000 | 1000 |
| 10000 | 1 | 0 | 0 | 1400 | 1400 |
| 15000 | 1 | 0 | 0 | 1174 | 1626 |
| 20000 | 1 | 0 | 0 | 1203 | 1597 |
| 25000 | 0 | 4 | 0 | 1000 | 1000 |

These numbers refer to the bundled hexa build and samples.csv only. The last input has link = 0, so fault 4 and active 0 are expected. All six limited flags should be zero. A value of 1 means a command reached a software limit. M1_u is the normalized command, M1_us is simulated pulse width, and M1_rpm and M1_N are estimates from assumed curves.

### Roll response

In Excel, insert an XY scatter chart with lines. Use us as the horizontal axis and add roll_rad and requested_roll_rad as two series. Divide us by 1,000,000 for seconds if desired. The command rises to 0.1 rad at 0.010 s and returns to zero at 2 s.

The bundled 802-row trace peaks at 0.109261 rad at 1.530 s. Overshoot = (0.109261 − 0.1) / 0.1 × 100 = **9.261%**. At 4.005 s the angle is −0.00472298 rad and rate is 0.0111198 rad/s. This trace ends with residual motion. The regression does not test overshoot or settling time. The output does not demonstrate physical stability.

### Optimisation report

In tuning.json, check status, failed_indices and the limited lists. The bundled case reports SIMULATION PASS, an empty failed_indices list, and zero limiting in six training and four evaluation scenarios. Evaluation loss fell from 0.228738 to 0.161477, about 29.41% relative to the fixed baseline. Loss combines several penalties. It is not a percentage of real flight improvement. Two evaluation cases influenced development, so the four cases are not a fully independent test set.

## 3. Run the broader checks

~~~powershell
py verify.py
py check.py
py sweep.py
~~~

| Script | What to look for | Boundary |
|---|---|---|
| verify.py | PASS 8 board exports and host replays | Board labels and input checks on the computer, no board builds |
| check.py | PASS 18 builds and replays, 6 rejected configurations | Nine layouts × two sensor paths with baseline test parameters |
| sweep.py | 18 SIMULATION PASS lines, each ending in [0, 0, 0, 0] | Reruns the optimiser. Read each line for REVIEW REQUIRED |
| regression.py | PASS Hexa H replay | Includes nine single-gain and 36 paired perturbations |

Compare with validation.txt and sweep.txt. If a test fails, keep the complete terminal output and selection.json. Confirm the files are from the same release before comparing numbers. The scripts use assertions, so run without Python's -O flag.

## 4. Generate another desktop build

Run py launch.py and leave PowerShell open. Use the printed local URL if the browser does not open. Complete the component selections. For a runnable replay choose Manual / angle, Angle, Manual throttle, Desktop replay gate and Debug. Enter a fresh folder name. Review the selections and export. Ctrl+C closes the server.

Alternatively, reproduce the supplied selection from PowerShell.

~~~powershell
py studio.py --profile .\hexa\selection.json --out review_build
Get-Content .\review_build\review.txt
py run.py review_build samples.csv
py loop.py review_build
~~~

Use a new folder name on each export. PLAN ONLY records selections without runnable C code. REVIEW REQUIRED means the optimisation checks did not pass. Investigate before claiming success. Missing Python files usually indicate the wrong working directory. A locked CSV usually means Excel still has it open.

## 5. Code and evidence

- studio.py validates choices, engine.py creates the C configuration, and autotune.py evaluates candidates using sim/score.c. See START.md for the scoring procedure and relationship to papers [10] and [17] in the ANSA v0.5 Literature Analysis.
- Core/Control_stack contains the C templates. hexa/Core/Control_stack contains the generated example. sim/replay.c reads CSV inputs. sim/loop.c is the separate roll model.
- The simulated response uses the same mixing information as the controller. It cannot independently detect an incorrect motor layout. Real inertia, thrust curves, coaxial interference, vibration, and processor deadlines are unverified. New board selections do not implement drivers.
- The next review should establish independent response criteria and compare against a separate model. Record peak error, overshoot, settling time and saturation separately from the aggregate score.
