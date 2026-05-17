import streamlit as st
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from pathlib import Path
import platform

# -----------------------------
# 1. Streamlit 페이지 설정
# -----------------------------
st.set_page_config(
    page_title="6개 회사 주가 상관계수 히트맵",
    layout="wide"
)

# -----------------------------
# 2. 한글 폰트 설정
# -----------------------------
plt.rcParams["axes.unicode_minus"] = False

# 윈도우에서는 Malgun Gothic 사용
# Streamlit Cloud에서는 기본 폰트로 실행
if platform.system() == "Windows":
    plt.rc("font", family="Malgun Gothic")

# -----------------------------
# 3. 제목
# -----------------------------
st.title("📊 6개 회사 주가 상관계수 히트맵")

st.write(
    "9주차 과제: A~F 회사의 일별 주가 데이터를 기반으로 상관관계를 분석합니다."
)

# -----------------------------
# 4. CSV 파일 자동 찾기
# -----------------------------
# app.py가 있는 폴더 위치
app_folder = Path(__file__).parent

# 같은 폴더 안에 있는 csv 파일 찾기
csv_files = list(app_folder.glob("*.csv"))

if len(csv_files) == 0:
    st.error("🚨 CSV 파일을 찾을 수 없습니다.")
    st.info("app.py와 같은 폴더에 csv 파일을 넣어주세요.")
    st.stop()

# 첫 번째 csv 파일 사용
csv_path = csv_files[0]

st.success(f"'{csv_path.name}' 파일을 불러왔습니다.")

# -----------------------------
# 5. CSV 파일 읽기
# -----------------------------
# 한글 윈도우 CSV는 cp949인 경우가 있어서 여러 인코딩을 순서대로 시도
df = None

for encoding in ["utf-8-sig", "cp949", "utf-8"]:
    try:
        df = pd.read_csv(csv_path, encoding=encoding)
        break
    except UnicodeDecodeError:
        continue

if df is None:
    st.error("CSV 파일을 읽을 수 없습니다. 파일 인코딩을 확인해주세요.")
    st.stop()

# 컬럼 이름 앞뒤 공백 제거
df.columns = df.columns.str.strip()

# -----------------------------
# 6. 원본 데이터 출력
# -----------------------------
st.subheader("1. 원본 데이터")
st.dataframe(df)

# -----------------------------
# 7. 주가 데이터만 선택
# -----------------------------
# Date 컬럼이 있으면 제외
if "Date" in df.columns:
    stock_df = df.drop(columns=["Date"])
else:
    # Date라는 이름이 없으면 첫 번째 열을 날짜 열로 보고 제외
    stock_df = df.iloc[:, 1:]

# 숫자형 데이터로 변환
stock_df = stock_df.apply(pd.to_numeric, errors="coerce")

# 비어 있는 행 제거
stock_df = stock_df.dropna()

if stock_df.empty:
    st.error("상관계수를 계산할 수 있는 숫자 데이터가 없습니다.")
    st.stop()

# -----------------------------
# 8. 상관계수 계산
# -----------------------------
corr_matrix = stock_df.corr()

st.subheader("2. 상관계수 표")
st.dataframe(corr_matrix)

# -----------------------------
# 9. 히트맵 시각화
# -----------------------------
st.subheader("3. 상관계수 히트맵")

fig, ax = plt.subplots(figsize=(8, 6))

sns.heatmap(
    corr_matrix,
    annot=True,
    fmt=".2f",
    cmap="coolwarm",
    vmin=-1,
    vmax=1,
    linewidths=0.5,
    square=True,
    ax=ax
)

ax.set_title("6개 회사 주가 상관계수 히트맵")

st.pyplot(fig)

# -----------------------------
# 10. 결과 해석
# -----------------------------
st.subheader("4. 결과 해석")

st.write("""
상관계수는 두 회사의 주가가 함께 움직이는 정도를 나타냅니다.

- 1에 가까울수록 두 회사의 주가가 같은 방향으로 움직이는 경향이 강합니다.
- -1에 가까울수록 두 회사의 주가가 반대 방향으로 움직이는 경향이 강합니다.
- 0에 가까울수록 두 회사 주가 사이의 관계가 약합니다.

따라서 위 히트맵을 통해 A~F 회사 간 주가 상관관계를 색상과 수치로 쉽게 비교할 수 있습니다.
""")