---
layout: default
title: "Ansible Galaxy 보안 사고, 컬렉션의 무결성을 어떻게 확인할까"
date: 2027-01-01 06:04:57 +0900
excerpt: "Ansible 커뮤니티가 12월 30일 Galaxy의 제한적 재개와 저장 아티팩트 점검 결과를 안내했다. 조사에서 확인한 범위와 남은 불확실성을 구분하고, CI에 저장된 컬렉션을 검증하는 방법을 살펴본다."
tags: [Ansible, "소프트웨어 공급망", "CI/CD", 보안, DevOps]
ai_assisted: true
description: "Ansible Galaxy 사고의 공식 점검 결과와 연구자 분석을 비교하고, 컬렉션 캐시·출처·자격 증명을 점검하는 실무 절차를 정리한다."
---

인프라 자동화에 쓰는 Ansible 컬렉션은 서버 설정과 배포 작업에 필요한 권한으로 실행될 수 있습니다. 패키지를 받는 공개 저장소에 사고가 발생하면 어떤 파일을 언제 내려받았는지 확인하는 일이 중요해집니다. Ansible 커뮤니티는 12월 28일 Galaxy 보안 사고를 알렸고, 30일에는 컬렉션과 역할 다운로드를 재개했다고 공지했습니다. 업로드는 아직 비활성화된 상태라고 안내합니다. [Ansible 커뮤니티 공지](https://forum.ansible.com/t/galaxy-ansible-com-is-in-limited-functionality-mode/47041)

## 조사 결과가 말하는 범위

커뮤니티는 생산 데이터베이스의 컬렉션과 역할을 디스크 사본 및 체크섬과 비교해 데이터 손상이나 변조의 증거를 발견하지 못했다고 설명했습니다. 웹 세션, GalaxyNG GitHub 앱 세션과 Galaxy 토큰은 무효화했다고 밝혔습니다. 공지는 검토가 계속되고 있다고 안내하므로 서비스 상태와 후속 공지를 함께 확인해야 합니다.

보안 연구팀 Lava는 12월 26일 침해 정황을 발견해 Red Hat에 보고했다고 밝혔습니다. 29일 후속 분석에서 공격이 12월 7일 발생했고 Galaxy의 자격 증명과 사용자 관련 토큰을 대상으로 했다고 설명했습니다. 연구팀 StepSecurity는 공개 미러에서 확보한 1,026개 컬렉션 버전을 조사해 사용자가 설치할 컬렉션에서 악성 변경을 찾지 못했다고 보고했습니다. 이 수치는 연구팀이 확보한 버전의 범위이며 모든 다운로드의 무결성을 증명하지는 않습니다. [Lava 분석](https://lava.security/blog/ansible-galaxy-zero-day-breach) · [StepSecurity 검증 범위](https://www.stepsecurity.io/blog/ansible-galaxy-compromise-what-we-verified-how-to-check-exposure)

## 원래 받은 파일을 기준으로 확인한다

먼저 12월 7일부터 서비스 중단 시점까지 Galaxy에서 컬렉션을 받은 CI 작업과 개발 환경을 찾습니다. 사내 미러나 프록시가 대신 다운로드한 경우도 포함합니다. 빌드 로그, 캐시, 설치된 파일과 승인 당시의 체크섬을 보존하세요. 지금 다시 받은 파일은 과거 빌드가 실제 사용한 파일과 같았는지 알려주지 못합니다.

승인한 시점에 별도로 보관한 SHA-256 값이나 신뢰할 수 있는 이전 빌드의 파일과 비교합니다. 배포 서버가 제공한 체크섬만 같은 경로에서 다시 받아 비교하면 저장소와 체크섬이 함께 바뀐 경우를 구분하기 어렵습니다. 서명된 컬렉션은 신뢰하는 키로 매니페스트 서명을 검증할 수 있습니다. 서명 지원 여부와 설치 방식에 따른 제약은 공식 문서에서 확인하세요. [Ansible 컬렉션 설치 및 서명 검증 문서](https://docs.ansible.com/projects/ansible/latest/collections_guide/collections_installing.html)

## 자격 증명과 배포 경로를 점검한다

Galaxy 토큰을 사용하는 자동화는 새 토큰이 필요한지 확인하고 비밀 저장소의 값을 갱신합니다. 커뮤니티 안내에 따라 GitHub로 로그인하는 사용자는 앱 재승인이 필요합니다. GitHub의 승인된 OAuth 앱 목록에서 기존 Galaxy 권한을 검토하고 필요하면 철회하세요. 다른 토큰의 교체 여부는 접근 기록과 노출 범위를 기준으로 결정합니다.

캐시와 승인된 아티팩트 저장소는 조사 증거를 보존한 뒤 갱신합니다. 컬렉션 버전을 고정하고 승인 시점의 해시를 별도로 기록하면 이후 파일 변경을 검출하는 데 도움이 됩니다. 배포 단계에서 사용하는 클라우드 권한도 작업별로 제한하면 검증을 통과한 코드에 문제가 있더라도 영향을 줄일 수 있습니다.

## 수업과 운영에서 검증 절차 만들기

실습에서는 임의의 테스트 컬렉션을 승인한 뒤 별도 저장한 해시와 설치 파일을 비교해 보세요. 같은 버전 이름을 가진 테스트 파일의 내용을 바꾸면 버전 문자열만 검사하는 방식과 파일 해시를 검사하는 방식이 어떻게 다른지 확인할 수 있습니다. 운영 환경에서는 불일치한 파일을 실행하지 않고 원본과 로그를 보존해 조사 담당자에게 전달합니다.

## 참고 자료

- [Ansible 커뮤니티, 제한적 서비스 재개 공지 (2026-12-30 갱신)](https://forum.ansible.com/t/galaxy-ansible-com-is-in-limited-functionality-mode/47041)
- [Lava, Galaxy 사고 분석 (2026-12-29)](https://lava.security/blog/ansible-galaxy-zero-day-breach)
- [StepSecurity, 컬렉션 검증 분석 (2026-12-28)](https://www.stepsecurity.io/blog/ansible-galaxy-compromise-what-we-verified-how-to-check-exposure)
- [The Next Web, Ansible Galaxy 사고 보도 (2026-12-28)](https://thenextweb.com/news/ansible-galaxy-breach-lava-security-red-hat-offline)
- [Ansible 공식 문서, 컬렉션 설치](https://docs.ansible.com/projects/ansible/latest/collections_guide/collections_installing.html)
