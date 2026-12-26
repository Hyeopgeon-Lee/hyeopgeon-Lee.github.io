---
layout: default
title: "오픈소스 버그 수정과 회귀 테스트: Spark, Airflow, Arrow, pandas, Sentence Transformers"
date: 2026-12-26 10:30:00 +0900
tags: [오픈소스, 소프트웨어공학, 회귀테스트, 데이터엔지니어링]
description: "5개 글로벌 오픈소스 프로젝트에 제출한 버그 수정 PR을 통해 재현 테스트, 수정 범위, 회귀 검증과 심사의 차이를 정리합니다."
ai_assisted: true
---
## 재현에서 검증까지

오픈소스 버그 수정의 핵심은 코드를 바꾸는 것보다 **문제를 재현하고, 수정으로 해결되었음을 입증하며, 기존 동작에 영향을 주지 않는지 확인하는 과정**입니다. 데이터 처리와 AI 도구를 중심으로 제출한 다섯 건의 사례를 정리했습니다. 각 테스트 수치는 해당 수정 후보를 검증한 범위이며 프로젝트 전체에 대한 품질 인증이나 병합 결과가 아닙니다.

| 프로젝트 | 문제 | 검증 핵심 |
| --- | --- | --- |
| [Apache Spark #61793](https://github.com/apache/spark/pull/61793) | 중복 제거와 상관 서브쿼리의 속성 참조 오류 | EXISTS, IN, NOT EXISTS 회귀 테스트 |
| [Apache Airflow #79758](https://github.com/apache/airflow/pull/79758) | ADBC 연결의 자동 커밋 설정이 조회에도 적용되지 않음 | 드라이버 설정과 조회·연결 테스트 일관성 |
| [Apache Arrow #56370](https://github.com/apache/arrow/pull/56370) | Flight GeneratorStream에서 IPC 압축 옵션 전달 누락 | Table, RecordBatchReader, RecordBatch의 압축 전송 확인 |
| [pandas #73220](https://github.com/pandas-dev/pandas/pull/73220) | JSON에서 부동소수점 값이 정수형으로 변환됨 | 64비트, 32비트 및 Pyodide 환경의 자료형 회귀 검증 |
| [Sentence Transformers #4745](https://github.com/huggingface/sentence-transformers/pull/4745) | DDP에서 손실함수가 소유한 가중치의 동기화 누락 | CPU 분산학습 2개 프로세스 가중치 일치, Tiny BERT 검증 |

## 테스트 설계에서 배운 점

- **Spark:** 정확한 결과 행뿐 아니라 최적화 과정에서 표현식 식별자가 일관되게 연결되는지도 검증해야 합니다.
- **Airflow:** 일반 조회와 UI 연결 테스트처럼 같은 연결을 공유하는 여러 진입점에서 설정이 일관되게 적용되는지 살펴야 합니다.
- **Arrow:** 동일한 논리 데이터를 다른 입력 형식으로 전송할 때 옵션이 누락되지 않는지 확인해야 합니다.
- **pandas:** 정수 자료형의 범위는 플랫폼별 차이가 있으므로 x86_64, Linux i686, WebAssembly 기반 Pyodide 환경을 구분했습니다. 수정 후보의 JSON 관련 검증은 세 환경에서 각각 1,527건, 1,380건, 1,520건 통과했습니다. 건너뛴 테스트와 예상 실패는 통과 수치에 포함하지 않았습니다.
- **Sentence Transformers:** 분산 프로세스 간 가중치 일치만으로는 정확한 최적화를 보장하지 못합니다. 직렬 학습과 비교하고 그래디언트 누적 조건도 검증했습니다. 로컬 회귀 테스트 71건이 통과했으며 9건은 건너뛰었습니다. 다중 GPU/NCCL 환경은 아직 검증하지 않았습니다.

## 수업에서 적용하는 방법

학생 프로젝트에서도 먼저 작은 재현 코드와 예상 결과를 작성하고, 수정 전 실패와 수정 후 통과를 비교할 수 있습니다. 정상 경로뿐 아니라 입력의 경계값·자료형·실행 환경을 함께 고려하는 습관이 중요합니다. PR 제출과 CI 통과, 공식 리뷰 및 최종 병합은 서로 다른 단계입니다.

각 공개 PR의 최신 진행 상태와 검증 상세는 [오픈소스 기여](/opensource/)에서 확인할 수 있습니다. 데이터 처리 수업에는 [빅데이터·클라우드 교육](/teaching/) 자료를 함께 활용할 수 있습니다.
