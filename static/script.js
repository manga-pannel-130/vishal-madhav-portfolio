document.addEventListener("DOMContentLoaded", () => {
  const dialog = document.getElementById("project-dialog");
  const dialogContent = document.getElementById("dialog-content");
  const dialogClose = dialog?.querySelector(".dialog-close");
  let lastProjectTrigger = null;
  let moveModalSlide = null;

  function readProjectGallery(element) {
    try {
      const gallery = JSON.parse(element.dataset.projectGallery || "[]");
      if (Array.isArray(gallery) && gallery.every((image) => typeof image.src === "string" && typeof image.alt === "string")) {
        return gallery;
      }
      throw new TypeError("Project gallery must contain image sources and alt text.");
    } catch (error) {
      console.error("Project gallery data could not be read", error);
      return [];
    }
  }

  function setGalleryFrame(container, image) {
    const portrait = image.naturalHeight > image.naturalWidth * 1.15;
    container.classList.toggle("is-portrait", portrait);
    if (portrait) container.style.setProperty("--gallery-backdrop", `url("${image.currentSrc || image.src}")`);
    else container.style.removeProperty("--gallery-backdrop");
  }

  function showGalleryImage(container, gallery, index) {
    const image = container.querySelector("img");
    const slide = gallery[index];
    if (!image || !slide) return;
    image.alt = slide.alt;
    image.onerror = () => console.error(`Project image failed to load: ${slide.src}`);
    image.onload = () => setGalleryFrame(container, image);
    if (image.getAttribute("src") === slide.src) {
      if (image.complete && image.naturalWidth) setGalleryFrame(container, image);
      return;
    }
    image.src = slide.src;
  }

  // Native dialog semantics provide modal keyboard containment and Escape close.
  document.querySelectorAll(".project-card").forEach((card) => {
    const cardGallery = readProjectGallery(card);
    const cardArt = card.querySelector(".card-art");
    const cardImage = card.querySelector(".card-image");
    let cardIndex = 0;
    let hoverTimer = null;

    if (cardArt && cardImage) {
      if (cardImage.complete && cardImage.naturalWidth) setGalleryFrame(cardArt, cardImage);
      else cardImage.addEventListener("load", () => setGalleryFrame(cardArt, cardImage), { once: true });
    }

    function startCardGallery() {
      if (!cardArt || cardGallery.length < 2 || hoverTimer !== null) return;
      hoverTimer = window.setInterval(() => {
        cardIndex = (cardIndex + 1) % cardGallery.length;
        showGalleryImage(cardArt, cardGallery, cardIndex);
      }, 1100);
    }

    function stopCardGallery() {
      if (hoverTimer !== null) {
        window.clearInterval(hoverTimer);
        hoverTimer = null;
      }
      if (cardArt && cardGallery.length > 1) {
        cardIndex = 0;
        showGalleryImage(cardArt, cardGallery, cardIndex);
      }
    }

    card.addEventListener("mouseenter", startCardGallery);
    card.addEventListener("mouseleave", stopCardGallery);
    card.addEventListener("focus", startCardGallery);
    card.addEventListener("blur", stopCardGallery);

    card.addEventListener("click", () => {
      stopCardGallery();
      const template = card.querySelector(".project-detail-template");
      if (!dialog || !dialogContent || !template) return;
      lastProjectTrigger = card;
      dialogContent.replaceChildren(template.content.cloneNode(true));
      const modalGallery = dialogContent.querySelector(".modal-gallery");
      if (modalGallery) {
        const images = readProjectGallery(modalGallery);
        const counter = modalGallery.querySelector(".gallery-count");
        let currentIndex = 0;
        const updateSlide = (direction) => {
          if (images.length < 2) return;
          currentIndex = (currentIndex + direction + images.length) % images.length;
          showGalleryImage(modalGallery, images, currentIndex);
          if (counter) counter.textContent = `${String(currentIndex + 1).padStart(2, "0")} / ${String(images.length).padStart(2, "0")}`;
        };
        modalGallery.querySelector(".gallery-previous")?.addEventListener("click", () => updateSlide(-1));
        modalGallery.querySelector(".gallery-next")?.addEventListener("click", () => updateSlide(1));
        showGalleryImage(modalGallery, images, currentIndex);
        moveModalSlide = updateSlide;
      }
      if (cursor) dialog.append(cursor);
      dialog.showModal();
      document.body.classList.add("modal-open");
      dialogClose?.focus();
      requestAnimationFrame(() => refreshCursorHover());
    });
  });
  dialogClose?.addEventListener("click", () => dialog?.close());
  dialog?.addEventListener("click", (event) => {
    if (event.target === dialog) dialog.close();
  });
  dialog?.addEventListener("close", () => {
    dialogContent?.replaceChildren();
    moveModalSlide = null;
    restoreCursorToPage();
    document.body.classList.remove("modal-open");
    lastProjectTrigger?.focus();
    requestAnimationFrame(() => refreshCursorHover());
  });
  dialog?.addEventListener("keydown", (event) => {
    if (event.key === "ArrowLeft") { event.preventDefault(); moveModalSlide?.(-1); }
    else if (event.key === "ArrowRight") { event.preventDefault(); moveModalSlide?.(1); }
  });

  // Small-screen navigation.
  const menuButton = document.querySelector(".mobile-menu-toggle");
  const nav = document.getElementById("primary-nav");
  function setMenu(open) {
    if (!menuButton || !nav) return;
    menuButton.setAttribute("aria-expanded", String(open));
    menuButton.setAttribute("aria-label", open ? "Close navigation" : "Open navigation");
    nav.classList.toggle("is-open", open);
  }
  menuButton?.addEventListener("click", () => setMenu(menuButton.getAttribute("aria-expanded") !== "true"));
  nav?.querySelectorAll("a").forEach((link) => link.addEventListener("click", () => setMenu(false)));
  document.addEventListener("click", (event) => {
    if (nav?.classList.contains("is-open") && event.target instanceof Node &&
        !nav.contains(event.target) && !menuButton?.contains(event.target)) setMenu(false);
  });
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && nav?.classList.contains("is-open")) setMenu(false);
  });
  window.matchMedia("(max-width: 640px)").addEventListener("change", (event) => {
    if (!event.matches) setMenu(false);
  });

  // Entrance transitions are decorative and disappear under reduced motion.
  const revealItems = document.querySelectorAll(".reveal");
  document.body.classList.add("has-reveal");
  if ("IntersectionObserver" in window && !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    const observer = new IntersectionObserver((entries, currentObserver) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-visible");
          currentObserver.unobserve(entry.target);
        }
      });
    }, { threshold: 0.08 });
    revealItems.forEach((item) => observer.observe(item));
  } else {
    revealItems.forEach((item) => item.classList.add("is-visible"));
  }

  // Custom cursor is enabled only on fine-pointer devices.
  const cursor = document.querySelector(".cursor-dot");
  const cursorHome = cursor?.parentNode ?? null;
  const cursorHomeNext = cursor?.nextSibling ?? null;
  let pointerPosition = null;
  function updateCursorHover(target) {
    if (!cursor) return;
    const interactive = target instanceof Element && target.closest("a[href], button, input, textarea, select, [role=button]");
    cursor.classList.toggle("is-hover", Boolean(interactive));
  }
  function refreshCursorHover() {
    if (!cursor || !pointerPosition) return;
    updateCursorHover(document.elementFromPoint(pointerPosition.x, pointerPosition.y));
  }
  function restoreCursorToPage() {
    if (!cursor || !cursorHome) return;
    if (cursorHomeNext?.parentNode === cursorHome) cursorHome.insertBefore(cursor, cursorHomeNext);
    else cursorHome.append(cursor);
  }
  if (cursor && window.matchMedia("(hover: hover) and (pointer: fine)").matches && !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    document.body.classList.add("has-custom-cursor");
    window.addEventListener("pointermove", (event) => {
      pointerPosition = { x: event.clientX, y: event.clientY };
      cursor.style.left = `${pointerPosition.x}px`;
      cursor.style.top = `${pointerPosition.y}px`;
      cursor.classList.add("is-visible");
      updateCursorHover(event.target);
    }, { passive: true });
    document.addEventListener("pointerleave", () => cursor.classList.remove("is-hover", "is-visible"));
    window.addEventListener("blur", () => cursor.classList.remove("is-hover", "is-visible"));
  }

  // Chat panel preserves the existing POST /chat contract and history flow.
  const openChat = document.getElementById("openChat");
  const closeChat = document.getElementById("closeChat");
  const chatOverlay = document.getElementById("chatOverlay");
  const chatInput = document.getElementById("chatInput");
  const chatForm = document.getElementById("chatForm");
  const sendButton = document.getElementById("sendMessage");
  const chatMessages = document.getElementById("chatMessages");
  const chatPanel = document.getElementById("chat-panel");
  const history = [];
  let chatTrigger = null;
  const footer = document.querySelector(".site-footer");
  if (openChat && footer && "IntersectionObserver" in window) {
    const footerObserver = new IntersectionObserver(([entry]) => {
      openChat.classList.toggle("footer-visible", entry.isIntersecting);
      if (entry.isIntersecting) {
        openChat.style.setProperty("--footer-height", `${entry.target.getBoundingClientRect().height}px`);
      } else {
        openChat.style.removeProperty("--footer-height");
      }
    });
    footerObserver.observe(footer);
  }

  function setChatOpen(open) {
    if (!chatOverlay) return;
    chatOverlay.classList.toggle("active", open);
    chatOverlay.setAttribute("aria-hidden", String(!open));
    document.body.classList.toggle("chat-open", open);
    openChat?.setAttribute("aria-expanded", String(open));
    if (open) window.setTimeout(() => chatInput?.focus(), 250);
    else chatTrigger?.focus();
  }
  openChat?.addEventListener("click", () => {
    chatTrigger = openChat;
    setChatOpen(true);
  });
  closeChat?.addEventListener("click", () => setChatOpen(false));
  chatOverlay?.addEventListener("click", (event) => {
    if (event.target === chatOverlay) setChatOpen(false);
  });
  chatPanel?.addEventListener("keydown", (event) => {
    if (event.key !== "Tab") return;
    const focusables = [...chatPanel.querySelectorAll("button:not(:disabled), textarea, a[href]")].filter((item) => item.offsetParent !== null);
    if (!focusables.length) return;
    const first = focusables[0];
    const last = focusables[focusables.length - 1];
    if (event.shiftKey && document.activeElement === first) { event.preventDefault(); last.focus(); }
    else if (!event.shiftKey && document.activeElement === last) { event.preventDefault(); first.focus(); }
  });

  function addMessage(role, text) {
    if (!chatMessages) return;
    const message = document.createElement("div");
    message.className = `chat-message ${role}`;
    const label = document.createElement("span");
    label.className = "message-label";
    label.textContent = role === "user" ? "YOU" : "ARCHIVE";
    const content = document.createElement("div");
    content.className = "message-content markdown-body";
    if (typeof window.renderSafeMarkdown === "function") window.renderSafeMarkdown(text, content);
    else content.textContent = text;
    message.append(label, content);
    chatMessages.append(message);
    chatMessages.scrollTop = chatMessages.scrollHeight;
  }

  function showTyping() {
    if (!chatMessages) return null;
    const indicator = document.createElement("div");
    indicator.className = "chat-message assistant typing-message";
    indicator.setAttribute("aria-label", "Project guide is responding");
    const label = document.createElement("span");
    label.className = "message-label";
    label.textContent = "PROJECTS";
    const dots = document.createElement("span");
    dots.className = "typing-dots";
    dots.setAttribute("aria-hidden", "true");
    for (let index = 0; index < 3; index += 1) dots.append(document.createElement("span"));
    indicator.append(label, dots);
    chatMessages.append(indicator);
    chatMessages.scrollTop = chatMessages.scrollHeight;
    return indicator;
  }

  async function sendChatMessage(message = chatInput?.value || "") {
    const text = message.trim();
    if (!text || !sendButton) return;
    addMessage("user", text);
    if (chatInput) { chatInput.value = ""; chatInput.style.height = "auto"; }
    sendButton.disabled = true;
    const typing = showTyping();
    try {
      const response = await fetch("/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: text, history: history.slice(-10) }),
      });
      const data = await response.json();
      typing?.remove();
      const reply = data.response || "I couldn't generate a response right now.";
      addMessage("assistant", reply);
      history.push({ role: "user", content: text }, { role: "assistant", content: reply });
      if (history.length > 10) history.splice(0, history.length - 10);
    } catch (error) {
      console.error("Project chat request failed", error);
      typing?.remove();
      addMessage("assistant", "Something went wrong while sending your question. Try again in a moment.");
    } finally {
      sendButton.disabled = false;
      chatInput?.focus();
    }
  }
  chatForm?.addEventListener("submit", (event) => {
    event.preventDefault();
    sendChatMessage();
  });
  if (!chatForm) {
    sendButton?.addEventListener("click", () => sendChatMessage());
    chatInput?.addEventListener("keydown", (event) => {
      if (event.key === "Enter" && !event.shiftKey) {
        event.preventDefault();
        sendChatMessage();
      }
    });
  }
  chatInput?.addEventListener("input", () => {
    chatInput.style.height = "auto";
    chatInput.style.height = `${Math.min(chatInput.scrollHeight, 140)}px`;
  });
  document.querySelectorAll("[data-prompt]").forEach((button) => {
    button.addEventListener("click", () => {
      if (!chatOverlay?.classList.contains("active")) {
        chatTrigger = openChat;
        setChatOpen(true);
      }
      sendChatMessage(button.dataset.prompt || "");
    });
  });
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && chatOverlay?.classList.contains("active")) setChatOpen(false);
    if (event.key === "Escape" && nav?.classList.contains("is-open")) {
      setMenu(false);
      menuButton?.focus();
    }
  });
});
