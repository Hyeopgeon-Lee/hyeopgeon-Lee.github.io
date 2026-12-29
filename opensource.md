---
layout: default
title: "오픈소스 기여 | 이협건 교수"
description: "이협건 교수의 Apache Spark, Apache Airflow, Apache Arrow, pandas, Sentence Transformers, vLLM, Triton, ONNX Runtime 오픈소스 버그 수정 기여 및 GitHub Pull Request 진행 현황"
permalink: /opensource/
opensource_page: true
---

{% assign snapshot = site.data.contribution_status %}
<header class="research-hero">
  <p class="eyebrow">OPEN SOURCE CONTRIBUTIONS</p>
  <h1>오픈소스 기여</h1>
  <p>빅데이터·데이터 엔지니어링·AI 분야 오픈소스 버그 수정 내역</p>
  <div class="research-overview" aria-label="GitHub 기여 현황">
    <div><strong>{{ site.data.contributions.size }}</strong><span>등록된 PR</span></div>
    <div><strong>{{ snapshot.counts.open | default: "—" }}</strong><span>심사 중</span></div>
    <div><strong>{{ snapshot.counts.merged | default: "—" }}</strong><span>병합 완료</span></div>
  </div>
</header>

<p class="contribution-note">{% if snapshot.checked_at %}최근 갱신 <time datetime="{{ snapshot.checked_at }}">{{ snapshot.checked_at | date: "%Y.%m.%d %H:%M" }} KST</time>{% else %}상태 확인 필요{% endif %}</p>

<p class="contribution-note"><a href="{{ '/2026/12/26/open-source-regression-testing.html' | relative_url }}">버그 재현과 회귀 테스트 사례 읽기 →</a></p>

<section class="publication-year" aria-labelledby="contribution-title">
  <div class="publication-year__heading"><h2 id="contribution-title">기여 상세 내역</h2><a class="text-link" href="https://github.com/Hyeopgeon-Lee">GitHub 프로필 ↗</a></div>
  <div class="publication-list">
    {% for item in site.data.contributions %}
    {% assign record = snapshot.records[item.key] %}
    <article class="publication-card contribution-detail">
      <div class="contribution-logo"><img src="{{ '/assets/images/contributions/' | append: item.logo | relative_url }}" alt="" width="{{ item.width }}" height="{{ item.height }}" loading="lazy" decoding="async"></div>
      <div>
        <div class="contribution-detail-top"><span class="contribution-field">{{ item.field | escape }}</span>{% include contribution-status.html item=item %}</div>
        <h3>{{ item.name | escape }} · {{ item.summary | escape }}</h3>
        <p class="publication-authors contribution-description">{{ item.description | escape }}</p>
        <p class="publication-authors">{{ item.detail | escape }}</p>
        <p class="publication-source"><strong>검증 이력:</strong> {{ item.verification | escape }}</p>
        {% if record.created_at %}<p class="publication-source">PR 제출 {{ record.created_at | date: "%Y.%m.%d" }}{% if record.state == 'merged' and record.merged_at %} · 병합 {{ record.merged_at | date: "%Y.%m.%d" }}{% endif %}</p>{% endif %}
        <a class="text-link contribution-pr-link" href="https://github.com/{{ item.repo }}/pull/{{ item.pr }}">GitHub PR #{{ item.pr }} 상세 보기 ↗</a>
      </div>
    </article>
    {% endfor %}
  </div>
</section>
