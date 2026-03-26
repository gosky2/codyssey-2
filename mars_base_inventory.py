#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
화성 기지 입고 물질 목록 처리 (문제3 인화 물질을 찾아라)

텍스트 파일과 이진 파일의 차이(요약):
- 텍스트 파일: 사람이 읽을 수 있는 문자 인코딩(UTF-8 등)으로 저장한다.
  장점은 에디터·터미널에서 바로 확인·수정하기 쉽고, CSV처럼 형식이
  표준화되어 호환성이 좋다는 점이다. 단점은 숫자도 문자로 두면
  용량이 커질 수 있고, 구조화된 데이터를 표현하려면 파싱 규칙이 필요하다.
- 이진 파일: 바이트 단위로 그대로 저장한다(예: pickle, struct).
  장점은 리스트·숫자 등을 그대로 직렬화해 읽고 쓰기가 빠르고
  표현이 촘촘할 수 있다. 단점은 전용 규칙 없이 열면 사람이 읽기
  어렵고, 버전·플랫폼에 따라 호환을 신경 써야 할 수 있다.
"""

import csv
import os
import pickle
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_NAME = 'Mars_Base_Inventory_List.csv'
DANGER_CSV_NAME = 'Mars_Base_Inventory_danger.csv'
BIN_NAME = 'Mars_Base_Inventory_List.bin'

CSV_PATH = os.path.join(BASE_DIR, CSV_NAME)
DANGER_CSV_PATH = os.path.join(BASE_DIR, DANGER_CSV_NAME)
BIN_PATH = os.path.join(BASE_DIR, BIN_NAME)


def read_file_text(path):
    """파일 전체를 텍스트로 읽는다. 예외는 호출부에서 처리."""
    with open(path, 'r', encoding='utf-8') as f:
        return f.read()


def load_inventory_as_list(path):
    """
    CSV를 읽어 각 행을 리스트로 한 Python 리스트로 반환한다.
    첫 행은 헤더다.
    """
    with open(path, 'r', newline='', encoding='utf-8') as f:
        reader = csv.reader(f)
        return list(reader)


def sort_by_flammability_desc(rows):
    """헤더를 제외한 데이터 행을 인화성(마지막 열) 내림차순으로 정렬한다."""
    if not rows:
        return []
    header, *data = rows
    sorted_data = sorted(
        data,
        key=lambda row: float(row[-1]),
        reverse=True,
    )
    return [header] + sorted_data


def filter_flammability_at_least(rows, threshold):
    """헤더 + 인화성 지수가 threshold 이상인 행만 반환한다."""
    if not rows:
        return []
    header, *data = rows
    kept = [row for row in data if float(row[-1]) >= threshold]
    return [header] + kept


def write_csv(path, rows):
    """리스트 형태의 행들을 CSV로 저장한다."""
    with open(path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerows(rows)


def write_sorted_binary(path, sorted_rows):
    """인화성 순으로 정렬된 배열(리스트)을 이진 파일로 저장한다."""
    with open(path, 'wb') as f:
        pickle.dump(sorted_rows, f, protocol=pickle.HIGHEST_PROTOCOL)


def read_sorted_binary(path):
    """이진 파일에서 정렬된 배열을 읽어 반환한다."""
    with open(path, 'rb') as f:
        return pickle.load(f)


def print_rows(title, rows):
    """표 형태로 행을 출력한다."""
    print(title)
    for row in rows:
        print('\t'.join(row))
    print()


def main():
    # 1) CSV 내용 읽어서 출력
    try:
        raw_text = read_file_text(CSV_PATH)
    except OSError as exc:
        print(f'CSV 읽기 실패: {exc}', file=sys.stderr)
        sys.exit(1)

    print('=== 원본 CSV 텍스트 ===')
    print(raw_text.rstrip('\n'))
    print()

    # 2) Python 리스트로 변환
    try:
        inventory_list = load_inventory_as_list(CSV_PATH)
    except OSError as exc:
        print(f'CSV 목록 로드 실패: {exc}', file=sys.stderr)
        sys.exit(1)
    except (ValueError, IndexError) as exc:
        print(f'CSV 파싱 오류: {exc}', file=sys.stderr)
        sys.exit(1)

    print('=== 리스트 객체(행 단위) ===')
    for i, row in enumerate(inventory_list):
        print(f'  [{i}] {row}')
    print()

    # 3) 인화성 높은 순 정렬
    try:
        sorted_list = sort_by_flammability_desc(inventory_list)
    except (ValueError, IndexError) as exc:
        print(f'정렬 처리 오류: {exc}', file=sys.stderr)
        sys.exit(1)

    print_rows('=== 인화성 높은 순 정렬 ===', sorted_list)

    # 4) 인화성 0.7 이상만 출력
    try:
        danger_list = filter_flammability_at_least(inventory_list, 0.7)
    except (ValueError, IndexError) as exc:
        print(f'필터 처리 오류: {exc}', file=sys.stderr)
        sys.exit(1)

    print_rows('=== 인화성 지수 0.7 이상 ===', danger_list)

    # 5) 위험 목록 CSV 저장
    try:
        write_csv(DANGER_CSV_PATH, danger_list)
    except OSError as exc:
        print(f'위험 CSV 저장 실패: {exc}', file=sys.stderr)
        sys.exit(1)
    print(f'위험 목록 저장: {DANGER_CSV_PATH}')
    print()

    # 보너스: 정렬된 배열을 이진 파일로 저장 후 다시 읽어 출력
    try:
        write_sorted_binary(BIN_PATH, sorted_list)
    except OSError as exc:
        print(f'이진 파일 저장 실패: {exc}', file=sys.stderr)
        sys.exit(1)
    print(f'정렬 배열 이진 저장: {BIN_PATH}')

    try:
        loaded = read_sorted_binary(BIN_PATH)
    except OSError as exc:
        print(f'이진 파일 읽기 실패: {exc}', file=sys.stderr)
        sys.exit(1)
    except (pickle.UnpicklingError, EOFError) as exc:
        print(f'이진 파일 역직렬화 오류: {exc}', file=sys.stderr)
        sys.exit(1)

    print_rows('=== 이진 파일에서 다시 읽은 정렬 목록 ===', loaded)

    return 0


if __name__ == '__main__':
    sys.exit(main())
