# Data to AI Engineer

One path, done in order. This is stage 1. Later stages are outlines in `stages/` until they are built.
This course makes no promise of a job, of remote work or of an "expert" level.

## Start today (about 15 minutes, an estimate)
1. Get this folder. Without Git, download the ZIP file and extract all of it.
2. Open a black window in the folder that holds `go.py`.
3. Open [lesson 000](lessons/000-setup/README.md) and follow it.

On Windows type `py`. On a Mac or Linux type `python3`.

```
py -m pip install -r requirements.txt
py go.py
```

## The commands
| Type | What you get |
|---|---|
| `py go.py` | Your next lesson |
| `py go.py check` | A check of your work |
| `py go.py check 009` | A check of one lesson |
| `py go.py list` | All lessons and your progress |
| `py go.py ssms 001` | Record your `LESSON PASSED` from SSMS for a SQL lesson |
| `py go.py testout` | Try to skip lessons 001-008 with a test |
| `py go.py answer` | Answers, only in the teacher copy and only after a real attempt |

Run these from the folder that holds `go.py`, not from a lesson folder.

## WORK and HOME
- `[WORK]` lessons use temporary tables and invented data. They need no administrator rights.
- `[HOME]` lessons use your own SQL Server on your own computer. Never use a work server.
- Never put real patient, customer or employer data in this course or in your Git history.

Install only what your employer allows. This course has not been tried on a locked work laptop.

## When is SQL correct?
Only SQL Server decides. The check on your computer uses DuckDB, a different database. It is practice only.
Each SQL lesson has `selftest.sql`. Run it in SSMS. It prints `PASS`, `FAIL` or `NOT RUN`.

## Your day
One block is 33 minutes and 33 seconds. Take a short break after each block.

| Block | What to do |
|---|---|
| 1 | Recall an old lesson, then start the new one |
| 2 | Solve one problem |
| 3 | Look back: check your result and write what you learned |
| 4, if you can | Rebuild an old answer from an empty file |

Plan 3 or 4 blocks. One block still counts. Stop at the end of a step and write where you are.
The timer and the reference tab are in `docs/index.html`. Open it in your browser.

## The four-line card
Write it for each real problem.

```
UNDERSTAND: what must come out?
PLAN:       which small steps?
CARRY OUT:  what happened?
LOOK BACK:  how do you know it is right?
```

## Write from an empty file
After a lesson passes, make a new empty file. Write the main part again without looking.
Do it again a few days later. This is where the skill grows.

## Using an AI tutor
The tutor can explain, ask questions, show an example on other data and review your attempt.
It must not write your answer. The rules are in `CLAUDE.md`.

## Leaving stage 1
Lesson 068 is the stage exam. You solve a task that you have not seen, from an empty file, with no AI.
Then you explain your work aloud to a person.

## If your computer blocks the install: Codespaces
Put your own copy of this course in a private GitHub repository. Click Code, then Codespaces, then create one.
The file `.devcontainer/devcontainer.json` asks for Python 3.13 and installs the packages.
Codespaces has no SQL Server, so SQL still needs SSMS. Check the free limits and your employer's rules first.
Nobody has tried this setup for this course yet.

## For teachers
- The teacher copy is private. It holds `teacher/` with answers, notes and exam material.
- Give students the copy that `py tools/build_student.py` makes. It must hold no answers.
- Never push the teacher copy to a public repository.
- Test every lesson with `py tools/audit.py`.
- A pasted `PASS` line is a self-check, not proof. Use the stage exam and the spoken explanation for a grade.
