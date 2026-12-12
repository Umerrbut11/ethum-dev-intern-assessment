# Notes

A log of how this assessment was done with an AI assistant (Claude Code):
my prompts, places where I corrected the assistant, and bugs we hit.

## Prompts

### Prompt 1 - setup rules
> We're doing a job assessment for ETHUM (Dev Intern). Rules:
> - Python 3 only. pytest for tests. Task 4 uses FastAPI + SQLite.
> - One folder per task: task1/ to task4/, plus a root README.md explaining how to run each.
> - Work in small steps and make a git commit after each step with a clear message. Never one giant commit.
> - I must understand every line: after each step, explain the code to me in simple English, including time complexity.
> - Keep a file NOTES.md where you log: my prompts, any place I corrected you, and any bug we hit and how we found it.
> - Don't add libraries we don't need. No API keys in the repo.
> Wait for my task description before writing code.

### Prompt 2 - style rules
> IMPORTANT style rules for every task:
> - Keep the code SHORT and SIMPLE, like a student would write. No classes unless really needed, no clever tricks, no extra features.
> - Do only what the assessment asks, nothing more.
> - Use plain variable names and add a short comment on each important line.
> - Prefer one small file per task (plus a test file).
> - After each step, explain the code to me in very simple English.
> Python 3 + pytest. Task 4 uses FastAPI + SQLite. One folder per task (task1/ to task4/), a root README.md, small git commits after each step, and a NOTES.md logging my prompts, corrections and bugs.
> Wait for my task description before writing code.

### Prompt 3 - Task 1
> Task 1 (task1/): Write solution(rules). Each rule is a string like "P>E" meaning letter P is immediately followed by E in a hidden word. Every letter appears exactly once in the word, and every letter appears in at least one rule. Return the hidden word, or "IMPOSSIBLE" if the rules contradict each other or don't describe exactly one word.
> Examples: ["P>E","E>R","R>U"] -> "PERU", ["I>N","A>I","P>A","S>P"] -> "SPAIN", ["U>N","G>A","R>Y","H>U","N>G","A>R"] -> "HUNGARY", ["A>B","B>A"] -> "IMPOSSIBLE" (cycle), ["A>B","A>C"] -> "IMPOSSIBLE" (A has two successors), ["A>B","C>D"] -> "IMPOSSIBLE" (two separate words), ["A>B","A>B"] -> "AB" (duplicates allowed)
> Up to 26 letters, up to 10,000 rules. Must be O(n). Hidden test cases will be run, so handle edge cases (empty list, malformed rule, a letter with two predecessors). Write at least 8 pytest tests. Keep it short and simple. Commit tests and solution separately.

## Corrections

- After Prompt 1, I added stricter style rules (Prompt 2): shorter, student-style code,
  no classes or extras, a comment on each important line.
- After Task 1, the commits had a placeholder author email (`your@email.com`). I gave the
  assistant commands to set my real GitHub noreply email in the repo's git config, rewrite
  the 4 unpushed commits with `git rebase --exec "git commit --amend ..."`, and push.

## Bugs

(none yet)
