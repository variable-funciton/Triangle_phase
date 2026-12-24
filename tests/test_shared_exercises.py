"""Project-TS と同じ型(exercises/shared/)の演習のテスト:  python -m tests.test_shared_exercises

演習のページに載せた型について、たくさんのセット番号で問題を作り、
  - 選択肢が 4 つで重ならず、正解がちょうど 1 つ
  - LaTeX 一式(問題・解答)が作れる
ことを確かめる。答えの数値の検証は Project-TS の tests/check_trig1.py・check_trig_eq.py・check_transform.py が受け持つ
(ファイルは同じなので、そちらで確かめた内容がそのまま当てはまる)。
"""
import sys
import types

if "streamlit" not in sys.modules:
    st = types.ModuleType("streamlit")
    st.cache_data = lambda *a, **k: (a[0] if a and callable(a[0]) else (lambda f: f))
    sys.modules["streamlit"] = st

from exercises.shared import ex_transform, ex_trig1, ex_trig_eq  # noqa: E402
from exercises.shared.ex_core import build, latex_files, rng_for  # noqa: E402

KEYS1 = ["t1_id_sum", "t1_id_simplify", "t1_area_r", "t1_quad", "t1_quad_sub", "t1_quad_ineq", "t1_quad_tan"]
TYPES = [t for t in ex_trig1.REGISTRY if t.key in KEYS1] + ex_trig_eq.REGISTRY \
    + [t for t in ex_transform.REGISTRY if not any(t.key == f"t1_tr_p{k}" for k in range(1, 7))]
N = 40


def test_shared_types():
    assert len(TYPES) == 7 + 5 + 37, len(TYPES)
    for t in TYPES:
        probs = []
        for seed in range(1, N + 1):
            p = build(t, rng_for(seed, 0, 0, t.key))
            texs = [c.tex for c in p.choices]
            assert len(p.choices) == 4, (t.key, seed)
            assert len(set(texs)) == 4, (t.key, seed, texs)
            assert sum(c.correct for c in p.choices) == 1, (t.key, seed)
            probs.append(p)
        files = latex_files(probs[:6], t.name, 1)
        assert all(isinstance(v, str) and v for v in files.values()), t.key


if __name__ == "__main__":
    test_shared_types()
    print(f"shared exercises: {len(TYPES)} types ok")
