---
layout: default
title: Links
---

<div class="page">
  <h1 class="page-title">Links</h1>
  <p class="text-muted">
    Bookmarks worth keeping — what I read, what changed my mind, and what I build
    against. {{ site.links | size }} notes so far.
  </p>

  {% assign sorted = site.links | sort: "date" | reverse %}
  {% for item in sorted %}
  <div class="link-row mb-4">
    <p class="text-muted small mb-1">
      {{ item.date | date: "%b %d, %Y" }}{% if item.source %} · {{ item.source }}{% endif %}
    </p>
    <h3 class="mb-1">
      <a href="{{ item.link }}" target="_blank" rel="noopener">{{ item.title }}</a>
    </h3>
    <p class="mb-1">{{ item.excerpt | strip_html | truncatewords: 30 }}</p>
    <p class="small">
      <a href="{{ item.url | relative_url }}">note →</a>
    </p>
  </div>
  {% else %}
  <p class="text-muted">Nothing collected yet.</p>
  {% endfor %}
</div>
