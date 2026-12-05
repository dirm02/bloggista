---
layout: default
title: Links
---

<div class="page">
  <h1 class="page-title">Links</h1>
  <p class="text-muted">
    {{ site.links | size }} written up · {{ site.data.trending.count }} ranked in the latest
    curator run. Thumbnails are the repositories themselves — click any card.
    <br /><a href="{{ '/picks/' | relative_url }}">Picks by shelf →</a> ·
    <a href="{{ '/trends/' | relative_url }}">every run, batched by date →</a>
  </p>

  {% assign sorted = site.links | sort: "date" | reverse %}
  <div class="blog-grid row">
    {% for item in sorted %}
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

  <h2 class="mt-5">Ranked this run — not written up yet</h2>
  <p class="text-muted small">
    Top 60 of {{ site.data.trending.count }} by curator overlap, from the run
    {{ site.data.trending.generated }}.
  </p>

  <div class="blog-grid row">
    {% for t in site.data.trending.items limit:60 %}
    <div class="col-12 col-sm-6 col-md-4 col-lg-3 mb-4">
      <a href="{{ t.url }}" target="_blank" rel="noopener" class="blog-card text-decoration-none">
        <div class="blog-card-image">
          <img src="{{ t.thumb }}" alt="{{ t.repo }} repository preview" loading="lazy"
               onerror="this.src='{{ '/assets/images/portfolio-placeholder.svg' | relative_url }}'"/>
        </div>
        <div class="blog-card-content">
          <h3 class="blog-card-title">{{ t.repo }}</h3>
          <p class="blog-card-date">{{ t.curators }} curators · {{ t.stars }}★</p>
          <p class="blog-card-excerpt">{{ t.desc | truncatewords: 18 }}</p>
        </div>
      </a>
    </div>
    {% endfor %}
  </div>
</div>
