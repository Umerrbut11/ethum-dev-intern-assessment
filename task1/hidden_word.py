def solution(rules):
    after = {}   # after["P"] = "E" means P is followed by E
    before = {}  # before["E"] = "P" means E comes right after P

    if not rules:  # no rules means no word
        return "IMPOSSIBLE"

    for rule in rules:
        # a good rule looks like "P>E": 3 characters, a capital letter on each side
        if not isinstance(rule, str) or len(rule) != 3 or rule[1] != ">":
            return "IMPOSSIBLE"
        first, second = rule[0], rule[2]
        if not ("A" <= first <= "Z" and "A" <= second <= "Z") or first == second:
            return "IMPOSSIBLE"

        # a letter can't have two different letters after it (or before it)
        if after.get(first, second) != second or before.get(second, first) != first:
            return "IMPOSSIBLE"
        after[first] = second
        before[second] = first

    letters = set(after) | set(before)  # every letter that appears in a rule

    # the first letter of the word is the only one with nothing before it
    starts = [letter for letter in letters if letter not in before]
    if len(starts) != 1:  # zero starts = a cycle, two or more = separate words
        return "IMPOSSIBLE"

    # walk from the start letter, following "after", to build the word
    word = starts[0]
    while word[-1] in after:
        word += after[word[-1]]

    # if some letters were never reached, they sit in a separate loop
    if len(word) != len(letters):
        return "IMPOSSIBLE"
    return word


if __name__ == "__main__":
    # the examples from the assessment
    examples = [
        ["P>E", "E>R", "R>U"],
        ["I>N", "A>I", "P>A", "S>P"],
        ["U>N", "G>A", "R>Y", "H>U", "N>G", "A>R"],
        ["A>B", "B>A"],
        ["A>B", "A>C"],
        ["A>B", "C>D"],
        ["A>B", "A>B"],
    ]
    for rules in examples:
        print(rules, "->", solution(rules))
