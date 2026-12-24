---
layout: default
title: "Cloud SQL의 PostgreSQL 19 프리뷰, 버전 전환 전에 확인할 것"
date: 2026-12-25 06:04:32 +0900
excerpt: "Google Cloud가 12월 17일 Cloud SQL for PostgreSQL 19 프리뷰를 발표했다. 비동기 I/O, 복제 지연과 확장 기능 호환성을 중심으로 업그레이드 실험을 설계한다."
tags: [PostgreSQL, "Google Cloud", "Cloud SQL", "데이터베이스", "클라우드"]
ai_assisted: true
description: "Cloud SQL의 PostgreSQL 19 프리뷰 범위와 데이터베이스 업그레이드 전 성능·복제·확장 기능 점검 방법을 살펴본다."
---

Google Cloud는 12월 17일 Cloud SQL for PostgreSQL에서 PostgreSQL 19를 프리뷰로 제공한다고 발표했습니다. 커뮤니티는 11월 19일 PostgreSQL 19를 정식 출시했습니다. 오픈소스의 정식 출시와 관리형 서비스의 제공 단계는 별도로 확인해야 합니다. Google은 이 프리뷰에 정식 출시 전 약관이 적용되고 지원이 제한될 수 있다고 안내합니다. [Google Cloud 출시 노트](https://docs.cloud.google.com/sql/docs/postgres/release-notes) · [PostgreSQL 19 공식 발표](https://www.postgresql.org/about/news/postgresql-19-released-3449/)

## I/O 설정과 실제 병목을 구분한다

PostgreSQL 19는 비동기 I/O 작업자 수를 부하에 맞춰 조정할 수 있습니다. Cloud SQL 출시 노트에 따르면 기존 `io_workers` 플래그는 `io_min_workers`, `io_max_workers` 등 동적 작업자 설정으로 대체됩니다. 이전 버전의 플래그를 그대로 넘기는 배포 스크립트와 인프라 설정을 점검하세요. [Cloud SQL 기술 해설](https://cloud.google.com/blog/products/databases/postgresql-19-now-available-on-cloud-sql)

비동기 I/O는 데이터를 읽는 동안 다른 작업을 진행할 여지를 줍니다. 효과는 쿼리의 접근 패턴, 캐시 적중률, CPU와 스토리지 대역폭에 따라 달라집니다. Google의 기술 해설은 순차 스캔에서 작업자 상한에 따라 대기 횟수가 달라진 예를 보여줍니다. 이 결과를 서비스 전체의 응답 시간 개선율로 적용하기는 어렵습니다. 실제 쿼리는 `EXPLAIN (ANALYZE, IO)`와 시스템 지표를 함께 보며 병목을 찾아야 합니다. `ANALYZE`는 쿼리를 실행하므로 운영 데이터에 쓰기 작업을 하는 쿼리에는 특히 주의해야 합니다.

## 읽기 복제본에서 방금 쓴 데이터를 보려면

PostgreSQL 19의 `WAIT` 명령은 WAL 위치가 지정한 단계에 도달할 때까지 기다릴 수 있습니다. 기본 대기 모드인 `standby_replay`는 대기 서버에 변경이 재생될 때까지 기다립니다. 시간 제한을 생략하거나 0으로 설정하면 무기한 대기할 수 있습니다. [PostgreSQL WAIT 문서](https://www.postgresql.org/docs/19/sql-wait.html)

예를 들어 주문 저장 직후 읽기 복제본에서 주문을 조회하면 복제 지연 때문에 아직 보이지 않을 수 있습니다. 커밋 이후의 적절한 WAL 위치를 확보하고 복제본에서 제한 시간 안에 재생됐는지 확인하는 흐름을 설계할 수 있습니다. 시간 초과나 복제본 승격 시에는 주 서버로 조회를 전환할지 오류를 반환할지 정해야 합니다. 위치가 어떤 트랜잭션을 포함하는지와 복제본 연결 경로를 검증하고, Cloud SQL에서 해당 명령을 사용할 수 있는지도 시험하세요.

## 확장 기능과 전환 계획을 함께 살펴본다

Cloud SQL의 12월 17일 출시 노트는 PostgreSQL 19에서 `pg_plan_advice`와 `pg_stash_advice`를 새로 제공하고, `pg_hint_plan`과 `pg_ivm` 등을 제공하지 않는다고 안내합니다. 기존 확장을 사용하는 서비스라면 설치 목록과 쿼리 의존성을 먼저 조사해야 합니다. [Cloud SQL 확장 기능 문서](https://docs.cloud.google.com/sql/docs/postgres/extensions)

메이저 버전 전환 전에는 운영 데이터의 비식별 복사본으로 별도 인스턴스를 준비하고 스키마, 확장, 드라이버와 인증 동작을 확인해 보세요. 같은 데이터와 쿼리로 실행 계획, 상위 지연 구간, 복제 지연을 비교하면 회귀를 찾는 데 도움이 됩니다. 전환 방식과 중단 시간, 복구 절차는 서비스별로 연습해야 합니다. [Cloud SQL 메이저 버전 업그레이드 문서](https://docs.cloud.google.com/sql/docs/postgres/upgrade-major-db-version-inplace)

## 교육 실습에서 검증하기

실습에서는 주 서버에 데이터를 쓴 뒤 복제본에서 곧바로 읽는 경우와 재생 위치를 확인한 뒤 읽는 경우를 비교해 보세요. 대기 시간이 길어질 때 애플리케이션의 응답 시간과 오류 처리도 기록합니다. 프리뷰 환경은 운영 배포 판단과 구분하고, 비용이 발생하는 실습 자원은 사용 후 정리하세요.

## 참고 자료

- [Google Cloud, Cloud SQL PostgreSQL 19 기술 해설 (2026-12-17)](https://cloud.google.com/blog/products/databases/postgresql-19-now-available-on-cloud-sql)
- [Google Cloud, Cloud SQL for PostgreSQL 출시 노트 (2026-12-17)](https://docs.cloud.google.com/sql/docs/postgres/release-notes)
- [PostgreSQL 프로젝트, 19 릴리스 노트 (2026-11-19)](https://www.postgresql.org/docs/19/release-19.html)
- [PostgreSQL, WAIT 명령](https://www.postgresql.org/docs/19/sql-wait.html)
- [Google Cloud, PostgreSQL 확장 기능](https://docs.cloud.google.com/sql/docs/postgres/extensions)
- [Google Cloud, 메이저 버전 업그레이드](https://docs.cloud.google.com/sql/docs/postgres/upgrade-major-db-version-inplace)
