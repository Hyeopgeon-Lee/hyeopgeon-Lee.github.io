---
layout: default
title: "Databricks Zerobus 영속 스트림 베타, 재시작 후 중복을 막는 조건"
date: 2026-12-30 06:00:20 +0900
excerpt: "Databricks가 12월 23일 Zerobus Ingest 영속 스트림을 베타로 공개했다. 스트림 ID와 오프셋을 이용한 정확히 한 번 전달의 조건, 장애 복구와 실습 방법을 살펴본다."
tags: [Databricks, Zerobus, "데이터 엔지니어링", 스트리밍, "Delta Lake"]
ai_assisted: true
description: "Zerobus 영속 스트림의 재개 방식과 정확히 한 번 전달의 범위를 설명하고 장애 복구 시 확인할 설계 조건을 정리한다."
---

센서나 애플리케이션에서 발생한 이벤트를 데이터 테이블로 보내다가 연결이 끊기면, 마지막 요청이 저장됐는지 발신자는 모를 수 있습니다. 같은 이벤트를 다시 보내면 중복이 생길 수 있고, 건너뛰면 데이터가 빠질 수 있습니다. Databricks는 12월 23일 Lakeflow Connect의 Zerobus Ingest 영속 스트림을 베타로 안내했습니다. 스트림의 식별자와 진행 위치를 이용해 장애 뒤에도 수집을 재개하는 기능입니다. [Databricks 12월 출시 노트](https://docs.databricks.com/aws/en/release-notes/product/2026/december)

## 정확히 한 번 전달은 어떻게 동작할까

일반 스트림은 연결이 닫히면 종료됩니다. 확인 응답을 받지 못한 데이터를 새 스트림으로 다시 보내면 이미 저장된 행이 중복될 수 있습니다. 영속 스트림은 연결을 다시 열어도 같은 스트림 ID를 사용합니다. SDK는 수집 호출에 0부터 증가하는 오프셋을 부여합니다. 한 번에 여러 레코드를 보내면 그 배치 전체에 오프셋 하나가 부여됩니다. [Zerobus 영속 스트림 문서](https://docs.databricks.com/aws/en/ingestion/zerobus-persistent-streams)

재개할 때 반환되는 워터마크는 내구성이 확인된 가장 높은 오프셋입니다. 예를 들어 오프셋 0, 1, 2를 보낸 뒤 재개 워터마크가 1이라면 2부터 다시 보냅니다. 확인된 제출이 없다면 처음부터 보냅니다. 데이터가 내구성을 확보한 시점과 대상 테이블에 조회 가능해지는 시점은 다를 수 있습니다.

## 중복 방지는 클라이언트 설계에도 달려 있다

애플리케이션은 첫 전송 전에 스트림 ID를 영속 저장소에 기록하고, 각 오프셋에 어떤 원본 레코드나 배치가 대응하는지 재구성할 수 있어야 합니다. 재시작하면서 원본 순서나 배치 경계가 달라지면 같은 오프셋에 다른 데이터를 대응시킬 위험이 있습니다. 원본 큐의 파티션과 오프셋, 배치 경계를 함께 보관하는 설계를 검토하세요.

Zerobus는 레코드 내용이 아니라 스트림 ID와 오프셋을 기준으로 추적합니다. 같은 이벤트를 새 오프셋으로 보내면 중복 행이 생길 수 있습니다. 원본 시스템에서 이미 중복된 이벤트까지 자동으로 제거한다고 가정하면 안 됩니다. 업무상 고유 이벤트 ID가 필요하다면 별도로 관리하고 하류 처리에서도 검증하는 편이 좋습니다.

## 적용 조건과 운영 점검

문서에 따르면 워크스페이스 관리자가 Zerobus Ingest Exactly Once Delivery 프리뷰를 활성화해야 합니다. gRPC SDK를 사용하며 Python 1.11.0 이상, Rust 2.12.0 이상과 `eos` 기능, Java 1.10.0 이상, Go 1.9.0 이상을 지원합니다. 레코드는 JSON 또는 컴파일된 Protocol Buffers 형식이며 OAuth 또는 사용자 지정 헤더 제공자로 인증합니다. 실제 워크스페이스와 리전에서 기능을 사용할 수 있는지 먼저 확인하세요. [지원 조건과 SDK 안내](https://docs.databricks.com/aws/en/ingestion/zerobus-persistent-streams)

원본 큐의 메시지를 삭제하거나 커서를 전진시키기 전에는 대상의 내구성 확인이 필요합니다. 매 레코드마다 동기적으로 기다리면 처리량이 낮아질 수 있으므로 체크포인트나 확인 콜백을 사용하는 방법도 검토합니다. 일시적 오류는 SDK가 재연결을 시도할 수 있지만 인증 실패처럼 원인을 고쳐야 하는 오류도 있습니다. [확인 및 대기 문서](https://docs.databricks.com/aws/en/ingestion/zerobus-message-blocking) · [복구 패턴](https://docs.databricks.com/aws/en/ingestion/zerobus-recovery)

## 실습에서 장애 경계를 확인한다

테스트용 이벤트에 고유 ID를 넣고 전송 중 연결을 끊는 경우를 가정해 보세요. 스트림 ID와 원본 위치를 복구한 뒤 워터마크 이후의 데이터만 재전송하고, 대상 테이블에서 누락과 중복을 각각 검사합니다. 이어 같은 이벤트를 의도적으로 새 오프셋에 보내면 내용 기반 중복 제거가 별도 문제임을 확인할 수 있습니다. 베타 기능이므로 운영 적용 전에는 복구 절차와 장애 시 비용, 원본 보관 기간도 검토해야 합니다.

## 참고 자료

- [Databricks, 2026년 12월 출시 노트 (12월 23일 항목)](https://docs.databricks.com/aws/en/release-notes/product/2026/december)
- [Databricks, Persistent streams](https://docs.databricks.com/aws/en/ingestion/zerobus-persistent-streams)
- [Databricks, Message blocking and acknowledgment](https://docs.databricks.com/aws/en/ingestion/zerobus-message-blocking)
- [Databricks, Recovery and retry patterns](https://docs.databricks.com/aws/en/ingestion/zerobus-recovery)
- [Databricks Zerobus SDK 릴리스](https://github.com/databricks/zerobus-sdk/releases)
