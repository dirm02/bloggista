---
layout: default
title: Likes
---

<div class="page">
  <h1 class="page-title">Likes</h1>
  <p class="text-muted">Posts I liked — usually a tool, a demo or an argument I want to be able to find again.</p>

  {% assign items = site.links | where: "via", "like" | sort: "date" | reverse %}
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
