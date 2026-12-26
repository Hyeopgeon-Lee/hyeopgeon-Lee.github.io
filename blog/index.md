---
layout: default
title: "AI·클라우드·빅데이터 기술 블로그 | 이협건 교수"
description: "AI 에이전트, Kubernetes, 클라우드 네이티브, DevOps, 빅데이터와 소프트웨어 개발을 다룬 이협건 교수의 기술 해설 및 실무 적용 기록입니다."
permalink: /blog/
---

<div class="blog-intro">
  <p class="eyebrow">TECHNICAL NOTES</p>
  <h1>기술 블로그</h1>
  <p>AI, 클라우드, 빅데이터, 소프트웨어 엔지니어링을 직접 탐구하고 가르치며 정리한 기록입니다.</p>
</div>

<nav class="author-page-links" aria-label="기술 주제 탐색">
  {% for topic in site.data.blog_topics %}
    <a href="#{{ topic.id }}">{{ topic.title }}</a>
  {% endfor %}
</nav>

<div class="blog-list-heading">
  <h2>주제별 전체 글</h2>
  <span>{{ site.posts | size }} Articles</span>
</div>

{% for topic in site.data.blog_topics %}
<section aria-labelledby="{{ topic.id }}" class="blog-topic">
  <div class="blog-list-heading">
    <h2 id="{{ topic.id }}">{{ topic.title }}</h2>
  </div>
  <p>{{ topic.description }}</p>
  {% for post in site.posts %}
    {% capture category %}{% include post-topic.html post=post %}{% endcapture %}
    {% assign category = category | strip %}
    {% if category == topic.id %}
    <div class="post-card">
      <a class="post-card__title" href="{{ post.url | relative_url }}">{{ post.title }}</a>
      <div class="post-card__meta">{{ post.date | date: "%Y-%m-%d" }}</div>
      {% if post.excerpt %}
      <div class="post-card__excerpt">{{ post.description | default: post.excerpt | strip_html | truncate: 180 }}</div>
      {% endif %}
    </div>
    {% endif %}
  {% endfor %}
</section>
{% endfor %}
