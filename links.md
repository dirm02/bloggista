---
layout: default
title: Links
---

<div class="page">
  <h1 class="page-title">Links</h1>

  <h2 class="mt-2 mb-3">Runs by date</h2>
  <div class="row row-cols-1 row-cols-md-2 g-4 mb-5">
    {% for run in site.data.runs %}
    <div class="col">
      <a href="{{ '/trends/' | append: run.label | append: '/' | relative_url }}" class="blog-card d-block text-decoration-none h-100 p-3">
        <h3 class="blog-card-title mb-1">{{ run.pretty }}</h3>
        <p class="text-muted small mb-1">{{ run.repos }} repos · {{ run.batches }} batches · picks by shelf included</p>
        <p class="small mb-0">Open the run — every repository with its thumbnail</p>
      </a>
    </div>
    {% endfor %}
  </div>

  <h2 class="mb-3">Written up</h2>
  <p class="text-muted">
    The ones I actually read and wrote up — {{ site.links | size }} notes, newest first.
  </p>

  <p class="mb-4">
    <a href="{{ '/picks/' | relative_url }}" class="btn btn-outline-primary btn-sm me-2 mb-2">Picks by shelf →</a>
    <a href="{{ '/trends/' | relative_url }}" class="btn btn-outline-primary btn-sm mb-2">Every run, batched by date →</a>
  </p>


  {% assign sorted = site.links | sort: "date" | reverse %}
  <div class="row row-cols-1 row-cols-sm-2 row-cols-md-3 row-cols-lg-4 g-4">
    {% for item in sorted limit:24 %}
    <div class="col">
      <a href="{{ item.url | relative_url }}" class="blog-card text-decoration-none h-100">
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

  <p class="text-muted small mt-4">build {{ site.time | date: "%Y-%m-%d %H:%M UTC" }} — if this timestamp is old, hard-refresh (Ctrl+Shift+R)</p>

</div>
