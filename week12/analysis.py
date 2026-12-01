"""12주차 성적 분석. 배포된 week12_files.zip을 이 파일 옆 또는 Downloads에 둡니다.

실행: python analysis.py
필요한 패키지: pandas, pytest
AI 사용: Codex로 명세에 따른 정제·분석·검증 코드를 작성했습니다.
"""

from pathlib import Path
from zipfile import ZipFile

import pandas as pd


def 읽기(파일):
    """배포 ZIP을 직접 읽어 CSV 복사본을 만들지 않습니다."""
    경로 = Path(__file__).with_name("week12_files.zip")
    if not 경로.exists():
        경로 = Path.home() / "Downloads" / "week12_files.zip"
    with ZipFile(경로) as 묶음:
        with 묶음.open(파일) as 원본:
            return pd.read_csv(원본, dtype={"학번": str})


def 정제(df):
    """결측 삭제 → 완전 중복 제거 → 공백 제거 → 점수 검증 순서로 처리합니다."""
    결과 = df.copy()
    print("시작:", len(결과))
    # 점수를 알 수 없으므로 0점으로 채우지 않고 제외합니다.
    결과 = 결과.dropna(subset=["점수"])
    print("빈 점수 제거:", len(결과))
    # 다섯 열이 모두 같은 행만 하나 남깁니다.
    결과 = 결과.drop_duplicates()
    print("중복 제거:", len(결과))
    # 반과 과목의 앞뒤 공백을 제거합니다.
    결과["반"] = 결과["반"].str.strip()
    결과["과목"] = 결과["과목"].str.strip()
    print("공백 제거:", len(결과))
    # 0~100점의 정수만 남기고 원본을 바꾸지 않습니다.
    유효 = 결과["점수"].between(0, 100) & 결과["점수"].mod(1).eq(0)
    결과 = 결과.loc[유효].copy()
    결과["점수"] = 결과["점수"].astype(int)
    print("범위 밖·비정수 제거:", len(결과))
    return 결과


def 반별평균(df):
    """반별 통계를 출력하고 소수 둘째 자리까지 반올림한 평균을 반환합니다."""
    통계 = df.groupby("반")["점수"].agg(
        인원="count", 평균="mean", 중앙값="median", 최댓값="max"
    ).round(2)
    print(통계.to_string())
    return 통계["평균"].to_dict()


if __name__ == "__main__":
    본 = 정제(읽기("scores_2026.csv"))
    # ① 필터링을 확인합니다.
    수학 = 본[본["과목"] == "수학"]
    print("수학 행 수:", len(수학))
    print("1반 90점 이상:", len(본[(본["반"] == "1반") & (본["점수"] >= 90)]))
    # ② 반별·과목별 묶음을 각각 확인합니다.
    print("반별 평균:\n", 본.groupby("반")["점수"].mean().round(2).to_string())
    print("과목×반 평균:\n", 본.groupby(["과목", "반"])["점수"].mean().round(2).to_string())
    # ③ 통계와 합계·개수 보존을 확인합니다.
    반별평균(본)
    print("그룹 합계 / 전체 합계:", 본.groupby("반")["점수"].sum().sum(), 본["점수"].sum())
    print("그룹 개수 / 전체 개수:", 본.groupby("반")["점수"].count().sum(), len(본))
