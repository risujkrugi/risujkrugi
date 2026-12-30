"""python3 canvas/test_draw.py"""
from draw import follow, render

letters = {ch: [10, 1, 9, "M0 0h9"] for ch in "@abc"}
state = {"cells": [[0, 0], [10, 0], [20, 0]], "circles": [{"id": 1, "login": "a", "color": "white"}]}
follow(state, [{"id": 2, "login": "b"}, {"id": 3, "login": "c"}])
assert [c["id"] for c in state["circles"]] == [1, 2, 3]
follow(state, [{"id": 3, "login": "c"}])
assert [c["id"] for c in state["circles"]] == [1, 3]  # unfollowed leaves, mine stays
svg = render(state, "<svg><!--circles--></svg>", letters)
assert "#FFFFFF" in svg and svg.count('class="who"') == 2 and svg.endswith("</svg>")
assert "who" not in render({"cells": [[0, 0]], "circles": []}, "<svg></svg>", letters)
print("ok")
