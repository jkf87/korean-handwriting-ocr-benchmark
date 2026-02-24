#!/usr/bin/env python3
"""
OCR 벤치마크: CER (Character Error Rate) 및 WER (Word Error Rate) 계산

사용법:
  python3 calculate_cer_wer.py

입력:
  - benchmark_dataset.json (ground_truth 필드가 채워진 상태)
  또는
  - ground_truth/ 폴더 내 개별 텍스트 파일 (01_6월민주항쟁.txt 등)

출력:
  - 이미지별 CER, WER
  - 전체 평균 CER, WER
  - 결과 CSV 파일
"""

import json
import os
import csv
import statistics


def levenshtein_distance(s1, s2):
    """두 문자열 간 Levenshtein 편집 거리 계산."""
    if len(s1) < len(s2):
        return levenshtein_distance(s2, s1)
    if len(s2) == 0:
        return len(s1)

    prev_row = range(len(s2) + 1)
    for i, c1 in enumerate(s1):
        curr_row = [i + 1]
        for j, c2 in enumerate(s2):
            # 삽입, 삭제, 교체
            insertions = prev_row[j + 1] + 1
            deletions = curr_row[j] + 1
            substitutions = prev_row[j] + (c1 != c2)
            curr_row.append(min(insertions, deletions, substitutions))
        prev_row = curr_row

    return prev_row[-1]


def normalize_text(text):
    """텍스트 정규화: 앞뒤 공백 제거, 연속 공백 하나로."""
    lines = text.strip().split('\n')
    lines = [line.strip() for line in lines]
    # 빈 줄 제거하지 않음 (구조 보존)
    return '\n'.join(lines)


def calculate_cer(reference, hypothesis):
    """Character Error Rate 계산.
    CER = edit_distance(ref, hyp) / len(ref)
    """
    ref = normalize_text(reference).replace('\n', ' ').replace('  ', ' ')
    hyp = normalize_text(hypothesis).replace('\n', ' ').replace('  ', ' ')

    if len(ref) == 0:
        return 0.0 if len(hyp) == 0 else 1.0

    distance = levenshtein_distance(ref, hyp)
    return distance / len(ref)


def calculate_wer(reference, hypothesis):
    """Word Error Rate 계산.
    WER = edit_distance(ref_words, hyp_words) / len(ref_words)
    """
    ref_words = normalize_text(reference).split()
    hyp_words = normalize_text(hypothesis).split()

    if len(ref_words) == 0:
        return 0.0 if len(hyp_words) == 0 else 1.0

    distance = levenshtein_distance(ref_words, hyp_words)
    return distance / len(ref_words)


def main():
    BASE = os.path.dirname(os.path.abspath(__file__))
    dataset_path = os.path.join(BASE, 'benchmark_dataset.json')
    gt_dir = os.path.join(BASE, 'ground_truth')

    with open(dataset_path, 'r', encoding='utf-8') as f:
        dataset = json.load(f)

    results = []
    missing = []

    for image_id, data in sorted(dataset.items()):
        sys_text = data['system_extracted_text']

        # Ground truth 찾기: dataset.json의 ground_truth 필드 또는 파일
        gt_text = data.get('ground_truth', '')

        if not gt_text:
            gt_file = os.path.join(gt_dir, f'{image_id}.txt')
            if os.path.exists(gt_file):
                with open(gt_file, 'r', encoding='utf-8') as f:
                    gt_text = f.read()

        if not gt_text or gt_text.strip() == '' or gt_text.strip() == '[여기에 전사]':
            missing.append(image_id)
            continue

        cer = calculate_cer(gt_text, sys_text)
        wer = calculate_wer(gt_text, sys_text)

        ref_chars = len(normalize_text(gt_text).replace('\n', ' '))
        hyp_chars = len(normalize_text(sys_text).replace('\n', ' '))
        ref_words = len(normalize_text(gt_text).split())
        hyp_words = len(normalize_text(sys_text).split())

        results.append({
            'image_id': image_id,
            'cer': cer,
            'wer': wer,
            'ref_chars': ref_chars,
            'hyp_chars': hyp_chars,
            'ref_words': ref_words,
            'hyp_words': hyp_words,
        })

    if missing:
        print(f"\n⚠  Ground truth 미입력: {len(missing)}건")
        for m in missing:
            print(f"   - {m}")
        print(f"\n   → ground_truth/ 폴더에 텍스트 파일을 넣거나")
        print(f"   → benchmark_dataset.json의 ground_truth 필드를 채워주세요.\n")

    if not results:
        print("❌ 평가 가능한 데이터가 없습니다.")
        print("   ground_truth/ 폴더에 전사 파일을 추가해 주세요.")
        return

    # 결과 출력
    print("=" * 70)
    print(f"{'OCR 벤치마크 결과':^70}")
    print("=" * 70)
    print(f"\n{'이미지':<25} {'CER':>8} {'WER':>8} {'Ref글자':>8} {'Sys글자':>8}")
    print("-" * 70)

    for r in results:
        print(f"{r['image_id']:<25} {r['cer']:>7.1%} {r['wer']:>7.1%} {r['ref_chars']:>8} {r['hyp_chars']:>8}")

    # 통계
    cers = [r['cer'] for r in results]
    wers = [r['wer'] for r in results]

    print("-" * 70)
    print(f"\n📊 전체 통계 (N={len(results)})")
    print(f"   CER: 평균={statistics.mean(cers):.1%}, 중앙값={statistics.median(cers):.1%}", end="")
    if len(cers) >= 2:
        print(f", SD={statistics.stdev(cers):.1%}", end="")
    print(f", 범위={min(cers):.1%}~{max(cers):.1%}")

    print(f"   WER: 평균={statistics.mean(wers):.1%}, 중앙값={statistics.median(wers):.1%}", end="")
    if len(wers) >= 2:
        print(f", SD={statistics.stdev(wers):.1%}", end="")
    print(f", 범위={min(wers):.1%}~{max(wers):.1%}")

    accuracy = 1 - statistics.mean(cers)
    print(f"\n   ✅ 문자 수준 인식 정확도 = {accuracy:.1%}")
    print(f"   ✅ 단어 수준 인식 정확도 = {1 - statistics.mean(wers):.1%}")

    # CSV 저장
    csv_path = os.path.join(BASE, 'benchmark_results.csv')
    with open(csv_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['image_id', 'cer', 'wer', 'ref_chars', 'hyp_chars', 'ref_words', 'hyp_words'])
        writer.writeheader()
        writer.writerows(results)
        # 평균 행
        writer.writerow({
            'image_id': 'AVERAGE',
            'cer': f"{statistics.mean(cers):.4f}",
            'wer': f"{statistics.mean(wers):.4f}",
            'ref_chars': sum(r['ref_chars'] for r in results),
            'hyp_chars': sum(r['hyp_chars'] for r in results),
            'ref_words': sum(r['ref_words'] for r in results),
            'hyp_words': sum(r['hyp_words'] for r in results),
        })

    print(f"\n📁 결과 저장: {csv_path}")


if __name__ == '__main__':
    main()
