# Korean Handwriting OCR Benchmark

초등학생 손글씨 이미지에 대한 AI OCR(Optical Character Recognition) 성능 벤치마크 데이터셋.

## Overview

본 데이터셋은 교원 업무 부담 경감을 위한 멀티모달 기술 기반 프로토타입(LMMSolver) 연구에서 사용된 OCR 파이프라인의 정확도를 검증하기 위해 구축되었다.

| 항목 | 값 |
|------|-----|
| 이미지 수 | 8 |
| 텍스트 유형 | 초등학생 손글씨 (7), 인쇄 텍스트 (1) |
| OCR 시스템 | Gemini 2.0 Flash (via Upstage Document Parse) |
| Ground Truth | 교사 수동 전사 |
| 평가 지표 | CER (Character Error Rate), WER (Word Error Rate) |

## Results

| 지표 | 평균 | 중앙값 | SD | 범위 |
|------|------|--------|-----|------|
| **CER** | 4.3% | 2.8% | 4.6% | 0.0% ~ 13.4% |
| **WER** | 10.1% | 5.1% | 12.5% | 0.0% ~ 34.4% |
| **문자 인식 정확도** | **95.7%** | — | — | 86.6% ~ 100.0% |

### Per-Image Results

| Image | Type | CER | WER | Ref Chars |
|-------|------|-----|-----|-----------|
| 01_6월민주항쟁 | 손글씨 (보통) | 5.7% | 7.2% | 547 |
| 02_추석에세이 | 손글씨 (정돈) | 1.1% | 1.9% | 438 |
| 03_일란성쌍둥이 | 손글씨 (정돈) | 0.5% | 2.1% | 782 |
| 05_소금아이 | 인쇄 텍스트 | 0.0% | 0.0% | 420 |
| 07_수영대회 | 손글씨 (거친) | 8.3% | 24.8% | 495 |
| 08_체육부선거 | 손글씨 (거친) | 13.4% | 34.4% | 284 |
| 09_이한열에세이 | 손글씨 (보통) | 2.2% | 4.7% | 364 |
| 10_나라만들기 | 손글씨 (보통) | 3.3% | 5.6% | 541 |

## Dataset Structure

```
ocr_benchmark/
├── README.md                  # 본 문서
├── images/                    # 원본 스캔 이미지 (JPG)
│   ├── 01_6월민주항쟁.jpg
│   ├── 02_추석에세이.jpg
│   ├── ...
│   └── 10_나라만들기.jpg
├── ground_truth/              # 교사 수동 전사 (정답)
│   ├── 01_6월민주항쟁.txt
│   └── ...
├── system_texts/              # AI OCR 추출 텍스트 (시스템 출력)
│   ├── 01_6월민주항쟁.txt
│   └── ...
├── benchmark_dataset.json     # 메타데이터 (이미지-텍스트 매핑)
├── benchmark_results.csv      # 벤치마크 결과 (CSV)
└── calculate_cer_wer.py       # CER/WER 계산 스크립트
```

## Methodology

### 1. Ground Truth 구축
- 교사가 원본 이미지를 보며 학생이 실제로 쓴 내용을 그대로 전사
- 학생의 맞춤법 오류도 원문 그대로 유지 (OCR 정확도 측정이 목적)
- 예: "시위르 하던" → 학생이 쓴 그대로 "시위를 하던"으로 전사

### 2. System Text
- LMMSolver 프로토타입의 OCR 파이프라인 출력
- Gemini 2.0 Flash 모델을 통한 이미지-텍스트 변환 결과
- Firebase Firestore에 저장된 `extractedTexts` 컬렉션에서 추출

### 3. 평가 지표
- **CER (Character Error Rate)**: 문자 수준 Levenshtein 편집 거리 / 정답 문자 수
- **WER (Word Error Rate)**: 단어 수준 Levenshtein 편집 거리 / 정답 단어 수
- 텍스트 정규화: 앞뒤 공백 제거, 줄바꿈을 공백으로 변환

## Usage

```bash
python3 calculate_cer_wer.py
```

### Requirements
- Python 3.7+
- 추가 패키지 불필요 (표준 라이브러리만 사용)

## Limitations

- 표본 크기(N=8)가 작아 일반화에 한계가 있음
- 단일 OCR 시스템(Gemini 2.0 Flash)만 평가
- 이미지 품질, 학생 필체 다양성의 대표성이 제한적
- 향후 연구에서 표본 확대 및 다중 OCR 시스템 비교 필요

## Citation

본 데이터셋은 다음 연구의 부록 자료로 제공됩니다:

> 한준구 (2024). 교원 업무 부담 경감을 위한 멀티모달 기술 기반 프로토타입 개발.

## License

This dataset is provided for academic research purposes.
