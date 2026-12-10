# Contrast Checker (Full Page), v4.0.25

A Chrome extension that checks the color contrast of visible text on a whole page: the top page, iframes (including cross-origin frames and frames inside frames), SVG text, `<select>` values, and open shadow DOM. It works from the colors the browser actually paints, not from the CSS rules alone.

## Install

1. Unzip the folder.
2. Open `chrome://extensions`, turn on **Developer mode**.
3. Click **Load unpacked** and pick the unzipped `contrast-checker-full-page` folder (the folder that contains `manifest.json`).
4. Pin the extension from the puzzle-piece icon.

## Use

1. Open the page and click the icon. Choose the scan settings if needed.
2. Click **Scan whole page**. Nothing is outlined or listed until you do.
3. The results show **Fail** and **Pass**. Use **Show** to switch between them, and **Find text** to search.
4. **Unable to determine** is listed in its own section, with the reason for each item.
5. Failing text gets a red box that stays on the text as you scroll. Use **Download Excel report** (beside **Show**), **Download PDF** or **Copy report** to save the results.

## Statuses

- **Fail**: the measured contrast is below the required ratio. v4 reports this even when a text shadow is present, because the shadow does not rescue the text. A fail is *not* reported when the number depends on something the scanner cannot measure exactly (see below). Those become review.
- **Review**: the number may be wrong, so a person should look. Each item lists the reason. Examples:
  - a background image or gradient, a blur or filter, a blend mode, or a decorative `::before`/`::after` block (the color stack cannot see these, so a measured number under them is not trusted);
  - a translucent overlay in the parent page (read per 8×8 cell, so approximate);
  - text that is below the visible area or cannot be hit-tested (so overlays there were not checked);
  - part of the text is covered, or part of its frame is covered by the parent page;
  - gradient-filled text or SVG gradient fills;
  - **disabled controls**, which WCAG 1.4.3 exempts. The note says so.

  When a review item would fail on a solid background, the note says so.
- **Pass**: meets the required ratio, with nothing uncertain.
- **On-screen check (top page)**: after the scan, the popup takes a screenshot of the visible tab and samples the pixels inside each top-page text box. Colors that cover at least 10% of the box and are not close to the text color are treated as the background, and the worst contrast against the text is reported. If it fails, the item becomes **fail** with the pixel number in its notes. A pixel pass never overrides a DOM fail. Turn it off with **Check on-screen pixels**.
- **Hidden under other elements**: an opaque element sits on top of the text, so a user can't see it. Not checked.

Text that is clipped, scrolled out of its scroll box, off-screen to the side, or set to `opacity: 0` is skipped. The popup reports how many were skipped.

## How the background is found

For each text item, the scanner samples a 3 × 3 grid across each of its text boxes (up to 12 boxes, so long wrapped text is covered line by line). For each point it asks the browser which elements are painted there, top to bottom. It stacks the translucent layers beneath the text and blends them in order. That catches sibling panels, positioned blocks, and overlays. It also checks anything painted on top of the text: opaque = hidden, translucent = review.

## Iframes

Each frame asks its parent frame what covers it. The parent describes the frame on an 8 × 8 grid: which cells are covered, which are under an overlay, and what color is behind each cell. Frames talk with `postMessage`, so the check works across origins and after redirects. Frames inside frames pass the context down one level at a time.

Text inside a frame is judged against the parent's description of the cell it sits in. A scrim that covers only the top of a frame is applied to the text at the top and not to the text at the bottom.

If a frame cannot be matched to its parent, every item in it is marked **review** with the reason, rather than passing silently. The popup also warns about frames Chrome knows about that returned nothing.

## Live mode

Every frame re-checks itself when its content changes, and it asks its parent again. Changes in the parent cause the child frames to re-check. The badge shows the total for the whole page. Idle pages do not re-check.

## Limits

- **Closed shadow DOM** (`attachShadow({mode: 'closed'})`) cannot be read by any extension. Text inside it is not checked.
- **Text below the fold, or outside a frame's visible area,** is checked for color. Overlays there cannot be hit-tested, so the item is marked review. Scroll to that area and scan again to clear it.
- **Elements with `pointer-events: none`** are not in the browser's hit test, so an overlay with that setting is not detected. Text like that is marked review.
- **Overlay detail is per cell.** The parent's grid is 8 × 8. A cover smaller than one cell can fall between samples.
- **Scrolled-out content** inside a scroll box is counted as hidden, not checked. Scroll it into view and scan again.
- **Text in `<canvas>` and images** is not checked. Text in **SVG** is checked from `<text>` elements; `<tspan>` pieces are covered by their parent `<text>`.
- **Icons** drawn with icon fonts (private-use characters), bullets, arrows and other symbols with no letter or digit are ignored.
- **Hover, focus, open-menu, and modal states** are not scanned. Open the state and scan again.
- **Opacity** is approximated. Text is faded by its ancestors' opacity; the backgrounds behind a faded element are not faded in full detail.
- **Non-text contrast** (borders, icons, focus rings, chart segments) is not checked.
- **Keyboard, focus order, labels, and headings** are not checked. This is color contrast only.
- **Iframe borders** are treated as part of the frame's content box. A thick border can shift cell boundaries slightly.

## Changes from v3

- A measured fail under a text shadow is now reported as a fail (the active "Dashboard" tab case: white on `#e5e5e5`, 1.26:1, was review).
- Effects the color stack cannot measure (gradients, pseudo-element backgrounds, filters, images, parent overlays) stay review, with the would-fail number in the note. Without this gate, a `::before` dark block was measured against white and reported a false 1:1 fail.
- Default filter shows failing and review items.
- Every **fail** now includes a suggested text color: the nearest color with the same hue that meets the required ratio, shown in the item's notes.
- Logos and brand names (an element or ancestor whose id or class contains `logo`, `brand`, or `wordmark`) pass with a note. WCAG 1.4.3 exempts them, and they are skipped by the pixel check.
- On-screen pixel check for top-page text, and each item shows its on-screen ratio.

## Tests

The `test/` folder holds the earlier v2 test files (`cases.html`, `run-test.js`, `live-test.js`). They have not been updated for v4.0.16, so their results do not cover the latest changes.

## Changes in 4.0.3

- A scan that checks no text now shows a clear "NOTHING WAS CHECKED" warning instead of a silent result. This is the case when a table has no rows showing or its text is hidden or clipped.
- A warning appears when most text on the page was skipped as hidden or clipped.

## Changes in 4.0.4

- Text cut off by a scroll box or an ancestor is now checked and reported as **review** (reason: cut off), instead of being skipped silently. Its colours are still measured where they can be, so a real failure shows its number in the note.
- Every skipped item is listed in **Copy report** as `[NOT CHECKED]` with its text, selector, reason, and frame.
- Zero-size text is still skipped, and the reason is listed.
- The status line now says that text cut off by a scroll box is reported for review.
- Not added: automatic scrolling of scroll boxes. It would move the page under the user, so it is left for a later version.

## Changes in 4.0.5

- **Iframe audit.** After each scan the popup reads every iframe on the top page, including cross-origin ones, and reports any whose `sandbox` attribute lacks `allow-scripts`. The scanner cannot run in those frames, so their text cannot be checked, and the status line warns about them.
- **Frame list in the report.** Copy report lists each frame as SCANNED or NOT SCANNED, plus each blocked iframe with its sandbox value.

## Changes in 4.0.6

- Items the checker cannot measure are now labelled **unable to determine** (previously "review") in the summary, the filter, and each item's badge. This is the wording used by the MVP spec.
- The filter default reads "Failing and unable to determine".

## Changes in 4.0.7

- **Background source.** Each item now says where its background came from: the element and its ancestors, the parent page (inside an iframe), or the page canvas (default white, or assumed dark). The popup shows it, and Copy report includes it.
- **Dark pages are flagged.** If the page uses a dark colour scheme and no opaque background is found, the colour is assumed, and the item is listed for review with that reason instead of being judged silently.

## Changes in 4.0.11

- **Frames that do not answer get a retry.** After the first pass, every frame that returned nothing is injected and scanned again on its own. This covers frames that load late or miss the first injection.
- **The reason is recorded.** A frame that still cannot be scanned is listed in **Copy report** as `[FRAME NOT SCANNED] <url> | reason: …`, with the browser's error when there is one.
- **Nested frames are included.** The frame list comes from `webNavigation`, so frames inside frames are retried too, not only the top level.
- **Content script in every frame.** `manifest.json` now loads `scanner.js` and `frame-agent.js` into every frame of every page (`all_frames: true`, `<all_urls>`). The popup asks each frame to scan itself with a message (`chrome.tabs.sendMessage` with the frame's `frameId`), and each frame sends its results back. Frames that do not answer fall back to direct injection.
- **Host permission added:** `<all_urls>`. The earlier version used `activeTab` only. This lets the checker read iframes on any site, including cross-origin ones, without a click on each page.

## Changes in 4.0.12

- **Export Excel** downloads a `.xlsx` workbook with four sheets: **Summary** (page, counts), **Items** (every checked item, with status, ratio, colours, background source, selector, frame, notes, and filters on the header row), **Not checked** (skipped text with reasons), and **Frames** (per-frame counts, blocked iframes, frames not scanned).
- **Export PDF** downloads a report: summary, frame status, every failing, unable-to-determine and hidden item with its colours and notes, then the not-checked list.
- Both files are built in the browser by `export.js`, with no external libraries. Nothing is sent anywhere.
- Copy report is unchanged.

## Changes in 4.0.13

- **Export Excel and Export PDF now list only failing text**, one row per item, with the columns: S/no, Title (*Text not meeting minimum color contrast ratio*), Current ratios (foreground, background), Expected ratios (foreground, background), Location (code of the issue), and Fix (code to fix the issue).
- **Expected ratios** give two independent options: a new text colour with the background kept, and a new background with the text colour kept. Each is the smallest change that meets the required ratio.
- **Fix** gives the CSS rule for each option, using the element's selector.
- Each item now records the opening HTML of its element (`snippet`), which the Location column shows.

## Changes in 4.0.14

- **Download Excel report** is the main export. It downloads a one-sheet `.xlsx` with one row per failing text item and these columns: S/no, Title, Current ratios (foreground, background), Expected ratios (foreground, background), Location (code of the issue), and Fix (code to fix the issue).
- **Download PDF** gives the same content as a readable document.
- The status line reports how many failing items were downloaded, or says that the report is empty.
- Copy report is unchanged.

## Changes in 4.0.15

- **SVG text is checked again.** `<text>` and `<tspan>` inside SVG (chart labels, legends, and links drawn in SVG) were skipped silently since 4.0.10. They are now collected, as this README has always described.
- **Explain an element.** Type a CSS selector in the popup and press **Explain**. For each matching element it shows whether the element is collected, and if not, why. For collected elements it shows rendering, clipping, the text colour, what covers it, and the measured contrast. This runs in every frame.


## Changes in 4.0.16

- **Only real text is checked.** Icon-font characters (private-use glyphs), bullets, arrows and other symbols with no letter or digit are ignored, so they no longer produce findings. Text in HTML and SVG is checked the same way.

## Changes in 4.0.16

This repository (`contrast-checker-full-page`) is version 4.0.16. Changes from v2 include: iframe and frame-in-frame checks, Excel and PDF exports, the "Explain an element" tool, SVG text checks, and the icon and symbol filter.

## Changes in 4.0.17

- The whole page is swept by scrolling it, including scroll boxes and iframes. This was replaced in 4.0.18, which no longer scrolls the page.
- Outline failures on page, Deep scan and Live re-check are on by default.

## Changes in 4.0.18

- **The page does not move.** Scans no longer scroll the page. Text below the fold and inside scroll boxes is measured where it sits.
- **Off-screen text** uses the colours of its element and its ancestors. A note says that overlays off screen were not checked.
- **Partly visible text** is checked on the part that is on screen. The rest is noted, not sent to review.
- **Clipped text** (cut off by a scroll box) is measured and noted, not sent to review.
- **Iframes outside the screen** are scanned in full. Their cover from the parent page is not read while they are off screen.
- **Outline failures on page** is always on, and outlines stay until the page is reloaded.
- **Deep scan** is on by default.
- **Nothing shows on open.** Failures are outlined and listed only after you press Scan whole page.
- **Live re-check** is off by default. Tick it after a scan to keep re-checking as the page changes.

## Changes in 4.0.19

- **A red box around each failing text**, with a label that reads "Failing text" and the start of the text. The box is drawn on a layer over the page, so the page itself is not changed. It replaces the outline around the whole element.
- Boxes stay until the page is reloaded, and they are redrawn when the window is resized.

## Changes in 4.0.20

- **The boxes stay on their text while the page is scrolled.** They are placed in page coordinates and redrawn as the page or a scroll box moves.
- **A box is cut to the visible part of its scroll box**, so it never shows outside the box its text sits in. Text scrolled out of view has no box until it comes back.

## Changes in 4.0.21

- Popup layout: a bold dark-brown title, a short description, a Scan options section, and a description under every control.
- Results show Pass and Fail only. Unable to determine has its own section, with the reason for each item.
- Total tested counts pass, fail and unable-to-determine items.
- The Explain an element section is the last part before the footer. The footer lists the steps and a note that Playwright integration steps will be added there.

## Changes in 4.0.22

- All popup wording is rewritten in plainer language.
- The results list, the unable-to-determine list and the element look-up no longer have their own scroll areas.
- The footer shows only the note that Playwright integration steps are under development. The Steps list is removed.

## Changes in 4.0.23

- The description and settings are shortened to a few words each.

## Changes in 4.0.24

- The popup wording is restored to the original (OG) text for the hint, checkboxes, buttons, stat labels, filter, search, unable-to-determine and explain labels.
- The footer note is kept as requested.

## Changes in 4.0.25

- Download Excel report now sits beside the Show dropdown. It appears with the results, after a scan.
