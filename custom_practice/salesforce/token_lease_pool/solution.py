"""
Q269 — 有限 Token 租借池（Salesforce custom practice）

这是什么题？
把 token 想成停车位：总数固定，借出就占用，提前归还或一小时到期后
才能借给别人。实现 requestTokens(userId, n)、releaseTokens(userId)
和后台到期回收。这里用显式 now 和 expire(now) 模拟时间与后台调用。

来源是社区报告，不是逐字原题，也不是 LeetCode 269：
https://www.reddit.com/r/SalesforceDeveloper/comments/1tl8isw/salesforce_smts_staff_backend_full_4round_loop/
本地题单：相邻 career-docs 仓库的
context/Interview/salesforce/salesforce-smts-onsite-interview-prep-2026-10-26.md
锚点 q269。未找到精确 LC；LC1797 只覆盖相关的认证 token 到期管理。

练习合同（补齐原报告未披露的细节）：
1. capacity 是非负整数，初始 available == capacity；userId 是非空字符串。
2. requestTokens(userId, n, now) 整笔批准返回 True，否则 False。
   每人最多一笔有效租借；重复申请拒绝，不加量、不续期；不足时整笔拒绝。
3. 成功租借的有效区间是 [now, now + 3600)，到期时刻先回收再处理操作。
4. releaseTokens(userId, now) 释放整笔租借并返回数量；无有效租借返回 0。
   expire(now) 返回这次实际到期回收的数量。重复释放不重复归还。
5. now 是非负整数且不递减，允许同一秒多次调用；n 是正整数。
   n <= 0 或负容量抛出 ValueError；超出容量的正数请求返回 False。
6. 这是单线程练习，不启动真实后台线程。直接运行本文件即可看例子和检查。

为什么用字典 + min-heap？
字典 active[userId] = (数量, 租借ID)，回答“这个用户现在持有什么”。
堆保存 (到期时间, 租借ID, userId)，回答“下一笔何时到期”。
每次操作先弹出所有 deadline <= now 的事件；堆顶未到期即可停止。
相比每次扫描所有用户，不需要反复检查那些仍在未来的截止时间。
不变量：每个操作返回后，可用数量 + 所有有效租借数量 == capacity。

关键反例：旧事件误伤新租借
t=0 Alice 借 3（ID=1，3600 到期）；t=10 提前释放；
t=20 又借 4（ID=2，3620 到期）。到 3600 时，堆里旧事件仍会弹出。
仅检查 Alice 是否在字典里会错误释放第二笔！必须比较租借 ID。
旧事件 ID=1，而当前 ID=2，因此跳过；到 3620 才归还第二笔。
这叫 lazy invalidation：提前释放只更新字典和容量，旧堆事件以后再丢弃。
字典是当前事实，堆是待处理事件；两者不能混为一谈。

正确性：批准把 n 从可用量转入租借；释放或有效到期反向转移一次。
删除字典记录和核对租借 ID 阻止重复归还，因此守恒式始终成立。
清理使用 while 和 <=，保证所有已到期租借都在本次决定之前回收。

复杂度：H 是堆中事件数（含失效事件），A 是有效租借数，k 是本次弹出数。
成功申请 O(1 + (k+1) log(H+1))，释放/到期 O(1 + k log(H+1))。
哈希操作按平均 O(1) 计算。不能把一次大量到期的清理成本藏起来。
每笔租借至多入堆、出堆一次；M 次操作总时间 O(M log(M+1))。
空间 O(A+H)：提前释放的旧事件还在堆里，H 可能远大于 A。

已报追问：
- 并发：同一把锁保护清理、检查、扣减与字典/堆更新；只原子减计数不够。
  普通锁下应抽出私有清理函数，避免公开方法嵌套获取同一把非重入锁。
- 后台：按最近到期时刻唤醒；前台仍先清理，以容忍 worker 晚醒。
  持锁后读一次单调时钟，把本次清理与决定按这个逻辑时刻串行执行。
- 部分批准：改为返回 min(n, available)，但已有租借如何处理仍需约定。
- 多次申请：若每笔从各自申请时刻计时，必须保留各笔独立租借，不能统一延期。
- 固定 TTL 且时间不递减时，deque 也成立，入队和出队摊还 O(1)。
  这里用 heap 覆盖来源明确披露的追问；不同 TTL 时也能按到期时间排序。

Say aloud:
"The map tracks active leases, and the heap tracks expiration events.
I use a unique lease ID so an old event cannot release a newer lease."

下面是带讲解的参考实现。检查是自行设计的用例，不是官方或隐藏测试。
"""

import heapq


class TokenPool:
    def __init__(self, capacity: int):
        if capacity < 0:
            raise ValueError("capacity must be nonnegative")
        self.capacity = capacity
        # Free tokens; available + the amounts in active always equals capacity.
        self.available = capacity
        # Hash map: userId -> (token count, lease ID), e.g. {"alice": (3, 1)}.
        # This is the source of truth for leases; lookup/removal averages O(1).
        self.active = {}
        # Min-heap stored in a list: (deadline, lease ID, userId).
        # Only index 0 is guaranteed smallest; the whole list is not sorted.
        # Tuples compare deadline first, then lease ID to break deadline ties.
        self.expirations = []
        # A fresh ID distinguishes a user's new lease from their old heap events.
        self.next_lease_id = 0

    def requestTokens(self, userId: str, n: int, now: int) -> bool:
        if n <= 0:
            raise ValueError("n must be positive")
        self.expire(now)
        if userId in self.active:
            return False
        if n > self.available:
            return False

        self.next_lease_id += 1
        lease_id = self.next_lease_id
        self.active[userId] = (n, lease_id)
        self.available -= n
        # The map answers "who holds tokens?"; the heap answers "who expires next?".
        heapq.heappush(self.expirations, (now + 3600, lease_id, userId))
        return True

    def releaseTokens(self, userId: str, now: int) -> int:
        self.expire(now)
        lease = self.active.pop(userId, None)
        if lease is None:
            return 0
        n, lease_id = lease
        self.available += n
        # Leave its heap event in place; expire() will discard it later (lazy deletion).
        return n

    def expire(self, now: int) -> int:
        reclaimed = 0
        # Once the earliest deadline is in the future, no remaining event is due.
        while self.expirations and self.expirations[0][0] <= now:
            deadline, lease_id, userId = heapq.heappop(self.expirations)
            current = self.active.get(userId)
            # No map entry means already released; a different ID means re-borrowed.
            if current is None or current[1] != lease_id:
                continue
            n, current_id = self.active.pop(userId)
            self.available += n
            reclaimed += n
        return reclaimed


def main():
    # Grant, deny, release, and reuse.
    pool = TokenPool(5)
    assert pool.requestTokens("alice", 3, 0) is True
    print("Alice borrows 3; available:", pool.available)
    assert pool.requestTokens("bob", 3, 1) is False
    assert pool.requestTokens("bob", 2, 2) is True
    assert pool.available == 0
    assert pool.releaseTokens("alice", 3) == 3
    assert pool.requestTokens("carol", 3, 4) is True
    assert pool.available == 0

    # Just before and exactly at expiration; repeat cleanup.
    pool = TokenPool(2)
    assert pool.requestTokens("alice", 2, 10) is True
    assert pool.expire(3609) == 0 and pool.available == 0
    assert pool.expire(3610) == 2 and pool.available == 2
    assert pool.expire(3610) == 0 and pool.available == 2

    # A request reclaims tokens even without a prior background tick.
    pool = TokenPool(2)
    assert pool.requestTokens("alice", 2, 0) is True
    assert pool.requestTokens("bob", 2, 3600) is True
    assert pool.available == 0

    # Duplicate requests do not increase or renew a lease.
    pool = TokenPool(5)
    assert pool.requestTokens("alice", 2, 0) is True
    assert pool.requestTokens("alice", 1, 100) is False
    assert pool.available == 3
    assert pool.expire(3600) == 2 and pool.available == 5

    # Repeated release and an old event cannot return tokens twice.
    pool = TokenPool(3)
    assert pool.requestTokens("alice", 3, 0) is True
    assert pool.releaseTokens("alice", 1) == 3
    assert pool.releaseTokens("alice", 2) == 0
    assert pool.expire(3600) == 0 and pool.available == 3

    # The old event must not release Alice's newer lease.
    pool = TokenPool(5)
    assert pool.requestTokens("alice", 3, 0) is True
    assert pool.releaseTokens("alice", 10) == 3
    assert pool.requestTokens("alice", 4, 20) is True
    assert pool.expire(3600) == 0 and pool.available == 1
    assert pool.requestTokens("bob", 2, 3600) is False
    print("Old Alice event skipped; available:", pool.available)
    assert pool.expire(3620) == 4 and pool.available == 5

    # Release and re-borrow at the same timestamp still use distinct IDs.
    pool = TokenPool(2)
    assert pool.requestTokens("alice", 1, 0) is True
    assert pool.releaseTokens("alice", 0) == 1
    assert pool.requestTokens("alice", 2, 0) is True
    assert pool.expire(3600) == 2 and pool.available == 2

    # Several leases expire together.
    pool = TokenPool(6)
    assert pool.requestTokens("alice", 1, 0) is True
    assert pool.requestTokens("bob", 2, 0) is True
    assert pool.requestTokens("carol", 3, 0) is True
    assert pool.expire(3600) == 6 and pool.available == 6

    # Expiration happens before a release at that timestamp.
    pool = TokenPool(1)
    assert pool.requestTokens("alice", 1, 0) is True
    assert pool.releaseTokens("alice", 3600) == 0 and pool.available == 1

    # Unknown users and an empty pool.
    pool = TokenPool(2)
    assert pool.releaseTokens("nobody", 0) == 0
    assert pool.expire(5000) == 0 and pool.available == 2

    # Zero capacity rejects a positive request.
    pool = TokenPool(0)
    assert pool.requestTokens("alice", 1, 0) is False
    assert pool.releaseTokens("alice", 1) == 0 and pool.available == 0

    # A long idle gap drains both valid and stale events.
    pool = TokenPool(4)
    assert pool.requestTokens("alice", 1, 0) is True
    assert pool.releaseTokens("alice", 1) == 1
    assert pool.requestTokens("bob", 4, 2) is True
    assert pool.expire(100000) == 4 and pool.available == 4
    assert pool.requestTokens("alice", 4, 100000) is True
    assert pool.available == 0

    try:
        TokenPool(-1)
    except ValueError:
        pass
    else:
        raise AssertionError("negative capacity was accepted")

    for n in (0, -1):
        pool = TokenPool(5)
        try:
            pool.requestTokens("alice", n, 0)
        except ValueError:
            assert pool.available == 5 and not pool.active and not pool.expirations
        else:
            raise AssertionError("nonpositive request was accepted")

    print("All 12 scenarios and 3 invalid-input checks passed.")


if __name__ == "__main__":
    main()
