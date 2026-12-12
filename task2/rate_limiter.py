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
