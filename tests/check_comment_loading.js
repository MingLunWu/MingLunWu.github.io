// Run with node tests/check_comment_loading.js.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const source = fs.readFileSync(path.join(__dirname, "../static/js/post-comments.js"), "utf8");

function run(supportsObserver) {
  const settings = { repo: "owner/blog", "issue-term": "title", theme: "github-light", crossorigin: "anonymous" };
  const scripts = [];
  let callback;
  let disconnected = false;
  const container = {
    getAttribute: name => settings[name.slice(5)],
    appendChild: script => scripts.push(script),
  };
  class Observer {
    constructor(fn, options) {
      callback = fn;
      assert.equal(options.rootMargin, "600px 0px");
    }
    observe(element) { assert.equal(element, container); }
    disconnect() { disconnected = true; }
  }
  const window = supportsObserver ? { IntersectionObserver: Observer } : {};
  vm.runInNewContext(source, {
    window, IntersectionObserver: Observer,
    document: {
      getElementById(id) { assert.equal(id, "post-comments"); return container; },
      createElement(tag) {
        assert.equal(tag, "script");
        return { attributes: {}, setAttribute(name, value) { this.attributes[name] = value; } };
      },
    },
  });
  if (supportsObserver) {
    assert.equal(scripts.length, 0, "No third-party script before approaching comments");
    callback([{ isIntersecting: false }]);
    assert.equal(scripts.length, 0);
    callback([{ isIntersecting: true }]);
    assert.equal(disconnected, true, "Stop observing after loading");
  }
  assert.equal(scripts.length, 1);
  assert.equal(scripts[0].src, "https://utteranc.es/client.js");
  assert.equal(scripts[0].async, true);
  assert.deepEqual(scripts[0].attributes, settings, "Keep existing comment mapping and configuration");
}

run(true);
run(false);
console.log("PASS: delayed loading, observer disconnect, browser fallback, and preserved settings");
