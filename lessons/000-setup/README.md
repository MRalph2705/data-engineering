# 000 [WORK] Setup: your first green tick
Part: Setup
Where: WORK (no administrator rights, temporary tables only)
Time: 30 minutes

## Goal
Make your computer ready. See one green tick. Learn what a setup error looks like, so that it does not stop you.

A green tick here means the word PASSED in the black window.

## Look first
The black window is a program where you type commands. On Windows it is Command Prompt.

You need three things.

| Thing | What it does |
|---|---|
| Python | Runs the checks and your Python code |
| The course folder | Holds every lesson |
| SSMS and a SQL Server that you are allowed to use | Runs your SQL |

Do not install software that your employer does not allow. Ask your IT team if a step is blocked.
Never put real patient or customer data in this folder.

Get the course folder.

1. Download the course as a ZIP file.
2. Right-click the ZIP file and choose Extract All.
3. Open the new folder in File Explorer. You must see `go.py` and the folder `lessons`.
4. Click the address bar, type `cmd` and press Enter. A black window opens in this folder.

Get Python. The Python install manager is in the Microsoft Store and on python.org/downloads.
Source: https://docs.python.org/3/using/windows.html (read on 2027-01-01).

1. Install the Python install manager for your own user only.
2. Type `py --version` in the black window.
3. If no version shows, type `py install 3.13` and then `py --version` again.

You must see a line that starts with `Python 3.`. This course was tested on Python 3.13 on Linux, not on Windows.

On a Mac or on Linux, type `python3` where this course says `py`.

## Build

### Step 1: Ask the doctor
New idea: a program can test your setup and tell you what is missing.

1. Type `py lessons\000-setup\doctor.py` and press Enter.
2. Read each line. `OK` is good. `MISSING` tells you what to do.
3. Type `py -m pip install -r requirements.txt` and press Enter.
4. Run the doctor again.

You must see the last line `All OK. Go to Step 2.`

| You see | It means | What to do |
|---|---|---|
| `'py' is not recognized` | Windows cannot find Python | Close the black window, open a new one, try again |
| `can't open file` | The black window is in the wrong folder | Open it from the folder that holds `go.py` |
| `No module named 'pytest'` | The packages are not installed | Run the pip command above |
| `ProxyError` or `SSL` in red | Your network blocks the download | Ask IT, or use Codespaces (see the main README) |

### Step 2: Your first line of code
New idea: you change one line, save the file and run the check.

1. Open `lessons\000-setup\work.py` in Notepad or VS Code.
2. Find the function `first_tick`. Delete its line that starts with `raise`.
3. Type `    return "ready"` in the same place. Start with 4 spaces.
4. Press Ctrl+S to save. The check reads the saved file, not the screen.
5. Type `py go.py check 000` and press Enter.

You must see a message that names `SSMS_LINE`. That message means Step 2 is correct.
If you see `NOT WRITTEN YET: first_tick`, you did not save the file.

### Step 3: Prove that SQL Server works
New idea: only SQL Server can say that your SQL works. This course never trusts a copy of it.

1. Open SSMS and connect to a server that you are allowed to use.
2. Press Ctrl+N for a new query window.
3. Open `lessons\000-setup\selftest.sql` and press F5.
4. Copy the text in the column `CopyThisLine`.
5. Paste it between the quotes after `SSMS_LINE =` in `work.py`. Save.

You must see a line that starts with `PASS setup`.
The script makes one temporary table, named `#Setup`. It needs no administrator rights.

If you have no SQL Server yet, write `LATER` between the quotes. You can then continue.
Run this step when you have SQL Server. SQL lessons stay "practice only" until then.

### Step 4: The four-line card
New idea: before and after a problem, you write four short lines. You use this card in the whole course.

| Line | Question |
|---|---|
| UNDERSTAND | What must come out? |
| PLAN | Which small steps get there? |
| CARRY OUT | What happened when you did the steps? |
| LOOK BACK | How do you know it is right, and what will you reuse? |

1. Fill the four lines of the card in `work.py`. Write at least 4 words on each line.
2. Save, then type `py go.py check 000`.

You must see `PASSED: 000 [WORK] Setup: your first green tick`.

## Explain it back
After `# EXPLAIN:` in `work.py`, write one or two sentences. Why does the check need a saved file?

## Check
Type `py go.py check 000` from the folder that holds `go.py`.
Then type `py go.py` to see your next lesson.
