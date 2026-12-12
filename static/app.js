// Browser interactions: wishlist, menus, search suggestions, finder, and compare.
// It loads on every page; each feature checks for its own controls before running.
const toast = document.querySelector(".toast-message");
let toastTimer;

// Save or remove a laptop without leaving the current filtered results.
document.querySelectorAll("[data-wishlist-form]").forEach((form) => {
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const buttons = [...document.querySelectorAll(`[data-wishlist-button][data-laptop-id="${CSS.escape(form.querySelector('[data-wishlist-button]').dataset.laptopId)}"]`)];
    const submitButton = form.querySelector("[data-wishlist-button]");
    submitButton.disabled = true;
    try {
      const response = await fetch(form.action, {
        method: "POST",
        body: new FormData(form),
        headers: { "X-Requested-With": "XMLHttpRequest" },
      });
      if (!response.ok) throw new Error("Wishlist update failed");
      const result = await response.json();
      buttons.forEach((button) => {
        const saved = button.closest("form").querySelector("[data-wishlist-action]");
        if (saved) saved.value = result.saved ? "remove" : "add";
        button.setAttribute("aria-pressed", String(result.saved));
        button.classList.toggle("is-saved", result.saved);
        button.textContent = result.saved ? "♥ Saved" : "♡ Wishlist";
        button.disabled = false;
      });
      const count = document.querySelector("#wishlist-count");
      if (count) count.textContent = String(result.count);
      if (!result.saved && document.querySelector("#wishlist-page")) {
        form.closest(".product-card")?.remove();
        const grid = document.querySelector("#wishlist-page .product-grid");
        if (grid && !grid.querySelector(".product-card")) {
          const empty = document.createElement("div");
          empty.className = "empty";
          empty.textContent = document.querySelector("#wishlist-page").dataset.emptyMessage;
          grid.replaceWith(empty);
        }
      }
    } catch {
      form.submit();
    }
  });
});

// Open login and sign-up forms in a shared account dialog.
const authModal = document.querySelector("#auth-modal");
const authOpenButtons = [...document.querySelectorAll("[data-auth-modal-open]")];
if (authModal && authOpenButtons.length) {
  const content = authModal.querySelector(".auth-modal-content");
  const tabs = [...authModal.querySelectorAll("[data-auth-tab]")];
  let lastFocused = null;
  let authRequest = 0;
  let activeAuthButton = authOpenButtons[0];

  // Turn the server's form HTML into a small, ready-to-use modal form.
  function renderAuthForm(html, tabName, url) {
    const parsed = new DOMParser().parseFromString(html, "text/html");
    const formCard = parsed.querySelector(".form-card");
    if (!formCard) throw new Error(`${tabName} form unavailable`);

    content.replaceChildren(...formCard.childNodes);
    content.querySelectorAll(".form-card").forEach((card) => card.replaceWith(...card.childNodes));
    content.querySelectorAll(".errorlist").forEach((list) => {
      list.setAttribute("role", "alert");
      list.setAttribute("aria-live", "polite");
      if (list.textContent.includes("Please enter a correct username and password")) {
        const item = document.createElement("li");
        item.textContent = "Username or password is incorrect. Check your details and try again.";
        list.replaceChildren(item);
      }
    });
    content.querySelectorAll("form").forEach((form) => form.setAttribute("action", url));
    content.querySelectorAll("input").forEach((input) => {
      input.classList.add("auth-modal-input");
      if (input.type === "text" && input.name === "username") input.placeholder = "Username";
      if (input.type === "email") input.placeholder = "Email Address";
      if (input.name === "full_name") input.placeholder = "Full Name";
      if (input.name === "mobile_number") input.placeholder = "Mobile Number (optional)";
      if (input.type === "password") input.placeholder = input.name === "password1" ? "Create Password" : input.name === "password2" ? "Confirm Password" : "Password";
    });
    content.querySelectorAll("label, .helptext").forEach((item) => {
      if (item.classList.contains("helptext")) item.hidden = true;
      else if (item.closest(".field")) item.classList.add("auth-modal-label");
    });
  }

  // Load only the chosen login or sign-up form into the modal.
  function setAuthTab(tabName) {
    tabs.forEach((tab) => tab.setAttribute("aria-selected", String(tab.dataset.authTab === tabName)));
    content.innerHTML = '<div class="auth-modal-loading">Loading...</div>';
    const requestId = ++authRequest;
    const url = tabName === "signup"
      ? activeAuthButton.dataset.signupUrl
      : activeAuthButton.dataset.loginUrl;

    fetch(url, { headers: { "X-Requested-With": "XMLHttpRequest" } })
      .then((response) => {
        if (!response.ok) throw new Error(`Could not load ${tabName} form`);
        return response.text();
      })
      .then((html) => {
        if (requestId !== authRequest) return;
        renderAuthForm(html, tabName, url);
      })
      .catch((error) => {
        if (requestId !== authRequest) return;
        console.error(error);
        content.innerHTML = '<p class="auth-modal-error">Could not load the form. Please try again.</p>';
      });
  }

  // Open the modal and remember the button to return focus to when it closes.
  function openAuthModal(event) {
    activeAuthButton = event.currentTarget;
    lastFocused = document.activeElement;
    authModal.hidden = false;
    document.body.classList.add("auth-modal-open");
    setAuthTab("login");
    requestAnimationFrame(() => authModal.querySelector(".auth-modal-close").focus());
  }

  // Close the modal and cancel any form request that is still loading.
  function closeAuthModal() {
    authModal.hidden = true;
    document.body.classList.remove("auth-modal-open");
    authRequest += 1;
    if (lastFocused) lastFocused.focus();
  }

  authOpenButtons.forEach((button) => button.addEventListener("click", openAuthModal));
  authModal.querySelectorAll("[data-auth-modal-close]").forEach((control) => control.addEventListener("click", closeAuthModal));
  tabs.forEach((tab) => tab.addEventListener("click", () => setAuthTab(tab.dataset.authTab)));
  // Switch tabs when someone clicks the alternate login/sign-up link in a form.
  content.addEventListener("click", (event) => {
    const link = event.target.closest(".form-note a");
    if (!link) return;
    event.preventDefault();
    const tabName = new URL(link.href).pathname.endsWith("/signup/") ? "signup" : "login";
    setAuthTab(tabName);
  });
  // Submit forms in the modal so validation errors stay inside the popup.
  content.addEventListener("submit", async (event) => {
    const form = event.target.closest("form");
    if (!form) return;
    event.preventDefault();
    const submitButton = event.submitter;
    if (submitButton) submitButton.disabled = true;
    const requestId = ++authRequest;
    const tabName = tabs.find((tab) => tab.getAttribute("aria-selected") === "true")?.dataset.authTab || "login";
    const url = form.action;
    try {
      const response = await fetch(url, {
        method: "POST",
        body: new FormData(form),
        headers: { "X-Requested-With": "XMLHttpRequest" },
      });
      if (response.redirected) {
        window.location.assign(response.url);
        return;
      }
      if (!response.ok) throw new Error(`Could not submit ${tabName} form`);
      const html = await response.text();
      if (requestId === authRequest) renderAuthForm(html, tabName, url);
    } catch (error) {
      if (requestId === authRequest) {
        console.error(error);
        const message = document.createElement("p");
        message.className = "auth-modal-error";
        message.textContent = "Could not submit the form. Please try again.";
        content.prepend(message);
      }
    } finally {
      if (submitButton && submitButton.isConnected) submitButton.disabled = false;
    }
  });
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && !authModal.hidden) closeAuthModal();
  });

  const params = new URLSearchParams(window.location.search);
  const autoOpenTab = params.get("auth");
  // Direct visits to login/signup return home with this query to open the modal.
  if (["login", "signup"].includes(autoOpenTab)) {
    const opener = authOpenButtons[0];
    const next = params.get("next");
    if (next) {
      for (const key of ["loginUrl", "signupUrl"]) {
        const url = new URL(opener.dataset[key], window.location.origin);
        url.searchParams.set("next", next);
        opener.dataset[key] = url.href;
      }
    }
    openAuthModal({ currentTarget: opener });
    if (autoOpenTab === "signup") setAuthTab("signup");
  }
}

const repairIssueSelect = document.querySelector("#repair-issue");
const customIssueWrap = document.querySelector("#custom-issue-wrap");
const customIssueInput = document.querySelector("#custom-issue");
if (repairIssueSelect && customIssueWrap && customIssueInput) {
  // Keep details visible, and require them only for "Something else".
  function syncCustomIssueField() {
    const requireCustomIssue = repairIssueSelect.value === "other";
    customIssueWrap.hidden = false;
    customIssueInput.required = requireCustomIssue;
  }
  repairIssueSelect.addEventListener("change", syncCustomIssueField);
  syncCustomIssueField();
}

// Show a short message at the bottom of the page, then hide it after a moment.
function showToast(message) {
  // Show a short status message, then remove it automatically.
  if (!toast) return;
  toast.textContent = message;
  toast.classList.add("is-visible");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toast.classList.remove("is-visible"), 2500);
}

// Small-screen menu: tap to open or close.
const siteHeader = document.querySelector(".site-header");
const menuToggle = document.querySelector(".menu-toggle");
if (siteHeader && menuToggle) {
  menuToggle.addEventListener("click", () => {
    const isOpen = siteHeader.classList.toggle("nav-open");
    menuToggle.setAttribute("aria-expanded", String(isOpen));
  });
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && siteHeader.classList.contains("nav-open")) {
      siteHeader.classList.remove("nav-open");
      menuToggle.setAttribute("aria-expanded", "false");
      menuToggle.focus();
    }
  });
  document.addEventListener("click", (event) => {
    if (!siteHeader.contains(event.target) && siteHeader.classList.contains("nav-open")) {
      siteHeader.classList.remove("nav-open");
      menuToggle.setAttribute("aria-expanded", "false");
    }
  });
}

// Offer matching laptops while keeping Enter as a normal catalog search.
const searchForm = document.querySelector(".header-search");
if (searchForm) {
  const searchInput = searchForm.querySelector('input[type="search"]');
  const searchSuggestions = searchForm.querySelector(".search-suggestions");
  let searchTimer;
  let searchRequest = 0;
  let activeSuggestion = -1;

  function closeSearchSuggestions() {
    // Hide suggestions and invalidate any response that is still on the way.
    clearTimeout(searchTimer);
    searchRequest += 1;
    activeSuggestion = -1;
    searchSuggestions.hidden = true;
    searchInput.setAttribute("aria-expanded", "false");
    searchInput.removeAttribute("aria-activedescendant");
  }

  function showSearchMessage(message) {
    // Use one accessible result row for empty and unavailable search results.
    const option = document.createElement("div");
    option.className = "search-empty";
    option.setAttribute("role", "option");
    option.setAttribute("aria-disabled", "true");
    option.textContent = message;
    searchSuggestions.replaceChildren(option);
    searchSuggestions.hidden = false;
    searchInput.setAttribute("aria-expanded", "true");
    activeSuggestion = -1;
  }

  function renderSearchSuggestions(results) {
    // Make each safe text-only result a link to its laptop page.
    if (!results.length) {
      showSearchMessage("No matching laptops");
      return;
    }

    searchSuggestions.replaceChildren();
    results.forEach((result, index) => {
      const option = document.createElement("a");
      option.className = "search-suggestion";
      option.id = `header-search-option-${index}`;
      option.href = result.url;
      option.setAttribute("role", "option");
      option.setAttribute("aria-selected", "false");

      const name = document.createElement("strong");
      name.textContent = result.name;
      const details = document.createElement("span");
      details.textContent = `${result.brand} · ₹${Number(result.price).toLocaleString("en-IN")}`;
      option.append(name, details);
      searchSuggestions.append(option);
    });
    searchSuggestions.hidden = false;
    searchInput.setAttribute("aria-expanded", "true");
    activeSuggestion = -1;
  }

  function requestSearchSuggestions() {
    // Wait until two letters are typed, then fetch matching catalog entries.
    clearTimeout(searchTimer);
    const query = searchInput.value.trim();
    if (query.length < 2) {
      closeSearchSuggestions();
      return;
    }

    const requestId = ++searchRequest;
    searchTimer = setTimeout(async () => {
      const url = new URL(searchForm.dataset.suggestUrl, window.location.origin);
      url.searchParams.set("q", query);
      try {
        const response = await fetch(url);
        if (!response.ok) throw new Error(`Suggestion request failed: ${response.status}`);
        const data = await response.json();
        if (requestId !== searchRequest) return;
        renderSearchSuggestions(data.results);
      } catch (error) {
        if (requestId !== searchRequest) return;
        console.error("Could not load laptop search suggestions.", error);
        showSearchMessage("Suggestions unavailable. Press Enter to search.");
      }
    }, 180);
  }

  function setActiveSuggestion(index) {
    // Keep keyboard selection within the list, wrapping at either end.
    const options = [...searchSuggestions.querySelectorAll(".search-suggestion")];
    if (!options.length) return;
    activeSuggestion = (index + options.length) % options.length;
    options.forEach((option, optionIndex) => {
      const isActive = optionIndex === activeSuggestion;
      option.setAttribute("aria-selected", String(isActive));
      option.classList.toggle("is-active", isActive);
    });
    searchInput.setAttribute("aria-activedescendant", options[activeSuggestion].id);
  }

  searchInput.addEventListener("input", requestSearchSuggestions);
  searchInput.addEventListener("focus", () => {
    if (searchInput.value.trim().length >= 2) requestSearchSuggestions();
  });
  searchInput.addEventListener("keydown", (event) => {
    const options = searchSuggestions.querySelectorAll(".search-suggestion");
    if (event.key === "Escape") {
      closeSearchSuggestions();
    } else if (event.key === "ArrowDown" && options.length) {
      event.preventDefault();
      setActiveSuggestion(activeSuggestion + 1);
    } else if (event.key === "ArrowUp" && options.length) {
      event.preventDefault();
      setActiveSuggestion(activeSuggestion < 0 ? options.length - 1 : activeSuggestion - 1);
    } else if (event.key === "Enter" && activeSuggestion >= 0 && options[activeSuggestion]) {
      event.preventDefault();
      window.location.assign(options[activeSuggestion].href);
    }
  });
  document.addEventListener("click", (event) => {
    if (!searchForm.contains(event.target)) closeSearchSuggestions();
  });
}

// Ask only the questions that match the visitor's familiarity level.
const finderForm = document.querySelector("#finder-form");
if (finderForm) {
  const levelRadios = [...finderForm.querySelectorAll('input[name="level"]')];
  // Hide questions not meant for this visitor and disable their form fields.
  function updateLevelFields() {
    const level = levelRadios.find((radio) => radio.checked)?.value || "beginner";
    finderForm.querySelectorAll(".level-option").forEach((field) => {
      const visibleFor = (field.dataset.level || "").split(/\s+/);
      const visible = visibleFor.includes(level);
      field.hidden = !visible;
      field.querySelectorAll("input, select").forEach((control) => {
        control.disabled = !visible;
      });
    });
  }
  levelRadios.forEach((radio) => radio.addEventListener("change", updateLevelFields));
  updateLevelFields();
}

// Budget shortcuts fill the finder field, but users can still type any amount.
const budgetInput = document.querySelector('input[name="budget"]');
// Clicking a budget chip copies its value into the normal number input.
document.querySelectorAll("[data-budget]").forEach((chip) => {
  chip.addEventListener("click", () => {
    if (!budgetInput) return;
    budgetInput.value = chip.dataset.budget;
    document.querySelectorAll("[data-budget]").forEach((other) => other.classList.remove("is-active"));
    chip.classList.add("is-active");
    budgetInput.focus();
  });
});
if (budgetInput) {
  budgetInput.addEventListener("input", () => {
    document.querySelectorAll("[data-budget]").forEach((chip) => {
      chip.classList.toggle(
        "is-active",
        chip.dataset.budget === budgetInput.value,
      );
    });
  });
}

// Keep the comparison action clear and prevent accidentally selecting four.
const compareChecks = [...document.querySelectorAll(".compare-check")];
const compareTray = document.querySelector("#compare-tray");
const compareTrayItems = document.querySelector("#compare-tray-items");
const compareTrayCount = document.querySelector("#compare-tray-count");
const compareTrayHint = document.querySelector("#compare-tray-hint");
const compareButton = document.querySelector("#compare-tray-submit");
const compareTrayContent = document.querySelector("#compare-tray-content");
const compareTrayCollapse = document.querySelector(".compare-tray-collapse");

function renderCompareTray(selected) {
  // Rebuild the tray from the current selection so removed items disappear.
  if (!compareTrayItems) return;
  compareTrayItems.replaceChildren();
  for (let index = 0; index < 3; index += 1) {
    const laptop = selected[index];
    if (!laptop) {
      const emptySlot = document.createElement("div");
      emptySlot.className = "compare-tray-slot-empty";
      const addIcon = document.createElement("span");
      addIcon.setAttribute("aria-hidden", "true");
      addIcon.textContent = "+";
      const hint = document.createElement("small");
      hint.textContent = "Add from results";
      emptySlot.append(addIcon, hint);
      compareTrayItems.append(emptySlot);
      continue;
    }

    const card = document.createElement("article");
    card.className = "compare-tray-card";
    const remove = document.createElement("button");
    remove.type = "button";
    remove.className = "compare-tray-remove";
    remove.dataset.removeCompare = laptop.id;
    remove.setAttribute("aria-label", `Remove ${laptop.name}`);
    remove.textContent = "×";
    const brand = document.createElement("span");
    brand.className = "compare-tray-brand";
    brand.textContent = laptop.brand;
    const name = document.createElement("strong");
    name.textContent = laptop.name;
    const price = document.createElement("span");
    price.className = "compare-tray-price";
    price.textContent = `₹${Number(laptop.price).toLocaleString("en-IN")}`;
    card.append(remove, brand, name, price);
    compareTrayItems.append(card);
  }
}

// Keep the tray in sync and allow at most three laptops at a time.
function updateCompareButton() {
  // Read checked laptops, refresh the tray, and disable invalid selections.
  const selected = compareChecks.filter((box) => box.checked).map((box) => ({
    id: box.value,
    name: box.dataset.laptopName || "Laptop",
    brand: box.dataset.laptopBrand || "",
    price: box.dataset.laptopPrice || "0",
  }));
  const count = selected.length;
  if (compareTray) compareTray.hidden = count === 0;
  document.body.classList.toggle("compare-tray-open", count > 0);
  if (compareTrayCount) compareTrayCount.textContent = String(count);
  if (compareTrayHint) compareTrayHint.textContent = count < 2
    ? "Choose one more laptop to compare."
    : `${count} laptops selected. You can compare up to 3.`;
  if (compareButton) compareButton.disabled = count < 2 || count > 3;
  renderCompareTray(selected);
}
compareChecks.forEach((box) =>
  box.addEventListener("change", () => {
    const selected = compareChecks.filter((item) => item.checked);
    if (selected.length > 3) {
      box.checked = false;
      showToast("You can compare up to 3 laptops at a time.");
    }
    updateCompareButton();
    if (box.checked && compareTray) {
      const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      compareTray.scrollIntoView({ behavior: reduceMotion ? "auto" : "smooth", block: "end" });
    }
  }),
);
updateCompareButton();
if (compareButton) compareButton.addEventListener("click", () => {
  // Send checked laptop IDs to the comparison page in the URL.
  const ids = compareChecks.filter((box) => box.checked).map((box) => box.value);
  if (ids.length >= 2 && ids.length <= 3) window.location.href = `/compare/?ids=${ids.join(",")}`;
});
if (compareTray) {
  compareTray.addEventListener("click", (event) => {
    const removeButton = event.target.closest("[data-remove-compare]");
    if (removeButton) {
      const checkbox = compareChecks.find((box) => box.value === removeButton.dataset.removeCompare);
      if (checkbox) checkbox.checked = false;
      updateCompareButton();
    }
    if (event.target.closest("#compare-tray-clear")) {
      compareChecks.forEach((box) => { box.checked = false; });
      updateCompareButton();
    }
    if (event.target.closest(".compare-tray-collapse")) {
      const isExpanded = compareTrayCollapse.getAttribute("aria-expanded") === "true";
      compareTrayContent.hidden = isExpanded;
      compareTrayCollapse.setAttribute("aria-expanded", String(!isExpanded));
      compareTrayCollapse.setAttribute("aria-label", isExpanded ? "Expand comparison tray" : "Collapse comparison tray");
      compareTrayCollapse.textContent = isExpanded ? "+" : "−";
    }
  });
}

// Searchable, three-slot picker for the Compare page.
const compareBoard = document.querySelector("#compare-picker-board");
if (compareBoard) {
  // Keep only the chosen laptops in page HTML; search the rest on demand.
  const catalogOptions = [...compareBoard.querySelectorAll("#compare-laptop-catalog option")].map((option) => ({
    id: option.dataset.laptopId, name: option.value, brand: option.dataset.brand,
    price: option.dataset.price,
  }));
  const suggestUrl = compareBoard.dataset.suggestUrl;
  const slots = [...compareBoard.querySelectorAll("[data-compare-slot]")];
  const compareNow = document.querySelector("#compare-now-button");
  const useCase = document.querySelector("#compare-work");
  const preview = document.querySelector("#compare-selection-preview");

  // Return the IDs currently chosen in all picker boxes.
  function chosenIds() {
    // Return only the selected IDs from the three comparison slots.
    return slots.map((slot) => slot.dataset.selectedId).filter(Boolean);
  }
  function updatePicker() {
    // Refresh the comparison button, clear controls, and selected-item preview.
    const chosen = chosenIds();
    if (compareNow) compareNow.disabled = chosen.length < 2;
    slots.forEach((slot) => {
      const clear = slot.querySelector(".compare-slot-clear");
      if (clear) clear.hidden = !slot.dataset.selectedId;
    });
    // Refresh the small summary cards below the picker boxes.
    if (!preview) return;
    preview.replaceChildren();
    chosen.forEach((id) => {
      const item = catalogOptions.find((laptop) => laptop.id === id);
      if (!item) return;
      const card = document.createElement("div");
      card.className = "compare-preview-card";
      const name = document.createElement("strong");
      name.textContent = item.name;
      const price = document.createElement("span");
      price.textContent = `${item.brand} · ₹${Number(item.price).toLocaleString("en-IN")}`;
      card.append(name, price);
      preview.append(card);
    });
  }

  slots.forEach((slot) => {
    const input = slot.querySelector("[data-compare-search]");
    const suggestions = slot.querySelector(".compare-suggestions");
    const clear = slot.querySelector(".compare-slot-clear");
    let suggestionController;
    async function showSuggestions(query) {
      const term = query.trim();
      if (term.length < 2) {
        suggestionController?.abort();
        suggestions.replaceChildren();
        suggestions.hidden = true;
        return;
      }
      suggestionController?.abort();
      suggestionController = new AbortController();
      const controller = suggestionController;
      const params = new URLSearchParams({ q: term });
      let matches;
      try {
        const response = await fetch(`${suggestUrl}?${params}`, { signal: controller.signal });
        if (!response.ok) throw new Error("Suggestion request failed");
        matches = (await response.json()).results;
      } catch (error) {
        if (error.name === "AbortError") return;
        suggestions.replaceChildren();
        suggestions.hidden = true;
        return;
      }
      if (controller !== suggestionController) return;
      const taken = chosenIds().filter((id) => id !== slot.dataset.selectedId);
      matches = matches.filter((item) => !taken.includes(String(item.id)));
      matches.forEach((item) => {
        item.id = String(item.id);
        if (!catalogOptions.some((saved) => saved.id === item.id)) catalogOptions.push(item);
      });
      suggestions.replaceChildren();
      matches.forEach((item) => {
        const button = document.createElement("button");
        button.type = "button";
        button.className = "compare-suggestion";
        const title = document.createElement("strong");
        title.textContent = item.name;
        const meta = document.createElement("small");
        meta.textContent = `${item.brand} · ₹${Number(item.price).toLocaleString("en-IN")}`;
        button.append(title, meta);
        button.addEventListener("click", () => {
          slot.dataset.selectedId = item.id;
          input.value = item.name;
          suggestions.hidden = true;
          updatePicker();
        });
        suggestions.append(button);
      });
      suggestions.hidden = matches.length === 0;
    }
    input.addEventListener("focus", () => showSuggestions(input.value));
    input.addEventListener("input", () => {
      slot.dataset.selectedId = "";
      showSuggestions(input.value);
      updatePicker();
    });
    input.addEventListener("keydown", (event) => {
      if (event.key === "Escape") suggestions.hidden = true;
    });
    clear.addEventListener("click", () => {
      slot.dataset.selectedId = "";
      input.value = "";
      showSuggestions("");
      updatePicker();
      input.focus();
    });
  });

  // Restore laptop IDs supplied by a link from another page.
  const initialIds = (compareBoard.dataset.selectedIds || "").split(",").filter(Boolean);
  initialIds.slice(0, slots.length).forEach((id, index) => {
    const item = catalogOptions.find((laptop) => laptop.id === id);
    if (item) {
      slots[index].dataset.selectedId = item.id;
      slots[index].querySelector("[data-compare-search]").value = item.name;
    }
  });
  updatePicker();
  if (compareNow) compareNow.addEventListener("click", () => {
    const ids = chosenIds();
    if (ids.length < 2 || ids.length > 3) return;
    const params = new URLSearchParams({ ids: ids.join(","), work: useCase.value });
    window.location.href = `/compare/?${params.toString()}`;
  });
  document.addEventListener("click", (event) => {
    // Close suggestion lists when the visitor clicks outside the comparison form.
    if (!compareBoard.contains(event.target)) {
      slots.forEach((slot) => {
        slot.querySelector(".compare-suggestions").hidden = true;
      });
    }
  });
}


// After the Finder or Repair form is sent, jump straight to the answer.
const answerBox = document.querySelector("#results .finder-results, #steps .section");
if (answerBox) {
  const prefersReducedMotion = window.matchMedia(
    "(prefers-reduced-motion: reduce)",
  ).matches;
  answerBox.scrollIntoView({
    behavior: prefersReducedMotion ? "auto" : "smooth",
    block: "start",
  });
}

// Shared premium motion: reveal sections, add pointer depth, and draw a light particle field.
const prefersReducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

if (!prefersReducedMotion) {
  const revealTargets = [
    ...document.querySelectorAll(".hero, .trust-row, .section, .team-section, .page-title, .form-card, .detail-layout"),
  ];
  revealTargets.forEach((element) => element.classList.add("reveal-ready"));

  if ("IntersectionObserver" in window) {
    const revealObserver = new IntersectionObserver((entries, observer) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        entry.target.classList.add("is-visible");
        observer.unobserve(entry.target);
      });
    }, { threshold: 0.12 });
    revealTargets.forEach((element) => revealObserver.observe(element));
  } else {
    revealTargets.forEach((element) => element.classList.add("is-visible"));
  }

  const depthTargets = document.querySelectorAll(
    ".tile, .person-card, .laptop-card, .used-card, .retailer-card, .compare-card",
  );
  depthTargets.forEach((element) => {
    element.addEventListener("pointermove", (event) => {
      if (event.pointerType === "touch") return;
      const rect = element.getBoundingClientRect();
      const x = (event.clientX - rect.left) / rect.width - 0.5;
      const y = (event.clientY - rect.top) / rect.height - 0.5;
      element.style.transform =
        `perspective(900px) translateY(-7px) rotateX(${(-y * 5).toFixed(2)}deg) rotateY(${(x * 7).toFixed(2)}deg)`;
    });
    element.addEventListener("pointerleave", () => {
      element.style.transform = "";
    });
  });

  const canvas = document.createElement("canvas");
  canvas.className = "particle-canvas";
  canvas.setAttribute("aria-hidden", "true");
  Object.assign(canvas.style, {
    position: "fixed",
    inset: "0",
    zIndex: "-1",
    pointerEvents: "none",
    opacity: "0.5",
  });
  document.body.style.isolation = "isolate";
  document.body.prepend(canvas);
  const context = canvas.getContext("2d");

  let width = 0;
  let height = 0;
  let particles = [];
  let frameId = 0;
  let pointerX = -1000;
  let pointerY = -1000;

  function resizeParticles() {
    const ratio = Math.min(window.devicePixelRatio || 1, 2);
    width = window.innerWidth;
    height = window.innerHeight;
    canvas.width = Math.floor(width * ratio);
    canvas.height = Math.floor(height * ratio);
    canvas.style.width = `${width}px`;
    canvas.style.height = `${height}px`;
    context.setTransform(ratio, 0, 0, ratio, 0, 0);
    const count = width < 720 ? 24 : Math.min(58, Math.floor(width / 24));
    particles = Array.from({ length: count }, () => ({
      x: Math.random() * width,
      y: Math.random() * height,
      vx: (Math.random() - 0.5) * 0.16,
      vy: (Math.random() - 0.5) * 0.16,
      radius: Math.random() * 1.3 + 0.35,
    }));
  }

  function drawParticles() {
    context.clearRect(0, 0, width, height);
    particles.forEach((particle, index) => {
      particle.x += particle.vx;
      particle.y += particle.vy;
      if (particle.x < -10) particle.x = width + 10;
      if (particle.x > width + 10) particle.x = -10;
      if (particle.y < -10) particle.y = height + 10;
      if (particle.y > height + 10) particle.y = -10;

      const pointerDistance = Math.hypot(particle.x - pointerX, particle.y - pointerY);
      if (pointerDistance < 120) {
        particle.x += (particle.x - pointerX) * 0.006;
        particle.y += (particle.y - pointerY) * 0.006;
      }

      context.beginPath();
      context.arc(particle.x, particle.y, particle.radius, 0, Math.PI * 2);
      context.fillStyle = "rgba(154, 184, 255, 0.42)";
      context.fill();

      for (let otherIndex = index + 1; otherIndex < particles.length; otherIndex += 1) {
        const other = particles[otherIndex];
        const distance = Math.hypot(particle.x - other.x, particle.y - other.y);
        if (distance < 95) {
          context.beginPath();
          context.moveTo(particle.x, particle.y);
          context.lineTo(other.x, other.y);
          context.strokeStyle = `rgba(120, 164, 255, ${(1 - distance / 95) * 0.10})`;
          context.lineWidth = 0.6;
          context.stroke();
        }
      }
    });
    frameId = window.requestAnimationFrame(drawParticles);
  }

  window.addEventListener("resize", resizeParticles);
  window.addEventListener("pointermove", (event) => {
    pointerX = event.clientX;
    pointerY = event.clientY;
  });
  document.addEventListener("visibilitychange", () => {
    if (document.hidden) {
      window.cancelAnimationFrame(frameId);
    } else {
      frameId = window.requestAnimationFrame(drawParticles);
    }
  });

  resizeParticles();
  drawParticles();
}

// Open product photos in one shared viewer with keyboard and button navigation.
const photoLightbox = document.querySelector("#photo-lightbox");
if (photoLightbox) {
  const lightboxImage = photoLightbox.querySelector("#photo-lightbox-image");
  const lightboxCount = photoLightbox.querySelector("#photo-lightbox-count");
  const previousPhoto = photoLightbox.querySelector("[data-photo-prev]");
  const nextPhoto = photoLightbox.querySelector("[data-photo-next]");
  const closePhotoButtons = photoLightbox.querySelectorAll("[data-photo-close]");
  let photos = [];
  let photoIndex = 0;
  let returnFocus = null;

  function showPhoto(index) {
    photoIndex = (index + photos.length) % photos.length;
    lightboxImage.src = photos[photoIndex].src;
    lightboxImage.alt = photos[photoIndex].alt;
    lightboxCount.textContent = `Photo ${photoIndex + 1} of ${photos.length}`;
    previousPhoto.hidden = nextPhoto.hidden = photos.length < 2;
  }

  function closePhotoViewer() {
    photoLightbox.hidden = true;
    document.body.classList.remove("photo-view-open");
    lightboxImage.removeAttribute("src");
    returnFocus?.focus();
  }

  document.querySelectorAll("[data-photo-gallery] [data-photo-open]").forEach((button) => {
    button.addEventListener("click", () => {
      const gallery = button.closest("[data-photo-gallery]");
      photos = [...gallery.querySelectorAll("[data-photo-source]")].map((source) => ({
        src: source.dataset.src,
        alt: source.dataset.alt,
      }));
      if (!photos.length) return;
      returnFocus = button;
      showPhoto(Number(button.dataset.photoIndex) || 0);
      photoLightbox.hidden = false;
      document.body.classList.add("photo-view-open");
      photoLightbox.querySelector("[data-photo-close]").focus();
    });
  });

  closePhotoButtons.forEach((button) => button.addEventListener("click", closePhotoViewer));
  previousPhoto.addEventListener("click", () => showPhoto(photoIndex - 1));
  nextPhoto.addEventListener("click", () => showPhoto(photoIndex + 1));
  document.addEventListener("keydown", (event) => {
    if (photoLightbox.hidden) return;
    if (event.key === "Escape") closePhotoViewer();
    if (event.key === "ArrowLeft") showPhoto(photoIndex - 1);
    if (event.key === "ArrowRight") showPhoto(photoIndex + 1);
  });
}
