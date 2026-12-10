"""
画面デザイン用の部品をまとめたモジュール

スタイルシートの読み込みと、ヒーロー・セクション見出し・指標カードの
HTML を作る関数を提供する。
"""

from html import escape
from pathlib import Path

import streamlit as st

# スタイルシートの場所
STYLE_PATH = Path(__file__).parent / "assets" / "style.css"

def _icon(cls: str) -> str:
    """四つの円を組み合わせたアイコン（見出しの飾り）を作る。

    st.html は安全のため <svg> や <img> を取り除くため、
    形と色は style.css の .clover-icon で描画する。
    """
    return f'<div class="clover-icon {cls}" aria-hidden="true"></div>'


def load_css() -> None:
    """スタイルシートをページに読み込む。"""
    css = STYLE_PATH.read_text(encoding="utf-8")
    st.html(f"<style>{css}</style>")


def hero(title: str, description: str) -> None:
    """ページ上部のタイトル部分を表示する。"""
    icon = _icon("hero-icon")
    st.html(
        f"""
        <section class="hero">
          {icon}
          <h1>{escape(title)}</h1>
          <p>{escape(description)}</p>
        </section>
        """
    )


def section_header(title: str, description: str) -> None:
    """セクションの見出し（アイコン・タイトル・説明文）を表示する。"""
    icon = _icon("section-icon")
    st.html(
        f"""
        <div class="section-header">
          {icon}
          <h2>{escape(title)}</h2>
          <p>{escape(description)}</p>
        </div>
        """
    )


def footer(text: str) -> None:
    """ページ下部のフッター（クレジット表記など）を表示する。"""
    st.html(f'<footer class="page-footer">{escape(text)}</footer>')


def sub_header(title: str) -> None:
    """セクション内の小見出し（統計サマリーなど）を表示する。"""
    st.html(f'<h3 class="sub-header">{escape(title)}</h3>')


def card_title(title: str) -> None:
    """カード内の見出し（グラフのタイトルと同じ見た目）を表示する。"""
    st.html(f'<div class="card-title">{escape(title)}</div>')


def kpi_cards(cards: list[dict]) -> None:
    """指標カードを横に並べて表示する（画面幅に応じて自動で折り返す）。

    cards の各要素: {"label": 見出し, "value": 数値の文字列, "note": タグに表示する補足}
    """
    items = "".join(
        f"""
        <div class="kpi-card">
          <div class="kpi-label">{escape(c["label"])}</div>
          <div class="kpi-value">{escape(c["value"])}</div>
          <span class="pill">{escape(c["note"])}</span>
        </div>
        """
        for c in cards
    )
    st.html(f'<div class="kpi-grid">{items}</div>')
