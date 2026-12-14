---
layout: default
title: "NemesIIS 취약점 대응: ASP.NET 서버는 패치와 침해 확인을 함께 해야 한다"
date: 2026-12-14 09:07:41 +0900
excerpt: "CVE-2026-142748(NemesIIS)는 .NET Framework 기반 classic ASP.NET의 런타임 컴파일 경로를 노리는 원격 코드 실행 취약점이다. Microsoft와 영국 NCSC가 실제 악용을 확인한 가운데, 적용 대상과 재부팅 조건, 침해 후 점검 순서를 살펴본다."
tags: [ASP.NET, IIS, ".NET Framework", 취약점, 보안]
ai_assisted: true
description: "CVE-2026-142748(NemesIIS)는 .NET Framework 기반 classic ASP.NET의 런타임 컴파일 경로를 노리는 원격 코드 실행 취약점이다. Microsoft와 영국 NCSC가 실제 악용을 확인한 가운데, 적용 대상과 재부팅 조건, 침해 후 점검 순서를 살펴본다."
---

IIS를 운영한다면 이번 주에는 단순히 “Windows 업데이트를 했는가?”만 확인해서는 부족합니다. CVE-2026-142748, 별칭 NemesIIS는 .NET Framework의 classic ASP.NET 런타임 컴파일 경로에서 발생하는 원격 코드 실행 취약점입니다. Microsoft는 12월 11일 위협 분석에서 실제 공격을 확인했다고 밝혔고, 영국 국가사이버보안센터(NCSC)도 적극적인 악용을 확인해 즉시 대응을 촉구했습니다.

## 어떤 서버가 영향을 받나

이 문제는 IIS 자체의 모든 기능에 걸친 취약점이라기보다 **.NET Framework에서 동작하는 classic ASP.NET의 런타임 컴파일 경로**와 관련됩니다. NCSC는 .NET Framework 3.5, 4.6.2, 4.7 계열, 4.8 및 4.8.1을 사용하는 ASP.NET 서버를 대상으로 제시합니다. 실제 영향 여부는 해당 버전과 취약 기능의 사용 여부를 Microsoft 보안 권고에서 확인해야 합니다. Huntress는 ASP.NET Core는 영향을 받지 않는다고 구분합니다.

공격자는 인증 없이 조작된 HTTP 요청을 보내 컴파일 과정에 개입할 수 있습니다. Microsoft가 분석한 공격에서는 IIS 작업자 프로세스 `w3wp.exe`가 Visual Basic 컴파일러 `vbc.exe`를 실행하고, `App_Web_*.dll` 형태의 결과물을 불러오는 흔적이 관찰됐습니다. 코드가 실행되면 권한은 해당 웹 애플리케이션의 애플리케이션 풀 계정에 따릅니다. 따라서 서버 관리자 권한이 곧바로 주어지는 취약점은 아니어도, 애플리케이션 풀에 파일·데이터베이스·클라우드 자격 증명 접근 권한이 과하게 부여돼 있다면 피해 범위가 커질 수 있습니다.

## 패치에는 서버 재부팅까지 포함한다

Microsoft는 이 취약점의 .NET Framework 보안 업데이트를 2026년 12월 8일 배포했습니다. 업데이트를 적용한 뒤 **서버를 재부팅해야 합니다.** IIS를 다시 시작하거나 애플리케이션 풀을 재활용하는 것만으로는 업데이트가 완료되지 않는다고 Microsoft는 안내합니다.

운영자는 인터넷에 노출된 서버부터 다음 순서로 확인하는 편이 좋습니다.

1. IIS 사이트와 애플리케이션을 조사해 classic ASP.NET과 .NET Framework 사용 여부를 확인합니다. Exchange·SharePoint 및 ASP.NET 기반 타사 제품도 서버 단위로 점검합니다.
2. 해당 Windows 및 .NET Framework 조합에 맞는 12월 8일 보안 업데이트가 설치됐는지 중앙 패치 관리 도구에서 확인합니다.
3. 업데이트 적용 후 서버를 재부팅하고, 재부팅 완료 상태와 설치된 업데이트를 다시 확인합니다.
4. 애플리케이션 풀 계정에 불필요한 로컬 관리자 권한이나 공유 저장소·서비스의 넓은 권한이 없는지 검토합니다.

특히 12월 10일에 별도로 배포된 IIS 긴급 업데이트는 **CVE-2026-105519**을 위한 것입니다. 이것은 NemesIIS의 .NET Framework 패치를 대체하지 않습니다. 같은 IIS 서버에서 두 문제가 함께 다뤄지고 있어도, 취약점별 업데이트와 재부팅을 각각 추적해야 합니다.

## 패치 전에 침해됐는지도 확인한다

패치는 알려진 취약 경로를 닫지만, 이미 서버에 들어온 공격자의 파일이나 훔친 비밀 정보를 자동으로 제거하지는 않습니다. Microsoft는 취약한 서버에서 웹셸, `w3wp.exe`의 비정상 자식 프로세스, ASP.NET machine key 노출 가능성을 조사하라고 권고합니다. 보안 연구업체 Huntress도 공격 뒤 웹셸과 여러 후속 활동을 관찰했다고 보고했습니다.

로그와 엔드포인트 기록에서는 평소와 다른 경로 조작 요청, 웹 작업자 프로세스가 컴파일러나 `cmd.exe`·PowerShell을 자식으로 실행한 흔적, 예상하지 못한 `App_Web_*.dll` 생성 등을 함께 살펴볼 수 있습니다. 각각의 흔적 하나만으로 침해를 확정해서는 안 되지만, 서로 연결되는 시간대와 프로세스 계보가 발견되면 사고 대응 절차로 전환해야 합니다. 의심되는 서버는 외부 접근을 제한하고, 웹셸·예약 작업·계정 및 접근 로그를 조사한 뒤 필요한 경우 재구축합니다. 침해가 의심되면 노출된 machine key와 관련 자격 증명도 교체해야 합니다. Microsoft는 키가 유출됐다면 패치만으로 공격자의 접근이 사라지지 않는다고 설명합니다.

## 운영과 교육에서 얻을 점

웹 애플리케이션 취약점 대응은 패치 버전 확인으로 끝나지 않습니다. 이 사례는 플랫폼 구성요소의 런타임 기능 하나가 여러 웹사이트와 타사 제품에 공통 영향을 줄 수 있음을 보여 줍니다. 운영 목록에는 제품 이름뿐 아니라 Windows·.NET Framework 버전, classic ASP.NET 사용 여부, 인터넷 노출, 업데이트와 재부팅 완료 시각을 함께 기록해야 합니다.

교육용 서버나 개발 서버도 운영 서버와 같은 프로세스 경계를 가질 수 있습니다. 실습 환경에서는 애플리케이션 풀을 별도 계정으로 실행하고 파일 쓰기 및 비밀 값 접근을 최소화해, 웹 코드 실행 취약점이 생겼을 때 권한 설계가 피해 범위를 어떻게 바꾸는지 확인할 수 있습니다. 취약점 공지의 “영향 제품”을 실제 배포 구성과 대조하는 습관도 함께 익혀야 합니다.

## 참고 자료

- [Microsoft Security Blog, ASP.NET 및 IIS 취약점 악용·완화 안내 (2026-12-11)](https://www.microsoft.com/en-us/security/blog/2026/12/11/critical-asp-net-iis-vulnerabilities-exploitation-mitigation-microsoft-defender-guidance/)
- [Microsoft Security Response Center, CVE-2026-142748 보안 권고](https://msrc.microsoft.com/update-guide/vulnerability/CVE-2026-142748)
- [영국 NCSC, .NET Framework ASP.NET 취약점의 적극적 악용 안내](https://www.ncsc.gov.uk/sites/default/files/2026-12/Active-exploitation-of-vulnerability-affecting-Microsoft-NET-Framework-ASPNET.pdf)
- [Huntress, NemesIIS 악용 추적 및 기술 분석 (2026-12-12 갱신)](https://www.huntress.com/blog/nemesiis-exploitation-iis-aspnet)
