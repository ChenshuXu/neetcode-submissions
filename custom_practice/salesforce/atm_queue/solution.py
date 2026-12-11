"""
Q255 — ATM Queue（Salesforce custom practice）

题目：n 个人按编号 1..n 排队，amounts[i] 是第 i+1 个人要取的金额。
每次取 min(k, 剩余金额)，取完离开，没取完回队尾。返回退出的编号顺序。
练习约定：金额及 k 都是正整数，允许空队伍，不修改输入。
原面经没有披露零金额及非法 k 的行为，这里不扩展这些合同。
来源：相邻 career-docs 仓库的
context/Interview/salesforce/salesforce-smts-onsite-interview-prep-2026-10-26.md
中的 Q255；不是 LeetCode 255，精确 LC 对应未确认。

例子：amounts = [7, 2, 6, 3, 8], k = 3
第一轮：2号、4号取完；队伍剩 1号(4)、3号(3)、5号(5)。
第二轮：3号取完；队伍剩 1号(1)、5号(2)。
第三轮：1号、5号依次取完。答案 [2, 4, 3, 1, 5]。
一轮指仍在排队的人各取一次，不是单笔交易。

为什么不逐笔模拟？
deque 可以模拟，但总交易次数 T = sum(ceil(amount / k))。
时间 O(n + T)，空间 O(n)；金额 10**18、k=1 时，循环次数太多。
题目只要退出顺序，所以直接算出每个人第几轮离开。

解法：按（需要的交易次数，原始编号）排序。
金额 a 需要 ceil(a/k) 次交易，用整数算式 (a + k - 1) // k。
例如 k=3 时，1..3 需要一次，4..6 需要两次，7..9 需要三次。
原例对应 (3,1), (1,2), (2,3), (1,4), (3,5)。
排序后 (1,2), (1,4), (2,3), (3,1), (3,5)，取第二项就是答案。

不变量：每轮开始时，仍在队伍里的人保持原始相对顺序。
初始成立；本轮未完成的人按访问顺序回到队尾，完成的人被删去，
所以下一轮仍成立。因此需要 r 次交易的人恰在第 r 轮离开；
同轮离开的人，原始编号更小的先访问、先离开。

反例与边界：
- [6,4,5], k=3：都需要两次，答案 [1,2,3]，不能按金额排序。
- [4,3], k=3：答案 [2,1]；a//k+1 会把整除的金额多算一次。
- 不先做浮点除法，避免大整数丢失精度。
- 返回编号从1开始，不是数组下标；空队伍返回 []。

时间 O(n log n)，空间 O(n)，按通常整数运算为常数时间分析。
若要求每次取款的完整日志，就用 deque 模拟，输出本身已有 T 次事件。
若允许零金额，先问是开始前移除，还是轮到才离开；两种合同顺序不同。

Say aloud:
"Each person needs ceiling of amount divided by k visits. The remaining
people keep their original relative order after every round. I'll sort by
the number of visits, breaking ties by the original position."

直接运行本文件即可查看示例，并运行底部少量自建检查。
"""


def atm_queue(amounts: list[int], k: int) -> list[int]:
    exit_keys = []
    for person_id, amount in enumerate(amounts, start=1):
        rounds = (amount + k - 1) // k
        exit_keys.append((rounds, person_id))

    exit_keys.sort()

    order = []
    for rounds, person_id in exit_keys:
        order.append(person_id)
    return order


if __name__ == "__main__":
    amounts = [7, 2, 6, 3, 8]
    result = atm_queue(amounts, 3)
    print(result)  # [2, 4, 3, 1, 5]
    assert result == [2, 4, 3, 1, 5]
    assert amounts == [7, 2, 6, 3, 8]
    assert atm_queue([6, 4, 5], 3) == [1, 2, 3]
    assert atm_queue([4, 3], 3) == [2, 1]
    assert atm_queue([10**18 + 1, 10**18, 1], 10**18) == [2, 3, 1]
    assert atm_queue([], 3) == []
    print("All inline checks passed.")
