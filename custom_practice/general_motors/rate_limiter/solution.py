"""
Q009 — RateLimiter（General Motors custom practice）

这是什么题？
给每个 client 限流：同一个 client 在 window_seconds 秒内最多放行
max_requests 次，超出的请求返回 False；窗口过去后恢复放行；
不同 client 各算各的。

    limiter = RateLimiter(max_requests=3, window_seconds=10)
    limiter.allow_request("client_A")  # True  (1st request)
    limiter.allow_request("client_A")  # True  (2nd request)
    limiter.allow_request("client_A")  # True  (3rd request)
    limiter.allow_request("client_A")  # False (4th request within 10s)
    limiter.allow_request("client_B")  # True  (different client)

来源：GM senior software developer Codility OA 的 Task 2（文件名
rate_limiter.py），一亩三分地匿名亲历，2026-08-22 发布，结果 WaitList：
https://www.1point3acres.com/bbs/thread-1187010-1-1.html
本地题单：相邻 career-docs 仓库的
context/Interview/general-motors/gm-protocol-operations-trust-panel-interview-prep-2026-11-19.md
锚点 q009；来源记录 S-W3-003。没有对应的 LeetCode 原题；
同族练习是 LC359 Logger Rate Limiter 和 LC362 Design Hit Counter。

原题明确给出的要求：
1. 实现 RateLimiter(max_requests, window_seconds) 和 allow_request(client_id)。
2. 限额内放行，超额拒绝；窗口过期后重新放行；client 之间独立。
3. max_requests >= 1、window_seconds > 0，否则抛 ValueError。

练习合同（原题没说，这里自己定下来）：
4. 滑动窗口：时刻 t 的放行记录在 now - t < window_seconds 时仍然有效。
   所以 t=0 的请求到 t=10 正好过期，t=10 的新请求可以放行。
5. 被拒绝的请求不占名额，只记录放行的请求时刻。
6. clock 默认是 time.monotonic，可以注入假时钟做测试。原题签名不变。
7. 用一把锁保证多线程调用时结果正确。
8. cleanup() 是追问用的内存清理，原题没有要求。
Codility OA 没人可问，所以把 4 和 5 写成代码注释交上去。

为什么用 dict + deque（sliding window log）？
dict[client_id] 是这个 client 最近放行的时刻队列，最老的在左边。
每次请求先从左边弹出所有过期时刻，剩下的就是窗口内的放行次数。
次数 < max_requests 就放行并把 now 加到右边，否则拒绝。
时刻按放行顺序进队，所以队列有序，过期的一定在最左边，
看到第一个没过期的就可以停。

不变量：每次 allow_request 返回后，每个 client 的队列里
只有窗口内的放行时刻（对这个 client 刚算过的那一刻而言），
而且长度 <= max_requests。

为什么不用固定窗口？
固定窗口只存 (窗口起点, 计数)，O(1) 空间，但边界会突发：
max=3, window=10 时，t=9 放行 3 次，t=10 新窗口又放行 3 次，
1 秒内放了 6 次。滑动窗口在 t=10 会拒绝（见 main 里的检查）。
如果面试官接受这种突发，固定窗口更省内存，可以说出这个取舍。
Token bucket 也是 O(1) 空间，允许短时突发、平均速率受控，
但它的语义是“速率”，不是“任意 10 秒内最多 3 次”。

关键坑：读时钟必须在锁里面
如果线程 A 先读到 now=5，线程 B 读到 now=6 并先进队，
A 再把 5 追加到 6 后面，队列就乱序了，popleft 的停止条件不再成立。
在锁里读时钟，同一个 client 的进队时刻就是非递减的。

复杂度：C 是 client 数，k 是这次弹出的过期时刻数。
allow_request 是 O(1 + k)，k <= max_requests；每个时刻最多进队、出队一次，
所以摊还 O(1)。哈希操作按平均 O(1) 计算。
空间 O(C * max_requests)：每个 client 最多存 max_requests 个时刻。
cleanup() 是 O(C)。

追问：
- 内存：不再访问的 client 永远留在 dict 里。cleanup() 删除最新放行
  已经过期的 client；可以定期调用，或每 N 次请求调用一次。
- 并发：一把锁最简单。热点多时可以按 client_id 分段加锁。
- 分布式：多台机器要共享计数，放到 Redis。滑动窗口用 sorted set：
  ZREMRANGEBYSCORE 删过期、ZCARD 计数、ZADD 记录，用 Lua 脚本保证原子；
  固定窗口用 INCR + EXPIRE。还要说 Redis 不可用时是放行还是拒绝。
- 时钟：用 monotonic，不用 time.time()，避免系统时间被调回去。

Say aloud:
"Each client has a deque of allowed timestamps. On every request I drop
timestamps older than the window, then allow only if fewer than
max_requests remain. Each timestamp is added and removed once, so it is
amortized O(1), and memory is bounded by max_requests per client."

下面是参考实现。检查是自己设计的用例，不是 Codility 的隐藏测试。
"""

import threading
import time
from collections import deque


class RateLimiter:
    def __init__(self, max_requests: int, window_seconds: float, clock=time.monotonic):
        if max_requests < 1:
            raise ValueError("max_requests must be >= 1")
        if window_seconds <= 0:
            raise ValueError("window_seconds must be > 0")
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.clock = clock
        # client_id -> deque of allowed request times, oldest on the left.
        # Assumption: sliding window; denied requests are not recorded.
        self.requests = {}
        self.lock = threading.Lock()

    def allow_request(self, client_id: str) -> bool:
        with self.lock:
            # Read the clock inside the lock so each deque stays sorted.
            now = self.clock()
            if client_id not in self.requests:
                self.requests[client_id] = deque()
            timestamps = self.requests[client_id]

            # A timestamp t is still inside the window while now - t < window_seconds.
            while timestamps and now - timestamps[0] >= self.window_seconds:
                timestamps.popleft()

            if len(timestamps) >= self.max_requests:
                return False
            timestamps.append(now)
            return True

    def cleanup(self) -> int:
        """Follow-up: remove clients whose newest allowed request has expired."""
        with self.lock:
            now = self.clock()
            idle_clients = []
            for client_id in self.requests:
                # Every stored deque is non-empty: a new client is always allowed once.
                newest = self.requests[client_id][-1]
                if now - newest >= self.window_seconds:
                    idle_clients.append(client_id)
            for client_id in idle_clients:
                del self.requests[client_id]
            return len(idle_clients)


class FakeClock:
    def __init__(self):
        self.now = 0

    def __call__(self):
        return self.now


def main():
    # The example from the prompt.
    clock = FakeClock()
    limiter = RateLimiter(max_requests=3, window_seconds=10, clock=clock)
    assert limiter.allow_request("client_A") is True
    assert limiter.allow_request("client_A") is True
    assert limiter.allow_request("client_A") is True
    assert limiter.allow_request("client_A") is False
    assert limiter.allow_request("client_B") is True
    print("Prompt example passed")

    # Just before and exactly at expiration.
    clock.now = 9
    assert limiter.allow_request("client_A") is False
    clock.now = 10
    assert limiter.allow_request("client_A") is True
    print("t=10: the t=0 requests expired, client_A allowed again")

    # Sliding window: requests at 0, 4, 8 expire one at a time.
    clock = FakeClock()
    limiter = RateLimiter(3, 10, clock=clock)
    for t in (0, 4, 8):
        clock.now = t
        assert limiter.allow_request("a") is True
    clock.now = 9
    assert limiter.allow_request("a") is False
    clock.now = 10
    assert limiter.allow_request("a") is True
    clock.now = 13
    assert limiter.allow_request("a") is False
    clock.now = 14
    assert limiter.allow_request("a") is True

    # Denied requests do not use up the quota.
    clock = FakeClock()
    limiter = RateLimiter(3, 10, clock=clock)
    for t in (0, 1, 2):
        clock.now = t
        assert limiter.allow_request("a") is True
    for t in (3, 5, 9):
        clock.now = t
        assert limiter.allow_request("a") is False
    clock.now = 10
    assert limiter.allow_request("a") is True

    # No boundary burst: a fixed window starting at 0 would allow t=10.
    clock = FakeClock()
    limiter = RateLimiter(3, 10, clock=clock)
    clock.now = 9
    for i in range(3):
        assert limiter.allow_request("a") is True
    clock.now = 10
    assert limiter.allow_request("a") is False
    clock.now = 19
    assert limiter.allow_request("a") is True
    print("Sliding window denies the boundary burst at t=10")

    # max_requests = 1 and a fractional window.
    clock = FakeClock()
    limiter = RateLimiter(1, 0.5, clock=clock)
    assert limiter.allow_request("a") is True
    clock.now = 0.25
    assert limiter.allow_request("a") is False
    clock.now = 0.5
    assert limiter.allow_request("a") is True

    # Clients stay independent after one is throttled.
    clock = FakeClock()
    limiter = RateLimiter(2, 10, clock=clock)
    assert limiter.allow_request("a") is True
    assert limiter.allow_request("a") is True
    assert limiter.allow_request("a") is False
    assert limiter.allow_request("b") is True
    assert limiter.allow_request("b") is True
    assert limiter.allow_request("b") is False

    # Follow-up: cleanup removes only expired clients.
    clock = FakeClock()
    limiter = RateLimiter(3, 10, clock=clock)
    assert limiter.allow_request("a") is True
    clock.now = 5
    assert limiter.allow_request("b") is True
    clock.now = 12
    assert limiter.cleanup() == 1
    assert "a" not in limiter.requests and "b" in limiter.requests
    clock.now = 15
    assert limiter.cleanup() == 1
    assert limiter.requests == {}
    assert limiter.allow_request("a") is True

    # Invalid configuration.
    for max_requests, window_seconds in ((0, 10), (-1, 10), (3, 0), (3, -1)):
        try:
            RateLimiter(max_requests, window_seconds)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid configuration was accepted")

    # Follow-up: concurrent calls on one client never exceed the limit.
    limiter = RateLimiter(50, 60)
    results = []
    results_lock = threading.Lock()

    def worker():
        for i in range(100):
            allowed = limiter.allow_request("shared")
            with results_lock:
                results.append(allowed)

    threads = []
    for i in range(8):
        thread = threading.Thread(target=worker)
        threads.append(thread)
        thread.start()
    for thread in threads:
        thread.join()
    allowed_count = 0
    for allowed in results:
        if allowed:
            allowed_count += 1
    assert len(results) == 800
    assert allowed_count == 50
    print("8 threads x 100 requests: exactly", allowed_count, "allowed")

    print("All 8 scenarios, 4 invalid-config checks and 1 thread check passed.")


if __name__ == "__main__":
    main()
