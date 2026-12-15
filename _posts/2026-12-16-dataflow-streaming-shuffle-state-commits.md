---
layout: default
title: "Dataflow 스트리밍 개선: 느린 키가 전체 파이프라인을 막지 않도록"
date: 2026-12-16 06:00:12 +0900
excerpt: "Google Cloud가 12월 14일 Dataflow Streaming Engine의 셔플 전송과 상태 저장 구조 개선을 공개했다. 긴 RPC 스트림과 분할된 커밋 큐의 의미를 살펴보고, 지연과 정확성을 함께 검증하는 방법을 정리한다."
tags: [Google Cloud, Dataflow, 스트리밍, "Apache Beam", "데이터 엔지니어링"]
ai_assisted: true
description: "Google Cloud가 12월 14일 Dataflow Streaming Engine의 셔플 전송과 상태 저장 구조 개선을 공개했다. 긴 RPC 스트림과 분할된 커밋 큐의 의미를 살펴보고, 지연과 정확성을 함께 검증하는 방법을 정리한다."
---

실시간 광고 집계나 장비 로그 분석에서는 입력이 계속 들어오는 동안 같은 키의 데이터를 모으고 상태를 저장해야 합니다. 특정 광고에 클릭이 몰리거나 저장소의 일부 응답이 느려지면, 관련 없는 데이터까지 기다리는 일이 생길 수 있습니다. Google Cloud는 12월 14일 Dataflow Streaming Engine의 셔플 전송과 상태 커밋 구조를 재설계했다고 설명했습니다. 회사에 따르면 두 변경은 Streaming Engine 파이프라인에 기본 적용되며 사용자 코드나 설정을 바꿀 필요가 없습니다. [Google Cloud 기술 해설](https://cloud.google.com/blog/products/data-analytics/how-dataflow-streaming-engine-rebuilt-shuffle-and-state-commits)

## 셔플에서 무엇을 바꿨나

Apache Beam의 GroupByKey는 키와 윈도에 따라 데이터를 묶습니다. 상태를 사용하는 처리도 키와 윈도에 범위가 묶입니다. 데이터가 여러 작업자에 흩어져 있다면 필요한 데이터를 같은 처리 단계로 전달해야 합니다. Dataflow는 이 과정에서 네트워크 전송과 재시도, 중복 제거를 관리합니다. [Apache Beam 모델 기본 개념](https://beam.apache.org/documentation/basics/)

Google의 설명에 따르면 기존에는 작업자 사이에서 묶음마다 원격 프로시저 호출(RPC)을 만들었습니다. 수신자가 밀리면 거절과 재시도가 반복돼 연결 관리와 버퍼에 자원이 더 들었습니다. 새 구조는 연결된 작업자 사이에 오래 유지되는 양방향 스트림을 사용합니다. 흐름 제어로 송신 속도를 조절하고, 수신자는 저장이 완료된 묶음부터 응답할 수 있습니다. 스트림에서 묶음이 도착하는 순서가 곧 모든 처리의 완료 순서를 뜻하지는 않습니다.

## 느린 키의 영향을 줄이는 방법

상태를 저장할 때 하나의 키 범위에 커밋이 줄을 서면, 특정 키의 저장이 늦어져 같은 범위의 다른 키도 기다릴 수 있습니다. Google은 범위를 여러 하위 구역으로 나누고 각 구역이 독립적으로 커밋하도록 바꿨습니다. 느린 키가 속한 구역은 영향을 받지만 나머지 구역은 계속 진행할 수 있습니다.

이 구조는 지연이 긴 일부 요청 때문에 전체 분포의 상위 구간이 나빠지는 현상을 줄이는 데 도움이 됩니다. Google은 특히 키 쏠림과 저장 지연이 있는 경우를 설명합니다. 한 키 자체의 처리 속도에는 여전히 한계가 있으므로 최대 지연까지 반드시 줄어든다고 기대하면 안 됩니다. 공개된 설명만으로 모든 작업의 비용 절감률을 예측할 수도 없습니다.

## 정확히 한 번의 범위를 확인한다

Dataflow 스트리밍은 기본적으로 정확히 한 번 처리 모드를 사용하며, 중복을 허용하는 최소 한 번 모드도 선택할 수 있습니다. 정확히 한 번 모드에서도 사용자 변환 코드는 재시도로 여러 번 실행될 수 있습니다. 파이프라인 안에서 결과가 중복 반영되지 않는다는 보장과 외부 API 호출이나 데이터베이스 쓰기가 한 번만 일어난다는 보장은 다릅니다. 외부 저장소까지의 보장은 출력 커넥터와 설계에 따라 달라집니다. [Dataflow 정확히 한 번 처리 문서](https://docs.cloud.google.com/dataflow/docs/concepts/exactly-once)

예를 들어 결제 이벤트를 외부 서비스에 전달한다면 이벤트 ID를 기준으로 중복 요청을 안전하게 처리할 수 있는지 확인해야 합니다. 윈도 집계가 늦은 데이터로 수정될 수 있다면 결과의 버전과 갱신 규칙도 정해야 합니다. Beam의 워터마크와 허용 지연 설정은 늦게 도착한 데이터를 언제 반영할지 결정하는 데 쓰입니다. [Beam 프로그래밍 가이드](https://beam.apache.org/documentation/programming-guide/)

## 운영과 실습에서 확인할 것

운영자는 변경 전후의 동일한 작업 구간에서 입력량, 처리량, 시스템 지연, 백로그와 워터마크 추이를 비교할 수 있습니다. 자원 기반 과금이라면 Streaming Engine 사용량과 비용도 함께 기록합니다. 트래픽과 키 분포가 다른 기간을 그대로 비교하면 플랫폼 변경의 효과를 구분하기 어렵습니다. 외부 데이터베이스가 병목이라면 셔플이 개선돼도 종단 지연은 그대로일 수 있습니다.

실습에서는 균등한 키를 가진 이벤트와 한 키에 집중된 이벤트를 각각 만들어 같은 윈도 집계를 실행해 보세요. 결과 건수와 중복 여부를 먼저 확인하고, 키별 처리량과 지연을 비교합니다. 집계가 결합 가능한 연산이라면 부분 집계를 적용할 여지가 있는지도 검토합니다. 상태와 순서에 의존하는 처리에서는 키를 임의로 나누면 결과 의미가 달라질 수 있습니다. 이런 실험은 관리형 서비스의 개선 효과와 애플리케이션의 데이터 설계 문제를 구분하는 데 도움이 됩니다.

## 참고 자료

- [Google Cloud, Dataflow 셔플과 상태 커밋 재설계 (2026-12-14)](https://cloud.google.com/blog/products/data-analytics/how-dataflow-streaming-engine-rebuilt-shuffle-and-state-commits)
- [Google Cloud, Dataflow 2026 기능 소개 (2026-12-10)](https://cloud.google.com/blog/products/data-analytics/dataflow-in-2026-new-ai-streaming-compute-and-lakehouse-tools)
- [Apache Beam, 모델 기본 개념](https://beam.apache.org/documentation/basics/)
- [Apache Beam, 프로그래밍 가이드](https://beam.apache.org/documentation/programming-guide/)
- [Google Cloud, Dataflow 정확히 한 번 처리](https://docs.cloud.google.com/dataflow/docs/concepts/exactly-once)
- [Google Cloud, Dataflow 작업 측정항목](https://docs.cloud.google.com/dataflow/docs/guides/using-monitoring-intf)
