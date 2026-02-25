// ==UserScript==
// @name         Example Script
// @namespace    codex.local
// @version      0.1.0
// @description  Example userscript template
// @author       Codex
// @match        https://example.com/*
// @grant        none
// @run-at       document-idle
// ==/UserScript==

(function () {
  "use strict";

  function main() {
    console.log("[example-script] loaded");
    // Implement logic here.
  }

  try {
    main();
  } catch (err) {
    console.error("[example-script] failed:", err);
  }
})();
