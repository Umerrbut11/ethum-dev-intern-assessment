from hidden_word import solution


# --- examples from the task ---

def test_peru():
    assert solution(["P>E", "E>R", "R>U"]) == "PERU"


def test_spain_rules_out_of_order():
    assert solution(["I>N", "A>I", "P>A", "S>P"]) == "SPAIN"


def test_hungary():
    assert solution(["U>N", "G>A", "R>Y", "H>U", "N>G", "A>R"]) == "HUNGARY"


def test_cycle():
    assert solution(["A>B", "B>A"]) == "IMPOSSIBLE"


def test_two_successors():
    assert solution(["A>B", "A>C"]) == "IMPOSSIBLE"


def test_two_separate_words():
    assert solution(["A>B", "C>D"]) == "IMPOSSIBLE"


def test_duplicate_rules_allowed():
    assert solution(["A>B", "A>B"]) == "AB"


# --- edge cases ---

def test_empty_list():
    assert solution([]) == "IMPOSSIBLE"


def test_two_predecessors():
    assert solution(["A>C", "B>C"]) == "IMPOSSIBLE"


def test_letter_follows_itself():
    assert solution(["A>A"]) == "IMPOSSIBLE"


def test_word_plus_separate_cycle():
    # A>B is a fine word, but C and D form a loop that is not part of it
    assert solution(["A>B", "C>D", "D>C"]) == "IMPOSSIBLE"


def test_malformed_rules():
    assert solution(["AB"]) == "IMPOSSIBLE"
    assert solution(["A-B"]) == "IMPOSSIBLE"
    assert solution(["A>"]) == "IMPOSSIBLE"
    assert solution(["AA>B"]) == "IMPOSSIBLE"
    assert solution(["1>2"]) == "IMPOSSIBLE"
    assert solution(["P>E", 5]) == "IMPOSSIBLE"


def test_all_26_letters_with_many_duplicates():
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    rules = [letters[i] + ">" + letters[i + 1] for i in range(25)]
    rules = rules * 400  # 10,000 rules
    assert solution(rules) == letters
