// Topic filters on the home page.
(function () {
  var chips = document.querySelectorAll(".chip[data-filter]");
  if (!chips.length) return;
  var rows = document.querySelectorAll(".row");
  var empty = document.querySelector(".empty");
  chips.forEach(function (chip) {
    chip.addEventListener("click", function () {
      var f = chip.dataset.filter, shown = 0;
      chips.forEach(function (c) { c.setAttribute("aria-pressed", c === chip ? "true" : "false"); });
      rows.forEach(function (r) {
        var on = f === "all" || (" " + r.dataset.topics + " ").indexOf(" " + f + " ") > -1;
        r.hidden = !on;
        if (on) shown++;
      });
      if (empty) empty.hidden = shown > 0;
    });
  });
})();

// Click an image in a project to view it full size. Esc or click to close.
(function () {
  var box = document.querySelector(".lightbox");
  if (!box) return;
  var big = box.querySelector("img");
  var lastFocus = null;

  function open(src, alt) {
    lastFocus = document.activeElement;
    big.src = src;
    big.alt = alt || "";
    box.hidden = false;
    document.body.style.overflow = "hidden";
    box.querySelector(".lightbox-close").focus();
  }
  function close() {
    box.hidden = true;
    big.removeAttribute("src");
    document.body.style.overflow = "";
    if (lastFocus) lastFocus.focus();
  }

  document.addEventListener("click", function (e) {
    var img = e.target.closest("img[data-zoom]");
    if (img) { open(img.currentSrc || img.src, img.alt); return; }
    if (!box.hidden && (e.target === box || e.target === big || e.target.closest(".lightbox-close"))) close();
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && !box.hidden) close();
  });
})();
