# 065 Git: save your work and undo your mistakes
Part: Working like an engineer
Where: WORK (Git 2.28 or newer, Python 3.9 or newer)
Time: 60 minutes (an estimate, not measured)

## Goal
Save versions of your files with Git. You learn to commit, to ignore secrets, to use a branch, to undo and to solve a conflict.
A team cannot use code that lives in one folder on one computer. Git is the record of what changed and why.

If your work computer does not have Git, do this lesson on your own computer. Do not install software that your employer does not allow.

## Problem card
Your report script worked on Monday. Today it fails, and you changed it many times. Fill the four lines at the top of `work.py` before you start.

1. Understand: what must you get back, and what must stay private?
2. Plan: which commands do you already know? Which one step do you try first?
3. Carry out: run one command, then read what Git says.
4. Look back: run `git log --oneline`. Can you explain each line?

## Look first
Open a black window. Type `git --version`. You must see a line that starts with `git version`.

Give Git your name one time. Use your own name and email address. These go into each commit.

```
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
```

Make a practice folder OUTSIDE the course folder.

```
cd ..
mkdir git-practice
cd git-practice
```

Use your editor to make the file `report.py` in this folder. Give it one line.

```python
print('Attendance report')
```

## Build
Practise each step in `git-practice`. Then write the commands that worked into `work.py`.
A repository is a folder that Git records. A commit is one saved version with a message.

### Step 1: Your first commit
New idea: Git records a file in two moves. `git add` puts the file in the staging area. `git commit` saves the staging area.

1. Type `git init -b main`. You must see `Initialized empty Git repository`.
2. Type `git status`. You must see `report.py` under `Untracked files`.
3. Type `git add report.py`. Then type `git commit -m "Add report"`. You must see `1 file changed, 1 insertion(+)`.
4. Type `git log --oneline`. You must see one line that ends with `Add report`.
5. In `work.py`, write `step1_commands()`. It returns your three commands as a list of texts.

### Step 2: Keep secrets out
New idea: the file `.gitignore` lists the files that Git must not record. A password or a patient file in a commit stays in the history.

1. Make `secrets.env` with the line `PASSWORD=not-a-real-password`.
2. Make the folder `data` with the file `patients.csv`. Write invented data only.
3. Make `notes.txt` with the line `Run the report on Monday.`.
4. Type `git status --short`. You must see `data/`, `notes.txt` and `secrets.env` after `??`.
5. Make the file `.gitignore`. Write one line for the secrets file and one line for the data folder.
6. Type `git status --short`. You must see only `.gitignore` and `notes.txt`.
7. Commit the two files.
8. In `work.py`, write `IGNORE_TEXT` and `step2_commands()`. The list does not need to make the files.

### Step 3: Work on a branch
New idea: a branch is a separate line of commits. You change the branch, and `main` stays safe until you merge.

1. Change the line in `report.py` to `print('Daily attendance report')`.
2. Type `git diff`. You must see the old line after `-` and the new line after `+`. Type `q` if the screen waits.
3. Type `git switch -c fix-title`. You must see `Switched to a new branch 'fix-title'`.
4. Commit `report.py`.
5. Type `git switch main`. Open `report.py`. You must see the OLD title.
6. Type `git merge fix-title`. You must see `Fast-forward`. Open the file again. You must see the new title.
7. In `work.py`, write `step3_commands()`.

### Step 4: Undo
New idea: you undo in two ways. `git restore` removes a change that you did not commit. `git revert` makes a new commit that removes an old commit.

1. Break `report.py`: delete the last `)`. Save and commit with the message `Break the report`.
2. Change `notes.txt` to `asdfasdf`. Do not commit it.
3. Type `git restore notes.txt`. Open the file. You must see the Monday line again.
4. Type `git revert --no-edit HEAD`. The word `HEAD` means the newest commit.
5. Type `git log --oneline`. The top line must show a short code and then `Revert "Break the report"`.
6. In `work.py`, write `step4_commands()`. The checker makes the broken commit and the bad change for you.

`git restore` deletes your change for good. Read `git diff` before you use it.

### Step 5: Solve a conflict
New idea: a conflict occurs when two branches change the same line. Git stops, and you choose the final text.

1. Type `git switch -c by-site`. Change the title to `Daily attendance report by site`. Commit.
2. Type `git switch main`. Change the title to `Daily attendance report 2026`. Commit.
3. Type `git merge by-site`. You must see `CONFLICT (content): Merge conflict in report.py`.
4. Open `report.py`. You must see the lines `<<<<<<< HEAD`, `=======` and `>>>>>>> by-site`.
5. Replace all five lines with ONE line that keeps both changes. Save.
6. Type `git add report.py`. Then type `git commit --no-edit`.
7. In `work.py`, write `RESOLVED_TEXT` and `step5_commands()`. The first command is the merge.

### After the lesson: your one project on GitHub
This part has no check. Make one repository for your course project, and commit after each lesson.
Start with a private repository. Before you make it public, read every file and the history.
Never put work data, patient data or passwords in it.
If a real password reaches a commit, change the password at once.

## Explain it back
At the bottom of `work.py`, write 3 to 5 sentences after `# EXPLAIN:`. Answer these three questions. Write at least 40 words.

1. What is the difference between `git add` and `git commit`?
2. Why is it not enough to delete a committed password file?
3. When do you use `git revert`?

## Check
Type `python go.py check` in the course folder. The checker runs your commands in an empty folder of its own.
