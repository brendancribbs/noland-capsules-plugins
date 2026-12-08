/**
 * Lightweight self-contained HTML widget rendered inside ChatGPT's Apps SDK
 * iframe (text/html+skybridge). Reads window.openai.toolOutput to display
 * verified reference data pack results, freshness dates, and checkout/sample links.
 */
export const CAPSULE_WIDGET_URI = "ui://widget/noland-capsule-catalog.html";

export function renderCapsuleWidgetHtml(): string {
  return `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>Noland Context Capsules</title>
<style>
  :root {
    color-scheme: light dark;
    --bg: #ffffff;
    --card: #f7f8fa;
    --border: #e2e6ee;
    --text: #111827;
    --muted: #4b5563;
    --accent: #0f766e;
    --badge-bg: #ccfbf1;
    --badge-text: #115e59;
  }
  @media (prefers-color-scheme: dark) {
    :root {
      --bg: #111318;
      --card: #1a1f29;
      --border: #2a3140;
      --text: #f3f4f6;
      --muted: #9ca3af;
      --accent: #2dd4bf;
      --badge-bg: #134e4a;
      --badge-text: #99f6e4;
    }
  }
  body {
    margin: 0;
    padding: 12px;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    background: var(--bg);
    color: var(--text);
    font-size: 14px;
    line-height: 1.45;
  }
  .header {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    margin-bottom: 10px;
  }
  .header h1 {
    font-size: 15px;
    margin: 0;
  }
  .header a {
    color: var(--accent);
    text-decoration: none;
    font-size: 12px;
  }
  .list {
    display: grid;
    gap: 10px;
  }
  .card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 12px;
  }
  .row {
    display: flex;
    justify-content: space-between;
    gap: 8px;
    align-items: center;
  }
  .title {
    font-weight: 600;
    font-size: 14px;
  }
  .badge {
    background: var(--badge-bg);
    color: var(--badge-text);
    border-radius: 999px;
    padding: 2px 8px;
    font-size: 12px;
    font-weight: 600;
    white-space: nowrap;
  }
  .desc {
    color: var(--muted);
    margin: 6px 0;
    font-size: 13px;
  }
  .meta {
    font-size: 12px;
    color: var(--muted);
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
  }
  .license {
    margin-top: 10px;
    font-size: 11px;
    color: var(--muted);
  }
</style>
</head>
<body>
  <div class="header">
    <h1>Noland Context Capsules</h1>
    <a href="https://capsules.nolandsoftwarellc.com" target="_blank" rel="noopener noreferrer">Open Store</a>
  </div>
  <div id="root" class="list">Loading reference data packs...</div>
  <div class="license">
    License: Noland-Commercial-Use-1.0 (redistribution not allowed). Reference data only; verify against primary sources before compliance decisions.
  </div>
  <script>
    (function () {
      const root = document.getElementById("root");
      const output = (window.openai && window.openai.toolOutput) || {};
      const items = Array.isArray(output.capsules)
        ? output.capsules
        : output.id
          ? [output]
          : [];

      if (!items.length) {
        root.textContent = "No matching reference data packs returned.";
        return;
      }

      root.innerHTML = "";
      for (const item of items.slice(0, 10)) {
        const card = document.createElement("div");
        card.className = "card";

        const price = item.free || item.price_usd === 0 ? "Free sample" : "$" + String(item.price_usd ?? "");
        const verified = item.verified_at ? "Verified " + item.verified_at : "";
        const validUntil = item.valid_until ? "Valid until " + item.valid_until : "";

        card.innerHTML =
          '<div class="row">' +
            '<span class="title"></span>' +
            '<span class="badge"></span>' +
          '</div>' +
          '<div class="desc"></div>' +
          '<div class="meta"></div>';

        card.querySelector(".title").textContent = item.title || item.id || "Capsule";
        card.querySelector(".badge").textContent = price;
        card.querySelector(".desc").textContent = item.headline || item.description || "";
        card.querySelector(".meta").textContent = [item.id, verified, validUntil].filter(Boolean).join(" · ");
        root.appendChild(card);
      }
    })();
  </script>
</body>
</html>`;
}
