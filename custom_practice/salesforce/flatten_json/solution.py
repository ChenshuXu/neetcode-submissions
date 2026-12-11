"""
Q250 — Flatten nested Map / JSON into full parent-key paths

这是什么题？
把嵌套 dict 看成一棵树。每个 key 是路径的一段；遇到叶子时，输出
从根到它经过的全部 key。例如 {"a": {"b": 1}} -> "a.b = 1"。
难点是保留祖先路径，并在处理完一个分支后退回去，避免污染兄弟分支。

Custom practice (based on Salesforce Q250, not a verbatim interview prompt)
Implement flatten_json(data), returning ONE string with one leaf per line.
1. Input is an already-parsed JSON object (a Python dict), not JSON text.
2. Join path segments with '.': {"a": {"b": 1}} -> a.b = 1.
3. Follow-up: include zero-based list indices: {"a": [7]} -> a.0 = 7.
4. Values use JSON notation: strings are quoted, booleans are true/false,
   and Python None becomes null. Keep the original traversal order.
5. Empty dicts/lists produce no lines. An empty input returns "".
6. Keys are nonempty strings without '.', and nesting fits Python's recursion
   limit. Input is valid JSON data with no cycles. Do not modify the input.

上面的分隔符、列表索引、顺序、空容器和类型格式都是练习约定；
原面经只确认完整 parent-key 路径及 LIST 追问，没有披露这些细节。
可以先只实现 dict 分支，再补上 list 分支。

解法：DFS + 路径回溯
进入子节点前把 key / index 加入 path，返回后 pop；遇到基础值就输出。
不变量：每次调用 dfs(value) 时，path 恰好是从根到 value 的完整路径。
因为每次返回都会恢复 path，兄弟节点不会继承上一个分支的路径。
例如先访问 a.b，再访问 c，输出必须是 a.b 和 c，不能是 a.b.c。

N = 节点数，D = 最大嵌套深度，L = 最终输出字符数。
时间 O(N + L)：访问所有节点，并生成路径和值的文本。
空间 O(D + L)：当前路径及递归栈 O(D)，保存输出 O(L)。

Say aloud:
"I'll use DFS and keep the full path to the current value. Before visiting a
child, I append its key or index; after returning, I remove that segment. At
a leaf, I join the path and emit one line."

Follow-up: What if the nesting is too deep?
"I'd replace recursion with an explicit stack to avoid the recursion limit."

Run this file with Python 3 to see the example and run all six checks.
"""

import json


def flatten_json(data):
    lines = []
    path = []

    def dfs(value):
        if isinstance(value, dict):
            for key, child in value.items():
                path.append(key)
                dfs(child)
                path.pop()
        elif isinstance(value, list):
            for index, child in enumerate(value):
                path.append(str(index))
                dfs(child)
                path.pop()
        else:
            full_path = ".".join(path)
            text = json.dumps(value, ensure_ascii=False)
            lines.append(full_path + " = " + text)

    dfs(data)
    return "\n".join(lines)


def main():
    data = {
        "user": {"name": "Newton", "address": {"city": "Seattle"}},
        "active": True,
        "skills": ["Python", {"name": "SQL"}],
    }
    expected = (
        'user.name = "Newton"\n'
        'user.address.city = "Seattle"\n'
        'active = true\n'
        'skills.0 = "Python"\n'
        'skills.1.name = "SQL"'
    )
    actual = flatten_json(data)
    assert actual == expected, actual

    assert flatten_json({}) == ""
    assert flatten_json({"a": {}, "b": []}) == ""

    actual = flatten_json({"zero": 0, "flag": False, "value": None, "text": ""})
    assert actual == 'zero = 0\nflag = false\nvalue = null\ntext = ""', actual

    actual = flatten_json({"left": {"id": 1}, "right": {"id": 2}, "id": 3})
    assert actual == "left.id = 1\nright.id = 2\nid = 3", actual

    actual = flatten_json({"items": [[1, 2], {"id": 3}, None, {}, []]})
    expected = "items.0.0 = 1\nitems.0.1 = 2\nitems.1.id = 3\nitems.2 = null"
    assert actual == expected, actual

    print("Input:")
    print(json.dumps(data, indent=2, ensure_ascii=False))
    print("\nFlattened:")
    print(flatten_json(data))
    print("\nAll 6 self-generated checks passed.")


if __name__ == "__main__":
    main()
