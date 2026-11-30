// Highlight the download button for the visitor's OS and preselect the matching install tabs.
(function () {
  var ua = (navigator.userAgentData && navigator.userAgentData.platform) || navigator.platform || navigator.userAgent;
  var os = /mac/i.test(ua) ? "mac" : /win/i.test(ua) ? "windows" : /linux|x11/i.test(ua) ? "linux" : null;
  if (!os) return;
  var label = { mac: "macOS", windows: "Windows", linux: "Linux" }[os];
  function apply() {
    document.querySelectorAll('.os-btn[data-os="' + os + '"]').forEach(function (b) { b.classList.add("os-detected"); });
    // only if the reader hasn't picked a tab yet
    document.querySelectorAll(".tabbed-labels > label").forEach(function (l) {
      if (l.textContent.trim() === label) { var input = document.getElementById(l.htmlFor); if (input && !input.checked) input.checked = true; }
    });
  }
  if (window.document$) document$.subscribe(apply); else document.addEventListener("DOMContentLoaded", apply);
})();
