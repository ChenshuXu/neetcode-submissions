"""
Q002 — Sound-Track Iterator（Airbnb Backend Engineer 技术电面 custom practice）

这是什么题？
已经有若干 track 类，都继承基类 Sound，各自实现 read(x, buffer)：
把这个 track 剩下数据的前 x 个字符读进 buffer。
    data = "abcde"：read(3) 得 "abc"，再 read(2) 得 "de"。
实现一个 iterator，接收一组 track（可能是不同子类），它自己的
read(x, buffer) 读完一个 track 就接着读下一个。
    tracks = ["a", "bcd", "ef"]
    read(2) -> "ab"，read(1) -> "c"，read(3) -> "def"

来源：一亩三分地 2026-11-16 匿名亲历 "airbnb电面挂经"（Senior SWE，2026-10 面试，
Fail），thread-1197357，是 text justification 那一场之后加面的第二场电面，作者称
"新题"；FastPrep/PracHub 有同一份转载（PracHub 把签名写成 read(x int, s string)）。
作者失分在"花很久理解题目和怎么调用给定的 read"，最后留了一个 bug 没修。
本地题单：相邻 career-docs 仓库
context/Interview/airbnb/airbnb-backend-engineer-profile-community-interview-prep-2026-12-11.md
锚点 q002。LC 没有原题；结构最接近 LC 158 Read N Characters Given read4 II
（多次调用、底层一次读不满也要接着读）。

原题明确给出的要求（原帖签名是 read（x int, s string），例子写成 read(3, '')）：
1. 基类 Sound 有 read(x, s)，把这个 track 的数据读进 buffer s；子类已实现，不用改。
2. iterator 的 read(x, s) 跨 track 连续读，下一次调用接着上次的位置。
原帖没说：给定 read 的返回值是什么（个数、字符串还是没有）；写 buffer 是追加还是
从头覆盖；读不满算不算读完。原帖例子 read(2, '') -> 'ab' 的箭头也可能表示返回字符串。
作者正是卡在"如何调用给定 read function"上。

练习合同（原题没说，这里自己定下来，面试时先问）：
3. Python 没有可变字符串，buffer 用 list。iterator 自己的 read 把字符 append 到调用方
   buffer 末尾，返回这次实际读到的个数；全部读完后返回 0。
4. 不依赖给定 read 的返回值和写法：每次给 track 传一个新的空 list，用 len(temp) 当读到
   的个数，再拷到调用方 buffer。这样 track 是追加写（StringTrack）、从下标 0 覆盖写
   （OverwriteTrack，像 Java char[] / read4）、还是不返回值（VoidTrack）都能用。
5. 子类一次 read 可能比要的少，但还没读完（例如 ChunkedTrack 一次最多给 k 个）。
   所以只有读到 0 个才算这个 track 读完，读得少不算。
6. 绝不向底层多要：每次只要 x - 已读个数。多要的字符已经从 track 里取出来了，
   没地方放就丢了（LC 158 要自建缓冲区，正是因为 read4 总是读 4 个）。
7. x == 0 返回 0，x < 0 抛 ValueError。track 列表里可以有空 track。

开场该问的澄清问题：
- 给定的 read 返回什么？buffer 是追加写还是从头覆盖？怎么知道一个 track 读完了？
- 我的 read 是写进传入的 buffer，还是直接返回字符串？读完以后返回 0 还是抛异常？
- 子类 read 读不满时，是不是一定表示读完了？
- track 列表构造后会变吗？要不要线程安全？

思路：
iterator 只存两样东西：track 列表和当前 track 下标 idx。
每次 read 循环：还差 need = x - total 个，就拿一个空的 temp 向 tracks[idx] 要 need 个；
len(temp) == 0 说明这个 track 空了，idx 前进；否则把 temp 拷进 buffer，total 加上
len(temp)。直到读够 x 个或者所有 track 都用完。track 自己记着读到哪了，
所以 iterator 不用记 track 内部的偏移。

不变量：tracks[:idx] 都已经读空；tracks[idx] 可能还有数据。

为什么用 temp，不把调用方 buffer 直接传给 track？
直接传的前提是 track 追加写并且返回个数。如果 track 从下标 0 覆盖写，第二个 track
会把第一个读到的字符盖掉：tracks "a"、"bcd" 时 read(2) 得到 "b" 而不是 "ab"
（见测试里的 NaiveIterator）。如果 track 不返回值，got 是 None，total += got 直接报错。
代价是每次多拷贝一次。面试官确认"追加写 + 返回个数"后，可以说出直接传 buffer 的优化。

为什么用"读到 0 个才换 track"，不用"读不满就换"？
"读不满就换"每个 track 少一次调用，但如果子类分块返回（合同 5），
会把还没读完的 track 跳过去，数据就丢了。代价只是每个 track 多一次读到 0 个的调用。
面试时如果面试官确认"读不满 = 读完"，可以说出这个优化。

易错点：
- 向底层要 x 而不是 x - total，会多读、丢数据。
- 把调用方 buffer 直接传下去，覆盖写的 track 会把前面的字符盖掉。
- 一个 track 读完后同一次调用里要接着读下一个，不能直接 return。
- 一次读正好停在 track 末尾时，idx 先不动；下一次调用读到 0 个才前进。
  这里最容易 off-by-one：不要在"读够了"的分支里顺手前进或跳过下一个 track。
- 空 track 要能跳过：循环里读到 0 个就前进，不要假设每个 track 至少一个字符。
- 先用题目例子手算一遍调用顺序（作者就挂在这里）。

复杂度：T 是 track 数，x 是这次要读的个数。
一次 read 最多调用底层 O(x + 跳过的 track 数) 次（每次至少读到 1 个字符，或者跳过一个
track）；所有调用加起来跳过 track 的总次数 <= T。拷贝字符 O(x)（经过 temp 拷两次）。
额外空间 O(x)，就是 temp。

Say aloud:
"The iterator keeps the list of tracks and the index of the current one. Each call
asks the current track for exactly the number of characters still needed, into a fresh
temp buffer, so I don't depend on whether the given read appends or overwrites, or what
it returns. Zero characters means that track is exhausted and I move to the next; a
short read alone doesn't, because a subclass may return data in chunks."

追问：
- 动态加 track：addTrack 直接 append 到列表末尾，idx 逻辑不变。
- 读 track 很慢（磁盘或网络）：当前 track 快读完时，用后台线程或线程池提前打开并读出
  下一个 track 的前一段，放进队列；read 先从预取的数据里拿。要处理预取失败和取消。
- 只给 read4 式接口（底层每次必须读固定 k 个）：要像 LC 158 那样存一个内部缓冲区，
  多读出来的留到下一次调用。见 FixedBlockIterator。
- skip(n)：读 n 个丢掉即可；seek 回退需要 track 支持 seek，或者缓存已读数据。
  （skip/seek、预取、线程安全是 PracHub 自己写的追问，不是现场追问。）
- 线程安全：read 整体加一把锁，因为 idx 和 track 内部偏移要一起前进。

下面是参考实现。检查是自己设计的用例加题目例子，不是面试原题的测试。
"""

from typing import List


# ---------- Given classes (already written in the interview) ----------

class Sound:
    def read(self, x: int, buffer: List[str]) -> int:
        raise NotImplementedError


class StringTrack(Sound):
    """Stores the whole data string."""

    def __init__(self, data: str):
        self.data = data
        self.pos = 0

    def read(self, x: int, buffer: List[str]) -> int:
        chunk = self.data[self.pos:self.pos + x]
        buffer.extend(chunk)
        self.pos += len(chunk)
        return len(chunk)


class RepeatTrack(Sound):
    """A generated track: `char` repeated `count` times, no stored string."""

    def __init__(self, char: str, count: int):
        self.char = char
        self.left = count

    def read(self, x: int, buffer: List[str]) -> int:
        n = min(x, self.left)
        buffer.extend(self.char * n)
        self.left -= n
        return n


class ChunkedTrack(Sound):
    """Returns at most chunkSize characters per call, even when more remain."""

    def __init__(self, data: str, chunkSize: int):
        self.inner = StringTrack(data)
        self.chunkSize = chunkSize

    def read(self, x: int, buffer: List[str]) -> int:
        return self.inner.read(min(x, self.chunkSize), buffer)


class OverwriteTrack(Sound):
    """Writes from index 0 of the buffer, like Java char[] or read4; returns the count."""

    def __init__(self, data: str):
        self.data = data
        self.pos = 0

    def read(self, x: int, buffer: List[str]) -> int:
        chunk = list(self.data[self.pos:self.pos + x])
        buffer[:len(chunk)] = chunk
        self.pos += len(chunk)
        return len(chunk)


class VoidTrack(Sound):
    """Appends to the buffer but returns nothing."""

    def __init__(self, data: str):
        self.inner = StringTrack(data)

    def read(self, x: int, buffer: List[str]) -> None:
        self.inner.read(x, buffer)


# ---------- Solution ----------

class SoundTrackIterator(Sound):
    def __init__(self, tracks: List[Sound]):
        self.tracks = tracks
        self.idx = 0  # tracks[:idx] are exhausted

    def read(self, x: int, buffer: List[str]) -> int:
        if x < 0:
            raise ValueError("x must be >= 0")
        total = 0
        while total < x and self.idx < len(self.tracks):
            # Ask only for what is still needed, so nothing is over-read.
            # A fresh temp works whether the track appends or overwrites, and
            # whatever it returns: len(temp) is what it actually read.
            temp = []
            self.tracks[self.idx].read(x - total, temp)
            if not temp:
                # Only a zero read means exhausted; a short read may be a chunk.
                self.idx += 1
            else:
                buffer.extend(temp)
                total += len(temp)
        return total


# ---------- Follow-up: the underlying read always reads a fixed block ----------

class FixedBlockIterator:
    """
    LC 158 style: readBlock(buf) always tries to read k characters and returns how many
    it got (fewer only at the end). Extra characters are kept in self.cache for the next call.
    """

    def __init__(self, readBlock, k: int):
        self.readBlock = readBlock
        self.k = k
        self.cache = []  # read from the source but not yet returned
        self.cacheStart = 0

    def read(self, x: int, buffer: List[str]) -> int:
        total = 0
        while total < x:
            if self.cacheStart == len(self.cache):
                self.cache = []
                self.cacheStart = 0
                if self.readBlock(self.cache) == 0:
                    break
            take = min(x - total, len(self.cache) - self.cacheStart)
            buffer.extend(self.cache[self.cacheStart:self.cacheStart + take])
            self.cacheStart += take
            total += take
        return total


# ---------- Tests ----------

FAILURES = []


def check(name, actual, expected):
    if actual == expected:
        print(f"PASS  {name}")
        return
    FAILURES.append(name)
    print(f"FAIL  {name}")
    print(f"  expected: {expected!r}")
    print(f"  actual:   {actual!r}")


def check_raises(name, fn):
    try:
        fn()
    except ValueError:
        print(f"PASS  {name}")
        return
    FAILURES.append(name)
    print(f"FAIL  {name}: expected ValueError")


def readStr(reader, x):
    """Call read with a fresh buffer; check the return value matches what was written."""
    buffer = []
    n = reader.read(x, buffer)
    if n != len(buffer):
        FAILURES.append(f"return value {n} != chars written {len(buffer)}")
    return "".join(buffer)


def readAll(reader, sizes):
    return [readStr(reader, x) for x in sizes]


class SpyTrack(Sound):
    """Records every x it is asked for."""

    def __init__(self, data: str):
        self.inner = StringTrack(data)
        self.requests = []

    def read(self, x: int, buffer: List[str]) -> int:
        self.requests.append(x)
        return self.inner.read(x, buffer)


class NaiveIterator(Sound):
    """The tempting version: pass the caller's buffer straight down and trust the return value."""

    def __init__(self, tracks: List[Sound]):
        self.tracks = tracks
        self.idx = 0

    def read(self, x: int, buffer: List[str]) -> int:
        total = 0
        while total < x and self.idx < len(self.tracks):
            got = self.tracks[self.idx].read(x - total, buffer)
            if got == 0:
                self.idx += 1
            else:
                total += got
        return total


def test_given_track():
    t = StringTrack("abcde")
    check("given: 'abcde' read 3 then 2", readAll(t, [3, 2]), ["abc", "de"])
    check("given: read after end returns ''", readStr(t, 1), "")


def test_iterator():
    it = SoundTrackIterator([StringTrack("a"), StringTrack("bcd"), StringTrack("ef")])
    check("prompt example: read 2, 1, 3", readAll(it, [2, 1, 3]), ["ab", "c", "def"])
    check("after everything is read: returns 0", readStr(it, 5), "")

    it = SoundTrackIterator([StringTrack("abc"), StringTrack("de")])
    check("read more than remains returns a partial read", readAll(it, [4, 4, 1]), ["abcd", "e", ""])

    it = SoundTrackIterator([StringTrack(""), StringTrack("ab"), StringTrack(""),
                             StringTrack(""), StringTrack("c")])
    check("empty tracks are skipped", readAll(it, [3]), ["abc"])

    check("no tracks", readStr(SoundTrackIterator([]), 3), "")
    check("only empty tracks",
          readStr(SoundTrackIterator([StringTrack(""), StringTrack("")]), 3), "")

    it = SoundTrackIterator([StringTrack("ab")])
    check("read 0 returns '' and does not advance", readAll(it, [0, 2]), ["", "ab"])
    check_raises("negative x", lambda: it.read(-1, []))

    it = SoundTrackIterator([StringTrack("xy"), RepeatTrack("z", 3), StringTrack("w")])
    check("different subclasses in one list", readAll(it, [3, 3]), ["xyz", "zzw"])


def test_track_boundary():
    it = SoundTrackIterator([StringTrack("ab"), StringTrack("cd")])
    check("read ends exactly at a track end, next read moves on", readAll(it, [2, 2, 1]),
          ["ab", "cd", ""])
    check("after the extra read, both tracks are marked exhausted", it.idx, 2)

    it = SoundTrackIterator([StringTrack("ab"), StringTrack("cd")])
    readAll(it, [2])
    check("after reading exactly track 0, idx has not advanced yet", it.idx, 0)
    check("then the next read crosses into track 1", readStr(it, 1), "c")

    it = SoundTrackIterator([StringTrack("ab"), StringTrack(""), StringTrack("cd")])
    check("boundary followed by an empty track", readAll(it, [2, 1, 1]), ["ab", "c", "d"])


def test_read_semantics():
    it = SoundTrackIterator([OverwriteTrack("a"), OverwriteTrack("bcd"), OverwriteTrack("ef")])
    check("overwrite-style tracks: prompt example", readAll(it, [2, 1, 3]), ["ab", "c", "def"])

    it = SoundTrackIterator([VoidTrack("a"), VoidTrack("bcd"), VoidTrack("ef")])
    check("tracks that return nothing: prompt example", readAll(it, [2, 1, 3]), ["ab", "c", "def"])

    it = SoundTrackIterator([OverwriteTrack("ab"), VoidTrack("c"), ChunkedTrack("de", 1),
                             StringTrack("f")])
    check("all read styles mixed", readAll(it, [4, 4]), ["abcd", "ef"])

    naive = NaiveIterator([OverwriteTrack("a"), OverwriteTrack("bcd")])
    buffer = []
    naive.read(2, buffer)
    check("naive version: overwrite track clobbers 'a'", "".join(buffer), "b")
    try:
        NaiveIterator([VoidTrack("a")]).read(1, [])
        check("naive version: void track crashes", "no error", "TypeError")
    except TypeError:
        check("naive version: void track crashes", "TypeError", "TypeError")


def test_short_reads():
    it = SoundTrackIterator([ChunkedTrack("abcdefg", 2), StringTrack("hi")])
    check("chunked track: a short read is not the end", readAll(it, [5, 4]), ["abcde", "fghi"])

    it = SoundTrackIterator([ChunkedTrack("abc", 1), ChunkedTrack("de", 1)])
    check("chunk size 1 across tracks", readAll(it, [4, 4]), ["abcd", "e"])


def test_no_over_read():
    first, second = SpyTrack("abc"), SpyTrack("defg")
    it = SoundTrackIterator([first, second])
    check("spy: reads are correct", readAll(it, [2, 3, 10]), ["ab", "cde", "fg"])
    # read(2): ask first for 2. read(3): ask first for 3, gets 1, asks 2, gets 0, moves on.
    check("spy: first track asked only for what was needed", first.requests, [2, 3, 2])
    # read(3) asked second for 2. read(10) asked for 10, got 2, asked for 8, got 0.
    check("spy: second track asked only for what was needed", second.requests, [2, 10, 8])


def test_fixed_block_follow_up():
    def makeSource(data, k):
        state = {"pos": 0}

        def readBlock(buf):
            chunk = data[state["pos"]:state["pos"] + k]
            buf.extend(chunk)
            state["pos"] += len(chunk)
            return len(chunk)
        return readBlock

    it = FixedBlockIterator(makeSource("abcdefghij", 4), 4)
    check("follow-up: block of 4, extra chars kept for the next call",
          readAll(it, [1, 2, 6, 5]), ["a", "bc", "defghi", "j"])


def main():
    test_given_track()
    test_iterator()
    test_track_boundary()
    test_read_semantics()
    test_short_reads()
    test_no_over_read()
    test_fixed_block_follow_up()

    if FAILURES:
        print(f"{len(FAILURES)} failed: {FAILURES}")
        raise SystemExit(1)
    print("All checks passed")


if __name__ == "__main__":
    main()
