import streamlit as st
from typing import List, Optional, Dict, Tuple

st.set_page_config(
    page_title="🎸 左利きギターコード検索",
    page_icon="🎸",
    layout="wide",
)

st.markdown("""
<style>
  .chord-wrap { text-align:center; padding:6px 4px; }
  .diff-stars  { font-size:12px; color:#e08000; letter-spacing:1px; }
  .prog-label  { font-size:13px; font-weight:bold; color:#333; margin-bottom:4px; }
  .prog-arrow  { font-size:28px; color:#aaa; text-align:center; padding-top:50px; }
  hr.thin      { border:none; border-top:1px solid #ddd; margin:8px 0; }
</style>
""", unsafe_allow_html=True)

# ============================================================
# コードデータベース
# voicing: [E6, A5, D4, G3, B2, e1]  (6弦→1弦)
# -1=ミュート  0=開放  正数=フレット番号
# barre: {"fret": n, "from_str": 開始弦(0=6弦), "to_str": 終了弦(5=1弦)}
# difficulty: 1-10
# ============================================================
CHORD_DB: Dict[str, List[Dict]] = {
    "C": [
        {"label":"C (オープン)",       "voicing":[-1,3,2,0,1,0], "fingers":[0,3,2,0,1,0], "barre":None,                               "difficulty":2},
        {"label":"C (Aフォーム 3f)",   "voicing":[-1,3,5,5,5,3], "fingers":[0,1,3,4,2,1], "barre":{"fret":3,"from_str":1,"to_str":5}, "difficulty":6},
    ],
    "Cm": [
        {"label":"Cm (バレー 3f)",     "voicing":[-1,3,5,5,4,3], "fingers":[0,1,3,4,2,1], "barre":{"fret":3,"from_str":1,"to_str":5}, "difficulty":6},
    ],
    "C7": [
        {"label":"C7 (オープン)",      "voicing":[-1,3,2,3,1,0], "fingers":[0,3,2,4,1,0], "barre":None,                               "difficulty":3},
    ],
    "Cadd9": [
        {"label":"Cadd9",             "voicing":[-1,3,2,0,3,0], "fingers":[0,3,2,0,4,0], "barre":None,                               "difficulty":3},
    ],
    "C#": [
        {"label":"C# (バレー 9f)",     "voicing":[9,11,11,10,9,9],"fingers":[1,3,4,2,1,1], "barre":{"fret":9,"from_str":0,"to_str":5},"difficulty":7},
    ],
    "C#m": [
        {"label":"C#m (バレー 4f)",    "voicing":[-1,4,6,6,5,4], "fingers":[0,1,3,4,2,1], "barre":{"fret":4,"from_str":1,"to_str":5}, "difficulty":6},
    ],
    "D": [
        {"label":"D (オープン)",       "voicing":[-1,-1,0,2,3,2], "fingers":[0,0,0,1,3,2], "barre":None,                               "difficulty":2},
        {"label":"D (Eフォーム 5f)",   "voicing":[5,7,7,6,5,5],  "fingers":[1,3,4,2,1,1], "barre":{"fret":5,"from_str":0,"to_str":5}, "difficulty":6},
    ],
    "Dm": [
        {"label":"Dm (オープン)",      "voicing":[-1,-1,0,2,3,1], "fingers":[0,0,0,2,3,1], "barre":None,                               "difficulty":2},
    ],
    "D7": [
        {"label":"D7 (オープン)",      "voicing":[-1,-1,0,2,1,2], "fingers":[0,0,0,2,1,3], "barre":None,                               "difficulty":2},
    ],
    "Dsus4": [
        {"label":"Dsus4",             "voicing":[-1,-1,0,2,3,3], "fingers":[0,0,0,1,2,3],  "barre":None,                               "difficulty":2},
    ],
    "D#": [
        {"label":"D# (バレー 6f)",     "voicing":[6,8,8,7,6,6],  "fingers":[1,3,4,2,1,1], "barre":{"fret":6,"from_str":0,"to_str":5}, "difficulty":6},
    ],
    "E": [
        {"label":"E (オープン)",       "voicing":[0,2,2,1,0,0],  "fingers":[0,2,3,1,0,0], "barre":None,                               "difficulty":1},
    ],
    "Em": [
        {"label":"Em (オープン)",      "voicing":[0,2,2,0,0,0],  "fingers":[0,2,3,0,0,0], "barre":None,                               "difficulty":1},
    ],
    "E7": [
        {"label":"E7 (オープン)",      "voicing":[0,2,0,1,0,0],  "fingers":[0,2,0,1,0,0], "barre":None,                               "difficulty":1},
    ],
    "Em7": [
        {"label":"Em7 (オープン)",     "voicing":[0,2,0,0,0,0],  "fingers":[0,2,0,0,0,0], "barre":None,                               "difficulty":1},
    ],
    "F": [
        {"label":"F (バレー 1f)",      "voicing":[1,3,3,2,1,1],  "fingers":[1,3,4,2,1,1], "barre":{"fret":1,"from_str":0,"to_str":5}, "difficulty":5},
        {"label":"F (簡易版 4弦)",     "voicing":[-1,-1,3,2,1,1], "fingers":[0,0,4,3,1,1], "barre":{"fret":1,"from_str":4,"to_str":5}, "difficulty":3},
    ],
    "Fm": [
        {"label":"Fm (バレー 1f)",     "voicing":[1,3,3,1,1,1],  "fingers":[1,3,4,1,1,1], "barre":{"fret":1,"from_str":0,"to_str":5}, "difficulty":6},
    ],
    "F#": [
        {"label":"F# (バレー 2f)",     "voicing":[2,4,4,3,2,2],  "fingers":[1,3,4,2,1,1], "barre":{"fret":2,"from_str":0,"to_str":5}, "difficulty":5},
    ],
    "F#m": [
        {"label":"F#m (バレー 2f)",    "voicing":[2,4,4,2,2,2],  "fingers":[1,3,4,1,1,1], "barre":{"fret":2,"from_str":0,"to_str":5}, "difficulty":6},
    ],
    "F#m7": [
        {"label":"F#m7 (バレー 2f)",   "voicing":[2,4,2,2,2,2],  "fingers":[1,3,1,1,1,1], "barre":{"fret":2,"from_str":0,"to_str":5}, "difficulty":5},
    ],
    "G": [
        {"label":"G (オープン型1)",    "voicing":[3,2,0,0,0,3],  "fingers":[2,1,0,0,0,3], "barre":None,                               "difficulty":2},
        {"label":"G (オープン型2)",    "voicing":[3,2,0,0,3,3],  "fingers":[2,1,0,0,3,4], "barre":None,                               "difficulty":3},
    ],
    "Gm": [
        {"label":"Gm (バレー 3f)",     "voicing":[3,5,5,3,3,3],  "fingers":[1,3,4,1,1,1], "barre":{"fret":3,"from_str":0,"to_str":5}, "difficulty":6},
    ],
    "G7": [
        {"label":"G7 (オープン)",      "voicing":[3,2,0,0,0,1],  "fingers":[3,2,0,0,0,1], "barre":None,                               "difficulty":2},
    ],
    "Gadd9": [
        {"label":"Gadd9",             "voicing":[3,2,0,2,3,3],  "fingers":[2,1,0,0,3,4], "barre":None,                               "difficulty":3},
    ],
    "A": [
        {"label":"A (オープン)",       "voicing":[-1,0,2,2,2,0], "fingers":[0,0,1,2,3,0], "barre":None,                               "difficulty":2},
    ],
    "Am": [
        {"label":"Am (オープン)",      "voicing":[-1,0,2,2,1,0], "fingers":[0,0,2,3,1,0], "barre":None,                               "difficulty":1},
    ],
    "A7": [
        {"label":"A7 (オープン)",      "voicing":[-1,0,2,0,2,0], "fingers":[0,0,1,0,2,0], "barre":None,                               "difficulty":1},
    ],
    "Am7": [
        {"label":"Am7 (オープン)",     "voicing":[-1,0,2,0,1,0], "fingers":[0,0,2,0,1,0], "barre":None,                               "difficulty":1},
    ],
    "Asus2": [
        {"label":"Asus2",             "voicing":[-1,0,2,2,0,0], "fingers":[0,0,1,2,0,0], "barre":None,                               "difficulty":1},
    ],
    "Asus4": [
        {"label":"Asus4",             "voicing":[-1,0,2,2,3,0], "fingers":[0,0,1,2,3,0], "barre":None,                               "difficulty":2},
    ],
    "A#": [
        {"label":"A# (バレー 1f)",     "voicing":[-1,1,3,3,3,1], "fingers":[0,1,3,4,2,1], "barre":{"fret":1,"from_str":1,"to_str":5}, "difficulty":5},
    ],
    "B": [
        {"label":"B (バレー 2f)",      "voicing":[-1,2,4,4,4,2], "fingers":[0,1,3,4,2,1], "barre":{"fret":2,"from_str":1,"to_str":5}, "difficulty":5},
    ],
    "Bm": [
        {"label":"Bm (バレー 2f)",     "voicing":[-1,2,4,4,3,2], "fingers":[0,1,3,4,2,1], "barre":{"fret":2,"from_str":1,"to_str":5}, "difficulty":6},
    ],
    "B7": [
        {"label":"B7 (オープン)",      "voicing":[-1,2,1,2,0,2], "fingers":[0,2,1,3,0,4], "barre":None,                               "difficulty":3},
    ],
    "Bm7": [
        {"label":"Bm7 (バレー 2f)",    "voicing":[-1,2,4,2,3,2], "fingers":[0,1,3,1,2,1], "barre":{"fret":2,"from_str":1,"to_str":5}, "difficulty":5},
    ],
}

# ============================================================
# SVG コード図生成
# ============================================================
def chord_to_svg(voicing: List[int], barre: Optional[Dict],
                 title: str = "", left_hand: bool = True) -> str:
    """
    左利き用（left_hand=True）: 弦順を逆にして表示
    表示順 (左→右): e B G D A E
    """
    STRING_NAMES_LH = ["e","B","G","D","A","E"]   # 左利き（左から高い弦）
    STRING_NAMES_RH = ["E","A","D","G","B","e"]   # 右利き

    if left_hand:
        disp = list(reversed(voicing))
        labels = STRING_NAMES_LH
    else:
        disp = list(voicing)
        labels = STRING_NAMES_RH

    # 表示フレット範囲の計算
    active = [f for f in disp if f > 0]
    if not active:
        start_fret = 1
        n_frets = 5
        show_nut = True
    else:
        lo, hi = min(active), max(active)
        if lo <= 2:
            start_fret = 1
            show_nut = True
        else:
            start_fret = lo
            show_nut = False
        n_frets = max(5, hi - start_fret + 2)
    n_frets = min(n_frets, 6)

    # レイアウト定数
    CW = 26      # 弦間隔
    FH = 28      # フレット間隔
    ML = 36      # 左マージン（フレット番号用）
    MR = 12      # 右マージン
    MT = 58      # 上マージン（タイトル＋弦名）
    MB = 12      # 下マージン
    R  = 10      # ドット半径

    gw = CW * 5  # グリッド幅（6弦分 = 5間隔）
    W  = ML + gw + MR
    H  = MT + FH * n_frets + MB

    def sx(i: int) -> float:     # i番弦のx座標
        return ML + i * CW

    def ny(fret: int) -> float:  # フレットfretの音符y座標（フレット間の中央）
        return MT + (fret - start_fret + 0.5) * FH

    def ly(i: int) -> float:     # i番目のフレット線y座標（0=ナット位置）
        return MT + i * FH

    parts: List[str] = []
    parts.append(f'<svg width="{W}" height="{H}" xmlns="http://www.w3.org/2000/svg">')
    parts.append(f'<rect width="{W}" height="{H}" fill="white" rx="6"/>')

    # タイトル
    parts.append(
        f'<text x="{W/2}" y="20" text-anchor="middle" '
        f'font-family="Arial,sans-serif" font-size="15" font-weight="bold" fill="#111">'
        f'{title}</text>'
    )

    # 弦名ラベル
    for i, lbl in enumerate(labels):
        parts.append(
            f'<text x="{sx(i)}" y="42" text-anchor="middle" '
            f'font-family="Arial,sans-serif" font-size="11" fill="#555">{lbl}</text>'
        )

    # フレット番号（ハイポジション時）
    if not show_nut:
        parts.append(
            f'<text x="{ML-6}" y="{ly(0)+FH/2+4}" text-anchor="end" '
            f'font-family="Arial,sans-serif" font-size="11" fill="#555">{start_fret}f</text>'
        )

    # ナット or 上端線
    y0 = ly(0)
    if show_nut and start_fret == 1:
        parts.append(
            f'<line x1="{sx(0)}" y1="{y0}" x2="{sx(5)}" y2="{y0}" '
            f'stroke="#222" stroke-width="5" stroke-linecap="square"/>'
        )
    else:
        parts.append(
            f'<line x1="{sx(0)}" y1="{y0}" x2="{sx(5)}" y2="{y0}" '
            f'stroke="#999" stroke-width="1.5"/>'
        )

    # フレット線
    for i in range(1, n_frets + 1):
        y = ly(i)
        parts.append(
            f'<line x1="{sx(0)}" y1="{y}" x2="{sx(5)}" y2="{y}" '
            f'stroke="#bbb" stroke-width="1.5"/>'
        )

    # 弦（縦線）
    for i in range(6):
        x = sx(i)
        parts.append(
            f'<line x1="{x}" y1="{ly(0)}" x2="{x}" y2="{ly(n_frets)}" '
            f'stroke="#bbb" stroke-width="1.5"/>'
        )

    # バレー描画
    if barre:
        bf   = barre["fret"]
        # バレーの弦インデックスを表示用に変換
        if left_hand:
            b_lo = 5 - barre["to_str"]
            b_hi = 5 - barre["from_str"]
        else:
            b_lo = barre["from_str"]
            b_hi = barre["to_str"]
        if start_fret <= bf < start_fret + n_frets:
            by_  = ny(bf)
            bx1  = sx(b_lo)
            bx2  = sx(b_hi)
            blen = bx2 - bx1
            parts.append(
                f'<rect x="{bx1}" y="{by_-R}" width="{blen}" height="{2*R}" '
                f'rx="{R}" ry="{R}" fill="#222"/>'
            )

    # 音符ドット / ○ / ×
    for i, fret in enumerate(disp):
        x = sx(i)
        if fret == -1:
            # ミュート ×
            my = ly(0) - 14
            d  = 6
            parts.append(
                f'<line x1="{x-d}" y1="{my-d}" x2="{x+d}" y2="{my+d}" '
                f'stroke="#c00" stroke-width="2.5" stroke-linecap="round"/>'
            )
            parts.append(
                f'<line x1="{x+d}" y1="{my-d}" x2="{x-d}" y2="{my+d}" '
                f'stroke="#c00" stroke-width="2.5" stroke-linecap="round"/>'
            )
        elif fret == 0:
            # 開放弦 ○
            oy = ly(0) - 12
            parts.append(
                f'<circle cx="{x}" cy="{oy}" r="7" fill="none" stroke="#222" stroke-width="2"/>'
            )
        else:
            if start_fret <= fret < start_fret + n_frets:
                dot_y = ny(fret)
                # バレーで既にカバーされている場合はスキップ
                covered = False
                if barre:
                    orig = 5 - i if left_hand else i
                    if (fret == barre["fret"] and
                            barre["from_str"] <= orig <= barre["to_str"]):
                        covered = True
                if not covered:
                    parts.append(
                        f'<circle cx="{x}" cy="{dot_y}" r="{R}" fill="#222"/>'
                    )

    parts.append('</svg>')
    return "\n".join(parts)


# ============================================================
# 運指移動コスト計算
# ============================================================
def _active_positions(v: List[int]) -> List[Tuple[int, int]]:
    """弦インデックスとフレット番号のリスト（開放弦・ミュートを除く）"""
    return [(i, f) for i, f in enumerate(v) if f > 0]


def transition_cost(v1: List[int], v2: List[int], diff2: int) -> float:
    """v1→v2 の移動コスト（低いほど簡単）"""
    p1 = _active_positions(v1)
    p2 = _active_positions(v2)

    if not p1 or not p2:
        # どちらかが全開放・ミュートなら固有難易度だけ
        return diff2 * 0.5

    # 各音符の最近傍コスト
    move_cost = 0.0
    for s2, f2 in p2:
        min_d = min(abs(s1 - s2) + abs(f1 - f2) for s1, f1 in p1)
        move_cost += min_d

    # ポジション移動（重心差）
    center1 = sum(f for _, f in p1) / len(p1)
    center2 = sum(f for _, f in p2) / len(p2)
    pos_shift = abs(center1 - center2)

    return pos_shift * 1.5 + move_cost + diff2 * 0.4


def best_voicing_idx(chord_name: str, from_voicing: List[int]) -> int:
    """from_voicing を直前フォームとして、chord_name の最適フォームインデックスを返す"""
    voicings = CHORD_DB.get(chord_name, [])
    if not voicings:
        return 0
    best_i = 0
    best_c = float("inf")
    for i, v in enumerate(voicings):
        c = transition_cost(from_voicing, v["voicing"], v["difficulty"])
        if c < best_c:
            best_c, best_i = c, i
    return best_i


# ============================================================
# セッションステート初期化
# ============================================================
if "prog_chords" not in st.session_state:
    st.session_state.prog_chords: List[str]  = []
if "prog_vidx" not in st.session_state:
    st.session_state.prog_vidx:  List[int]   = []

# ============================================================
# UI
# ============================================================
st.title("🎸 左利きギターコード検索")
st.caption("左利き用ミラー表示　｜　コード進行の最適フォーム自動提案")

chord_names = sorted(CHORD_DB.keys())

# ── タブ構成 ──────────────────────────────────────────
tab_search, tab_prog = st.tabs(["🔍 コード検索", "🎵 コード進行"])

# ======================================================
# タブ1：コード検索
# ======================================================
with tab_search:
    col_sel, col_btn = st.columns([3, 1])
    with col_sel:
        sel = st.selectbox("コード名を選択", [""] + chord_names, label_visibility="collapsed",
                           placeholder="コードを選ぼう…")
    with col_btn:
        add_btn = st.button("➕ 進行に追加", use_container_width=True,
                            disabled=(not sel))

    if add_btn and sel:
        # 進行に追加：直前フォームから最適フォームを選ぶ
        if st.session_state.prog_chords:
            last_c = st.session_state.prog_chords[-1]
            last_i = st.session_state.prog_vidx[-1]
            last_v = CHORD_DB[last_c][last_i]["voicing"]
            vi = best_voicing_idx(sel, last_v)
        else:
            vi = 0  # 最初は難易度最小フォーム
            best_d = min(CHORD_DB[sel], key=lambda x: x["difficulty"])
            vi = CHORD_DB[sel].index(best_d)
        st.session_state.prog_chords.append(sel)
        st.session_state.prog_vidx.append(vi)
        st.toast(f"「{sel}」を進行に追加しました", icon="✅")

    if sel:
        st.markdown(f"### {sel} のコードフォーム")
        voicings = CHORD_DB[sel]
        cols = st.columns(min(len(voicings), 4))
        for col, v in zip(cols, voicings):
            with col:
                svg = chord_to_svg(v["voicing"], v["barre"], title=v["label"])
                st.markdown(
                    f'<div class="chord-wrap">{svg}</div>',
                    unsafe_allow_html=True
                )
                stars = "★" * v["difficulty"] + "☆" * (10 - v["difficulty"])
                st.markdown(
                    f'<p class="diff-stars">難易度: {stars}</p>',
                    unsafe_allow_html=True
                )
    else:
        st.info("コード名を選択するとコード図が表示されます。")

# ======================================================
# タブ2：コード進行
# ======================================================
with tab_prog:
    st.markdown("#### コード進行ビルダー")
    st.caption("コード検索タブで「進行に追加」すると、指の移動が少ない最適フォームが自動選択されます。")

    if not st.session_state.prog_chords:
        st.info("コード検索タブでコードを追加してください。")
    else:
        prog = st.session_state.prog_chords
        vidx = st.session_state.prog_vidx

        # ── コード図を横並び表示 ──
        n = len(prog)
        # 矢印込みで列数を計算 (コード列 + 矢印列)
        display_units = n * 2 - 1 if n > 1 else 1
        cols = st.columns(display_units)

        col_i = 0
        for pi, (cname, vi) in enumerate(zip(prog, vidx)):
            with cols[col_i]:
                v = CHORD_DB[cname][vi]
                svg = chord_to_svg(v["voicing"], v["barre"], title=cname)
                st.markdown(
                    f'<div class="chord-wrap">{svg}</div>',
                    unsafe_allow_html=True
                )
                # フォーム変更セレクト
                options = [vv["label"] for vv in CHORD_DB[cname]]
                new_vi = st.selectbox(
                    "フォーム",
                    options=list(range(len(options))),
                    format_func=lambda x, opts=options: opts[x],
                    index=vi,
                    key=f"vi_{pi}",
                    label_visibility="collapsed",
                )
                if new_vi != vi:
                    st.session_state.prog_vidx[pi] = new_vi
                    st.rerun()

                # 削除ボタン
                if st.button("🗑", key=f"del_{pi}", help="このコードを削除"):
                    st.session_state.prog_chords.pop(pi)
                    st.session_state.prog_vidx.pop(pi)
                    st.rerun()

            col_i += 1

            # 矢印
            if pi < n - 1:
                with cols[col_i]:
                    st.markdown('<p class="prog-arrow">→</p>', unsafe_allow_html=True)
                col_i += 1

        st.markdown("---")
        col_a, col_b, col_c = st.columns([2, 2, 1])
        with col_a:
            # 再最適化ボタン
            if st.button("🔄 全フォームを自動最適化", use_container_width=True):
                for pi in range(1, len(prog)):
                    prev_c = prog[pi - 1]
                    prev_v = CHORD_DB[prev_c][st.session_state.prog_vidx[pi - 1]]["voicing"]
                    st.session_state.prog_vidx[pi] = best_voicing_idx(prog[pi], prev_v)
                st.rerun()
        with col_b:
            pass
        with col_c:
            if st.button("🗑 全削除", use_container_width=True):
                st.session_state.prog_chords = []
                st.session_state.prog_vidx   = []
                st.rerun()

        # ── 移動距離テーブル ──
        if n >= 2:
            st.markdown("##### 各コード間の移動難易度")
            for pi in range(1, n):
                c1, c2 = prog[pi-1], prog[pi]
                v1 = CHORD_DB[c1][vidx[pi-1]]["voicing"]
                v2 = CHORD_DB[c2][vidx[pi]]["voicing"]
                cost = transition_cost(v1, v2, CHORD_DB[c2][vidx[pi]]["difficulty"])
                bar_len = min(int(cost * 3), 30)
                bar = "▓" * bar_len
                st.markdown(
                    f"**{c1} → {c2}** : `{bar}` (スコア {cost:.1f})"
                )
