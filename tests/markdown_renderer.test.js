const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const { URL } = require("node:url");

class Element {
  constructor(tagName) {
    this.tagName = tagName.toUpperCase();
    this.children = [];
    this._text = "";
  }
  append(...nodes) { this.children.push(...nodes); }
  set textContent(value) { this.children = []; this._text = String(value); }
  get textContent() { return this._text + this.children.map((node) => node.textContent).join(""); }
}

const document = {
  createElement: (tagName) => new Element(tagName),
  createTextNode: (value) => ({ tagName: "#text", textContent: String(value) }),
};
const window = { location: { href: "https://portfolio.example/", origin: "https://portfolio.example" } };
vm.runInNewContext(fs.readFileSync("static/markdown.js", "utf8"), { window, document, URL, String, Number, Math });

function allNodes(node, tagName, result = []) {
  if (node.tagName === tagName.toUpperCase()) result.push(node);
  for (const child of node.children || []) allNodes(child, tagName, result);
  return result;
}

const rendered = new Element("div");
window.renderSafeMarkdown(
  "# Project\n\nA **bold** and *clear* answer with `inline code`.\nA second line &lt;safe&gt; and 2 &lt; 3.\n\n- First\n- Second\n\n| Name | State |\n| --- | --- |\n| Demo | Ready |\n\n```js\nconst safe = true;\n```\n\n[External](https://example.com) [Unsafe](javascript:alert(1))\n\n<img src=x onerror=alert(1)>",
  rendered,
);
assert.equal(allNodes(rendered, "h1").length, 1);
assert.equal(allNodes(rendered, "strong").length, 1);
assert.equal(allNodes(rendered, "em").length, 1);
assert.equal(allNodes(rendered, "code").length, 2);
assert.equal(allNodes(rendered, "pre").length, 1);
assert.equal(allNodes(rendered, "ul").length, 1);
assert.equal(allNodes(rendered, "table").length, 1);
assert.equal(allNodes(rendered, "br").length, 1);
const links = allNodes(rendered, "a");
assert.equal(links.length, 1, "only the HTTP(S) link becomes an anchor");
assert.equal(links[0].target, "_blank");
assert.equal(links[0].rel, "noopener noreferrer");
assert.equal(allNodes(rendered, "img").length, 0, "raw HTML is never parsed into elements");
assert.match(rendered.textContent, /<img src=x onerror=alert\(1\)>/);
assert.match(rendered.textContent, /<safe> and 2 < 3/);

const plain = new Element("div");
window.renderSafeMarkdown("plain text\ncontinued", plain);
assert.equal(plain.textContent, "plain textcontinued");
assert.equal(allNodes(plain, "br").length, 1);
console.log("Markdown renderer safety and formatting checks: PASS");
