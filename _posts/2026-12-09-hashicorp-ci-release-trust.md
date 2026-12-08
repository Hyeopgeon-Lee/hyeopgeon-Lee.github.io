---
layout: default
title: "HashiCorp CI 침해가 드러낸 릴리스 신뢰의 한계: Terraform 업데이트 점검법"
date: 2026-12-09 06:09:32 +0900
excerpt: "HashiCorp는 12월 5일 CI 시스템의 악성 활동을 확인하고 새 릴리스 제한과 자격 증명 조사를 공지했다. 공개된 제품 릴리스가 변조됐다는 증거는 아직 확인되지 않았지만, Aikido는 빌드·서명 관련 자격 증명이 노출됐다고 분석했다. 서명과 잠금 파일이 각각 무엇을 보장하는지, 자동 업데이트를 어떻게 점검할지 살펴본다."
tags: [HashiCorp, Terraform, "소프트웨어 공급망", "CI/CD", 보안]
ai_assisted: true
description: "HashiCorp는 12월 5일 CI 시스템의 악성 활동을 확인하고 새 릴리스 제한과 자격 증명 조사를 공지했다. 공개된 제품 릴리스가 변조됐다는 증거는 아직 확인되지 않았지만, Aikido는 빌드·서명 관련 자격 증명이 노출됐다고 분석했다. 서명과 잠금 파일이 각각 무엇을 보장하는지, 자동 업데이트를 어떻게 점검할지 살펴본다."
---

Terraform과 Vault 같은 인프라 도구는 실행 권한이 넓고, 공급자 플러그인과 자동화 파이프라인을 통해 클라우드 운영에 직접 연결됩니다. 그래서 공급업체의 빌드·배포 파이프라인에서 자격 증명이 노출됐다는 소식은 “악성 버전이 이미 배포됐는가”와 “다음 릴리스를 어떻게 신뢰할 것인가”를 나눠 살펴봐야 합니다.

HashiCorp는 2026년 12월 5일 자사 CI 시스템에서 잠재적 악성 활동을 확인했다고 밝혔고, 12월 7일 보안 공지에서 조사 중인 자격 증명 범위와 제품 배포 영향을 점검하고 있다고 설명했습니다. 공지 기준으로는 공개된 커뮤니티·엔터프라이즈 제품 릴리스가 침해됐다는 증거를 확인하지 못했지만, 조사가 계속되는 동안 신규 릴리스를 제한하고 자동 업그레이드를 잠시 피하도록 권고했습니다. [HashiCorp 보안 공지 HCSEC-2026-64](https://discuss.hashicorp.com/t/hcsec-2026-64-security-update-regarding-hashicorp-ci-systems/78844)

## 1. 확인된 사실과 아직 조사 중인 주장을 구분한다

보안업체 Aikido는 12월 5일 HashiCorp의 자동화 계정 두 개가 Vault, Packer, 개발자 포털과 여러 Terraform 공급자 저장소 등 12개 저장소에 악성 브랜치를 만들고, GitHub Actions 워크플로와 Go 테스트를 통해 CI 비밀 값과 클라우드 인증 정보를 수집하려 했다고 분석했습니다. Aikido는 적어도 여섯 저장소의 실행 기록에서 자격 증명이 CI 환경 밖으로 전송된 정황을 확인했다고 밝혔습니다. 그중에는 릴리스와 서명 서비스에 연결된 값도 포함됐다고 보고했습니다. [Aikido 분석](https://www.aikido.dev/blog/stolen-hashicorp-release-keys-users-at-risk)

여기서 중요한 구분이 있습니다. **HashiCorp가 확인한 것은 CI 시스템의 악성 활동과 자격 증명 접근 가능성 조사이며, 릴리스 서명 키가 탈취됐다는 구체적인 목록은 Aikido의 분석입니다.** HashiCorp는 공개 공지에서 아직 제품 릴리스가 침해됐다는 증거를 찾지 못했다고 밝혔습니다. SecurityWeek와 ITPro도 HashiCorp의 릴리스 제한, Aikido의 자격 증명 유출 주장, 현재까지 악성 공개 릴리스가 확인되지 않았다는 점을 각각 보도했습니다. 따라서 지금 단계에서 “Terraform이나 Vault의 모든 기존 버전이 악성”이라고 단정할 근거는 없습니다. [SecurityWeek 보도](https://www.securityweek.com/hashicorp-restricts-software-releases-following-cyberattack/) · [ITPro 보도](https://www.itpro.com/cyber-resilience/data-breaches/hold-off-on-new-releases-of-affected-projects-researchers-issue-alert-after-hashicorp-breach-exposes-credentials)

## 2. 유효한 서명이 있어도 공급 경로를 살펴야 한다

디지털 서명은 특정 개인 키로 소프트웨어나 체크섬에 서명했다는 사실을 확인합니다. 일반적으로 사용자는 이 서명과 신뢰하는 공개 키를 이용해 출처와 무결성을 검증합니다. 그러나 서명 키나 서명 서비스의 자격 증명이 공격자에게 노출됐다면, **서명이 맞는다는 사실만으로 해당 시점 이후의 빌드가 정상적인 소스와 검토 절차를 거쳤다고 보장할 수 없습니다.**

이 사건에서 HashiCorp는 서명 관련 자격 증명 노출 가능성을 조사하고 있고, Aikido는 그 일부가 CI 환경에서 유출됐다고 분석했습니다. 실제로 공격자가 그 자격 증명을 사용해 악성 릴리스를 만들었다는 증거는 발표되지 않았습니다. 그러므로 “서명 검증은 쓸모없다”가 아니라, 키가 신뢰 가능한 상태인지 확인될 때까지 서명 하나만 안전성 판단의 근거로 삼지 말아야 한다는 의미입니다.

Terraform의 **.terraform.lock.hcl**은 공급자별 선택 버전과 패키지 체크섬을 기록합니다. 이미 검토한 구성에 잠금 파일이 커밋되어 있으면, Terraform은 다음 실행에서도 기록된 버전을 선택하고 저장된 체크섬과 맞지 않는 패키지를 거부할 수 있습니다. 다만 이 파일이 추적하는 것은 공급자 버전이며, 원격 모듈과 Terraform CLI 자체까지 모두 잠그지는 않습니다. 또한 새 공급자를 처음 받아들일 때는 그 시점에 신뢰를 설정해야 하며, **terraform init -upgrade**는 저장된 공급자 버전을 갱신할 수 있습니다. [Terraform 의존성 잠금 파일 문서](https://developer.hashicorp.com/terraform/language/files/dependency-lock)

## 3. 현재 사용자는 자동 업그레이드와 잠금 파일을 점검한다

HashiCorp는 자동화된 Terraform·공급자·기타 HashiCorp 소프트웨어 업그레이드를 일시적으로 피하고, 공급자 의존성을 잠금 파일로 고정하며, 활동 로그를 확인하라고 권고했습니다. Aikido는 서명 관련 자격 증명 회전과 사고 조치가 확인될 때까지 영향 가능성이 있는 프로젝트의 새 릴리스를 보류하라고 추가로 권고했습니다. 이 두 권고는 발행 주체가 다르므로, 운영 조직은 HashiCorp의 공식 공지와 후속 업데이트를 기준으로 조치 상태를 다시 확인해야 합니다.

실무에서는 다음 순서로 점검할 수 있습니다.

1. **현재 버전을 기록합니다.** Terraform CLI, Vault, Packer와 사용하는 Terraform 공급자의 정확한 버전을 목록으로 남깁니다.
2. **잠금 파일 변경을 검토합니다.** 저장소의 **.terraform.lock.hcl**을 보존하고, 사고 시점 이후 버전이나 체크섬이 바뀌었다면 변경 이유와 검토 기록을 확인합니다. 자동으로 잠금 파일을 다시 만들거나 무심코 **terraform init -upgrade**를 실행하지 않습니다.
3. **자동 갱신을 잠시 멈춥니다.** Dependabot·Renovate와 배포 파이프라인의 일괄 업데이트가 영향 가능 버전을 자동으로 받아들이지 않는지 확인합니다.
4. **공식 공지의 침해 지표와 실행 기록을 대조합니다.** HashiCorp는 HCSEC-2026-64에 조사 관련 네트워크 지표를 공개했습니다. 자동화 계정의 변경, CI 작업, 공급자 버전 변경을 해당 시간대와 비교합니다.
5. **새 버전은 출처와 상태를 함께 확인합니다.** 공식 릴리스 기록, 태그, 변경 내역과 공급업체의 키 회전·조사 완료 공지를 확인합니다. 체크섬이 기존에 신뢰한 값과 다른 경우에는 설치를 중단하고 검토합니다.

잠금 파일이 있다고 모든 위험이 사라지는 것은 아닙니다. 사고 이전에 신뢰한 버전과 체크섬을 보존하는 데는 도움이 되지만, 새 버전을 처음 승인하는 절차를 대신하지 않습니다. 따라서 Terraform CLI와 Vault 같은 별도 실행 파일은 각각 버전을 고정하고, 업데이트 전에는 공식 공지와 체크섬을 따로 확인해야 합니다.

## 4. CI 비밀 값은 로그 마스킹만으로 보호되지 않는다

Aikido의 분석에서는 공격자가 CI 실행 환경의 비밀 값과 토큰에 접근하려 한 정황이 나왔습니다. 일부 작업은 값을 인코딩해 공개 작업 로그에 남기기도 했습니다. GitHub는 로그에서 알려진 비밀 문자열을 자동으로 가리지만, 문서에서는 로그 마스킹이 완전한 보안 경계가 아니라고 설명합니다. 비밀 값을 인코딩하거나 변형하면 자동 마스킹을 우회할 수 있습니다. [GitHub Actions 보안 사용 지침](https://docs.github.com/en/actions/reference/security/secure-use)

이런 파이프라인은 다음 경계를 점검해야 합니다.

- 자동화 계정에는 맡은 작업에 필요한 저장소 쓰기 권한만 줍니다.
- 검토되지 않은 브랜치나 외부 기여 코드가 저장소 비밀 값과 쓰기 권한이 있는 토큰을 함께 사용하는 작업을 실행하지 못하게 합니다.
- GITHUB_TOKEN의 권한을 작업별로 최소화하고, 배포 환경에는 승인과 보호 규칙을 둡니다.
- OIDC를 사용하는 경우 토큰을 발급하는 것만으로 안전하다고 보지 말고, 클라우드 측 신뢰 정책을 저장소·브랜치·환경·대상 서비스 범위로 제한합니다.
- 릴리스 서명 키는 일반 테스트 작업에 상시 노출하지 않고, 검토된 릴리스 절차에서만 접근하도록 분리합니다.

GitHub의 보안 문서도 신뢰할 수 없는 코드가 비밀 값이나 권한 있는 GITHUB_TOKEN을 사용하는 워크플로에서 실행되지 않도록 경고합니다. 이 사건의 구조는 소스 저장소 자체의 악성 코드 유입만 감시해서는 부족하며, 누가 자동화 계정을 사용하고 어떤 이벤트가 비밀 값을 가진 작업을 실행하는지 함께 감사해야 함을 보여 줍니다.

## 5. 교육과 운영에서 얻을 교훈

소프트웨어 업데이트를 검증할 때는 “서명이 맞는가?”를 넘어 신뢰의 전체 경로를 질문해야 합니다. 소스 변경이 검토되었는지, 빌드 작업이 승인된 입력만 사용했는지, 서명 키가 정상적으로 관리됐는지, 배포 채널과 체크섬이 일치하는지를 각각 확인해야 합니다.

실습에서는 같은 공급자 버전을 잠금 파일이 있는 경우와 없는 경우에 설치해 차이를 비교할 수 있습니다. 이어서 잠금 파일의 버전이나 체크섬을 바꾸는 변경을 코드 리뷰 대상으로 만들고, 자동 업그레이드가 어떤 조건에서 새 값을 승인하는지 확인하면 됩니다. 이 과정은 공급망 보안이 서명 도구 하나의 문제가 아니라 **권한·빌드·검토·배포·소비 단계의 연결된 통제**라는 점을 보여 줍니다.

현재 확인된 사실은 HashiCorp가 CI 침해를 조사하고 릴리스 제한을 시행했으며, 공개 제품 릴리스의 변조 증거는 아직 확인하지 못했다는 것입니다. 보안 연구업체가 제기한 서명 자격 증명 노출 주장은 중요한 위험 신호지만, 공식 확인된 결과와 구분해 다뤄야 합니다. 운영자는 자동 업그레이드를 잠시 중단하고 알려진 버전과 잠금 파일을 보존한 뒤, HashiCorp의 자격 증명 조치와 릴리스 재개 공지를 확인하고 업데이트를 다시 시작하는 것이 적절합니다.

## 참고 자료

- [HashiCorp, HCSEC-2026-64 CI 시스템 보안 업데이트 (2026-12-07)](https://discuss.hashicorp.com/t/hcsec-2026-64-security-update-regarding-hashicorp-ci-systems/78844)
- [Aikido Security, 유출된 HashiCorp 릴리스 키와 Terraform·Vault 사용자 대응 (2026-12-07, 12월 8일 갱신)](https://www.aikido.dev/blog/stolen-hashicorp-release-keys-users-at-risk)
- [SecurityWeek, HashiCorp의 릴리스 제한과 CI 침해 보도 (2026-12-08)](https://www.securityweek.com/hashicorp-restricts-software-releases-following-cyberattack/)
- [ITPro, HashiCorp 자격 증명 노출과 새 릴리스 보류 권고 (2026-12-08)](https://www.itpro.com/cyber-resilience/data-breaches/hold-off-on-new-releases-of-affected-projects-researchers-issue-alert-after-hashicorp-breach-exposes-credentials)
- [HashiCorp, Terraform 의존성 잠금 파일 문서](https://developer.hashicorp.com/terraform/language/files/dependency-lock)
- [GitHub, Actions 보안 사용 지침](https://docs.github.com/en/actions/reference/security/secure-use)
