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
