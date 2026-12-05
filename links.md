---
layout: default
title: Links
---

<div class="page">
  <h1 class="page-title">Links</h1>
  <p class="text-muted">
    The ones I actually read and wrote up — {{ site.links | size }} notes, newest first.
    The full ranking of every run lives in dated batches.
  </p>

  <p class="mb-4">
    <a href="{{ '/picks/' | relative_url }}" class="btn btn-outline-primary btn-sm me-2 mb-2">Picks by shelf →</a>
    <a href="{{ '/trends/' | relative_url }}" class="btn btn-outline-primary btn-sm mb-2">Every run, batched by date →</a>
  </p>

  {% assign sorted = site.links | sort: "date" | reverse %}
  <div class="blog-grid row">
    {% for item in sorted limit:24 %}
    <div class="col-12 col-sm-6 col-md-4 col-lg-3 mb-4">
      <a href="{{ item.url | relative_url }}" class="blog-card text-decoration-none">
        <div class="blog-card-image">
          <img src="{% if item.shot %}{{ item.shot | relative_url }}{% elsif item.image %}{{ item.image | relative_url }}{% else %}{{ '/assets/images/portfolio-placeholder.svg' | relative_url }}{% endif %}"
               alt="{{ item.title }}" loading="lazy"
               onerror="this.src='{{ '/assets/images/portfolio-placeholder.svg' | relative_url }}'"/>
        </div>
        <div class="blog-card-content">
          <h3 class="blog-card-title">{{ item.title }}</h3>
          <p class="blog-card-date">{{ item.date | date: "%b %d, %Y" }}{% if item.source %} · {{ item.source }}{% endif %}</p>
          <p class="blog-card-excerpt">{{ item.excerpt | strip_html | truncatewords: 16 }}</p>
        </div>
      </a>
    </div>
    {% endfor %}
  </div>
</div>
