---
layout: default
title: Bookmarks
---

<div class="page">
  <h1 class="page-title">Bookmarks</h1>
  <p class="text-muted">
    Everything I saved on X, grouped by the folders I keep them in — {{ site.data.bookmark_folders | size }}
    folders. Images are downloaded here rather than hotlinked, so a deleted post does not take the picture with it.
  </p>

  {% for group in site.data.bookmark_folders %}
    {% assign name = group[0] %}
    {% assign items = group[1] %}
    <section class="mb-5">
      <h2 class="mb-1" id="{{ name | slugify }}">{{ name }} <span class="text-muted small">· {{ items | size }}</span></h2>
      <div class="row row-cols-1 row-cols-md-2 g-3">
        {% for it in items %}
        <div class="col">
          <div class="blog-card p-3 h-100 d-flex flex-column"><!-- imgs:{{ it.media_items.size }} id:{{ it.id }} -->
            {% if it.media_items.size > 0 %}
            <a href="https://x.com/{{ it.author }}/status/{{ it.tweet_id }}" target="_blank" rel="noopener" class="d-block mb-2">
              <img src="{{ it.media_items[0].src | relative_url }}" alt="{{ it.media_items[0].alt | default: 'post image' }}"
                   loading="lazy" style="width:100%;height:180px;object-fit:cover;border-radius:8px;"/>
            </a>
            {% endif %}
            <p class="text-muted small mb-1">
              {{ it.date }} · <a href="https://x.com/{{ it.author }}/status/{{ it.tweet_id }}" target="_blank" rel="noopener">@{{ it.author }}</a>
            </p>
            <p class="mb-2 small">{{ it.text | truncate: 240 }}</p>
            {% if it.text.size > 240 %}
            <details class="mb-2">
              <summary class="small text-muted">full post</summary>
              <p class="small mt-2">{{ it.text | newline_to_br }}</p>
            </details>
            {% endif %}
            {% if it.links.size > 0 %}
            <ul class="small mb-0 ps-3">
              {% for l in it.links %}
                {% assign snap = site.data.bookmarks_archive[l] %}
                <li>
                  <a href="{{ l }}" target="_blank" rel="noopener">{{ l | remove: 'https://' | remove: 'http://' | truncate: 52 }}</a>
                  {% if snap %}<a class="text-muted" href="{{ snap.archive }}" target="_blank" rel="noopener" title="archived copy">⧉ copy</a>{% endif %}
                </li>
              {% endfor %}
            </ul>
            {% else %}
            <p class="small mb-0 text-muted">
              no external link ·
              <a href="https://x.com/{{ it.author }}/status/{{ it.tweet_id }}" target="_blank" rel="noopener">open the post →</a>
            </p>
            {% endif %}
          </div>
        </div>
        {% endfor %}
      </div>
    </section>
  {% endfor %}
</div>
