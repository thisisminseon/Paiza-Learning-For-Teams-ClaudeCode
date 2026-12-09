"""
消費者物価指数（CPI）の取得・グラフ・画面表示をまとめたモジュール

e-Stat API から全国・総合の消費者物価指数を取得し、
直近12か月分の指標・グラフ・データ表をダッシュボードに表示する。

API仕様: https://www.e-stat.go.jp/api/api-info/e-stat-manual3-0
"""

import pandas as pd
import plotly.graph_objects as go
import requests
import streamlit as st

from i18n import t
from ui import card_title, kpi_cards, section_header, sub_header

# ===== e-Stat API の設定 =====

# e-Stat API（JSON形式）のベースURL
BASE_URL = "https://api.e-stat.go.jp/rest/3.0/app/json"

# 消費者物価指数（2025年基準）の統計表ID
CPI_STATS_DATA_ID = "0004052037"

# 統計表内の分類コード
CPI_AREA_NATIONAL = "00000"  # 地域: 全国
CPI_ITEM_ALL = "0001"  # 品目: 総合
CPI_TAB_INDEX = "1"  # 表章項目: 指数
CPI_TAB_YOY = "3"  # 表章項目: 前年同月比（%）

# 表示する月数
MONTHS = 12

# ===== グラフの配色 =====
# 系列は1つだけなので1色。画面デザインに合わせた紫を使う
# （ライト／ダーク各モードの背景に合わせて明るさを調整した値）
SERIES_COLOR = {"light": "#6e5bf0", "dark": "#9887ef"}
# 基準線（2025年＝100、0%）は目立たせないよう灰色にする
REFERENCE_COLOR = {"light": "#9c9c9c", "dark": "#666666"}
# グラフ内の文字の色とフォント（画面の本文と合わせる）
CHART_TEXT_COLOR = {"light": "#6b6b80", "dark": "#b8b8c8"}
CHART_GRID_COLOR = {"light": "#ecebf5", "dark": "#33334a"}
CHART_FONT = "Noto Sans JP, Noto Sans KR, sans-serif"


class EstatError(Exception):
    """e-Stat API の呼び出しに失敗したときの例外。

    メッセージにはリクエストURL（アプリケーションIDを含む）を入れないこと。
    """


# ===== データ取得 =====


def _get_stats_data(app_id: str, params: dict) -> list[dict]:
    """統計データ取得API（getStatsData）を呼び出し、値の一覧を返す。"""
    query = {"appId": app_id, **params}
    try:
        res = requests.get(f"{BASE_URL}/getStatsData", params=query, timeout=30)
        res.raise_for_status()
    except requests.RequestException as e:
        # 例外メッセージにはURL（=APIキー）が含まれるため、種類だけを伝える
        raise EstatError(f"通信エラー（{type(e).__name__}）") from None

    body = res.json()["GET_STATS_DATA"]
    result = body["RESULT"]
    # STATUS 0 は正常終了、それ以外はエラーまたは該当データなし
    if int(result["STATUS"]) != 0:
        raise EstatError(f"APIエラー（{result['STATUS']}）: {result['ERROR_MSG']}")

    values = body["STATISTICAL_DATA"]["DATA_INF"]["VALUE"]
    # 値が1件だけの場合は辞書で返ってくるため、リストにそろえる
    return values if isinstance(values, list) else [values]


def _is_monthly(time_code: str) -> bool:
    """時間軸コードが月次データかどうかを判定する。

    月次は「YYYY00MMMM」形式（例: 2026001010 = 2026年10月）、
    年次は「YYYY000000」形式になっている。
    """
    month = time_code[6:8]
    return time_code[4:6] == "00" and month != "00" and month == time_code[8:10]


@st.cache_data(ttl=60 * 60 * 6, show_spinner=False)
def fetch_cpi_monthly(app_id: str, months: int = MONTHS) -> pd.DataFrame:
    """全国・総合の消費者物価指数を直近 months か月分取得する。

    API呼び出しを減らすため、結果は6時間キャッシュする。

    戻り値の列:
        date: 対象月（月初の日付）
        index: 指数（2025年=100）
        yoy: 前年同月比（%）
    """
    values = _get_stats_data(
        app_id,
        {
            "statsDataId": CPI_STATS_DATA_ID,
            "cdArea": CPI_AREA_NATIONAL,
            "cdCat01": CPI_ITEM_ALL,
            "cdTab": f"{CPI_TAB_INDEX},{CPI_TAB_YOY}",
        },
    )

    rows = []
    for v in values:
        time_code = v["@time"]
        # 年次データや、数値でない値（「-」など）は除外する
        if not _is_monthly(time_code):
            continue
        try:
            value = float(v["$"])
        except ValueError:
            continue
        rows.append({"time": time_code, "tab": v["@tab"], "value": value})

    if not rows:
        raise EstatError("該当する月次データがありません")

    # 表章項目（指数・前年同月比）を列に展開する
    df = pd.DataFrame(rows).pivot(index="time", columns="tab", values="value")
    df = df.rename(columns={CPI_TAB_INDEX: "index", CPI_TAB_YOY: "yoy"})
    # 指数が公表されている月だけを残す（東京都区部の速報のみの月などを除く）
    df = df.dropna(subset=["index"]).reset_index()

    df["date"] = pd.to_datetime(df["time"].str[:4] + "-" + df["time"].str[6:8] + "-01")
    df = df.sort_values("date").tail(months)
    return df[["date", "index", "yoy"]].reset_index(drop=True)


# ===== グラフ =====


def _theme_mode() -> str:
    """閲覧者の表示テーマ（light / dark）を返す。判定できない場合は light。"""
    try:
        return "dark" if st.context.theme.type == "dark" else "light"
    except AttributeError:
        return "light"


def _axis_ticks(df: pd.DataFrame, labels: list[str], lang: str) -> tuple[list, list]:
    """横軸の目盛り（位置と表示する文字）を作る。

    スマートフォンの狭い画面でも重ならないよう、最新月を含めて1か月おきに表示する。
    文字は「10月」のように短くし、年が変わる目盛りにだけ2行目に年を添える
    （隣り合う目盛りの年同士がぶつからないよう、最初の目盛りには付けない。
    期間中に年が変わらない場合だけ、最初の目盛りに年を付ける）。
    各月の正確な年月はホバーで確認できる。
    """
    n = len(labels)
    shown = [i for i in range(n) if (n - 1 - i) % 2 == 0]
    dates = list(df["date"])

    # 年を添える目盛りを決める
    with_year = {
        i for prev, i in zip(shown, shown[1:]) if dates[i].year != dates[prev].year
    }
    if not with_year and shown:
        with_year = {shown[0]}

    vals, texts = [], []
    for i in shown:
        text = t("axis_month", lang).format(m=dates[i].month)
        if i in with_year:
            text += "<br>" + t("axis_year", lang).format(y=dates[i].year)
        vals.append(labels[i])
        texts.append(text)
    return vals, texts


def _base_layout(fig: go.Figure, ticks: tuple[list, list], height: int = 360) -> go.Figure:
    """グラフ共通のレイアウトを設定する。

    グラフのタイトルは、狭い画面でも折り返せるよう Plotly ではなく
    カードの見出し（ui.card_title）として表示する。

    height: グラフの高さ（px）
    """
    mode = _theme_mode()
    fig.update_layout(
        height=height,
        margin={"l": 8, "r": 24, "t": 24, "b": 8},
        showlegend=False,  # 系列が1つなので凡例は不要（タイトルで系列を示す）
        hovermode="x",
        # 背景は透明にして、カードの白をそのまま見せる
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"family": CHART_FONT, "color": CHART_TEXT_COLOR[mode]},
        hoverlabel={"font": {"family": CHART_FONT}},
    )
    fig.update_yaxes(gridcolor=CHART_GRID_COLOR[mode])
    # 縦の補助線は消し、横の補助線だけを控えめに残す
    # 軸の目盛りは _axis_ticks で間引いたものを水平に表示する
    fig.update_xaxes(
        showgrid=False,
        type="category",
        tickmode="array",
        tickvals=ticks[0],
        ticktext=ticks[1],
        tickangle=0,
    )
    return fig


def make_index_chart(df: pd.DataFrame, labels: list[str], lang: str) -> go.Figure:
    """指数の推移を折れ線グラフで作成する。

    labels: 各月の表示用ラベル（「2026年10月」など。ホバー時に表示）
    """
    mode = _theme_mode()
    color = SERIES_COLOR[mode]

    fig = go.Figure(
        go.Scatter(
            x=labels,
            y=df["index"],
            mode="lines+markers",
            line={"color": color, "width": 2},
            marker={"color": color, "size": 8},
            name=t("col_index", lang),
            hovertemplate="%{x}<br>" + t("col_index", lang) + " %{y:.1f}<extra></extra>",
        )
    )

    # 基準年（2025年＝100）の目安線
    fig.add_hline(
        y=100,
        line={"color": REFERENCE_COLOR[mode], "width": 1, "dash": "dot"},
        annotation_text=t("base_line_label", lang),
        annotation_position="top left",
        annotation_font_size=11,
    )

    # 最新月の値だけを直接表示する
    fig.add_annotation(
        x=labels[-1],
        y=df["index"].iloc[-1],
        text=f"{df['index'].iloc[-1]:.1f}",
        showarrow=False,
        # 前月より下がった場合は線と重ならないよう、点の下に表示する
        yshift=-16 if df["index"].iloc[-1] < df["index"].iloc[-2] else 16,
    )

    # 指数のグラフはメインのグラフとして、横幅いっぱい・高めに表示する
    fig = _base_layout(fig, _axis_ticks(df, labels, lang), height=500)
    fig.update_yaxes(tickformat=".1f")
    return fig


def make_yoy_chart(df: pd.DataFrame, labels: list[str], lang: str) -> go.Figure:
    """前年同月比の推移を棒グラフで作成する。

    labels の意味は make_index_chart と同じ。
    """
    mode = _theme_mode()
    color = SERIES_COLOR[mode]

    fig = go.Figure(
        go.Bar(
            x=labels,
            y=df["yoy"],
            marker={"color": color},
            name=t("col_yoy", lang),
            hovertemplate="%{x}<br>" + t("col_yoy", lang) + " %{y:+.1f}%<extra></extra>",
        )
    )

    # 最新月の値だけを直接表示する
    latest = df["yoy"].iloc[-1]
    fig.add_annotation(
        x=labels[-1],
        y=latest,
        text=f"{latest:+.1f}%",
        showarrow=False,
        yshift=12 if latest >= 0 else -12,
    )

    fig = _base_layout(fig, _axis_ticks(df, labels, lang))
    fig.update_layout(bargap=0.35, barcornerradius=4)
    # 0% の基準線を表示し、マイナスの月が出ても比較しやすくする
    fig.update_yaxes(
        ticksuffix="%",
        zeroline=True,
        zerolinecolor=REFERENCE_COLOR[mode],
        zerolinewidth=1,
    )
    return fig


# ===== 画面表示 =====


def _month_label(d: pd.Timestamp, lang: str) -> str:
    """日付を「2026年10月」のような表示用の文字列に変換する。"""
    return t("month_format", lang).format(y=d.year, m=d.month)


def render_cpi_section(app_id: str, lang: str) -> None:
    """消費者物価指数のセクション（指標・グラフ・データ表）を表示する。"""
    section_header(t("cpi_header", lang), t("cpi_desc", lang))

    try:
        with st.spinner(t("loading", lang)):
            df = fetch_cpi_monthly(app_id)
    except EstatError as e:
        st.error(f"{t('error_fetch', lang)} {e}")
        return

    labels = [_month_label(d, lang) for d in df["date"]]
    latest, prev = df.iloc[-1], df.iloc[-2]

    # ---- 最新月の指標 ----
    # 物価の上昇は良し悪しを一概に言えないため、増減の色分けはしない
    kpi_cards(
        [
            {
                "label": t("kpi_index", lang).format(month=labels[-1]),
                "value": f"{latest['index']:.1f}",
                "note": t("delta_prev_month", lang).format(v=latest["index"] - prev["index"]),
            },
            {
                "label": t("kpi_yoy", lang).format(month=labels[-1]),
                "value": f"{latest['yoy']:+.1f}%",
                "note": t("delta_prev_month_pt", lang).format(v=latest["yoy"] - prev["yoy"]),
            },
        ]
    )

    # ---- グラフ（指数・前年同月比）----
    # key に「card_」を付けると style.css のカードのデザインが適用される
    # 指数の折れ線グラフを横幅いっぱいに大きく表示し、その下に前年同月比を表示する
    with st.container(key="card_cpi_index"):
        card_title(t("chart_index_title", lang))
        st.plotly_chart(make_index_chart(df, labels, lang), width="stretch")
    with st.container(key="card_cpi_yoy"):
        card_title(t("chart_yoy_title", lang))
        st.plotly_chart(make_yoy_chart(df, labels, lang), width="stretch")

    # ---- データ表 ----
    # 折りたたまずに、グラフと同じカードの中に常に表示する
    with st.container(key="card_cpi_table"):
        card_title(t("table_title", lang))
        table = pd.DataFrame(
            {
                t("col_month", lang): labels,
                t("col_index", lang): df["index"],
                t("col_yoy", lang): df["yoy"],
            }
        )
        st.dataframe(
            table,
            hide_index=True,
            width="stretch",
            # 内部でスクロールさせず、全行を表示する高さにする（1行35px＋見出し行＋枠線）
            height=(len(table) + 1) * 35 + 3,
            column_config={
                t("col_index", lang): st.column_config.NumberColumn(format="%.1f"),
                t("col_yoy", lang): st.column_config.NumberColumn(format="%+.1f%%"),
            },
        )

    # ---- 統計サマリー ----
    render_cpi_summary(df, labels, lang)

    st.caption(t("cpi_source", lang))


def render_cpi_summary(df: pd.DataFrame, labels: list[str], lang: str) -> None:
    """表示期間（12か月）の指数の統計サマリー（平均・最高・最低・期間中の変化）を表示する。"""
    sub_header(t("summary_title", lang))

    i_max = int(df["index"].idxmax())
    i_min = int(df["index"].idxmin())
    first, last = df["index"].iloc[0], df["index"].iloc[-1]

    kpi_cards(
        [
            {
                "label": t("summary_avg", lang),
                "value": f"{df['index'].mean():.1f}",
                "note": t("summary_avg_note", lang),
            },
            {
                "label": t("summary_max", lang),
                "value": f"{df['index'].iloc[i_max]:.1f}",
                "note": labels[i_max],
            },
            {
                "label": t("summary_min", lang),
                "value": f"{df['index'].iloc[i_min]:.1f}",
                "note": labels[i_min],
            },
            {
                "label": t("summary_change", lang),
                "value": f"{last - first:+.1f}",
                "note": t("summary_change_rate", lang).format(v=(last / first - 1) * 100),
            },
        ]
    )
