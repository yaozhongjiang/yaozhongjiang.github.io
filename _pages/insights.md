---
permalink: /insights/
title: "见解"
excerpt: ""
author_profile: false
---

<div class="site-wrap">
  <div class="insights-heading">
    <h1 class="page-heading">见解</h1>
    <a class="insight-dash-link" href="{{ '/insights/dashboard/' | relative_url }}" target="_self">Dashboard</a>
  </div>
  <p class="contact-note">A directory of notes. Each note can include an image, audio, and video.</p>
  <p class="insight-store-note" data-insights-store-note>Likes, comments, and views are shared across visitors.</p>
  <p class="insight-status" data-insights-status role="status"></p>

  <div class="insights-layout">
    <nav class="insights-toc" aria-label="Directory">
      <h2>Directory</h2>
      <ol>
        {% for post in site.data.insights.posts %}
        <li>
          <a href="#{{ post.slug }}" target="_self">{{ post.title }}</a>
          {% if post.sample %}<span class="insight-kicker">Sample</span>{% endif %}
          <time datetime="{{ post.date }}">{{ post.date }}</time>
        </li>
        {% else %}
        <li>No notes yet.</li>
        {% endfor %}
      </ol>
    </nav>

    <div class="insights-main">
      <ul class="insight-cards">
        {% for post in site.data.insights.posts %}
        <li class="insight-card" data-insight="{{ post.slug }}">
          <div class="insight-card-head">
            <h2><a href="#{{ post.slug }}" target="_self">{{ post.title }}</a></h2>
            <time datetime="{{ post.date }}">{{ post.date }}</time>
          </div>
          {% if post.sample %}
          <p class="insight-sample">Sample markup only. This entry is not a view held by Zhongjiang Yao.</p>
          {% endif %}
          <p>{{ post.summary }}</p>
          {% include insight-media.html %}
          <p class="insight-counts" data-insight-counts="{{ post.slug }}">
            <span><span data-field="views">…</span> views</span>
            <span><span data-field="likes">…</span> likes</span>
            <span><span data-field="comments">…</span> comments</span>
          </p>
        </li>
        {% endfor %}
      </ul>

      <h2 class="insight-section-label">Notes</h2>
      {% for post in site.data.insights.posts %}
      <article class="insight-post" id="{{ post.slug }}" data-insight="{{ post.slug }}">
        <div class="insight-card-head">
          <h2>{{ post.title }}</h2>
          <time datetime="{{ post.date }}">{{ post.date }}</time>
        </div>
        {% if post.sample %}
        <p class="insight-sample">Sample markup only. This entry is not a view held by Zhongjiang Yao.</p>
        {% endif %}
        {% for paragraph in post.body %}
        <p>{{ paragraph }}</p>
        {% endfor %}
        {% include insight-media.html %}
        <div class="insight-engage">
          <p class="insight-counts" data-insight-counts="{{ post.slug }}">
            <span><span data-field="views">…</span> views</span>
            <span><span data-field="likes">…</span> likes</span>
            <span><span data-field="comments">…</span> comments</span>
            <button type="button" class="insight-like" data-insight-like="{{ post.slug }}" aria-pressed="false">Like</button>
          </p>
          <h3>Comments</h3>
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
        </div>
      </article>
      {% endfor %}
    </div>
  </div>
</div>
<script src="{{ '/assets/js/insights.js' | relative_url }}" defer></script>
