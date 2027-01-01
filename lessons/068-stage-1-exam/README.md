# 068 [WORK] Stage 1 exam: from an empty file
Part: Stage 1 exit
Where: WORK (SQL part on SQL Server with temporary tables, Python part on your computer)
Time: 4 blocks of 33:33 (an estimate, not timed with students)

## Goal
Show that you can do a new task alone. You start from empty files. You use no AI tool, no lesson and no note.
Then you explain your work to a person and change it while that person watches.

A second person must be your assessor. Without an assessor you can practise, but stage 1 stays open.

## Look first
Read the parts of the exam. The tasks themselves stay with the assessor until the day.

| Part | You make | Passes when |
|---|---|---|
| A. SQL | `exam.sql` with three results | The SQL Server check prints PASS for all three |
| B. Python | `solution.py` with one function | The hidden check gives the expected file |
| C. Tests and Git | `test_solution.py` and two commits | The tests pass and find a planted bug |
| D. Find the fault | `review.txt` | You name the fault and correct it |
| Oral | Your explanation and one live change | No rubric score is 0 and the total is 10 or more of 15 |

You can read error messages. This is a skill that you need at work.

## Build
Do the exam in this order. Do not open the `teacher` folder.

### Step 1: Say that you are ready
New idea: a short self-test shows if you are ready. It is not the exam.

1. Take the last problem of three old lessons. Solve each one in an empty file.
2. If one takes more than 33 minutes, do that lesson again first.
3. Ask a person to be your assessor. Agree a date.

You must see three problems that you solved without help.

### Step 2: Take the exam
New idea: the assessor gives you a folder with `task.md`, the setup script and a data file.

1. Make a new folder outside this repository.
2. Follow `task.md`. Take a break between the blocks.
3. Give the folder to your assessor.

You must see your files in the folder: `exam.sql`, `solution.py`, `test_solution.py` and `review.txt`.

### Step 3: Do the oral and record the result
New idea: the record holds the result that your assessor gives you.

1. Explain your work. Make the live change.
2. Fill the table in `work.md` with your assessor.
3. Type the release code that the assessor gives you.

You must see PASSED from the checker. If you do not pass, your assessor names the lessons to do again.

## Explain it back
In `work.md`, write what was hard and what you do next. Use your own words.

## Check
Type `python go.py check 068`. The checker reads only your record in `work.md`.
It cannot know who wrote the exam files. The assessor and the oral are the evidence. The record is not a certificate.
