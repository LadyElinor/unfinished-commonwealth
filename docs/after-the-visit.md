# Did they get to talk?

The library delivered the book. Nora wanted to hear Arthur’s reaction to the letter. A delivery record can be entirely accurate while her question remains unanswered.

In Acts 6:1–7 we learn who was appointed to answer a complaint about food. We do not get a follow-up from each widow. In Acts 12:13–16 Rhoda recognizes Peter’s voice while the people in the room dispute her account. Acts 15:28 asks how much weight a community should lay on people. These are prompts for a synthetic experiment. No religious profession is required to take part.

## Replay the comparison

From the repository root, run the following Python code.

```python
import json
from pathlib import Path
from commonwealth.hindrance_v1 import review

case = json.loads(Path("examples/thursday-v1.json").read_text(encoding="utf8"))
a, b = "repair/shift_swap", "relocation/shift_swap"
w = {key: dict(mandated=True, protects=True) for key in (a, b)}
first = review(case, a, b, w, [])
print(first["credit_change"], first["lighter_alternative"], first["reports"])
case["steps"]["booking"]["minutes"] = 15
print(review(case, a, b, w, [])["lighter_alternative"])
```

Moving the meeting saves 88 credits but takes five more library minutes. Reducing booking work from 20 to 15 minutes removes that increase. Under the supplied assumptions the second comparison finds a lighter route. Both plans depend on the daughter accepting two hours of unpaid work. Neither establishes next week’s access or pays an outstanding debt.

The comparison covers the same evening discussion only. Record whether each route has a mandate and protects the relevant interest. Unknowns cannot qualify a route. Compare credits and each party’s paid and unpaid minutes separately. An omitted burden, a different purpose or an unrepresented person can invalidate the comparison. A negative finding never certifies necessity.

For this single synthetic run, reports carry the input digest, current route, reader and a boolean `participated`. Each reader’s report stays separate. Opposing claims require follow-up. Identical inputs produce the same digest, so it cannot identify recurring real meetings or authenticate a witness. The review leaves prior duties intact, grants no authority and makes no journal changes. See [the tests](../tests/test_hindrance.py).
