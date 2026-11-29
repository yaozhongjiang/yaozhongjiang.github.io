---
permalink: /insights/dashboard/
title: "Dashboard"
excerpt: ""
author_profile: false
---

<div class="site-wrap" data-insights-dashboard>
  <div class="insights-heading">
    <h1 class="page-heading">Dashboard</h1>
    <a class="insight-dash-link" href="{{ '/insights/' | relative_url }}" target="_self">见解</a>
  </div>
  <p class="contact-note">Likes, comments, and views for every note.</p>
  <p class="insight-store-note" data-insights-store-note>Likes, comments, and views are shared across visitors.</p>
  <p class="insight-status" data-insights-status role="status"></p>

  <div class="pub-table-wrap">
    <table class="pub-table">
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
          <td><a href="{{ '/insights/' | relative_url }}#{{ post.slug }}" target="_self">{{ post.title }}</a></td>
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

  <h2 class="insight-section-label">Comments</h2>
  {% for post in site.data.insights.posts %}
  <section class="insight-dash-post" data-insight="{{ post.slug }}">
    <h3>{{ post.title }}</h3>
    <ol class="insight-comments" data-insight-comments="{{ post.slug }}"></ol>
  </section>
  {% endfor %}
</div>
<script src="{{ '/assets/js/insights.js' | relative_url }}" defer></script>
