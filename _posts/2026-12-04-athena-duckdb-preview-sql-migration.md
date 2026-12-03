---
layout: default
title: "Athena에 DuckDB가 들어왔다: 빨라진 쿼리보다 먼저 확인할 SQL 차이"
date: 2026-12-04 06:06:12 +0900
last_modified_at: 2026-12-04 06:11:31 +0900
excerpt: "AWS가 12월 1일 Amazon Athena에 DuckDB 엔진을 프리뷰로 추가했다. S3 분석의 속도와 비용 개선을 내세우지만, Athena 엔진 v3와 나눗셈·반올림 결과가 달라질 수 있고 Lake Formation 등 지원하지 않는 기능도 있다. 전환 전에 결과의 일치성, 지원 범위, 쿼리별 비용을 검증하는 방법을 살펴본다."
tags: ["Amazon Athena", DuckDB, SQL, "데이터 분석", 클라우드]
ai_assisted: true
description: "AWS가 12월 1일 Amazon Athena에 DuckDB 엔진을 프리뷰로 추가했다. S3 분석의 속도와 비용 개선을 내세우지만, Athena 엔진 v3와 나눗셈·반올림 결과가 달라질 수 있고 Lake Formation 등 지원하지 않는 기능도 있다. 전환 전에 결과의 일치성, 지원 범위, 쿼리별 비용을 검증하는 방법을 살펴본다."
---

AWS는 2026년 12월 1일 Amazon Athena에서 DuckDB를 쿼리 엔진으로 선택할 수 있는 프리뷰를 발표했습니다. AWS는 Athena 엔진 v3와 비교해 대규모 데이터 쿼리가 최대 2배 빠르고 비용은 최대 50% 낮아질 수 있다고 설명합니다. 로컬 DuckDB에서 작성한 SQL을 S3의 데이터에 그대로 실행하고, 인프라는 직접 관리하지 않는 방식입니다. 다만 발표된 수치는 모든 쿼리에 보장되는 결과가 아니며, 새 엔진은 아직 프리뷰입니다. [AWS 발표](https://aws.amazon.com/about-aws/whats-new/2026/12/amazon-athena-now-powered-by-duckdb/) · [Amazon Athena 제품 안내](https://aws.amazon.com/athena/)

이번 소식의 핵심은 단순한 속도 경쟁보다 **로컬 분석용 SQL 엔진과 클라우드의 탄력적 실행을 연결하려는 설계**에 있습니다. 따라서 기존 Athena 쿼리를 옮길 때는 실행 시간만 비교하지 말고, 같은 입력에서 같은 값이 나오는지와 접근 제어·비용 조건까지 함께 확인해야 합니다.

## 1. DuckDB를 Athena에서 실행한다는 것

DuckDB는 애플리케이션 안이나 개발자 컴퓨터에서 동작하는 분석 데이터베이스로 잘 알려져 있습니다. 새 Athena 프리뷰에서는 SQL이 Amazon S3의 데이터와 AWS Glue Data Catalog에 등록된 테이블을 대상으로 실행되고, 사용자는 서버를 만들거나 관리하지 않아도 됩니다. Athena는 쿼리의 종류와 데이터 크기를 보고 한 작업자에서 실행할지 여러 작업자로 나눌지 결정합니다. 여러 작업자를 쓸 수 있는 읽기 전용 쿼리도 Iceberg 테이블 또는 Glue 카탈로그의 Parquet 테이블 등 조건이 있습니다. 모든 쿼리가 자동으로 분산 처리되는 것은 아닙니다. [Athena DuckDB 사용 안내](https://docs.aws.amazon.com/athena/latest/ug/use-duckdb.html) · [쿼리 실행 방식](https://docs.aws.amazon.com/athena/latest/ug/duckdb-query-execution.html)

AWS가 제시한 “최대 2배 빠름, 최대 50% 낮은 비용”은 Athena 엔진 v3와 비교한 자사 측정치입니다. TechTarget 보도도 AWS가 발표 당시 독립적인 비교 실험 결과를 공개하지 않았다고 전합니다. 실제 이득은 데이터 파일 구성, 필터 선택도, 조인 형태, 쿼리 크기와 반복 횟수에 따라 달라질 수 있으므로, 소개 자료의 최고값을 운영 환경의 예상값으로 받아들이면 안 됩니다. [TechTarget의 re:Invent 보도](https://www.techtarget.com/news/aws-makes-duckdb-the-engine-for-athena-to-meet-ais-database-demands/876032/)

비용을 비교할 때도 과금 단위를 확인해야 합니다. DuckDB 쿼리는 사용한 DPU와 실행 시간을 기준으로 계산되며, S3 요청·데이터 전송과 Glue Data Catalog 사용료도 별도로 발생할 수 있습니다. AWS는 쿼리별 DPU 사용량을 `GetQueryExecution`에서 확인하도록 안내합니다. 따라서 스캔 바이트가 줄었는지만으로 비용이 절감됐다고 판단하지 말고, 대표 쿼리의 실제 DPU와 실행 시간을 기록해야 합니다. [사용량 확인과 비용 제어](https://docs.aws.amazon.com/athena/latest/ug/duckdb-usage-and-costs.html)

## 2. SQL이 성공해도 결과가 달라질 수 있다

Athena 엔진 v3와 DuckDB는 문법뿐 아니라 일부 연산의 결과 규칙도 다릅니다. 쿼리가 오류 없이 실행되는 것만 확인하면 숫자나 업무 지표가 조용히 바뀌는 문제를 놓칠 수 있습니다.

| 연산 | Athena 엔진 v3 | DuckDB | 확인할 점 |
|---|---:|---:|---|
| `5 / 2` | `2` | `2.5` | 정수 나눗셈의 소수 부분 처리 |
| `CAST(2.5E0 AS BIGINT)` | `3` | `2` | 정확히 중간인 값의 반올림 규칙 |
| `1 / 0` | 쿼리 실패 | `inf` | 예외 대신 무한대가 결과에 남을 수 있음 |

AWS 문서는 Athena 엔진 v3에서 정수 나눗셈이 소수 부분을 버리는 반면 DuckDB의 `/`는 `DOUBLE` 결과를 반환한다고 설명합니다. 기존 정수 나눗셈 동작이 필요하면 DuckDB의 `//`를 사용해야 합니다. 부동소수점 값을 정수로 변환할 때는 v3가 절반을 0에서 멀어지는 방향으로 반올림하지만, DuckDB는 가장 가까운 짝수로 반올림합니다. 0으로 나누는 식도 v3에서는 실패할 수 있지만 DuckDB에서는 무한대가 반환될 수 있습니다. [AWS의 산술 연산 차이 문서](https://docs.aws.amazon.com/athena/latest/ug/duckdb-functions-numeric-arithmetic-operators.html) · [형 변환과 반올림 차이](https://docs.aws.amazon.com/athena/latest/ug/duckdb-expressions.html)

이 차이는 주문당 평균 수량, 금액 배분, 비율, 지표 집계에 영향을 줄 수 있습니다. 특히 `DECIMAL` 나눗셈은 v3에서 `DECIMAL`을 반환하지만 DuckDB의 `/`는 `DOUBLE`을 반환할 수 있습니다. 소수점 자릿수가 중요한 재무 집계라면 결과 형식과 반올림 자릿수까지 명시해야 합니다. [AWS의 나눗셈 함수 안내](https://docs.aws.amazon.com/athena/latest/ug/duckdb-functions-numeric-division-and-divisors.html)

AWS는 v3 쿼리의 호환성을 평가하고 DuckDB SQL로 변환한 뒤 실행 결과를 검증하는 마이그레이션 에이전트를 제공합니다. 다만 자동 검증은 행 수, 열 수·이름, 자료형 같은 결과 메타데이터를 비교하며, **행의 실제 값은 비교하지 않습니다**. 검증 성공 표시가 나와도 비율·반올림 결과가 같은지 업무 규칙에 따라 따로 대조해야 합니다. 에이전트는 변환을 돕는 도구이지 결과값의 동등성을 보증하지 않습니다. [Athena DuckDB 마이그레이션 에이전트](https://docs.aws.amazon.com/athena/latest/ug/duckdb-migration-agent.html) · [검증 범위](https://docs.aws.amazon.com/athena/latest/ug/duckdb-migration-agent-validate.html)

## 3. 프리뷰의 지원 범위를 먼저 확인한다

현재 프리뷰는 미국 동부 버지니아·오하이오, 미국 서부 오리건, 유럽 아일랜드, 아시아 태평양 도쿄에서 제공됩니다. 한국 리전은 목록에 없습니다. 또 다른 AWS 리전에 있는 S3 버킷을 직접 읽는 기능도 지원되지 않습니다. [리전별 제공 범위](https://docs.aws.amazon.com/athena/latest/ug/duckdb-availability.html)

프리뷰 문서에는 운영 환경에서 중요한 제약도 명시되어 있습니다. Lake Formation에 등록된 S3 테이블은 현재 쿼리할 수 없고, 외부 데이터베이스에 대한 연합 쿼리, 준비된 SQL 문과 쿼리 결과 재사용, 일부 뷰·테이블 형식 및 Iceberg 유지 관리 기능도 지원되지 않습니다. 사용 중인 기능이 하나라도 해당하면 전체 작업 그룹을 바꾸기보다 별도 DuckDB 작업 그룹에서 적합한 쿼리만 시험하는 편이 안전합니다. 두 엔진은 Glue Data Catalog를 공유하므로 기존 v3 작업 그룹을 비교 기준과 복귀 경로로 유지할 수 있습니다. [DuckDB 프리뷰의 고려 사항과 제한](https://docs.aws.amazon.com/athena/latest/ug/duckdb-considerations-limitations.html)

비용 통제 설정도 그대로 동작한다고 가정하면 안 됩니다. AWS 문서에 따르면 `BytesScannedCutoffPerQuery` 값은 설정으로 받아들여져도 DuckDB 작업 그룹에서 쿼리별 스캔 한도로 강제되지 않습니다. 대신 DPU 상한과 CloudWatch 경보를 사용해 한 쿼리가 소비할 수 있는 컴퓨팅을 제한하고, `GetQueryExecution`의 사용량을 확인하도록 안내합니다. [Athena의 DPU 사용량 및 비용 제어](https://docs.aws.amazon.com/athena/latest/ug/duckdb-usage-and-costs.html)

## 4. 운영 전에는 결과·비용·권한을 함께 시험한다

데이터 플랫폼이나 실무 팀은 다음 순서로 제한된 검증을 할 수 있습니다.

1. **대표 쿼리를 고릅니다.** 대시보드 집계, 금액 계산, 대형 조인, AI 분석 에이전트의 반복 조회처럼 사용 빈도와 영향도가 다른 쿼리를 선정합니다.
2. **동일한 데이터 스냅샷으로 양쪽을 비교합니다.** 엔진 v3와 DuckDB의 실행 시간을 비교할 때 원본 데이터가 달라지면 결과 차이의 원인을 구별할 수 없습니다.
3. **값과 자료형을 대조합니다.** 행 수, 합계·평균, NULL·무한대, 나눗셈과 반올림, JSON·날짜 변환 결과를 업무 기준과 비교합니다.
4. **지원 범위와 접근 정책을 확인합니다.** 대상 테이블이 Lake Formation 제약에 걸리는지, S3와 작업 그룹이 같은 리전인지, 필요한 뷰와 데이터 형식을 읽을 수 있는지 점검합니다.
5. **실제 사용량으로 비용을 산정합니다.** 같은 조건에서 DPU 사용량, 실행 시간, S3 요청을 기록하고, DPU 상한과 CloudWatch 경보를 적용합니다.

처음부터 전체 쿼리 카탈로그를 이동할 이유는 없습니다. 특정 유형의 대형 분석이나 짧은 탐색 쿼리에서 정확성과 비용 이점이 확인되면 그 범위만 넓히면 됩니다. 반대로 계산 결과가 달라지거나 접근 통제가 맞지 않으면 Athena 엔진 v3에 남겨야 합니다.

## 5. 데이터 엔지니어링 교육에서 볼 지점

이번 변화는 쿼리 엔진 교체가 성능만의 문제가 아니라는 점을 보여 줍니다. 같은 SQL 문장이 실행되더라도 엔진의 자료형·반올림·오류 처리 규칙에 따라 업무 지표가 바뀔 수 있습니다. 또한 병렬 처리 방식과 사용량 계량, 데이터 카탈로그와 권한 모델이 결과 비용과 실행 가능성을 함께 결정합니다.

수업이나 실습에서는 작은 표를 만들어 `5 / 2`, `1 / 0`, 반올림 경계값과 소수 나눗셈을 두 엔진에서 실행해 볼 수 있습니다. 이후 같은 쿼리를 Parquet와 Iceberg 데이터에서 비교하고, DPU 사용량과 접근 제한까지 기록하면 “쿼리가 빠르게 끝났다”를 넘어 재현성·정확성·운영 비용을 함께 검토하는 연습이 됩니다.

DuckDB를 Athena에 연결한 발표는 로컬에서 쓰던 분석 흐름을 클라우드 데이터로 확장하려는 시도입니다. AWS가 제시한 성능과 비용 수치보다 중요한 운영 기준은 **같은 입력에서 결과가 보존되는지, 필요한 접근 제어와 기능을 지원하는지, 실제 사용량이 예산에 맞는지**입니다. 프리뷰를 별도 작업 그룹에서 검증하고 업무 결과의 동등성을 확인한 뒤 적용 범위를 정하는 것이 합리적입니다.

## 참고 자료

- [AWS, Amazon Athena powered by DuckDB 프리뷰 발표 (2026-12-01)](https://aws.amazon.com/about-aws/whats-new/2026/12/amazon-athena-now-powered-by-duckdb/)
- [AWS Athena, DuckDB 사용 안내와 실행 방식](https://docs.aws.amazon.com/athena/latest/ug/use-duckdb.html)
- [AWS Athena, 프리뷰 기능의 제한 사항](https://docs.aws.amazon.com/athena/latest/ug/duckdb-considerations-limitations.html)
- [AWS Athena, 엔진 간 산술 연산 차이](https://docs.aws.amazon.com/athena/latest/ug/duckdb-functions-numeric-arithmetic-operators.html)
- [AWS Athena, DPU 사용량과 비용 제어](https://docs.aws.amazon.com/athena/latest/ug/duckdb-usage-and-costs.html)
- [DuckDB, Athena와 DuckDB Scales 발표 (2026-12-01)](https://duckdb.org/2026/12/01/duckdb-scales)
- [TechTarget, AWS가 Athena 엔진으로 DuckDB를 채택한 배경 (2026-12-01)](https://www.techtarget.com/news/aws-makes-duckdb-the-engine-for-athena-to-meet-ais-database-demands/876032/)
