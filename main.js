/* Shared behaviour for Tzeke000 Studios. Every block does nothing on pages without its markup. */
(function () {
  "use strict";
  var $ = function (s) { return document.querySelector(s); };
  var all = function (s) { return Array.prototype.slice.call(document.querySelectorAll(s)); };
  var still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  var saving = navigator.connection && navigator.connection.saveData;

  /* ---- Lines that show only between two days (data-from, data-until), and "16 days" ---- */
  function day(s) { var p = s.split("-"); return new Date(p[0], p[1] - 1, p[2]); }
  var now = new Date(), today = new Date(now.getFullYear(), now.getMonth(), now.getDate());
  all("[data-from],[data-until]").forEach(function (el) {
    var d = el.dataset;
    el.hidden = !!(d.from && today < day(d.from)) || !!(d.until && today >= day(d.until));
  });
  all("[data-days]").forEach(function (el) {
    var n = Math.round((day(el.dataset.days) - today) / 864e5);
    el.textContent = n === 1 ? "Tomorrow" : "In " + n + " days";
  });

  /* ---- 30 seconds of a song ---- */
  var audio, playing;
  function label(b, text) { var s = b.querySelector("span"); if (s) s.textContent = text; }
  function stop() {
    if (!playing) return;
    audio.pause();
    playing.classList.remove("playing");
    label(playing, "Play 30 seconds");
    document.documentElement.style.removeProperty("--p");
    playing = null;
  }
  all("[data-preview]").forEach(function (b) {
    if (!b.dataset.preview) { b.hidden = true; return; }
    b.addEventListener("click", function () {
      var same = playing === b;
      stop();
      if (same) return;
      if (!audio) {
        audio = new Audio();
        audio.addEventListener("ended", stop);
        audio.addEventListener("timeupdate", function () {
          if (playing && audio.duration) document.documentElement.style.setProperty("--p", audio.currentTime / audio.duration);
        });
      }
      playing = b;
      b.classList.add("playing");
      label(b, "Stop");
      audio.src = b.dataset.preview;
      audio.play().catch(function (err) {
        if (err.name === "AbortError") return; // another song was tapped
        stop();
        label(b, "No sound right now");
      });
    });
  });

  /* ---- Film over the front picture: after the page has loaded, never with reduced motion or data saving ---- */
  var film = $(".scene video");
  if (film && !still && !saving) {
    addEventListener("load", function () {
      film.src = matchMedia("(max-aspect-ratio: 1/1)").matches ? film.dataset.tall : film.dataset.wide;
      film.addEventListener("playing", function () { film.classList.add("on"); });
      new IntersectionObserver(function (e) {
        if (e[0].isIntersecting) film.play().catch(function () {}); else film.pause();
      }).observe(film);
    });
  }

  /* ---- Silent clips play only while you can see them ---- */
  var clips = all("video[data-play]");
  if (still || saving) clips.forEach(function (v) { v.controls = true; });
  else {
    var seen = new IntersectionObserver(function (es) {
      es.forEach(function (x) { if (x.isIntersecting) x.target.play().catch(function () {}); else x.target.pause(); });
    }, { threshold: 0.35 });
    clips.forEach(function (v) { seen.observe(v); });
  }

  /* ---- Reel: the full file with music loads only when somebody asks for sound ---- */
  var reel = $("#reel"), sound = $("#sound");
  if (reel && sound) sound.addEventListener("click", function () {
    if (reel.dataset.full) { reel.src = reel.dataset.full; delete reel.dataset.full; }
    reel.muted = !reel.muted;
    if (!reel.muted) { reel.currentTime = 0; reel.play().catch(function () {}); }
    sound.textContent = reel.muted ? "Sound on" : "Sound off";
  });

  /* ---- Players from other sites load on tap ---- */
  function open(b) {
    var f = document.createElement("iframe");
    f.className = "embed";
    f.style.cssText = b.style.cssText;
    f.src = b.dataset.embed;
    f.title = b.textContent.trim().replace(/^(Open|Watch) /, "");
    f.allow = "autoplay; encrypted-media; fullscreen; picture-in-picture";
    f.referrerPolicy = "strict-origin-when-cross-origin";
    b.replaceWith(f);
    f.focus();
  }
  function openVideo(b) {
    var v = document.createElement("video");
    v.className = "embed";
    v.src = b.dataset.video;
    v.controls = v.playsInline = true;
    b.replaceWith(v);
    v.play().catch(function () {});
    v.focus();
  }
  document.addEventListener("click", function (e) {
    var b = e.target.closest("button.embed");
    if (b) (b.dataset.video ? openVideo : open)(b);
  });
  function embed(text, src, height, picture) {
    var b = document.createElement("button");
    b.type = "button";
    b.className = "embed";
    b.dataset.embed = src;
    if (height) b.style.setProperty("--h", height);
    if (picture) b.style.setProperty("--pic", "url(" + picture + ")");
    b.innerHTML = '<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4v16l13-8z"/></svg><span></span>';
    b.lastChild.textContent = text;
    return b;
  }
  function feed(name, use) {
    fetch("/data/" + name + ".json", { cache: "no-cache" })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (d) { if (d) use(d); })
      .catch(function () { /* the page already has a stand-in */ });
  }

  /* ---- Newest YouTube video + Short (music page) ---- */
  var yt = $("[data-yt-latest]");
  if (yt) feed("youtube", function (data) {
    ["video", "short"].forEach(function (kind) {
      var v = data[kind], slot = yt.querySelector('[data-yt-slot="' + kind + '"]');
      if (!v || !v.id) { slot.hidden = true; return; }
      var id = encodeURIComponent(v.id), p = document.createElement("p");
      p.textContent = (v.title || "").split(" #")[0];
      slot.append(embed(kind === "video" ? "Watch" : "Watch the Short", "https://www.youtube.com/embed/" + id + "?autoplay=1", "", "https://i.ytimg.com/vi/" + id + "/hqdefault.jpg"), p);
      yt.hidden = false;
    });
    $("[data-yt-fallback]").hidden = !yt.hidden;
  });

  /* ---- Newest Spotify releases (music page) ---- */
  var sp = $("[data-spotify-list]");
  if (sp) feed("spotify", function (data) {
    var list = (data.releases || []).filter(function (r) { return r.id; });
    if (list.length) sp.replaceChildren.apply(sp, list.map(function (r) {
      return embed("Open " + r.name + " on Spotify", "https://open.spotify.com/embed/album/" + encodeURIComponent(r.id), "152px");
    }));
  });

  /* ---- Plugin versions ---- */
  if ($("[data-ver]")) feed("plugins", function (data) {
    all("[data-ver]").forEach(function (el) { el.textContent = (data[el.dataset.ver] || {}).version || "soon"; });
  });

  /* ---- The app this phone most likely has goes first ---- */
  var apps = $("[data-listen-platforms]");
  if (apps) {
    var pick = apps.querySelector('[data-platform="' + (/iPhone|iPad|iPod|Macintosh/i.test(navigator.userAgent) ? "apple" : "spotify") + '"]');
    pick.dataset.suggested = "1";
    apps.prepend(pick);
  }

  /* ---- Discord live count ---- */
  var discord = $("[data-discord-widget]");
  if (discord) fetch("https://discord.com/api/guilds/" + discord.dataset.discordWidget + "/widget.json", { cache: "no-store" })
    .then(function (r) { return r.ok ? r.json() : null; })
    .then(function (d) { if (d && d.presence_count) discord.textContent = d.presence_count + " online now. Come in and talk."; })
    .catch(function () { /* widget may be off */ });

  /* ---- Newsletter (front page) ---- */
  var form = $("#newsletter-form");
  if (form) form.addEventListener("submit", function (e) {
    e.preventDefault();
    var input = $("#newsletter-email"), msg = $("#newsletter-msg"), btn = form.querySelector("button");
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(input.value.trim())) {
      msg.textContent = "That email address does not look complete.";
      input.focus();
      return;
    }
    var data = new FormData();
    data.append("entry.1314273606", input.value.trim());
    btn.disabled = true;
    fetch("https://docs.google.com/forms/d/e/1FAIpQLSewR9uuV6dV6svyKn5MhATST9_1nnW5K1ldcTV8CpwNS8G2VA/formResponse", { method: "POST", mode: "no-cors", body: data })
      .then(function () { input.value = ""; msg.textContent = "Done. You are on the list."; })
      .catch(function () { msg.textContent = "That did not go through. Check your connection and try again."; })
      .finally(function () { btn.disabled = false; });
  });

  /* ---- Music page: the first video does not start by itself with reduced motion ---- */
  var first = $(".now-video iframe");
  if (first && still) first.src = first.src.replace("autoplay=1&", "");

  if ("serviceWorker" in navigator) addEventListener("load", function () {
    navigator.serviceWorker.register("/sw.js").catch(function () {});
  });
})();
