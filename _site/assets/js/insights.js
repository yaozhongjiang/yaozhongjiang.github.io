(function () {
  var STORE_PAGE = "yaozhongjiang-insights-store-11-29";
  var STORE_TOKEN = "9622f9068e3ee944e51e6d1b98ae45301ce51032f97b72ac734a84b5d411";
  var LOCAL_KEY = "yaozhongjiang-insights-v1";
  var LIKED_KEY = "yaozhongjiang-insights-liked-v1";
  var VIEWED_KEY = "yaozhongjiang-insights-viewed-v1";
  var SLUG = /^[a-z0-9-]{1,80}$/;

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
    return comment && typeof comment.id === "string" && typeof comment.name === "string" && typeof comment.text === "string";
  }

  function ensure(doc, slug) {
    if (!doc.posts || typeof doc.posts !== "object" || Array.isArray(doc.posts)) doc.posts = {};
    if (!doc.posts[slug] || typeof doc.posts[slug] !== "object") {
      doc.posts[slug] = { views: 0, likes: 0, comments: [] };
    }
    var post = doc.posts[slug];
    post.views = Math.max(0, Math.floor(Number(post.views) || 0));
    post.likes = Math.max(0, Math.floor(Number(post.likes) || 0));
    post.comments = (Array.isArray(post.comments) ? post.comments : []).filter(validComment).slice(-80);
    return post;
  }

  function readPost(doc, slug) {
    var source = doc && doc.posts && doc.posts[slug];
    if (!source || typeof source !== "object") return { views: 0, likes: 0, comments: [] };
    return {
      views: Math.max(0, Math.floor(Number(source.views) || 0)),
      likes: Math.max(0, Math.floor(Number(source.likes) || 0)),
      comments: (Array.isArray(source.comments) ? source.comments : []).filter(validComment).slice(-80)
    };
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

  function renderComments(list, comments) {
    list.textContent = "";
    if (!comments.length) {
      var empty = document.createElement("li");
      empty.className = "insight-comment-empty";
      empty.textContent = "No comments yet.";
      list.appendChild(empty);
      return;
    }
    comments.forEach(function (comment) {
      var item = document.createElement("li");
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
    note.textContent = "This local preview keeps likes, comments, and views in this browser only.";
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
    var comment = { id: uid(), name: name, text: text, created: new Date().toISOString() };
    form.setAttribute("data-busy", "true");
    setStatus("Saving comment…");
    ready.then(function (doc) {
      if (!doc) throw new Error("store");
      return update(function (next) {
        var check = tag(next);
        ensure(next, slug).comments.push(comment);
        return check;
      });
    }).then(function (doc) {
      form.reset();
      ready = Promise.resolve(doc);
      render(doc);
      setStatus("Comment saved.");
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
    document.querySelectorAll(".insight-card").forEach(function (card) { watcher.observe(card); });
  }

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
