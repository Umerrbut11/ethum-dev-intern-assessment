from collections import deque


def rejected_per_client(requests, N, W):
    accepted = {}  # accepted[client] = deque of that client's ACCEPTED timestamps in the window
    result = []   # indices of rejected requests

    for i, (client, t) in enumerate(requests):
        if client not in accepted:
            accepted[client] = deque()
        times = accepted[client]

        # drop accepted requests that are now outside the window (t - W, t]
        while times and times[0] <= t - W:
            times.popleft()

        if len(times) < N:  # room left in the window: accept and remember it
            times.append(t)
        else:               # window is full: reject (and don't remember it)
            result.append(i)

    return result


def rejected(timestamps, N, W):
    # one client is the same as many clients that all have the same id
    return rejected_per_client([(None, t) for t in timestamps], N, W)


if __name__ == "__main__":
    # the examples from the assessment
    print("rejected([1,1,1,2,3,4,5,6], N=3, W=3) ->", rejected([1, 1, 1, 2, 3, 4, 5, 6], 3, 3))
    print("rejected([10,11,12,13,14,20], N=2, W=5) ->", rejected([10, 11, 12, 13, 14, 20], 2, 5))
    requests = [("a", 1), ("b", 1), ("a", 2), ("a", 3), ("b", 3), ("a", 7)]
    print("rejected_per_client(", requests, ", N=2, W=5) ->", rejected_per_client(requests, 2, 5))
