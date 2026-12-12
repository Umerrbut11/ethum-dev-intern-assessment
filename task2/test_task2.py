from rate_limiter import rejected, rejected_per_client


# --- examples from the task ---

def test_example_one():
    assert rejected([1, 1, 1, 2, 3, 4, 5, 6], 3, 3) == [3, 4]


def test_example_two():
    assert rejected([10, 11, 12, 13, 14, 20], 2, 5) == [2, 3, 4]


def test_per_client_example():
    requests = [("a", 1), ("b", 1), ("a", 2), ("a", 3), ("b", 3), ("a", 7)]
    assert rejected_per_client(requests, 2, 5) == [3]


# --- edge cases ---

def test_empty_list():
    assert rejected([], 3, 3) == []
    assert rejected_per_client([], 3, 3) == []


def test_n_zero_rejects_everything():
    assert rejected([1, 2, 3], 0, 5) == [0, 1, 2]


def test_same_timestamps():
    assert rejected([5, 5, 5, 5], 2, 10) == [2, 3]


def test_window_edge_is_excluded():
    # window is (t - W, t], so a request exactly W seconds ago no longer counts
    assert rejected([0, 3], 1, 3) == []
    # one second less and it still counts
    assert rejected([0, 2], 1, 3) == [1]


def test_rejected_requests_do_not_count():
    # 2 and 3 are rejected; at time 4 the window (1, 4] has no ACCEPTED request,
    # so 4 is accepted (it would be rejected if 2 and 3 counted)
    assert rejected([1, 2, 3, 4], 1, 3) == [1, 2]


def test_clients_do_not_share_limit():
    requests = [("a", 1), ("b", 1), ("c", 1), ("a", 1)]
    assert rejected_per_client(requests, 1, 10) == [3]
