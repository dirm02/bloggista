---
layout: default
title: Bookmarks
---

<div class="page">
  <h1 class="page-title">Bookmarks</h1>
  <p class="text-muted">
    Everything I saved on X, grouped by the folders I keep them in. Pulled from the bookmarks
    API, not retyped — {{ site.data.bookmark_folders | size }} folders, newest first inside each.
  </p>

  {% for group in site.data.bookmark_folders %}
    {% assign name = group[0] %}
    {% assign items = group[1] %}
    <section class="mb-5">
      <h2 class="mb-1">{{ name }} <span class="text-muted small">· {{ items | size }}</span></h2>
      <div class="row row-cols-1 row-cols-md-2 g-3">
        {% for it in items limit:6 %}
        <div class="col">
          <div class="blog-card p-3 h-100">
            <p class="text-muted small mb-1">{{ it.date }} · @{{ it.author }}</p>
            <p class="mb-2">{{ it.text | truncate: 220 }}</p>
            {% if it.links.size > 0 %}
            <p class="small mb-0">
              {% for l in it.links limit:2 %}
                <a href="{{ l }}" target="_blank" rel="noopener">{{ l | remove: 'https://' | remove: 'http://' | truncate: 52 }}</a>{% unless forloop.last %} · {% endunless %}
              {% endfor %}
            </p>
            {% endif %}
          </div>
        </div>
        {% endfor %}
      </div>
      {% if items.size > 6 %}
      <p class="small text-muted mt-2">+ {{ items.size | minus: 6 }} more in this group</p>
      {% endif %}
    </section>
  {% endfor %}
</div>
