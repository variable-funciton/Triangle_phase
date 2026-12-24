"""演習:いろいろな周期関数のグラフ(平行移動・拡大縮小をパターン別に)

sin・cos のパターン7(y = L × …)と、テントマップ・矩形波・ノコギリ波・|x|・1 − |x| のグラフ、
テントマップ y = f(f(x))。問題は exercises/shared/ex_transform.py(試験問題の作成アプリ Project-TS と同じファイル)。
sin・cos のパターン1〜6は「演習(変換と合成)」「演習(グラフ)」にあるので、ここには入れない。
"""

import streamlit as st

from exercises.shared import ex_transform
from exercises.shared.ex_core import render

FAMILIES = {
    "sin・cos(y = L × …)": ["t1_tr_p7"],
    "テントマップ": [f"t1_tent_p{k}" for k in range(1, 8)] + ["t1_tent_ff"],
    "矩形波": [f"t1_sq_p{k}" for k in range(1, 8)],
    "ノコギリ波": [f"t1_saw_p{k}" for k in range(1, 8)],
    "周期関数 |x|": [f"t1_vee_p{k}" for k in range(1, 8)],
    "周期関数 1 − |x|": [f"t1_cap_p{k}" for k in range(1, 8)],
}
BY_KEY = {t.key: t for t in ex_transform.REGISTRY}

st.title("演習：いろいろな周期関数のグラフ")
st.caption("グラフを見て式を読む。平行移動・拡大縮小を、y = f(x − a)、y = f(x) + b、y = f(A(x − a)) … のパターン別に練習する")
fam = st.radio("関数", list(FAMILIES), horizontal=True, key="ts_periodic_family")
st.caption("パターン:1. y = f(x − a)　2. y = f(x) + b　3. y = f(A(x − a))　4. y = f(Ax) + b　"
           "5. y = f(x − a) + b　6. y = f(A(x − a)) + b　7. y = L × (1〜6)")
REGISTRY = [BY_KEY[k] for k in FAMILIES[fam]]
render(f"ts_periodic_{list(FAMILIES).index(fam)}", REGISTRY, f"いろいろな周期関数のグラフ({fam})")
