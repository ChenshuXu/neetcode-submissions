"""
Q001 — Text Justification 三问（Airbnb Backend Engineer 技术电面 custom practice）

这是什么题？
一道题分三问逐步加需求，面试时写在同一个 coding pad 里：
  第一问：行已经分好，把每一行两端对齐到同一宽度（只考对齐）。
  第二问：按固定宽度分行。只给单词和宽度，自己贪心分行再对齐（LC 68）。
  第三问：把文章分成多列。给每列高度 height，第二问排好的行按列从上往下填满
          height 行再换下一列，列与列并排输出（报纸排版）。

来源：一亩三分地 2026-11-16 匿名亲历 "airbnb电面挂经"（Senior SWE，2026-10 面试，
Fail），thread-1197357；FastPrep/PracHub 有同一份转载。电面 1 的原文只有三句：
    高频面经题 text justification按固定行数
    写第二问按固定width分行的时候有一个print写错了位置，debug时被三姐提醒后改正。
    第三问按多列分文章说了解法没时间写。
"按固定行数"紧跟题名，没有标"第一问"，可能是对整题的概括；把它说成
"Part 1 - fixed number of lines"的是 FastPrep 的英文转述，不是作者原话。
作者对第一问一句没提，直接从第二问讲起，推断第一问很简单、顺利写完。
所以这里第一问按最简单的"只做对齐"准备，另外两种理解留作备选。
反馈是 debug 和沟通不够，被加面。

参考（网站自编，不是候选人原话）：PracHub 题目页
https://prachub.com/interview-questions/justify-text-by-line-count-by-fixed-width-and-across-multiple-columns
把三问写成：① 给文本和行数 k 排成 k 行，提示"行数怎么随允许宽度变化"（即备选 B
二分最小宽度），澄清"恰好 k 行还是至多 k 行、词数少于 k、按长度还是按词数均匀"；
② 固定宽度两端对齐（LC 68）；③ "as on a newspaper page" 多列并排、逐行打印，澄清
"给列数还是给列高、列宽和间距、是否先填满第一列、最后一列较短时怎么打印"。
追问：最小化参差（平方和 DP）、单词超长、页高固定时决定列数并翻页、超长文章
不全放内存。它是这道题全网写得最细的一份，但规则是网站补的，面试时仍要逐条问。本地题单：相邻 career-docs 仓库
context/Interview/airbnb/airbnb-backend-engineer-profile-community-interview-prep-2026-12-11.md
锚点 q001（同族 q003 text box formatter）。LC 对应：第二问就是 LC 68 Text Justification。

练习合同（三问的具体规则面经都没写，下面是我定的，面试时每一条都要先问）：
1. 两端对齐：多出来的空格尽量平均分到词间，除不尽时左边的间隔多一个。
2. 最后一行、以及只有一个词的行：左对齐，词间一个空格，右边补空格到 width。
3. 输出每行长度都正好是 width（保留右侧空格），方便多列拼接。
4. 第一问输入是已分好的行（字符串）。行内多余空格先压缩；width 不传时取
   压缩后最长行的长度；某行比 width 长就抛 ValueError。空行输出 width 个空格。
   备选 A（给单词和行数 k，每行词数平均）：每行放 ceil(n / k) 个词，宽度取最长
   那行，见 evenWordsJustify。
   备选 B（给单词和行数 k，求最小宽度）：二分出贪心分行后行数 <= k 的最小宽度，
   再调 fullJustify，见 fixedLinesJustify。行数可能少于 k（numLines >= 词数时
   宽度就是最长单词，短词会并排）。words 为空两者都返回 []。
5. 第二问沿用 LC 68 的前提：至少一个词，每个词长度 <= width。
6. 第三问给每列高度 height（行数），按列优先填：前面的列都填满 height 行，
   列数 = ceil(总行数 / height)，最后一列不满的行补 colWidth 个空格。列之间 gap 个空格。
   只有全文最后一行左对齐，不是每列最后一行都左对齐。原帖只说"按多列分文章"，
   "按固定行数"也可能就是指每列的行数，所以主解用 height 当输入。
   备选：给列数 numCols，height = ceil(总行数 / numCols)，见 toColumnsByCount；
   它可能用不满 numCols 列（5 行分 4 列 → 高 2，只用 3 列）。
7. Follow-up：单词比 width 长（Q003 S-W1-040 的现场追问，回复说 "just hard split,
   he said no hyphens"），见 hardSplitJustify：
   - 超长单词切成 width 长的块，每块当成一个普通单词交给 fullJustify。
   - 超长单词从新的一行开始，不拿它去填上一行剩下的空位
     （"hi" + "abcdefgh"、width 5 → "hi   " / "abcde" / "fgh"，不是 "hi ab"）。
   - 最后一块不满一行时，后面的词可以接在同一行（"fgh x"）。
   - 长度 <= width 的词不切。
   - hyphen=True 时每块放 width - 1 个字母再加 "-"，最后一块不加；width 至少 2。

开场该问的澄清问题（Box 文档强调 clarify + define interfaces）：
- 第一问：输入是分好的行，还是单词加行数？宽度给定还是自己算？
  如果给行数：每行词数平均，还是求最小宽度？凑不满 k 行要不要补空行？
- 两端对齐还是左对齐？除不尽的空格给左边还是右边？
- 最后一行怎么处理？单个词的行呢？
- 输出要不要保留行尾空格？返回 list 还是直接 print？
- 单词比宽度长怎么办？硬切还是加连字符？超长词要不要先填满上一行剩下的空位？
  切剩的尾巴能不能和后面的词同一行？
- 多列：给的是每列高度还是列数？按行填还是按列填？列间几个空格？最后一列不满补空行吗？

思路：以我自己的 LC 68 写法为核心，三问都复用 build(row, spaceLeft)。
- spaceLeft = width - 所有词长 - (词数 - 1)，也就是扣掉每个间隔 1 个基础空格后
  还剩的空格。build 把它平均分到间隔上，余数给左边；单词行全部补在右边。
- 第一问：行已给定，直接算每行的 spaceLeft 调 build；最后一行 join + 右补。
- 备选 A：按 ceil(n / k) 切行，之后和第一问一样逐行 build。
- 备选 B：对宽度二分。下界是最长单词（再窄放不下），上界是所有词一行
  （sum(len) + n - 1）。countLines(words, width) 用和 fullJustify 一样的贪心数行数；
  宽度越大行数越少（单调不增），所以能二分出行数 <= numLines 的最小宽度，
  最后直接调 fullJustify(words, 这个宽度)。
- 第二问：fullJustify 原样保留（贪心装行，装不下就 build）。
- 第三问：列数 = ceil(行数 / height)，fullJustify 的结果按下标 c * height + r
  放到第 r 行第 c 列，越界补空格。
- 追问（超长单词）：先把超长单词切成 width 长的块，再交给 fullJustify。
  fullJustify 不用改：切完以后每块长度都 <= width，LC 68 的前提又成立了。

易错点（作者就挂在 debug 上）：
- 判断能否放下用 len(word) < spaceLeft：要留 1 个基础空格，所以是严格小于。
- 单词行间隔数是 0，build 里 spaceCount 取 1 避免除零，空格全补右边。
- 最后一行在循环结束后单独处理，不进 build。
- 第一问空行没有词，build 会返回空串，要单独补 width 个空格。
- 备选 B 二分找的是"第一个满足 countLines <= numLines 的宽度"：满足时 hi = mid，
  不满足 lo = mid + 1，循环条件 lo < hi。countLines 的判断要和 fullJustify 一字不差，
  否则二分出来的宽度和实际排版对不上。
- 多列时最后一列可能不满，下标越界要补空格。
- 硬切用 range(0, len(word), step)，最后一块自然是余下的部分；加连字符时
  step 是 width - 1，最后一块不加 "-"，否则最后一块可能超宽。

复杂度：n 是词数，L 是输出行数，W 是 width，N 是所有字符总数。
贪心装行 O(n)；每行拼接 O(W)，总共 O(L * W)。第三问额外 O(L * W)。
第一问和备选 A 都是 O(N + L * W)。
备选 B 二分 O(log N) 次，每次 countLines O(n)，共 O(n log N)，再加一次排版。
空间就是输出大小 O(L * W)。（build 里 res += 是逐次拼字符串，
一行最多 W 个字符，面试里够用；要优化就改成 list 再 join。）

Say aloud:
"The core is build(row, spaceLeft): spaceLeft is what's left after one base space
per gap, and I spread it evenly with the remainder going to the left gaps. Part one
already has the lines, so it only calls build. Part two greedily packs words and
calls build when the next word doesn't fit. Part three takes part two's lines and
fills columns of the given height one after another, padding the short last column."

追问：
- 分页：给每页行数，lines[i : i + pageHeight] 切片即可，多列时每页再分列。
- 按行填（row-major）多列：下标改成 r * numCols + c。
- 分页：列数有上限时，每页装 height * maxCols 行，超出的放下一页。
- 中文或 emoji：len 不等于显示宽度，要用 unicodedata.east_asian_width。

下面是参考实现。检查是自己设计的用例加 LC 68 的三个官方例子，不是面试原题的测试。
"""

import math
from typing import List


class Solution:
    # ---------- Part 2: fixed width (LC 68, my original solution) ----------

    def fullJustify(self, words: List[str], maxWidth: int) -> List[str]:
        """
        simulation
        1. Greedily pack as many words as possible into the current row,
           reserving 1 base space before each word after the first.
        2. When the next word doesn't fit, distribute the remaining spaces
           evenly across the gaps (giving extra spaces to the leftmost gaps first).
        3. Left-justify the last row with single spaces between words and
           pad the right side with spaces to reach maxWidth.
        """
        res = []
        row = []
        spaceLeft = maxWidth
        for word in words:
            # Starting a new row, place the first word with no leading space
            if not row:
                row.append(word)
                spaceLeft -= len(word)
            # Word fits in the current row
            # Strictly less than (<) ensures room for 1 base space + the word itself
            elif len(word) < spaceLeft:
                row.append(word)
                spaceLeft -= len(word) + 1
            # Case 3: Word doesn't fit; finalize the current row and start a new one
            else:
                # insert space for space left and start a new row
                res.append(self.build(row, spaceLeft))
                row = [word]
                spaceLeft = maxWidth - len(word)
        # Finalize the last row with 0 extra spaces (single space between words)
        # Join the last row with single spaces and pad the remaining width on the right
        last_row = " ".join(row) + " " * spaceLeft
        res.append(last_row)
        return res

    """
    Build a justified line from the words in `row` by distributing `spaceLeft`
    extra spaces across the gaps (on top of the 1 base space per gap).

    spaceLeft = 0
    [] 1 [] 1 [] 1 []
    spaceLeft = 1
    [] 2 [] 1 [] 1 []
    spaceLeft = 5
    [] 3 [] 3 [] 2 []
    """
    def build(self, row: List[str], spaceLeft: int):
        res = ""
        if len(row) > 1:
            spaceCount = len(row) - 1
        else:
            spaceCount = 1
        extraSpace = spaceLeft % spaceCount
        for word in row:
            if not res:
                if len(row) == 1:
                    res = word + " " * spaceLeft
                else:
                    res = word
            else:
                spaceToAdd = 1 + spaceLeft // spaceCount
                if extraSpace > 0:
                    spaceToAdd += 1
                    extraSpace -= 1
                res += " " * spaceToAdd + word
        return res

    # ---------- Part 1: lines are given, justify only ----------

    def justifyLines(self, lines: List[str], width: int = None) -> List[str]:
        """Lines are already broken; justify each one to the same width."""
        rows = []
        for line in lines:
            rows.append(line.split())   # split() also collapses extra spaces

        if width is None:
            width = 0
            for row in rows:
                width = max(width, len(" ".join(row)))

        res = []
        for i, row in enumerate(rows):
            length = len(" ".join(row))     # 1 base space per gap
            if length > width:
                raise ValueError(f"line {i} has length {length} > width {width}")
            spaceLeft = width - length
            if not row:
                res.append(" " * width)
            elif i == len(rows) - 1:
                res.append(" ".join(row) + " " * spaceLeft)
            else:
                res.append(self.build(row, spaceLeft))
        return res

    # ---------- Part 1 alternative B: words + numLines, smallest width ----------


    def fixedLinesJustify(self, words: List[str], numLines: int) -> List[str]:
        """Find the smallest width that fits words into <= numLines lines, then justify."""
        if numLines < 1:
            raise ValueError("numLines must be >= 1")
        if not words:
            return []
        lo = 0              # narrowest possible: the longest word
        totalLetters = 0
        for word in words:
            lo = max(lo, len(word))
            totalLetters += len(word)
        hi = totalLetters + len(words) - 1      # widest needed: everything on one line
        # Line count is non-increasing in width: find the first width that fits.
        while lo < hi:
            mid = (lo + hi) // 2
            if self.countLines(words, mid) <= numLines:
                hi = mid
            else:
                lo = mid + 1
        return self.fullJustify(words, lo)

    def countLines(self, words: List[str], maxWidth: int) -> int:
        """Same greedy packing as fullJustify, but only counts the rows."""
        lines = 0
        spaceLeft = 0
        for word in words:
            if lines == 0 or len(word) >= spaceLeft:
                # Start a new row (mirrors fullJustify's `not row` / else branches)
                lines += 1
                spaceLeft = maxWidth - len(word)
            else:
                spaceLeft -= len(word) + 1
        return lines

    # ---------- Part 1 alternative A: words + numLines, even word count ----------

    def evenWordsJustify(self, words: List[str], numLines: int) -> List[str]:
        """Part 1 alternative A: ceil(n / k) words per line, width = longest such line."""
        if numLines < 1:
            raise ValueError("numLines must be >= 1")
        perLine = math.ceil(len(words) / numLines)
        if perLine == 0:
            return []
        rows = []
        for start in range(0, len(words), perLine):
            rows.append(words[start:start + perLine])
        width = 0
        for row in rows:
            width = max(width, len(" ".join(row)))
        res = []
        for i, row in enumerate(rows):
            spaceLeft = width - len(" ".join(row))
            if i == len(rows) - 1:
                res.append(" ".join(row) + " " * spaceLeft)
            else:
                res.append(self.build(row, spaceLeft))
        return res

    # ---------- Part 3: multiple columns, fixed height ----------

    def toColumns(self, words: List[str], colWidth: int, height: int, gap: int = 2) -> List[str]:
        """Justify to colWidth, then fill columns of `height` rows, left to right."""
        if height < 1:
            raise ValueError("height must be >= 1")
        lines = self.fullJustify(words, colWidth)

        # Step 1: cut the lines into columns, `height` lines each.
        columns = []
        for start in range(0, len(lines), height):
            columns.append(lines[start:start + height])

        # Step 2: the last column may be short; pad it with blank cells
        # so every column has exactly `height` cells.
        lastColumn = columns[-1]
        while len(lastColumn) < height:
            lastColumn.append(" " * colWidth)

        # Step 3: row r is the r-th cell of every column, joined by `gap` spaces.
        res = []
        for r in range(height): # 输出共 height 行，r 是第几行
            cells = []
            for column in columns: # 从左到右走过每一列
                cells.append(column[r]) # 取这一列的第 r 格
            res.append((" " * gap).join(cells))
        return res

    # ---------- Part 3 alternative: fixed number of columns ----------

    def toColumnsByCount(self, words: List[str], colWidth: int, numCols: int, gap: int = 2) -> List[str]:
        """Given the column count instead: height = ceil(total lines / numCols)."""
        if numCols < 1:
            raise ValueError("numCols must be >= 1")
        numLines = len(self.fullJustify(words, colWidth))
        # May use fewer than numCols columns, e.g. 5 lines in 4 columns -> height 2, 3 columns.
        return self.toColumns(words, colWidth, math.ceil(numLines / numCols), gap)

    # ---------- Follow-up: hard split long words ----------

    def hardSplitJustify(self, words: List[str], maxWidth: int, hyphen: bool = False) -> List[str]:
        """Follow-up: a word longer than maxWidth is cut into chunks, then justified as usual."""
        if hyphen and maxWidth < 2:
            raise ValueError("hyphen needs maxWidth >= 2")
        pieces = []
        for word in words:
            if len(word) <= maxWidth:
                pieces.append(word)
                continue
            # Each chunk becomes an ordinary word, so fullJustify's precondition holds again.
            if not hyphen:
                for start in range(0, len(word), maxWidth):
                    pieces.append(word[start:start + maxWidth])
            else:
                # maxWidth - 1 letters plus "-"; the last chunk gets no "-".
                step = maxWidth - 1
                for start in range(0, len(word), step):
                    chunk = word[start:start + step]
                    if start + step < len(word):
                        chunk += "-"
                    pieces.append(chunk)
        return self.fullJustify(pieces, maxWidth)


# ---------- Tests ----------

FAILURES = []


def check(name, actual, expected):
    if actual == expected:
        print(f"PASS  {name}")
        return
    FAILURES.append(name)
    print(f"FAIL  {name}")
    print("  expected:")
    for row in expected:
        print(f"    |{row}|")
    print("  actual:")
    for row in actual:
        print(f"    |{row}|")


def check_raises(name, fn):
    try:
        fn()
    except ValueError:
        print(f"PASS  {name}")
        return
    FAILURES.append(name)
    print(f"FAIL  {name}: expected ValueError")


def show(title, rows):
    print(f"\n{title}")
    for row in rows:
        print(f"  |{row}|")
    print()


def test_build(s):
    # The three cases drawn in build's docstring: 4 words, 3 gaps.
    row = ["a", "b", "c", "d"]
    check("build: spaceLeft 0", [s.build(row, 0)], ["a b c d"])
    check("build: spaceLeft 1", [s.build(row, 1)], ["a  b c d"])
    check("build: spaceLeft 5", [s.build(row, 5)], ["a   b   c  d"])
    check("build: single word pads right", [s.build(["solo"], 3)], ["solo   "])


def test_part1(s):
    check(
        "part1: width defaults to the longest line",
        s.justifyLines(["the quick brown", "fox jumps", "over"]),
        ["the quick brown",
         "fox       jumps",
         "over           "],
    )
    check(
        "part1: uneven spaces go to the left gaps",
        s.justifyLines(["a b c d", "end"], width=11),
        ["a   b  c  d",
         "end        "],
    )
    check(
        "part1: extra input spaces are collapsed, single word is left-aligned",
        s.justifyLines(["  hello   world ", "hi", "last line"], width=12),
        ["hello  world",
         "hi          ",
         "last line   "],
    )
    check("part1: empty line becomes blanks", s.justifyLines(["ab cd", "", "x"], 5),
          ["ab cd", "     ", "x    "])
    check("part1: no lines", s.justifyLines([]), [])
    check_raises("part1: line longer than width", lambda: s.justifyLines(["abc def"], 5))


def test_part1_min_width(s):
    words = ["This", "is", "an", "example", "of", "text", "justification."]
    # Width 14 needs 4 lines ("text" and "justification." split); width 15 needs 3.
    check(
        "part1 alt B: LC 68 words in 3 lines -> min width 15",
        s.fixedLinesJustify(words, 3),
        ["This    is   an",
         "example of text",
         "justification. "],
    )
    check(
        "part1 alt B: 1 line -> everything on one left-justified line",
        s.fixedLinesJustify(["a", "bb", "ccc"], 1),
        ["a bb ccc"],
    )
    check(
        "part1 alt B: more lines than words -> width = longest word, fewer lines",
        s.fixedLinesJustify(["a", "b", "ccc"], 5),
        ["a b", "ccc"],
    )
    check("part1 alt B: no words", s.fixedLinesJustify([], 3), [])
    check_raises("part1 alt B: zero lines", lambda: s.fixedLinesJustify(["a"], 0))

    # Brute force: the answer width is the first width whose greedy layout fits.
    import random
    rng = random.Random(7)
    for trial in range(300):
        ws = ["x" * rng.randint(1, 6) for _ in range(rng.randint(1, 12))]
        k = rng.randint(1, len(ws) + 2)
        got = s.fixedLinesJustify(ws, k)
        width = len(got[0])
        # Linear scan: the first width that fits every word and needs <= k lines.
        expected_width = 1
        while expected_width < max(len(w) for w in ws) or s.countLines(ws, expected_width) > k:
            expected_width += 1
        if width != expected_width or len(got) > k or got != s.fullJustify(ws, width):
            FAILURES.append(f"part1 alt B brute force {ws} k={k}")
            print(f"FAIL  part1 alt B brute force {ws} k={k}: width {width}, want {expected_width}")
            break
    else:
        print("PASS  part1 alt B: binary search matches linear scan on 300 random cases")


def test_part1_even(s):
    check(
        "part1 alt A: 5 words in 2 lines -> 3 + 2 words",
        s.evenWordsJustify(["a", "bb", "ccc", "dddd", "e"], 2),
        ["a bb ccc",
         "dddd e  "],
    )
    check(
        "part1 alt A: width 12 from the long line, short line spreads 7 spaces",
        s.evenWordsJustify(["a", "b", "c", "longword", "x", "y"], 2),
        ["a     b    c",
         "longword x y"],
    )
    check("part1 alt A: no words", s.evenWordsJustify([], 3), [])


def test_part2(s):
    check(
        "part2: LC 68 example 1",
        s.fullJustify(["This", "is", "an", "example", "of", "text", "justification."], 16),
        ["This    is    an",
         "example  of text",
         "justification.  "],
    )
    check(
        "part2: LC 68 example 2 (single-word line, short last line)",
        s.fullJustify(["What", "must", "be", "acknowledgment", "shall", "be"], 16),
        ["What   must   be",
         "acknowledgment  ",
         "shall be        "],
    )
    check(
        "part2: LC 68 example 3",
        s.fullJustify(["Science", "is", "what", "we", "understand", "well", "enough", "to",
                       "explain", "to", "a", "computer.", "Art", "is", "everything", "else",
                       "we", "do"], 20),
        ["Science  is  what we",
         "understand      well",
         "enough to explain to",
         "a  computer.  Art is",
         "everything  else  we",
         "do                  "],
    )
    check("part2: word exactly width", s.fullJustify(["abcde", "f"], 5), ["abcde", "f    "])
    check("part2: width 1", s.fullJustify(["a", "b"], 1), ["a", "b"])


def test_part3(s):
    words = ["This", "is", "an", "example", "of", "text", "justification."]
    check(
        "part3: 3 lines, height 2 -> 2 columns, last column padded",
        s.toColumns(words, 16, height=2),
        ["This    is    an  justification.  ",
         "example  of text                  "],
    )
    check(
        "part3: height >= lines -> one column equals part 2",
        s.toColumns(words, 16, height=5)[:3],
        s.fullJustify(words, 16),
    )
    check(
        "part3: height >= lines pads blank rows below",
        s.toColumns(["aa", "bb"], 2, height=3, gap=1),
        ["aa", "bb", "  "],
    )
    check(
        "part3: earlier columns full, height 2 for 5 lines -> 3 columns",
        s.toColumns(["l1", "l2", "l3", "l4", "l5"], 2, height=2, gap=1),
        ["l1 l3 l5",
         "l2 l4   "],
    )
    check(
        "part3: height 1 -> a single row",
        s.toColumns(["l1", "l2", "l3"], 2, height=1, gap=1),
        ["l1 l2 l3"],
    )
    check_raises("part3: zero height", lambda: s.toColumns(["a"], 5, 0))


def test_part3_by_count(s):
    check(
        "part3 alt: 2 columns for 5 lines -> height 3",
        s.toColumnsByCount(["l1", "l2", "l3", "l4", "l5"], 2, numCols=2, gap=1),
        ["l1 l4",
         "l2 l5",
         "l3   "],
    )
    check(
        "part3 alt: 4 columns for 5 lines -> height 2, only 3 columns used",
        s.toColumnsByCount(["l1", "l2", "l3", "l4", "l5"], 2, numCols=4, gap=1),
        ["l1 l3 l5",
         "l2 l4   "],
    )
    check_raises("part3 alt: zero columns", lambda: s.toColumnsByCount(["a"], 5, 0))


def test_follow_up(s):
    check(
        "follow-up: long word is hard split without hyphens",
        s.hardSplitJustify(["hi", "abcdefgh", "yo"], 3),
        ["hi ", "abc", "def", "gh ", "yo "],
    )
    check(
        "follow-up: long word starts a new line, its tail shares a line with the next word",
        s.hardSplitJustify(["hi", "abcdefgh", "x"], 5),
        ["hi   ", "abcde", "fgh x"],
    )
    check(
        "follow-up: word exactly 2x width splits into two full lines",
        s.hardSplitJustify(["abcdef", "go"], 3),
        ["abc", "def", "go "],
    )
    check(
        "follow-up: short words still fully justified around the split word",
        s.hardSplitJustify(["a", "b", "cdefghijkl", "m", "n"], 4),
        ["a  b", "cdef", "ghij", "kl m", "n   "],
    )
    check(
        "follow-up: no long words -> same as part 2",
        s.hardSplitJustify(["This", "is", "an", "example"], 8),
        s.fullJustify(["This", "is", "an", "example"], 8),
    )
    check(
        "follow-up: default (no hyphen) splits at the full width",
        s.hardSplitJustify(["abcdefg"], 4),
        ["abcd", "efg "],
    )
    check(
        "follow-up: hyphen=True",
        s.hardSplitJustify(["abcdefg", "x"], 4, hyphen=True),
        ["abc-", "def-", "g x "],
    )
    check_raises("follow-up: hyphen with width 1", lambda: s.hardSplitJustify(["ab"], 1, hyphen=True))


def main():
    s = Solution()
    test_build(s)
    test_part1(s)
    test_part1_even(s)
    test_part1_min_width(s)
    test_part2(s)
    test_part3(s)
    test_part3_by_count(s)
    test_follow_up(s)

    article = ("Airbnb began in 2008 when two designers who had space to share "
               "hosted three travelers looking for a place to stay").split()
    show("Demo, part 1 alt B, 5 lines (min width found by binary search):",
         s.fixedLinesJustify(article, 5))
    show("Demo, part 2, width 24:", s.fullJustify(article, 24))
    show("Demo, part 3, width 18, height 3:", s.toColumns(article, 18, height=3, gap=3))

    if FAILURES:
        print(f"{len(FAILURES)} failed: {FAILURES}")
        raise SystemExit(1)
    print("All checks passed")


if __name__ == "__main__":
    main()
