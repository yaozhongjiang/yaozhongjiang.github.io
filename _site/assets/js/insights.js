(function () {
  var STORE_PAGE = "yaozhongjiang-insights-store-11-29";
  var STORE_TOKEN = "9622f9068e3ee944e51e6d1b98ae45301ce51032f97b72ac734a84b5d411";
  var LOCAL_KEY = "yaozhongjiang-insights-v1";
  var LIKED_KEY = "yaozhongjiang-insights-liked-v1";
  var COMMENT_LIKED_KEY = "yaozhongjiang-insights-comment-liked-v1";
  var VIEWED_KEY = "yaozhongjiang-insights-viewed-v1";
  var SLUG = /^[a-z0-9-]{1,80}$/;
  var ID = /^[a-z0-9]{8,40}$/;

  function isDevHost() {
    var host = location.hostname;
    return location.protocol === "file:" || host === "localhost" || host === "127.0.0.1" || host === "::1" || host === "[::1]";
  }

  function uid() {
    return Math.random().toString(36).slice(2, 10) + Date.now().toString(36);
  }

  function clean(value, max) {
    return String(value || "").replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F]/g, "").trim().slice(0, max);
  }

  function readBag(storage, key) {
    try {
      var parsed = JSON.parse(storage.getItem(key) || "{}");
      return parsed && typeof parsed === "object" ? parsed : {};
    } catch (error) {
      return {};
    }
  }

  function writeBag(storage, key, value) {
    try {
      storage.setItem(key, JSON.stringify(value));
    } catch (error) {}
  }

  function emptyDoc() {
    return { rev: 0, lastOp: "", posts: {} };
  }

  function validComment(comment) {
    return comment && typeof comment.id === "string" && ID.test(comment.id) && typeof comment.name === "string" && typeof comment.text === "string";
  }

  function shapeComment(comment) {
    var parent = typeof comment.parent === "string" && ID.test(comment.parent) && comment.parent !== comment.id ? comment.parent : "";
    return {
      id: comment.id,
      name: clean(comment.name, 40),
      text: clean(comment.text, 500),
      created: typeof comment.created === "string" ? comment.created : "",
      parent: parent,
      likes: Math.max(0, Math.floor(Number(comment.likes) || 0))
    };
  }

  function validAnnotation(item) {
    return item && typeof item.id === "string" && ID.test(item.id) && typeof item.quote === "string" && typeof item.note === "string";
  }

  function shapeAnnotation(item) {
    return {
      id: item.id,
      quote: clean(item.quote, 400),
      note: clean(item.note, 500),
      paragraph: Math.max(0, Math.floor(Number(item.paragraph) || 0)),
      created: typeof item.created === "string" ? item.created : ""
    };
  }

  function shapePost(source) {
    var comments = (Array.isArray(source && source.comments) ? source.comments : []).filter(validComment).map(shapeComment).filter(function (comment) {
      return comment.name && comment.text;
    }).slice(-80);
    var annotations = (Array.isArray(source && source.annotations) ? source.annotations : []).filter(validAnnotation).map(shapeAnnotation).filter(function (item) {
      return item.quote && item.note;
    }).slice(-40);
    return {
      views: Math.max(0, Math.floor(Number(source && source.views) || 0)),
      likes: Math.max(0, Math.floor(Number(source && source.likes) || 0)),
      comments: comments,
      annotations: annotations
    };
  }

  function ensure(doc, slug) {
    if (!doc.posts || typeof doc.posts !== "object" || Array.isArray(doc.posts)) doc.posts = {};
    if (!doc.posts[slug] || typeof doc.posts[slug] !== "object") {
      doc.posts[slug] = { views: 0, likes: 0, comments: [], annotations: [] };
    }
    var post = doc.posts[slug];
    var shaped = shapePost(post);
    post.views = shaped.views;
    post.likes = shaped.likes;
    post.comments = shaped.comments;
    post.annotations = shaped.annotations;
    return post;
  }

  function readPost(doc, slug) {
    var source = doc && doc.posts && doc.posts[slug];
    if (!source || typeof source !== "object") return shapePost(null);
    return shapePost(source);
  }

  function collectText(nodes, parts) {
    (nodes || []).forEach(function (node) {
      if (typeof node === "string") parts.push(node);
      else if (node && node.children) collectText(node.children, parts);
    });
  }

  function docFromPage(result) {
    var parts = [];
    collectText(result && result.content, parts);
    var doc = JSON.parse(parts.join("").trim());
    if (!doc || typeof doc !== "object" || !doc.posts || typeof doc.posts !== "object" || Array.isArray(doc.posts)) {
      throw new Error("bad store");
    }
    return doc;
  }

  function contentFor(doc) {
    return JSON.stringify([{ tag: "pre", children: [JSON.stringify(doc)] }]);
  }

  function telegraph(path, fields) {
    var body = new URLSearchParams();
    Object.keys(fields).forEach(function (key) { body.set(key, fields[key]); });
    return fetch("https://api.telegra.ph/" + path, {
      method: "POST",
      cache: "no-store",
      credentials: "omit",
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
      body: body.toString()
    }).then(function (response) {
      if (!response.ok) throw new Error("store");
      return response.json();
    }).then(function (data) {
      if (!data.ok) throw new Error(data.error || "store");
      return data.result;
    });
  }

  function remoteGet() {
    return fetch("https://api.telegra.ph/getPage/" + STORE_PAGE + "?return_content=true", {
      cache: "no-store",
      credentials: "omit"
    }).then(function (response) {
      if (!response.ok) throw new Error("store");
      return response.json();
    }).then(function (data) {
      if (!data.ok) throw new Error(data.error || "store");
      return docFromPage(data.result);
    });
  }

  function remotePut(doc) {
    return telegraph("editPage/" + STORE_PAGE, {
      access_token: STORE_TOKEN,
      title: "yaozhongjiang insights store",
      author_name: "yaozhongjiang.github.io",
      content: contentFor(doc),
      return_content: "false"
    });
  }

  function loadLocal() {
    var doc = readBag(localStorage, LOCAL_KEY);
    if (!doc.posts || typeof doc.posts !== "object" || Array.isArray(doc.posts)) return emptyDoc();
    return doc;
  }

  function load() {
    if (isDevHost()) return Promise.resolve(loadLocal());
    return remoteGet();
  }

  function updateNow(mutator) {
    if (isDevHost()) {
      var local = loadLocal();
      var localCheck = mutator(local);
      local.rev = (Number(local.rev) || 0) + 1;
      writeBag(localStorage, LOCAL_KEY, local);
      if (!localCheck(local)) return Promise.reject(new Error("local"));
      return Promise.resolve(local);
    }
    var attempt = function (left) {
      return remoteGet().then(function (current) {
        var next = JSON.parse(JSON.stringify(current));
        var check = mutator(next);
        next.rev = (Number(next.rev) || 0) + 1;
        return remotePut(next).then(remoteGet).then(function (after) {
          if (check(after)) return after;
          if (left <= 1) throw new Error("conflict");
          return attempt(left - 1);
        });
      });
    };
    return attempt(5);
  }

  var queue = Promise.resolve();
  function update(mutator) {
    var run = queue.then(function () { return updateNow(mutator); });
    queue = run.then(function () {}, function () {});
    return run;
  }

  function tag(doc) {
    var op = uid();
    doc.lastOp = op;
    return function (after) { return after && after.lastOp === op; };
  }

  function slugs() {
    var seen = [];
    document.querySelectorAll("[data-insight]").forEach(function (node) {
      var slug = node.getAttribute("data-insight") || "";
      if (!SLUG.test(slug) || seen.indexOf(slug) !== -1) return;
      seen.push(slug);
    });
    return seen;
  }

  function formatTime(value) {
    var date = new Date(value);
    if (isNaN(date.getTime())) return "";
    return date.toLocaleString(undefined, { year: "numeric", month: "short", day: "numeric", hour: "2-digit", minute: "2-digit" });
  }

  function commentLikedMap() {
    return readBag(localStorage, COMMENT_LIKED_KEY);
  }

  function renderComments(list, comments) {
    list.textContent = "";
    var live = list.hasAttribute("data-insight-live");
    var liked = commentLikedMap();
    var rendered = {};
    function childrenOf(id) {
      return comments.filter(function (comment) { return comment.parent === id; });
    }
    function renderItem(comment, depth) {
      if (rendered[comment.id] || depth > 6) return null;
      rendered[comment.id] = true;
      var item = document.createElement("li");
      item.setAttribute("data-comment", comment.id);
      var name = document.createElement("span");
      name.className = "insight-comment-name";
      name.textContent = comment.name;
      var time = document.createElement("time");
      time.className = "insight-comment-time";
      time.dateTime = comment.created || "";
      time.textContent = formatTime(comment.created);
      var text = document.createElement("p");
      text.className = "insight-comment-text";
      text.textContent = comment.text;
      item.appendChild(name);
      item.appendChild(time);
      item.appendChild(text);
      var actions = document.createElement("p");
      actions.className = "insight-comment-actions";
      if (live) {
        var like = document.createElement("button");
        like.type = "button";
        like.className = "insight-comment-like";
        like.setAttribute("data-comment-like", comment.id);
        like.setAttribute("aria-pressed", liked[comment.id] ? "true" : "false");
        like.setAttribute("aria-label", liked[comment.id] ? "Remove like from comment" : "Like comment");
        like.textContent = String(comment.likes) + (comment.likes === 1 ? " like" : " likes");
        var reply = document.createElement("button");
        reply.type = "button";
        reply.className = "insight-reply";
        reply.setAttribute("data-comment-reply", comment.id);
        reply.textContent = "Reply";
        actions.appendChild(like);
        actions.appendChild(reply);
      } else {
        var count = document.createElement("span");
        count.textContent = String(comment.likes) + (comment.likes === 1 ? " like" : " likes");
        actions.appendChild(count);
      }
      item.appendChild(actions);
      var replies = childrenOf(comment.id);
      if (replies.length) {
        var nested = document.createElement("ol");
        nested.className = "insight-replies";
        replies.forEach(function (replyComment) {
          var child = renderItem(replyComment, depth + 1);
          if (child) nested.appendChild(child);
        });
        item.appendChild(nested);
      }
      return item;
    }
    var tops = comments.filter(function (comment) {
      if (!comment.parent) return true;
      return !comments.some(function (other) { return other.id === comment.parent; });
    });
    if (!tops.length && !comments.length) {
      var empty = document.createElement("li");
      empty.className = "insight-comment-empty";
      empty.textContent = "No comments yet.";
      list.appendChild(empty);
      return;
    }
    tops.forEach(function (comment) {
      var item = renderItem(comment, 0);
      if (item) list.appendChild(item);
    });
    comments.forEach(function (comment) {
      if (rendered[comment.id]) return;
      comment = { id: comment.id, name: comment.name, text: comment.text, created: comment.created, parent: "", likes: comment.likes };
      var item = renderItem(comment, 0);
      if (item) list.appendChild(item);
    });
  }

  function applyMarks(annotations) {
    var prose = document.querySelector("[data-insight-body]");
    if (!prose) return;
    var paragraphs = prose.querySelectorAll("[data-paragraph]");
    paragraphs.forEach(function (paragraph) {
      if (!paragraph.getAttribute("data-original")) paragraph.setAttribute("data-original", paragraph.textContent);
      var text = paragraph.getAttribute("data-original");
      var index = paragraph.getAttribute("data-paragraph");
      var ranges = [];
      annotations.forEach(function (note) {
        if (String(note.paragraph) !== index) return;
        var at = text.indexOf(note.quote);
        if (at === -1) return;
        ranges.push({ at: at, end: at + note.quote.length, id: note.id });
      });
      ranges.sort(function (a, b) { return a.at - b.at; });
      var kept = [];
      ranges.forEach(function (range) {
        if (!kept.length || range.at >= kept[kept.length - 1].end) kept.push(range);
      });
      paragraph.textContent = "";
      var cursor = 0;
      kept.forEach(function (range) {
        if (range.at > cursor) paragraph.appendChild(document.createTextNode(text.slice(cursor, range.at)));
        var mark = document.createElement("mark");
        mark.className = "insight-mark";
        mark.id = "note-" + range.id;
        mark.textContent = text.slice(range.at, range.end);
        paragraph.appendChild(mark);
        cursor = range.end;
      });
      if (cursor < text.length) paragraph.appendChild(document.createTextNode(text.slice(cursor)));
    });
  }

  function renderAnnotations(list, annotations) {
    list.textContent = "";
    if (!annotations.length) {
      var empty = document.createElement("li");
      empty.className = "insight-comment-empty";
      empty.textContent = "No notes yet.";
      list.appendChild(empty);
      return;
    }
    annotations.forEach(function (note) {
      var item = document.createElement("li");
      var quote = document.createElement("blockquote");
      quote.textContent = note.quote;
      var body = document.createElement("p");
      body.className = "insight-comment-text";
      body.textContent = note.note;
      var time = document.createElement("time");
      time.className = "insight-comment-time";
      time.dateTime = note.created || "";
      time.textContent = formatTime(note.created);
      var jump = document.createElement("button");
      jump.type = "button";
      jump.className = "insight-reply";
      jump.setAttribute("data-annotation-jump", note.id);
      jump.textContent = "Show passage";
      item.appendChild(quote);
      item.appendChild(body);
      item.appendChild(time);
      item.appendChild(jump);
      list.appendChild(item);
    });
  }

  function likedMap() {
    return readBag(localStorage, LIKED_KEY);
  }

  var lastDoc = emptyDoc();
  var activeSort = "";

  function directChild(parent, slug) {
    if (!parent) return null;
    for (var i = 0; i < parent.children.length; i++) {
      if (parent.children[i].getAttribute && parent.children[i].getAttribute("data-insight") === slug) {
        return parent.children[i];
      }
    }
    return null;
  }

  function applyOrder() {
    var buttons = document.querySelectorAll(".insight-sort button");
    for (var b = 0; b < buttons.length; b++) {
      var on = buttons[b].getAttribute("data-sort") === activeSort;
      buttons[b].classList.toggle("is-active", on);
      buttons[b].setAttribute("aria-pressed", on ? "true" : "false");
      buttons[b].setAttribute("aria-sort", on ? "descending" : "none");
    }
    if (activeSort !== "heat" && activeSort !== "time") return;
    var cards = [];
    document.querySelectorAll(".insight-cards > [data-insight]").forEach(function (card) { cards.push(card); });
    var ranked = cards.map(function (card, index) {
      var slug = card.getAttribute("data-insight") || "";
      var post = readPost(lastDoc, slug);
      var order = Number(card.getAttribute("data-order"));
      return {
        slug: slug,
        order: isFinite(order) ? order : index,
        date: card.getAttribute("data-date") || "",
        heat: post.likes + post.comments.length,
        views: post.views
      };
    });
    ranked.sort(function (a, b) {
      if (activeSort === "heat") {
        if (b.heat !== a.heat) return b.heat - a.heat;
        if (b.views !== a.views) return b.views - a.views;
      } else if (a.date !== b.date) {
        return a.date < b.date ? 1 : -1;
      }
      return a.order - b.order;
    });
    var parents = [
      document.querySelector(".insight-cards"),
      document.querySelector(".insights-toc ol"),
      document.querySelector(".insight-dash tbody"),
      document.querySelector(".insight-dash-comments")
    ];
    ranked.forEach(function (item) {
      parents.forEach(function (parent) {
        var child = directChild(parent, item.slug);
        if (child) parent.appendChild(child);
      });
    });
  }

  function render(doc) {
    lastDoc = doc && doc.posts ? doc : emptyDoc();
    var likes = likedMap();
    slugs().forEach(function (slug) {
      var post = readPost(lastDoc, slug);
      document.querySelectorAll('[data-insight="' + slug + '"]').forEach(function (root) {
        ["views", "likes", "comments"].forEach(function (field) {
          var value = field === "comments" ? post.comments.length : post[field];
          root.querySelectorAll('[data-field="' + field + '"]').forEach(function (node) {
            node.textContent = String(value);
          });
        });
      });
      document.querySelectorAll('[data-insight-comments="' + slug + '"]').forEach(function (list) {
        renderComments(list, post.comments);
      });
      document.querySelectorAll('[data-insight-annotations="' + slug + '"]').forEach(function (list) {
        renderAnnotations(list, post.annotations);
      });
      if (document.querySelector('[data-insight-page][data-insight="' + slug + '"]')) applyMarks(post.annotations);
      document.querySelectorAll('[data-insight-like="' + slug + '"]').forEach(function (button) {
        var on = !!likes[slug];
        button.setAttribute("aria-pressed", on ? "true" : "false");
        button.setAttribute("aria-label", on ? "Remove like" : "Like");
      });
    });
    applyOrder();
  }

  function setStatus(message) {
    var node = document.querySelector("[data-insights-status]");
    if (node) node.textContent = message || "";
  }

  function markUnavailable() {
    setStatus("The shared store did not respond.");
    document.querySelectorAll("[data-field]").forEach(function (node) {
      if (node.textContent === "…") node.textContent = "—";
    });
  }

  var note = document.querySelector("[data-insights-store-note]");
  if (note && isDevHost()) {
    note.textContent = "This local preview keeps likes, comments, notes, and views in this browser only.";
  }

  var ready = load().then(function (doc) {
    render(doc);
    return doc;
  }).catch(function () {
    markUnavailable();
    return null;
  });

  document.addEventListener("click", function (event) {
    var button = event.target.closest ? event.target.closest("[data-insight-like]") : null;
    if (!button) return;
    var slug = button.getAttribute("data-insight-like") || "";
    if (!SLUG.test(slug) || button.disabled) return;
    button.disabled = true;
    var likes = likedMap();
    var delta = likes[slug] ? -1 : 1;
    ready.then(function (doc) {
      if (!doc) throw new Error("store");
      return update(function (next) {
        var check = tag(next);
        var post = ensure(next, slug);
        post.likes = Math.max(0, post.likes + delta);
        return check;
      });
    }).then(function (doc) {
      likes[slug] = delta > 0;
      if (!likes[slug]) delete likes[slug];
      writeBag(localStorage, LIKED_KEY, likes);
      ready = Promise.resolve(doc);
      render(doc);
      setStatus(delta > 0 ? "Like saved." : "Like removed.");
    }).catch(function () {
      setStatus("Could not save the like. Try again.");
    }).then(function () {
      button.disabled = false;
    });
  });

  document.addEventListener("submit", function (event) {
    var form = event.target;
    if (!form || !form.getAttribute || !form.hasAttribute("data-insight-form")) return;
    event.preventDefault();
    var slug = form.getAttribute("data-insight-form") || "";
    if (!SLUG.test(slug) || form.getAttribute("data-busy") === "true") return;
    var name = clean(form.elements.name.value, 40);
    var text = clean(form.elements.text.value, 500);
    if (!name || !text) {
      setStatus("Enter a name and a comment.");
      return;
    }
    var parent = form.getAttribute("data-parent") || "";
    if (parent && !ID.test(parent)) parent = "";
    var comment = { id: uid(), name: name, text: text, created: new Date().toISOString(), parent: parent, likes: 0 };
    form.setAttribute("data-busy", "true");
    setStatus(parent ? "Saving reply…" : "Saving comment…");
    ready.then(function (doc) {
      if (!doc) throw new Error("store");
      return update(function (next) {
        var check = tag(next);
        var post = ensure(next, slug);
        if (parent && !post.comments.some(function (item) { return item.id === parent; })) throw new Error("missing");
        post.comments.push(comment);
        return check;
      });
    }).then(function (doc) {
      if (form.hasAttribute("data-parent")) form.remove();
      else form.reset();
      ready = Promise.resolve(doc);
      render(doc);
      setStatus(parent ? "Reply saved." : "Comment saved.");
    }).catch(function () {
      setStatus("Could not save the comment. Try again.");
    }).then(function () {
      form.removeAttribute("data-busy");
    });
  });

  if ("IntersectionObserver" in window) {
    var viewed = readBag(sessionStorage, VIEWED_KEY);
    var watcher = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        var slug = entry.target.getAttribute("data-insight") || "";
        if (!SLUG.test(slug) || viewed[slug]) return;
        viewed[slug] = true;
        writeBag(sessionStorage, VIEWED_KEY, viewed);
        watcher.unobserve(entry.target);
        ready.then(function (doc) {
          if (!doc) return null;
          return update(function (next) {
            var check = tag(next);
            ensure(next, slug).views += 1;
            return check;
          });
        }).then(function (doc) {
          if (!doc) return;
          ready = Promise.resolve(doc);
          render(doc);
        }).catch(function () {
          delete viewed[slug];
          writeBag(sessionStorage, VIEWED_KEY, viewed);
          watcher.observe(entry.target);
        });
      });
    }, { threshold: 0.05 });
    document.querySelectorAll("[data-insight-page]").forEach(function (page) { watcher.observe(page); });
  }

  document.addEventListener("click", function (event) {
    var like = event.target.closest ? event.target.closest("[data-comment-like]") : null;
    if (!like) return;
    var list = like.closest("[data-insight-comments]");
    var slug = list ? list.getAttribute("data-insight-comments") || "" : "";
    var id = like.getAttribute("data-comment-like") || "";
    if (!SLUG.test(slug) || !ID.test(id) || like.disabled) return;
    like.disabled = true;
    var liked = commentLikedMap();
    var delta = liked[id] ? -1 : 1;
    ready.then(function (doc) {
      if (!doc) throw new Error("store");
      return update(function (next) {
        var check = tag(next);
        var post = ensure(next, slug);
        var comment = null;
        for (var i = 0; i < post.comments.length; i++) {
          if (post.comments[i].id === id) comment = post.comments[i];
        }
        if (!comment) throw new Error("missing");
        comment.likes = Math.max(0, comment.likes + delta);
        return check;
      });
    }).then(function (doc) {
      liked[id] = delta > 0;
      if (!liked[id]) delete liked[id];
      writeBag(localStorage, COMMENT_LIKED_KEY, liked);
      ready = Promise.resolve(doc);
      render(doc);
      setStatus(delta > 0 ? "Comment like saved." : "Comment like removed.");
    }).catch(function () {
      setStatus("Could not save the comment like. Try again.");
    }).then(function () {
      like.disabled = false;
    });
  });

  document.addEventListener("click", function (event) {
    var reply = event.target.closest ? event.target.closest("[data-comment-reply]") : null;
    if (!reply) return;
    var item = reply.closest("[data-comment]");
    var list = reply.closest("[data-insight-comments]");
    if (!item || !list) return;
    var slug = list.getAttribute("data-insight-comments") || "";
    var parent = reply.getAttribute("data-comment-reply") || "";
    if (!SLUG.test(slug) || !ID.test(parent)) return;
    var existing = item.querySelector(":scope > .insight-reply-form");
    if (existing) {
      existing.remove();
      return;
    }
    document.querySelectorAll(".insight-reply-form").forEach(function (form) { form.remove(); });
    var form = document.createElement("form");
    form.className = "insight-form insight-reply-form";
    form.setAttribute("data-insight-form", slug);
    form.setAttribute("data-parent", parent);
    form.method = "get";
    form.action = "#comment-" + parent;
    form.innerHTML = '<label><span>Name</span><input name="name" type="text" maxlength="40" required autocomplete="nickname"></label><label><span>Reply</span><textarea name="text" maxlength="500" required rows="3"></textarea></label><button type="submit">Post reply</button> <button type="button" class="insight-reply-cancel">Cancel</button>';
    var actions = reply.parentNode;
    if (actions && actions.nextSibling) item.insertBefore(form, actions.nextSibling);
    else item.appendChild(form);
    var field = form.elements.name;
    if (field) field.focus();
  });

  document.addEventListener("click", function (event) {
    var cancel = event.target.closest ? event.target.closest(".insight-reply-cancel") : null;
    if (!cancel) return;
    var form = cancel.closest("form");
    if (form) form.remove();
  });

  document.addEventListener("click", function (event) {
    var jump = event.target.closest ? event.target.closest("[data-annotation-jump]") : null;
    if (!jump) return;
    var mark = document.getElementById("note-" + jump.getAttribute("data-annotation-jump"));
    if (mark && mark.scrollIntoView) mark.scrollIntoView({ behavior: "smooth", block: "center" });
  });

  function openNoteForm(quote, paragraph) {
    var form = document.querySelector("[data-insight-note-form]");
    if (!form) return;
    form.classList.add("is-open");
    form.setAttribute("data-quote", quote);
    form.setAttribute("data-paragraph", String(paragraph));
    var shown = form.querySelector("[data-note-quote]");
    if (shown) shown.textContent = quote;
    if (form.elements.note) form.elements.note.focus();
  }

  function captureSelection(event) {
    if (event.target && event.target.closest && event.target.closest(".insight-notes")) return;
    var prose = document.querySelector("[data-insight-body]");
    if (!prose) return;
    var selection = window.getSelection();
    if (!selection || !selection.rangeCount || selection.isCollapsed) return;
    var range = selection.getRangeAt(0);
    if (!prose.contains(range.startContainer) || !prose.contains(range.endContainer)) return;
    var quote = selection.toString().replace(/\s+/g, " ").trim();
    if (quote.length < 2 || quote.length > 400) return;
    function paragraphOf(node) {
      var current = node && node.nodeType === 1 ? node : node && node.parentNode;
      return current && current.closest ? current.closest("[data-paragraph]") : null;
    }
    var paragraph = paragraphOf(range.startContainer);
    var endParagraph = paragraphOf(range.endContainer);
    if (!paragraph || paragraph !== endParagraph) return;
    var source = paragraph.getAttribute("data-original") || paragraph.textContent;
    if (source.indexOf(quote) === -1) return;
    openNoteForm(quote, paragraph.getAttribute("data-paragraph") || "0");
  }

  document.addEventListener("mouseup", captureSelection);
  document.addEventListener("keyup", function (event) {
    if (event.key === "Shift" || event.key.indexOf("Arrow") === 0) captureSelection(event);
  });

  document.addEventListener("click", function (event) {
    var cancel = event.target.closest ? event.target.closest("[data-note-cancel]") : null;
    if (!cancel) return;
    var form = cancel.closest("form");
    if (!form) return;
    form.classList.remove("is-open");
    form.reset();
  });

  document.addEventListener("submit", function (event) {
    var form = event.target;
    if (!form || !form.getAttribute || !form.hasAttribute("data-insight-note-form")) return;
    event.preventDefault();
    var slug = form.getAttribute("data-insight-note-form") || "";
    var quote = clean(form.getAttribute("data-quote") || "", 400);
    var paragraph = Math.max(0, Math.floor(Number(form.getAttribute("data-paragraph")) || 0));
    var noteText = clean(form.elements.note.value, 500);
    if (!SLUG.test(slug) || !quote || !noteText || form.getAttribute("data-busy") === "true") {
      setStatus("Select a passage and write a note.");
      return;
    }
    var annotation = { id: uid(), quote: quote, note: noteText, paragraph: paragraph, created: new Date().toISOString() };
    form.setAttribute("data-busy", "true");
    setStatus("Saving note…");
    ready.then(function (doc) {
      if (!doc) throw new Error("store");
      return update(function (next) {
        var check = tag(next);
        ensure(next, slug).annotations.push(annotation);
        return check;
      });
    }).then(function (doc) {
      form.reset();
      form.classList.remove("is-open");
      form.removeAttribute("data-quote");
      ready = Promise.resolve(doc);
      render(doc);
      setStatus("Note saved.");
    }).catch(function () {
      setStatus("Could not save the note. Try again.");
    }).then(function () {
      form.removeAttribute("data-busy");
    });
  });

  document.querySelectorAll(".insight-sort button").forEach(function (button) {
    button.addEventListener("click", function () {
      activeSort = button.getAttribute("data-sort") || "";
      applyOrder();
    });
  });

  var intro = document.querySelector(".insight-intro");
  if (intro) {
    var syncIntro = function () {
      var open = intro.matches(":hover") || intro.contains(document.activeElement);
      intro.classList.toggle("is-open", open);
      intro.setAttribute("aria-expanded", open ? "true" : "false");
    };
    intro.addEventListener("pointerenter", syncIntro);
    intro.addEventListener("pointerleave", syncIntro);
    intro.addEventListener("focusin", syncIntro);
    intro.addEventListener("focusout", function () { setTimeout(syncIntro, 0); });
  }
})();
