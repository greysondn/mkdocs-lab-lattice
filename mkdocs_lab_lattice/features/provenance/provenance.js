/*
 * Provenance: who wrote each block of a page.
 *
 * The `provenance` plugin puts a `<!--prov:N-->` comment before each block and
 * a JSON script after the content. Here the comments are turned into marks on
 * the blocks that follow them. One icon moves to whichever block the pointer
 * is over; hovering the icon shows the details.
 */
(function () {
    "use strict";

    const MARGIN = 30;

    /**
     * Make an icon's content: text, or an image if the value is an address.
     *
     * @param {HTMLElement} target - where to put it
     * @param {string} value - the setting
     */
    function setIcon(target, value) {
        target.textContent = "";

        if (value.includes("/") || value.startsWith("data:")) {
            const image = document.createElement("img");

            image.src = value;
            image.alt = "";
            target.appendChild(image);
        } else {
            target.textContent = value;
        }
    }

    /**
     * Add a paragraph to the details.
     *
     * @param {HTMLElement} box - the details
     * @param {string} text - what to say
     * @param {string} className - an optional class
     */
    function line(box, text, className) {
        const paragraph = document.createElement("p");

        paragraph.textContent = text;

        if (className !== "") {
            paragraph.className = className;
        }

        box.appendChild(paragraph);
    }

    /**
     * Fill the details for a block.
     *
     * @param {HTMLElement} box - the details
     * @param {object} info - the block's data
     */
    function describe(box, info) {
        box.textContent = "";

        for (const who of info.by) {
            line(box, who.label, "");

            const meta = [who.date, who.hash, who.summary].filter(function (part) {
                return part !== "";
            });

            line(box, meta.join(" \u00b7 "), "prov-meta");
        }

        if (info.locked) {
            let text = "Locked: models must not change this.";

            if (info.reason !== "") {
                text = text + " " + info.reason;
            }

            line(box, text, "prov-lock");
        }
    }

    /**
     * Set up the page's marks and icon.
     */
    function init() {
        const content = document.querySelector(".site-content");
        const script = document.querySelector("script.provenance-data");

        if ((content === null) || (script === null)) {
            return;
        }

        const data = JSON.parse(script.textContent);
        const walker = document.createTreeWalker(content, NodeFilter.SHOW_COMMENT);
        const comments = [];

        while (walker.nextNode()) {
            comments.push(walker.currentNode);
        }

        for (const comment of comments) {
            const match = /^prov:(\d+)$/.exec(comment.nodeValue);
            let block = comment.nextSibling;

            while ((block !== null) && (block.nodeType !== Node.ELEMENT_NODE)) {
                block = block.nextSibling;
            }

            if ((match !== null) && (block !== null)) {
                block.dataset.prov = match[1];
            }
        }

        const icon = document.createElement("button");
        const glyph = document.createElement("span");
        const lockmark = document.createElement("span");
        const box = document.createElement("div");

        icon.type = "button";
        icon.className = "prov-icon";
        glyph.className = "prov-glyph";
        lockmark.className = "prov-lockmark";
        box.className = "prov-details";
        icon.append(glyph, lockmark, box);
        content.appendChild(icon);

        let current = null;

        content.addEventListener("mouseover", function (event) {
            const block = event.target.closest("[data-prov]");

            if ((block !== null) && (block !== current) && content.contains(block)) {
                const info = data.blocks[Number(block.dataset.prov)];

                current = block;
                setIcon(glyph, data.icons[info.kind]);
                setIcon(lockmark, data.icons.locked);
                icon.dataset.kind = info.kind;

                if (info.person === "") {
                    delete icon.dataset.person;
                } else {
                    icon.dataset.person = info.person;
                }

                icon.dataset.locked = String(info.locked);
                icon.dataset.visible = "true";
                icon.style.top = (block.offsetTop + 2) + "px";
                icon.style.left = (block.offsetLeft - MARGIN) + "px";
                icon.setAttribute("aria-label", info.by.map(function (who) {
                    return who.label;
                }).join(", "));
                describe(box, info);
            }
        });

        content.addEventListener("mouseleave", function () {
            icon.dataset.visible = "false";
            current = null;
        });
    }

    init();
    document.addEventListener("lablattice:pagechange", init);
})();
