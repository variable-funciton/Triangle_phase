"""演習:三角方程式・不等式の発展(2次の方程式・不等式、位相のずれ、周期のちがう関数)

問題は exercises/shared/ex_trig1.py・ex_trig_eq.py(試験問題の作成アプリ Project-TS と同じファイル)の生成関数で作る。
画面・LaTeX は exercises/shared/ex_core.py。
"""

import streamlit as st

from exercises.shared import ex_trig1, ex_trig_eq
from exercises.shared.ex_core import render

KEYS = ["t1_quad", "t1_quad_sub", "t1_quad_ineq", "t1_quad_tan"]
REGISTRY = [t for t in ex_trig1.REGISTRY if t.key in KEYS] + ex_trig_eq.REGISTRY

st.title("演習：三角方程式・不等式の発展")
st.caption("2 次の三角方程式・不等式(相互関係で 1 種類にそろえるもの、tan を含む)、"
           "sin(θ − α) = v のような位相のずれ、sin 2θ = v のような周期のちがう関数")
render("ts_equation_plus", REGISTRY, "三角方程式・不等式の発展")
