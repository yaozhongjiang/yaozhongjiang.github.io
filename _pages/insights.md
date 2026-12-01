---
permalink: /insights/
title: "Insight"
excerpt: ""
author_profile: false
---

<div class="site-wrap">
  <section class="insight-intro" tabindex="0" aria-label="Introduction" aria-expanded="false">
    <p>These notes gather ideas that grew out of personal interest. They are kept apart from the publications, projects, and work presented on the other pages of this site, and each one is retained as a personal record rather than offered as a research result.</p>
    <div class="insight-dash" data-insights-dashboard role="region" aria-label="Dashboard">
      <h2>Dashboard</h2>
      <div class="insight-overview" data-insight-overview>
        <h3 class="insight-section-label">Likes, comments, and views</h3>
        <div class="insight-chart" data-insight-chart></div>
        <table class="pub-table insight-cuts">
          <thead>
            <tr>
              <th>Cut</th>
              <th class="num">Likes</th>
              <th class="num">Comments</th>
              <th class="num">Views</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <th scope="row">Overall</th>
              <td class="num" data-cut="overall" data-metric="likes">…</td>
              <td class="num" data-cut="overall" data-metric="comments">…</td>
              <td class="num" data-cut="overall" data-metric="views">…</td>
            </tr>
            <tr>
              <th scope="row">Last month</th>
              <td class="num" data-cut="month" data-metric="likes">…</td>
              <td class="num" data-cut="month" data-metric="comments">…</td>
              <td class="num" data-cut="month" data-metric="views">…</td>
            </tr>
            <tr>
              <th scope="row">Top 3</th>
              <td class="num" data-cut="top" data-metric="likes">…</td>
              <td class="num" data-cut="top" data-metric="comments">…</td>
              <td class="num" data-cut="top" data-metric="views">…</td>
            </tr>
          </tbody>
        </table>
        <p class="insight-chart-note">Last month is the past 30 days. Top 3 is the three notes with the most likes and comments. Views break a tie.</p>
      </div>
      <div class="pub-table-wrap">
        <table class="pub-table insight-note-table">
          <thead>
            <tr>
              <th>Note</th>
              <th class="num">Views</th>
              <th class="num">Likes</th>
              <th class="num">Comments</th>
            </tr>
          </thead>
          <tbody>
            {% for post in site.data.insights.posts %}
            <tr data-insight="{{ post.slug }}">
              <td><a href="{{ '/insights/' | append: post.slug | append: '/' | relative_url }}" target="_self">{{ post.title }}</a></td>
              <td class="num" data-field="views">…</td>
              <td class="num" data-field="likes">…</td>
              <td class="num" data-field="comments">…</td>
            </tr>
            {% else %}
            <tr>
              <td colspan="4">No notes yet.</td>
            </tr>
            {% endfor %}
          </tbody>
        </table>
      </div>
      <h3 class="insight-section-label">Comments</h3>
      <div class="insight-dash-comments">
        {% for post in site.data.insights.posts %}
        <section class="insight-dash-post" data-insight="{{ post.slug }}">
          <h3>{{ post.title }}</h3>
          <ol class="insight-comments" data-insight-comments="{{ post.slug }}"></ol>
        </section>
        {% endfor %}
      </div>
    </div>
  </section>

  <p class="insight-store-note" data-insights-store-note>Likes, comments, notes, and views are shared across visitors.</p>
  <p class="insight-status" data-insights-status role="status"></p>

  <div class="insights-layout">
    <details class="insights-toc" open>
      <summary>Directory</summary>
      <ol>
        {% for post in site.data.insights.posts %}
        <li data-insight="{{ post.slug }}">
          <a href="{{ '/insights/' | append: post.slug | append: '/' | relative_url }}" target="_self">{{ post.title }}</a>
          {% if post.sample %}<span class="insight-kicker">Sample</span>{% endif %}
          <time datetime="{{ post.date }}">{{ post.date }}</time>
        </li>
        {% else %}
        <li>No notes yet.</li>
        {% endfor %}
      </ol>
    </details>

    <div class="insight-feed">
      <div class="insight-list-head">
        <div class="insight-sort" role="group" aria-label="Reorder notes">
          <button type="button" data-sort="heat" aria-pressed="false" aria-sort="none">Heat</button>
          <button type="button" data-sort="time" aria-pressed="false" aria-sort="none">Time</button>
        </div>
      </div>
    <ul class="insight-cards">
      {% for post in site.data.insights.posts %}
      <li class="insight-card{% unless post.media or post.cover %} insight-card--text{% endunless %}" id="{{ post.slug }}" data-insight="{{ post.slug }}" data-date="{{ post.date }}" data-order="{{ forloop.index0 }}">
        {% if post.media %}
        <div class="insight-card-media">
          {% include insight-media.html %}
        </div>
        {% elsif post.cover %}
        <div class="insight-card-media">
          <a class="insight-card-cover" href="{{ '/insights/' | append: post.slug | append: '/' | relative_url }}" target="_self" tabindex="-1" aria-hidden="true">
            <img src="{{ post.cover.src | relative_url }}" alt="{{ post.cover.alt | default: '' | escape }}" loading="lazy" decoding="async">
          </a>
        </div>
        {% endif %}
        <div class="insight-card-copy">
          <h2>
            <a href="{{ '/insights/' | append: post.slug | append: '/' | relative_url }}" target="_self">{{ post.title }}</a>
            {% if post.sample %}<span class="insight-kicker">Sample</span>{% endif %}
          </h2>
          <p class="insight-summary">{{ post.summary }}</p>
          <time datetime="{{ post.date }}">{{ post.date }}</time>
          <p class="insight-counts">
            <button type="button" class="insight-like" data-insight-like="{{ post.slug }}" aria-pressed="false" aria-label="Like">
              <svg class="insight-icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z"></path></svg>
              <span data-field="likes">…</span>
              <span class="visually-hidden">likes</span>
            </button>
            <span class="insight-views" data-insight-views="{{ post.slug }}">
              <svg class="insight-icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 5C7 5 2.73 8.11 1 12c1.73 3.89 6 7 11 7s9.27-3.11 11-7c-1.73-3.89-6-7-11-7zm0 11.5a4.5 4.5 0 110-9 4.5 4.5 0 010 9zm0-2.3a2.2 2.2 0 100-4.4 2.2 2.2 0 000 4.4z"></path></svg>
              <span data-field="views">…</span>
              <span class="visually-hidden">views</span>
            </span>
            <span><span data-field="comments">…</span> comments</span>
          </p>
        </div>
      </li>
      {% endfor %}
    </ul>
    </div>
  </div>
</div>
<script src="{{ '/assets/js/insights.js' | relative_url }}" defer></script>
