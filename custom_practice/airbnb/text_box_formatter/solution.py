"""
Q003 — Text Box Formatter 三问（Airbnb Backend Engineer 2026-12-11 技术电面原题）

题目描述（CodeSignal，Python，三问递进）：

三篇样例文章：
    articles = [
        Article("This is a short article."),
        Article("Now for a longer article. This one has a lot of text."),
        Article("Another article with medium length."),
    ]

Part 1: Single-line Article Box
给定 articles 和 width = 55，把每篇文章放进 ASCII 框打印到控制台：
- 顶部、每两篇文章之间、底部各有一条横线："+" + "-" * width + "+"（总宽 width + 2）。
- 每篇文章占一行："|" + 左对齐正文 + 右侧补空格到 width + "|"（框内宽严格为 width）。
- 假设每篇文章长度都不超过 width（55）。

Part 2: Word Wrapping
把 width 改为 12，每篇文章按词贪心换行后再放进同一个带横线分隔的框里：
- 一行尽量多放完整单词，词间一个空格。
- 下一个完整单词放不下时换到新行；不断词、不加连字符。
- 每行左对齐，右侧补空格到 width（12）。
- 假设没有任何单个单词长度超过 width（12）。

Part 3: Multi-column Layout（截图原文）
Given the following input:
{
  'articles': [
    [
      {
        'text': 'This is a short article.',
        'width': 15,
      },
      {
        'text': 'Now for a longer article. This one has a lot of text.',
        'width': 16,
      },
    ],
    [
      {
        'text': 'Another article with medium length.',
        'width': 32,
      },
    ],
  ],
  'width': 32,
}

Output the following to the console:
+--------------------------------+
|This is a short|Now for a longer|
|article.       |article. This   |
|               |one has a lot of|
|               |text.           |
+--------------------------------+
|Another article with medium     |
|length.                         |
+--------------------------------+

Note that:
- The `articles` value is now an array of arrays of article objects, where each array of
  articles represents a row in the output
- There are lines of spaces so that articles in the same row have the same height
- Each article's width in characters matches the width in the input for that article
- The overall width *inside* the box, in characters, matches the width in the input
- Each article can be assumed to have no words that are longer than its width
- Each row of articles can be assumed to have a width that sums up to the overall width
  minus the width of the separator characters

可选 Follow-up（社区报告 S-W1-040）：
- 单词长度超过 width 时硬切（hard split），不加连字符。

思路：完全沿用已有的 LC 68 写法，把“分行排版”和“画边框”拆成两层。
1. 核心复用 wrapLines(words, maxWidth)：
   就是 LC 68 fullJustify 的贪心循环（row + spaceLeft），把非末行从两端对齐
   build(row, spaceLeft) 换成左对齐 leftAlign(row, spaceLeft)（即 LC 68 最后一行的写法：
   " ".join(row) + " " * spaceLeft）。
   - 空行（not row）：放入首词，spaceLeft -= len(word)。
   - 非空行且 len(word) < spaceLeft：严格小于留出 1 个词间空格，放入词，
     spaceLeft -= len(word) + 1。
   - 放不下（else）：输出当前行，然后立刻用当前词开新行：
     row = [word]，spaceLeft = maxWidth - len(word)（绝不能写 row = [] 漏掉当前词）。
   - 循环结束后输出最后一行。
   wrapLines 只返回等宽纯文本行（不含 "|"），三问全部复用它。
   Article 自带 singleLine(width)（Part 1）和 wrap(width)（Part 2/3，内部调 wrapLines）。
2. Part 1：每篇文章 article.singleLine(width) 左对齐补空格到 width，外层统一加 "+" + "-" * width + "+" 和 "|"。
3. Part 2：每篇文章调 article.wrap(width)，外层加横线和左右 "|"。
4. Part 3：
   - 输入里的 {'text', 'width'} 对象直接用 Article(text, width) 表示，rows 是
     List[List[Article]]，总宽单独传入。
   - 对每一行里的每篇文章，调 article.wrap(article.width) 得到一列（list[str]）。
   - 取这一行所有列的最大高度 height；行数不足的列在底部补 " " * colWidth。
   - 对 r in range(height)：取出每列的第 r 行，用 "|" 拼接，再在最外层包左右 "|"。
   - 每一行文章块之前画一条 "+" + "-" * totalWidth + "+"，最后补一条底边。
5. Follow-up：先把超长单词按 width 切块，再交给 wrapLines，主循环不用改。

复杂度：N 为总字符数，L 为输出总行数，W 为框内总宽。
时间 O(N + L * W)，空间 O(L * W)。

Say aloud:
"I'll keep word wrapping and box rendering separate. wrapLines uses the same greedy loop as
LC 68: track spaceLeft, require len(word) < spaceLeft for the separating space, and when a
word doesn't fit, flush the current row and start the next row directly with [word]. Each
wrapped line is padded to exact width with no borders, so Part 3 just wraps each column to
its own width, pads shorter columns with blank lines to the row's max height, joins each
horizontal slice with '|', and adds the outer borders at the very end."
"""

from typing import List


class Article:
    def __init__(self, text: str, width: int = 0):
        self.text = text
        # Part 3 only: this article's column width. Parts 1-2 use the box width instead.
        self.width = width

    def singleLine(self, width: int) -> str:
        """Part 1: the whole text on one line, padded on the right to `width`."""
        if len(self.text) > width:
            raise ValueError(f"article length {len(self.text)} > width {width}")
        spaceLeft = width - len(self.text)
        return self.text + " " * spaceLeft

    def words(self, width: int, hardSplit: bool = False) -> List[str]:
        words = self.text.split()
        if hardSplit:
            words = splitLongWords(words, width)
        return words

    def wrap(self, width: int, hardSplit: bool = False) -> List[str]:
        """Parts 2-3: greedy word wrap; every line has exact length `width`, no borders."""
        return wrapLines(self.words(width, hardSplit), width)


# ---------- Shared: LC 68 greedy loop + box helpers ----------

def makeBorder(width: int) -> str:
    return "+" + "-" * width + "+"


def leftAlign(row: List[str], spaceLeft: int) -> str:
    # LC 68 last-row logic: single spaces between words, pad remaining width on the right.
    return " ".join(row) + " " * spaceLeft


def wrapLines(words: List[str], maxWidth: int) -> List[str]:
    """
    Same greedy loop as LC 68 fullJustify, left-aligned on every row.
    Returns lines of exact length `maxWidth` with no border characters.
    """
    if not words:
        return [" " * maxWidth]

    for word in words:
        if len(word) > maxWidth:
            raise ValueError(f"word {word!r} is longer than width {maxWidth}")

    res = []
    row = []
    spaceLeft = maxWidth
    for word in words:
        # Starting a new row, place the first word with no leading space
        if not row:
            row.append(word)
            spaceLeft -= len(word)
        # Strictly less than (<) ensures room for 1 base space + the word itself
        elif len(word) < spaceLeft:
            row.append(word)
            spaceLeft -= len(word) + 1
        # Word doesn't fit; finalize the current row and start a new row with `word`
        else:
            res.append(leftAlign(row, spaceLeft))
            row = [word]
            spaceLeft = maxWidth - len(word)
    res.append(leftAlign(row, spaceLeft))
    return res


def splitLongWords(words: List[str], width: int) -> List[str]:
    """Follow-up: hard split words longer than width, no hyphens."""
    pieces = []
    for word in words:
        for start in range(0, len(word), width):
            pieces.append(word[start:start + width])
    return pieces


# ---------- Part 1: single-line articles in a box ----------

def formatPart1(articles: List[Article], width: int) -> List[str]:
    border = makeBorder(width)
    res = []
    for article in articles:
        res.append(border)
        res.append("|" + article.singleLine(width) + "|")
    res.append(border)
    return res


# ---------- Part 2: word-wrapped articles in a box ----------

def formatPart2(articles: List[Article], width: int, hardSplit: bool = False) -> List[str]:
    border = makeBorder(width)
    res = []
    for article in articles:
        res.append(border)
        for line in article.wrap(width, hardSplit):
            res.append("|" + line + "|")
    res.append(border)
    return res


# ---------- Part 3: multi-column layout in one box ----------

def formatPart3(rows: List[List[Article]], width: int, hardSplit: bool = False) -> List[str]:
    border = makeBorder(width)
    res = []

    for rowArticles in rows:
        res.append(border)

        # Step 1: wrap each article in the row to its own column width.
        columns = []
        for article in rowArticles:
            columns.append(article.wrap(article.width, hardSplit))

        # Step 2: pad shorter columns at the bottom with blank lines of their own width.
        height = 0
        for column in columns:
            if len(column) > height:
                height = len(column)
        for c in range(len(columns)):
            while len(columns[c]) < height:
                columns[c].append(" " * rowArticles[c].width)

        # Step 3: join row r across all columns with "|", then wrap with outer "|".
        for r in range(height):
            cells = []
            for column in columns:
                cells.append(column[r])
            res.append("|" + "|".join(cells) + "|")

    res.append(border)
    return res


# ---------- Checks ----------

FAILURES = []


def check(name, actual, expected):
    if actual == expected:
        print(f"PASS  {name}")
        return
    FAILURES.append(name)
    print(f"FAIL  {name}")
    print("  expected:")
    for row in expected:
        print(f"    {row}")
    print("  actual:")
    for row in actual:
        print(f"    {row}")


def check_raises(name, fn):
    try:
        fn()
    except ValueError:
        print(f"PASS  {name}")
        return
    FAILURES.append(name)
    print(f"FAIL  {name}: expected ValueError")


def main():
    articles = [
        Article("This is a short article."),
        Article("Now for a longer article. This one has a lot of text."),
        Article("Another article with medium length."),
    ]

    # Real interview Part 1 (width = 55)
    check(
        "part1: real Airbnb example (width=55)",
        formatPart1(articles, 55),
        [
            "+-------------------------------------------------------+",
            "|This is a short article.                               |",
            "+-------------------------------------------------------+",
            "|Now for a longer article. This one has a lot of text.  |",
            "+-------------------------------------------------------+",
            "|Another article with medium length.                    |",
            "+-------------------------------------------------------+",
        ],
    )

    # Real interview Part 2 (width = 12, matching CodeSignal OUTPUT pane)
    check(
        "part2: real Airbnb example (width=12)",
        formatPart2(articles, 12),
        [
            "+------------+",
            "|This is a   |",
            "|short       |",
            "|article.    |",
            "+------------+",
            "|Now for a   |",
            "|longer      |",
            "|article.    |",
            "|This one has|",
            "|a lot of    |",
            "|text.       |",
            "+------------+",
            "|Another     |",
            "|article with|",
            "|medium      |",
            "|length.     |",
            "+------------+",
        ],
    )

    # Real interview Part 3: screenshot input as Article objects with per-article width
    part3_rows = [
        [
            Article("This is a short article.", 15),
            Article("Now for a longer article. This one has a lot of text.", 16),
        ],
        [
            Article("Another article with medium length.", 32),
        ],
    ]
    check(
        "part3: real Airbnb example (15 + 16 = 32 and 32)",
        formatPart3(part3_rows, 32),
        [
            "+--------------------------------+",
            "|This is a short|Now for a longer|",
            "|article.       |article. This   |",
            "|               |one has a lot of|",
            "|               |text.           |",
            "+--------------------------------+",
            "|Another article with medium     |",
            "|length.                         |",
            "+--------------------------------+",
        ],
    )

    # Edge cases & follow-up
    check(
        "edge: word exactly width and width=1",
        formatPart2([Article("abcde f")], 5),
        [
            "+-----+",
            "|abcde|",
            "|f    |",
            "+-----+",
        ],
    )
    check(
        "edge: empty article text -> one blank line",
        formatPart2([Article("")], 4),
        [
            "+----+",
            "|    |",
            "+----+",
        ],
    )
    check_raises(
        "edge: word longer than width without hardSplit",
        lambda: formatPart2([Article("abcdef")], 5),
    )
    check(
        "follow-up: hard split long word without hyphens",
        formatPart2([Article("hi abcdefgh x")], 5, hardSplit=True),
        [
            "+-----+",
            "|hi   |",
            "|abcde|",
            "|fgh x|",
            "+-----+",
        ],
    )

    if FAILURES:
        print(f"{len(FAILURES)} failed: {FAILURES}")
        raise SystemExit(1)
    print("All checks passed")


if __name__ == "__main__":
    main()
