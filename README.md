# ethum-dev-intern-assessment

ETHUM Dev Intern assessment. Python 3, tests with pytest.
Each task is in its own folder. See `NOTES.md` for how the work was done.

## Setup

```
pip install pytest
```

## Task 1 - Hidden word (`task1/`)

`solution(rules)` takes rules like `"P>E"` (P is right before E) and returns
the hidden word, or `"IMPOSSIBLE"`.

Run the tests:

```
python -m pytest task1
```

Use it yourself:

```
cd task1
python -c "from hidden_word import solution; print(solution(['P>E', 'E>R', 'R>U']))"
```
