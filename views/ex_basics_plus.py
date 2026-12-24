"""演習:基礎の発展(相互関係の和と積・式の簡単化、扇形の半径)

問題は exercises/shared/ex_trig1.py(試験問題の作成アプリ Project-TS と同じファイル)の生成関数で作る。
画面・LaTeX は exercises/shared/ex_core.py。
"""

import streamlit as st

from exercises.shared import ex_trig1
from exercises.shared.ex_core import render

KEYS = ["t1_id_sum", "t1_id_simplify", "t1_area_r"]
REGISTRY = [t for t in ex_trig1.REGISTRY if t.key in KEYS]

st.title("演習：基礎の発展")
st.caption("sin θ + cos θ の値から積や 3 乗の和を求める、相互関係を使った式の簡単化、面積と中心角から扇形の半径")
render("ts_basics_plus", REGISTRY, "基礎の発展")
