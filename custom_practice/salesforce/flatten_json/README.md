# Salesforce Q250 — Flatten nested Map / JSON

[solution.py](solution.py) contains the existing explanation, reference solution and six
inline checks, moved unchanged from Career Docs. Run from the repository root:

```bash
python3 custom_practice/salesforce/flatten_json/solution.py
```

The reported question confirms full parent-key paths and a LIST follow-up. This is a
custom exercise, not a verbatim interview prompt. Its practice contract is:

- Accept an already-parsed Python dict; return one string with one leaf per line.
- Join keys and zero-based list indices with `.`; format values with JSON notation.
- Preserve traversal order and leave the input unchanged.
- Empty containers emit no lines; an empty input returns `""`.
- Keys are nonempty strings without `.`; input is valid, acyclic JSON data within
  Python's recursion limit.

These formatting and input assumptions are local practice choices. Passing the inline
checks does not establish timed, unaided readiness.
