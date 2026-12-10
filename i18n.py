"""
多言語対応モジュール

画面に表示されるテキストはすべてここで管理する。
言語を追加・修正する場合は TRANSLATIONS 辞書を編集すること。
"""

# 既定の表示言語（日本語）
DEFAULT_LANG = "ja"

# 対応言語の一覧（言語コード: 表示名）
LANGUAGES = {
    "ja": "日本語",
    "ko": "한국어",
}

# 翻訳テキスト（言語コード -> キー -> テキスト）
TRANSLATIONS = {
    "ja": {
        "app_title": "国内経済指標",
        "error_no_app_id": "e-Stat のアプリケーションIDが設定されていません。.env ファイルに ESTAT_API_KEY を設定してください。",
        "error_fetch": "データの取得に失敗しました。",
        "loading": "データを取得しています…",
        "hero_desc": "政府統計の総合窓口「e-Stat」のデータをもとに、日本の主要な経済指標をまとめています。",
        "cpi_header": "消費者物価指数（全国・総合）",
        "cpi_desc": "家計が購入するモノやサービスの価格の動きを表す指標です。直近12か月の推移を表示しています。",
        "cpi_source": "出典：総務省統計局「消費者物価指数（2025年基準）」（e-Stat）。指数は2025年＝100。",
        "col_month": "年月",
        "col_index": "指数",
        "col_yoy": "前年同月比",
        "month_format": "{y}年{m}月",
        "axis_month": "{m}月",
        "axis_year": "{y}年",
        "kpi_index": "指数（{month}）",
        "kpi_yoy": "前年同月比（{month}）",
        "delta_prev_month": "前月差 {v:+.1f}",
        "delta_prev_month_pt": "前月差 {v:+.1f}ポイント",
        "chart_index_title": "指数の推移（2025年＝100）",
        "chart_yoy_title": "前年同月比の推移",
        "base_line_label": "2025年＝100",
        "table_title": "データ表",
        "summary_avg_note": "直近12か月",
        "summary_title": "統計サマリー",
        "summary_avg": "平均",
        "summary_max": "最高",
        "summary_min": "最低",
        "summary_change": "期間中の変化",
        "summary_change_rate": "変化率 {v:+.1f}%",
        "ci_header": "景気動向指数（{start}～{end}）",
        "ci_desc": "生産・雇用・販売など、景気とほぼ同時に動く指標を合成した一致指数（CI）です。景気の現状を表します。",
        "ci_chart_title": "景気動向指数（一致指数）の推移（基準年：2020年＝100）",
        "ci_series": "一致指数",
        "ci_source": "出典：内閣府「景気動向指数」（e-Stat）。CI指数は2020年＝100。",
        # e-Stat API の利用規約で表示が求められているクレジット表記
        "estat_credit": "このサービスは、政府統計総合窓口(e-Stat)のAPI機能を使用していますが、サービスの内容は国によって保証されたものではありません。",
    },
    "ko": {
        "app_title": "국내 경제 지표",
        "error_no_app_id": "e-Stat 애플리케이션 ID가 설정되지 않았습니다. .env 파일에 ESTAT_API_KEY를 설정해 주세요.",
        "error_fetch": "데이터를 가져오지 못했습니다.",
        "loading": "데이터를 가져오는 중…",
        "hero_desc": "일본 정부 통계 포털 「e-Stat」의 데이터를 바탕으로 일본의 주요 경제 지표를 정리했습니다.",
        "cpi_header": "소비자물가지수 (전국·종합)",
        "cpi_desc": "가계가 구입하는 상품과 서비스의 가격 변동을 나타내는 지표입니다. 최근 12개월의 추이를 보여줍니다.",
        "cpi_source": "출처: 일본 총무성 통계국 「소비자물가지수(2025년 기준)」(e-Stat). 지수는 2025년 = 100.",
        "col_month": "연월",
        "col_index": "지수",
        "col_yoy": "전년 동월 대비",
        "month_format": "{y}년 {m}월",
        "axis_month": "{m}월",
        "axis_year": "{y}년",
        "kpi_index": "지수 ({month})",
        "kpi_yoy": "전년 동월 대비 ({month})",
        "delta_prev_month": "전월 대비 {v:+.1f}",
        "delta_prev_month_pt": "전월 대비 {v:+.1f}%p",
        "chart_index_title": "지수 추이 (2025년 = 100)",
        "chart_yoy_title": "전년 동월 대비 추이",
        "base_line_label": "2025년 = 100",
        "table_title": "데이터 표",
        "summary_avg_note": "최근 12개월",
        "summary_title": "통계 요약",
        "summary_avg": "평균",
        "summary_max": "최고",
        "summary_min": "최저",
        "summary_change": "기간 중 변화",
        "summary_change_rate": "변화율 {v:+.1f}%",
        "ci_header": "경기동향지수 ({start} ~ {end})",
        "ci_desc": "생산·고용·판매 등 경기와 거의 동시에 움직이는 지표를 합성한 일치지수(CI)입니다. 경기의 현재 상태를 나타냅니다.",
        "ci_chart_title": "경기동향지수(일치지수) 추이 (기준연도: 2020년 = 100)",
        "ci_series": "일치지수",
        "ci_source": "출처: 일본 내각부 「경기동향지수」(e-Stat). CI 지수는 2020년 = 100.",
        "estat_credit": "이 서비스는 일본 정부 통계 포털(e-Stat)의 API 기능을 사용하지만, 서비스 내용은 일본 정부가 보증하는 것이 아닙니다.",
    },
}


def t(key: str, lang: str = DEFAULT_LANG) -> str:
    """指定された言語のテキストを返す。

    該当する翻訳がない場合は既定言語（日本語）にフォールバックし、
    それもなければキー名をそのまま返す。
    """
    return TRANSLATIONS.get(lang, {}).get(key) or TRANSLATIONS[DEFAULT_LANG].get(key, key)
