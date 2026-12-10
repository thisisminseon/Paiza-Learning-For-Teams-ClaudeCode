"""
国内経済指標ダッシュボード

起動方法:
    streamlit run dashboard.py
"""

import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

from fetch_ci import render_ci_section
from fetch_cpi import render_cpi_section
from i18n import DEFAULT_LANG, t
from ui import footer, hero, load_css

# .env ファイルから環境変数を読み込む
load_dotenv()

# ブラウザのタブに表示するアイコン（起動場所に関係なく読み込めるよう絶対パスで指定）
FAVICON_PATH = Path(__file__).parent / "assets" / "favicon.png"

# e-Stat API のアプリケーションID
ESTAT_API_KEY = os.getenv("ESTAT_API_KEY")

# 現在の表示言語（言語切替機能の追加時にセッション状態から取得する予定）
lang = st.session_state.get("lang", DEFAULT_LANG)

# ページ全体の設定（ブラウザのタブに表示されるタイトルなど）
st.set_page_config(
    page_title=t("app_title", lang),
    page_icon=str(FAVICON_PATH),
    layout="wide",
)

# デザイン（色・フォント・カードの動きなど）を読み込む
load_css()

# ページ上部のタイトル部分
hero(t("app_title", lang), t("hero_desc", lang))

# アプリケーションIDが未設定の場合はエラーを表示して処理を中断する
if not ESTAT_API_KEY:
    st.error(t("error_no_app_id", lang))
    st.stop()

# 消費者物価指数（全国・総合）の指標・グラフ・データ表
render_cpi_section(ESTAT_API_KEY, lang)

# 景気動向指数（一致指数）の推移
render_ci_section(ESTAT_API_KEY, lang)

# ページ下部のクレジット表記（e-Stat API の利用規約で表示が求められている）
footer(t("estat_credit", lang))
