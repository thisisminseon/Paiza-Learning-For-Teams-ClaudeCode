"""
景気動向指数（CI・一致指数）の取得・グラフ・画面表示をまとめたモジュール

e-Stat API から内閣府「景気動向指数」の一致指数（CI、2020年＝100）を取得し、
指定した期間の推移を折れ線グラフで表示する。

API の呼び出しやグラフの共通設定は fetch_cpi.py のものを使う。
"""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from fetch_cpi import (
    SERIES_COLOR,
    EstatError,
    _axis_ticks,
    _base_layout,
    _get_stats_data,
    _is_monthly,
    _month_label,
    _theme_mode,
)
from i18n import t
from ui import card_title, section_header

# ===== e-Stat API の設定 =====

# 景気動向指数（長期系列）の統計表ID
CI_STATS_DATA_ID = "0003446461"

# 統計表内の分類コード
CI_TAB_CI = "100"  # 表章項目: CI指数（2020年＝100）
CI_ITEM_COINCIDENT = "110"  # 分類: 一致指数

# 表示する期間（開始月・終了月）
CI_START = "2024-08"
CI_END = "2025-07"


# ===== データ取得 =====


def _time_code(year_month: str) -> str:
    """「2024-08」を e-Stat の時間軸コード「2024000808」に変換する。"""
    year, month = year_month.split("-")
    return f"{year}00{month}{month}"


@st.cache_data(ttl=60 * 60 * 6, show_spinner=False)
def fetch_ci_monthly(app_id: str, start: str = CI_START, end: str = CI_END) -> pd.DataFrame:
    """景気動向指数（CI・一致指数）を start～end の期間で取得する。

    API呼び出しを減らすため、結果は6時間キャッシュする。

    戻り値の列:
        date: 対象月（月初の日付）
        value: 一致指数（2020年=100）
    """
    values = _get_stats_data(
        app_id,
        {
            "statsDataId": CI_STATS_DATA_ID,
            "cdTab": CI_TAB_CI,
            "cdCat01": CI_ITEM_COINCIDENT,
            "cdTimeFrom": _time_code(start),
            "cdTimeTo": _time_code(end),
        },
    )

    rows = []
    for v in values:
        time_code = v["@time"]
        if not _is_monthly(time_code):
            continue
        try:
            value = float(v["$"])
        except ValueError:
            continue
        date = pd.Timestamp(year=int(time_code[:4]), month=int(time_code[6:8]), day=1)
        rows.append({"date": date, "value": value})

    if not rows:
        raise EstatError("該当する月次データがありません")

    return pd.DataFrame(rows).sort_values("date").reset_index(drop=True)


# ===== グラフ =====


def make_ci_chart(df: pd.DataFrame, labels: list[str], lang: str) -> go.Figure:
    """一致指数の推移を折れ線グラフで作成する。

    labels: 各月の表示用ラベル（「2025年7月」など。ホバー時に表示）
    """
    color = SERIES_COLOR[_theme_mode()]

    fig = go.Figure(
        go.Scatter(
            x=labels,
            y=df["value"],
            mode="lines+markers",
            line={"color": color, "width": 2},
            marker={"color": color, "size": 8},
            name=t("ci_series", lang),
            hovertemplate="%{x}<br>" + t("ci_series", lang) + " %{y:.1f}<extra></extra>",
        )
    )

    # 最新月の値だけを直接表示する
    # 前月より下がった場合は線と重ならないよう、点の下に表示する
    latest = df["value"].iloc[-1]
    went_down = len(df) > 1 and latest < df["value"].iloc[-2]
    fig.add_annotation(
        x=labels[-1],
        y=latest,
        text=f"{latest:.1f}",
        showarrow=False,
        yshift=-16 if went_down else 16,
    )

    # 消費者物価指数の折れ線グラフと同じく、横幅いっぱい・高めに表示する
    fig = _base_layout(fig, _axis_ticks(df, labels, lang), height=500)
    fig.update_yaxes(tickformat=".1f")
    return fig


# ===== 画面表示 =====


def render_ci_section(app_id: str, lang: str) -> None:
    """景気動向指数のセクション（見出し・一致指数のグラフ）を表示する。"""
    try:
        with st.spinner(t("loading", lang)):
            df = fetch_ci_monthly(app_id)
    except EstatError as e:
        st.error(f"{t('error_fetch', lang)} {e}")
        return

    labels = [_month_label(d, lang) for d in df["date"]]

    # 見出しの期間は、実際に取得できたデータの最初と最後の月から作る
    section_header(
        t("ci_header", lang).format(start=labels[0], end=labels[-1]),
        t("ci_desc", lang),
    )

    with st.container(key="card_ci_chart"):
        card_title(t("ci_chart_title", lang))
        st.plotly_chart(make_ci_chart(df, labels, lang), width="stretch")

    st.caption(t("ci_source", lang))
