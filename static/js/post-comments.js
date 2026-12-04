(function () {
  var container = document.getElementById("post-comments");
  function loadComments() {
    var script = document.createElement("script");
    script.src = "https://utteranc.es/client.js";
    script.async = true;
    ["repo", "issue-term", "theme", "crossorigin"].forEach(function (name) {
      script.setAttribute(name, container.getAttribute("data-" + name));
    });
    container.appendChild(script);
  }

  if (!("IntersectionObserver" in window)) {
    loadComments();
    return;
  }

  var observer = new IntersectionObserver(function (entries) {
    if (entries.some(function (entry) { return entry.isIntersecting; })) {
      observer.disconnect();
      loadComments();
    }
  }, { rootMargin: "600px 0px" });
  observer.observe(container);
})();
