# The picture

Every follower of [my profile](https://github.com/risujkrugi) gets a circle in it, and their name comes up next to it in turn. Follow, and yours appears within about an hour.

[The workflow](../.github/workflows/circle.yml) runs [draw.py](draw.py) on a schedule. It reads the follower list, saves each account’s numeric GitHub ID, login and color in [state.json](state.json) and updates the picture. Unfollowing removes the circle.

Circles fill the four runners from left to right. The ten circles without a name are decoration.

`python3 canvas/test_draw.py` checks the drawing.
