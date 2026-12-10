# Contrast Checker (Full Page)

A Chrome extension that checks whether the text on a web page is easy enough to read. It checks the whole page, including text below the fold, iframes, SVG text and text inside open shadow DOM.

It uses the colours the browser actually paints, not only the CSS, so it sees the real background behind each piece of text.

Version 4.0.26.

## Install

1. Unzip the folder.
2. Open `chrome://extensions` and turn on **Developer mode**.
3. Click **Load unpacked** and choose the unzipped folder (the one that contains `manifest.json`).
4. Pin the extension from the puzzle-piece icon.

## How to use

1. Open the web page you want to check.
2. Click the extension icon.
3. Click **Scan whole page**. Nothing is marked on the page until you scan.
4. Read the results:
   - **Pass** and **Fail** are listed. Use **Show** to switch between them.
   - **Unable to determine** is listed in its own section, with the reason for each item.
   - Each failing text gets a red box with a label. The box stays on its text when you scroll.
5. Save the results with **Download Excel report**, **Download PDF** or **Copy report**.

## What the results mean

- **Pass**: the text meets the contrast it needs (4.5:1 for normal text, 3:1 for large text).
- **Fail**: the text does not meet that contrast. The item shows the colours and a suggested text colour that would pass.
- **Unable to determine**: the checker cannot measure the background reliably, for example because it is an image, a gradient, a blur or an overlay it cannot read. Check these by hand. The reason is shown under each item.
- **Hidden under other elements**: an opaque element covers the text, so it cannot be seen and is not checked.

## Scan options

- **Outline failures on page**: always on. Red boxes stay until you reload the page.
- **Deep scan iframes in their own tabs**: on by default. Each iframe is opened in a background tab so its text can be read, and the iframe is marked red on the page.
- **Live re-check as page changes**: off by default. When it is on, the checker runs again as the page changes, and the badge counts problems across all frames.
- **Check on-screen pixels (top page)**: on by default. It takes a picture of the visible page and reads the real background colour behind the text.

## Explain an element

Type a CSS selector (for example `svg.legend a text`) and click **Explain**. The tool shows whether the element is checked, what covers it, and its text and background colours. Use it when a result looks wrong.

## Limits

- Closed shadow DOM cannot be read by any extension, so text inside it is not checked.
- Text inside `<canvas>` and images is not checked.
- Hover, focus, open-menu and modal states are not scanned. Open the state you need and scan again.
- Text that is cut off inside a scroll box is measured where it sits and marked with a note.
- Text that is off the screen is measured from its own colours and those of its ancestors. Overlays off the screen cannot be checked, and the item carries a note.
- Only colour contrast is checked. Keyboard use, labels, headings and non-text contrast are not.

This tool helps find contrast problems. It does not replace a full accessibility review.

## Tests

The `test/` folder runs the extension in Chrome and checks the popup from start to finish.

```
pip install playwright
python3 test/e2e.py
```

The test needs Google Chrome. It looks for `/usr/bin/google-chrome`; if Chrome is somewhere else, set `CHROME=/path/to/chrome` before running it. It loads the extension, scans a test page with known failing text, and checks the counts, the boxes, the filters, the explain tool and the Excel download.

## Version history

### 4.0.26
- Fixed the popup showing its results area and Show dropdown before a scan.
- Added the end-to-end test in `test/`.

### 4.0.25
- Results show Pass and Fail only. Unable to determine has its own section, with reasons.
- Red boxes around failing text, drawn on a layer over the page.
- Download Excel report sits beside the Show dropdown.

### 4.0.24
- Popup wording restored to the original text.

### 4.0.23
- Shorter description and settings text.

### 4.0.22
- Lists in the popup no longer scroll inside the popup.
- Footer shows that Playwright integration is under development.

### 4.0.21
- New popup layout: title and description, scan settings, results, unable to determine, report buttons and explain.

### 4.0.20
- Red boxes stay on their text while the page or a scroll box is scrolled.

### 4.0.19
- A red box and label around each failing text, replacing the outline around the whole element.

### 4.0.18
- The page is no longer scrolled. Text below the fold and in scroll boxes is measured where it sits.
- Outlines stay until the page is reloaded.
- Nothing is marked when the popup opens. Results appear after **Scan whole page**.

### 4.0.17
- Whole-page sweep by scrolling. Replaced in 4.0.18.

### 4.0.16
- Only real text is checked. Icon-font characters, bullets and arrows are ignored.
- Earlier work: iframe and frame-in-frame checks, Excel and PDF export, the Explain tool, SVG text checks.

### Earlier versions (4.0.3 to 4.0.15)
- 4.0.3: a scan that checks nothing says so clearly.
- 4.0.4: text cut off by a scroll box is reported for review, not skipped.
- 4.0.5: iframes that cannot be scanned are listed.
- 4.0.6: "review" is called "unable to determine".
- 4.0.7: each item says where its background came from.
- 4.0.11: frames that do not answer are retried, and the content script runs in every frame.
- 4.0.12 to 4.0.14: Excel and PDF exports, with one row per failing item and suggested fixes.
- 4.0.15: SVG text is checked again, and the Explain tool was added.
