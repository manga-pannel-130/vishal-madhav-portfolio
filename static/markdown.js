/* Markdown is converted through an explicit DOM allowlist; raw HTML is text. */
(function (global) {
  function decodeEntities(value) {
    const named = { amp: "&", lt: "<", gt: ">", quot: '"', apos: "'", nbsp: "\u00a0" };
    return value
      .replace(/&(?:amp|lt|gt|quot|apos|nbsp);/gi, (entity) => named[entity.slice(1, -1).toLowerCase()] ?? entity)
      .replace(/&#(x[\da-f]+|\d+);/gi, (entity, code) => {
        const point = code[0].toLowerCase() === "x" ? Number.parseInt(code.slice(1), 16) : Number.parseInt(code, 10);
        return Number.isFinite(point) && point > 0 && point <= 0x10ffff ? String.fromCodePoint(point) : entity;
      });
  }

  function appendInlineMarkdown(parent, source) {
    const token = /\[([^\]]+)\]\(([^)\s]+)\)|\*\*([^*]+)\*\*|__([^_]+)__|`([^`]+)`|\*([^*\n]+)\*|_([^_\n]+)_/g;
    let cursor = 0;
    let match;
    while ((match = token.exec(source)) !== null) {
      if (match.index > cursor) parent.append(document.createTextNode(decodeEntities(source.slice(cursor, match.index))));
      if (match[1] !== undefined) {
        const label = decodeEntities(match[1]);
        const rawUrl = decodeEntities(match[2]);
        let safeUrl = null;
        try {
          const parsed = new URL(rawUrl, global.location.href);
          if (parsed.protocol === "https:" || parsed.protocol === "http:") safeUrl = parsed.href;
        } catch (_) { /* Invalid destinations remain readable text. */ }
        if (safeUrl) {
          const link = document.createElement("a");
          link.href = safeUrl;
          link.textContent = label;
          if (new URL(safeUrl).origin !== global.location.origin) {
            link.target = "_blank";
            link.rel = "noopener noreferrer";
          }
          parent.append(link);
        } else {
          parent.append(document.createTextNode(label));
        }
      } else if (match[3] !== undefined || match[4] !== undefined) {
        const strong = document.createElement("strong");
        strong.textContent = decodeEntities(match[3] ?? match[4]);
        parent.append(strong);
      } else if (match[5] !== undefined) {
        const code = document.createElement("code");
        code.textContent = decodeEntities(match[5]);
        parent.append(code);
      } else {
        const emphasis = document.createElement("em");
        emphasis.textContent = decodeEntities(match[6] ?? match[7]);
        parent.append(emphasis);
      }
      cursor = token.lastIndex;
    }
    if (cursor < source.length) parent.append(document.createTextNode(decodeEntities(source.slice(cursor))));
  }

  function tableCells(line) {
    return line.trim().replace(/^\|/, "").replace(/\|$/, "").split("|").map((cell) => cell.trim());
  }

  function isTableDelimiter(line) {
    const cells = tableCells(line);
    return cells.length > 1 && cells.every((cell) => /^:?-{3,}:?$/.test(cell));
  }

  function isBlockStart(lines, index) {
    const line = lines[index] ?? "";
    return /^\s*```/.test(line) || /^\s{0,3}#{1,3}\s+/.test(line) ||
      /^\s*([-*_]\s*){3,}$/.test(line) || /^\s*(?:[-*+]\s+|\d+[.)]\s+)/.test(line) ||
      (index + 1 < lines.length && line.includes("|") && isTableDelimiter(lines[index + 1]));
  }

  function renderSafeMarkdown(source, target) {
    const lines = String(source ?? "").replace(/\r\n?/g, "\n").split("\n");
    let index = 0;
    while (index < lines.length) {
      const line = lines[index];
      if (!line.trim()) { index += 1; continue; }

      if (/^\s*```/.test(line)) {
        const language = line.trim().slice(3).trim().split(/\s+/)[0];
        const codeLines = [];
        index += 1;
        while (index < lines.length && !/^\s*```\s*$/.test(lines[index])) codeLines.push(lines[index++]);
        if (index < lines.length) index += 1;
        const pre = document.createElement("pre");
        const code = document.createElement("code");
        if (/^[a-z0-9_-]{1,24}$/i.test(language)) code.className = `language-${language}`;
        code.textContent = codeLines.join("\n");
        pre.append(code);
        target.append(pre);
        continue;
      }

      const heading = line.match(/^\s{0,3}(#{1,3})\s+(.+?)\s*#*\s*$/);
      if (heading) {
        const element = document.createElement(`h${heading[1].length}`);
        appendInlineMarkdown(element, heading[2]);
        target.append(element);
        index += 1;
        continue;
      }

      if (/^\s*([-*_]\s*){3,}$/.test(line)) {
        target.append(document.createElement("hr"));
        index += 1;
        continue;
      }

      if (index + 1 < lines.length && line.includes("|") && isTableDelimiter(lines[index + 1])) {
        const headers = tableCells(line);
        index += 2;
        const table = document.createElement("table");
        const thead = document.createElement("thead");
        const headerRow = document.createElement("tr");
        headers.forEach((value) => { const cell = document.createElement("th"); appendInlineMarkdown(cell, value); headerRow.append(cell); });
        thead.append(headerRow);
        const tbody = document.createElement("tbody");
        while (index < lines.length && lines[index].trim() && lines[index].includes("|")) {
          const cells = tableCells(lines[index++]);
          const row = document.createElement("tr");
          headers.forEach((_, cellIndex) => { const cell = document.createElement("td"); appendInlineMarkdown(cell, cells[cellIndex] ?? ""); row.append(cell); });
          tbody.append(row);
        }
        table.append(thead, tbody);
        const wrapper = document.createElement("div");
        wrapper.className = "markdown-table-wrap";
        wrapper.append(table);
        target.append(wrapper);
        continue;
      }

      const listMatch = line.match(/^\s{0,3}([-*+]\s+|\d+[.)]\s+)/);
      if (listMatch) {
        const ordered = /^\d/.test(listMatch[1]);
        const list = document.createElement(ordered ? "ol" : "ul");
        const pattern = ordered ? /^\s{0,3}\d+[.)]\s+(.*)$/ : /^\s{0,3}[-*+]\s+(.*)$/;
        while (index < lines.length) {
          const item = lines[index].match(pattern);
          if (!item) break;
          const li = document.createElement("li");
          appendInlineMarkdown(li, item[1]);
          list.append(li);
          index += 1;
        }
        target.append(list);
        continue;
      }

      const paragraphLines = [];
      while (index < lines.length && lines[index].trim() && !(paragraphLines.length && isBlockStart(lines, index))) {
        paragraphLines.push(lines[index++]);
      }
      const paragraph = document.createElement("p");
      paragraphLines.forEach((paragraphLine, lineIndex) => {
        if (lineIndex) paragraph.append(document.createElement("br"));
        appendInlineMarkdown(paragraph, paragraphLine);
      });
      target.append(paragraph);
    }
  }

  global.renderSafeMarkdown = renderSafeMarkdown;
})(window);
