/*
 * Chat threads after a page swap.
 *
 * `mkdocs-robust-chat` sets itself up when the page loads, and again on
 * Material's page-change event, which this theme does not send. So after each
 * instant-navigation swap, ask it to set up the new content. It is safe to ask
 * twice, and does nothing when the plugin is not on the page.
 */
(function () {
    "use strict";

    document.addEventListener("lablattice:pagechange", function () {
        if ((window.robustChat !== undefined) && (typeof window.robustChat.enhance === "function")) {
            window.robustChat.enhance(document);
        }
    });
})();
