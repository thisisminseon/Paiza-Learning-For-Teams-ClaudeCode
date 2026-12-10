# 국내경제지표 대시보드 (国内経済指標)

일본 정부 통계 포털 **e-Stat**의 API로 일본의 주요 경제지표를 가져와 시각화하는 **Streamlit** 웹 대시보드

Paiza Learning For Teams의 Claude Code 강의를 따라가며, AI 코딩 도구 **Claude Code**와 함께 만든 학습용 프로젝트.

<p align="center">
  <img src="docs/images/dashboard_desktop.png" alt="대시보드 전체 화면 (데스크톱)" width="640">
  &nbsp;&nbsp;
  <img src="docs/images/dashboard_mobile.png" alt="대시보드 화면 (스마트폰)" width="180">
</p>

## 주요 기능

**소비자물가지수 (전국·종합, 2025년 기준)**
- 최근 12개월 데이터를 e-Stat API에서 자동으로 가져옴 새 달의 데이터가 공표되면 자동 반영
- 최신 달의 지수와 전년 동월 대비 상승률을 카드로 표시
- 지수 추이는 꺾은선 그래프로, 전년 동월 대비는 막대그래프로 표시
- 데이터 표와 통계 요약(평균·최고·최저·기간 중 변화)을 함께 표시

**경기동향지수 (CI 일치지수, 2020년 기준)**
- 2024년 8월 ~ 2025년 7월의 추이를 꺾은선 그래프로 표시

## 기술 스택

| 구분 | 사용 기술 |
|---|---|
| 언어 | Python 3 |
| 웹 프레임워크 | Streamlit |
| 그래프 | Plotly |
| 데이터 처리 | pandas |
| 데이터 출처 | e-Stat API (일본 정부 통계 포털) |
| 환경 변수 관리 | python-dotenv |
| 개발 도구 | Claude Code |

## 실행 방법

### 1. 저장소 내려받기

```bash
git clone https://github.com/thisisminseon/Paiza-Learning-For-Teams-ClaudeCode.git
cd Paiza-Learning-For-Teams-ClaudeCode
```

### 2. 패키지 설치

```bash
pip install -r requirements.txt
```

Windows에서 `pip` 명령이 동작하지 않으면 `py -m pip install -r requirements.txt`를 사용한다

### 3. e-Stat API 키 발급

1. [e-Stat](https://www.e-stat.go.jp/)에 회원가입한 뒤 로그인
2. 「マイページ」→「API機能（アプリケーションID発行）」에서 애플리케이션 ID를 발급
   공개할 사이트가 없다면 URL에는 `http://test.localhost/`를 입력하면 완료

### 4. `.env` 파일 만들기

샘플 파일 `.env.example`을 `.env`라는 이름으로 복사

```bash
cp .env.example .env        # Windows (명령 프롬프트): copy .env.example .env
```

`.env`를 열어 `your_actual_api_key_here` 부분을 발급받은 ID로 변경

```
# e-Stat API設定
ESTAT_API_KEY=발급받은_애플리케이션_ID
```

> `.env` 파일은 `.gitignore`에 등록되어 있어 GitHub에 올라가지 않습니다. 

### 5. 실행

```bash
streamlit run dashboard.py
```

Windows에서는 `py -m streamlit run dashboard.py`를 사용한다. 브라우저에서 `http://localhost:8501`이 자동으로 열림

## 프로젝트 구조

```
.
├── dashboard.py          # 메인 페이지 (각 섹션을 순서대로 불러옴)
├── fetch_cpi.py          # 소비자물가지수: e-Stat 호출, 그래프, 화면 구성
├── fetch_ci.py           # 경기동향지수: 데이터 취득, 꺾은선 그래프
├── ui.py                 # 화면 부품 (타이틀, 섹션 제목, 지표 카드, 푸터)
├── i18n.py               # 화면 문구 (일본어 / 한국어)
├── assets/
│   ├── style.css         # 디자인 (색상, 카드, 마우스오버 효과, 반응형)
│   └── favicon.png       # 브라우저 탭 아이콘
├── .streamlit/
│   └── config.toml       # Streamlit 테마 설정
├── .claude/
│   └── settings.json     # Claude Code가 .env를 읽지 못하도록 막는 설정
├── docs/images/          # README용 스크린샷
├── requirements.txt      # 필요한 패키지 목록
├── .env.example          # .env 샘플 (실제 키는 들어 있지 않음)
└── .gitignore            # Git에 올리지 않을 파일 (.env 등)
```

## 데이터 출처

| 지표 | 작성 기관 | e-Stat 통계표 ID | 기준 |
|---|---|---|---|
| 소비자물가지수 (전국·종합) | 총무성 통계국 | `0004052037` | 2025년 = 100 |
| 경기동향지수 (CI 일치지수) | 내각부 | `0003446461` | 2020년 = 100 |

> このサービスは、政府統計総合窓口(e-Stat)のAPI機能を使用していますが、サービスの内容は国によって保証されたものではありません。
>
> (이 서비스는 일본 정부 통계 포털(e-Stat)의 API 기능을 사용하지만, 서비스 내용은 일본 정부가 보증하는 것이 아닙니다.)
