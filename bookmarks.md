---
layout: default
title: Bookmarks
---

<div class="page">
  <h1 class="page-title">Bookmarks</h1>
  <p class="text-muted">X posts I saved because they pointed at something worth keeping. Pulled from the bookmarks API, not retyped.</p>

  {% assign items = site.links | where: "via", "bookmark" | sort: "date" | reverse %}
  {% if items.size > 0 %}
  {% for item in items %}
  <div class="link-row mb-4">
    <p class="text-muted small mb-1">{{ item.date | date: "%b %d, %Y" }}{% if item.source %} · {{ item.source }}{% endif %}</p>
    <h3 class="mb-1"><a href="{{ item.link }}" target="_blank" rel="noopener">{{ item.title }}</a></h3>
    <p class="mb-1">{{ item.excerpt | strip_html | truncatewords: 30 }}</p>
    <p class="small"><a href="{{ item.url | relative_url }}">note →</a></p>
  </div>
  {% endfor %}
  {% else %}
  <p class="text-muted">Nothing here yet — the X pull fills this automatically.</p>
  {% endif %}
</div>
