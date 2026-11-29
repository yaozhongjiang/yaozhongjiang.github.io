---
permalink: /insights/
title: "Insight"
excerpt: ""
author_profile: false
---

<div class="site-wrap">
  <div class="insights-heading">
    <h1 class="page-heading">Insight</h1>
    <div class="insight-sort" role="group" aria-label="Reorder notes">
      <button type="button" data-sort="heat" aria-pressed="false" aria-sort="none">Heat</button>
      <button type="button" data-sort="time" aria-pressed="false" aria-sort="none">Time</button>
    </div>
  </div>

  <section class="insight-intro" tabindex="0" aria-label="Introduction" aria-expanded="false">
    <p>These notes are ideas that came from personal interest.</p>
    <p>They stand apart from the publications, projects, and work on the other pages of this site.</p>
    <p>Each note is a personal record, and it is not offered as a research result.</p>
    <div class="insight-dash" data-insights-dashboard role="region" aria-label="Dashboard">
      <h2>Dashboard</h2>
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
              <td><a href="#{{ post.slug }}" target="_self">{{ post.title }}</a></td>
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

  <p class="insight-store-note" data-insights-store-note>Likes, comments, and views are shared across visitors.</p>
  <p class="insight-status" data-insights-status role="status"></p>

  <div class="insights-layout">
    <details class="insights-toc" open>
      <summary>Directory</summary>
      <ol>
        {% for post in site.data.insights.posts %}
        <li data-insight="{{ post.slug }}">
          <a href="#{{ post.slug }}" target="_self">{{ post.title }}</a>
          {% if post.sample %}<span class="insight-kicker">Sample</span>{% endif %}
          <time datetime="{{ post.date }}">{{ post.date }}</time>
        </li>
        {% else %}
        <li>No notes yet.</li>
        {% endfor %}
      </ol>
    </details>

    <ul class="insight-cards">
      {% for post in site.data.insights.posts %}
      <li class="insight-card" id="{{ post.slug }}" data-insight="{{ post.slug }}" data-date="{{ post.date }}" data-order="{{ forloop.index0 }}">
        <div class="insight-card-media">
          {% include insight-media.html %}
        </div>
        <div class="insight-card-copy">
          <h2>
            <a href="#{{ post.slug }}" target="_self">{{ post.title }}</a>
            {% if post.sample %}<span class="insight-kicker">Sample</span>{% endif %}
          </h2>
          <p class="insight-summary">{{ post.summary }}</p>
          <time datetime="{{ post.date }}">{{ post.date }}</time>
          <p class="insight-counts">
            <span><span data-field="views">…</span> views</span>
            <button type="button" class="insight-like" data-insight-like="{{ post.slug }}" aria-pressed="false" aria-label="Like">
              <span data-field="likes">…</span> likes
            </button>
            <span><span data-field="comments">…</span> comments</span>
          </p>
          <details class="insight-thread">
            <summary>Comment</summary>
            <ol class="insight-comments" data-insight-comments="{{ post.slug }}"></ol>
            <form class="insight-form" data-insight-form="{{ post.slug }}" method="get" action="#{{ post.slug }}" target="_self">
              <label>
                <span>Name</span>
                <input name="name" type="text" maxlength="40" required autocomplete="nickname">
              </label>
              <label>
                <span>Comment</span>
                <textarea name="text" maxlength="500" required rows="4"></textarea>
              </label>
              <button type="submit">Post comment</button>
            </form>
          </details>
        </div>
      </li>
      {% endfor %}
    </ul>
  </div>
</div>
<script src="{{ '/assets/js/insights.js' | relative_url }}" defer></script>
