const tabs = document.querySelectorAll(".tab");
tabs.forEach(btn => btn.addEventListener("click", () => {
  tabs.forEach(x => x.classList.remove("active"));
  btn.classList.add("active");
  document.querySelectorAll(".panel").forEach(p => p.classList.add("hidden"));
  document.getElementById(btn.dataset.panel).classList.remove("hidden");
  document.getElementById("result").classList.add("hidden");
}));

function formObject(form) {
  const data = Object.fromEntries(new FormData(form).entries());
  if (data.user_count !== undefined) data.user_count = Number(data.user_count);
  if (data.requirements !== undefined) data.requirements = data.requirements.split(",").map(x => x.trim()).filter(Boolean);
  return data;
}
function node(tag, text, cls) {
  const el = document.createElement(tag);
  if (cls) el.className = cls;
  if (text !== undefined && text !== null) el.textContent = String(text);
  return el;
}
function addList(parent, title, items) {
  if (!items || !items.length) return;
  parent.append(node("h4", title));
  const ul = node("ul");
  items.forEach(x => ul.append(node("li", typeof x === "string" ? x : JSON.stringify(x))));
  parent.append(ul);
}
function renderReport(data) {
  const root = document.getElementById("result-content");
  root.replaceChildren();
  const analysis = data.analysis || {};
  if (analysis.summary || analysis.issue_summary) {
    root.append(node("p", analysis.summary || analysis.issue_summary));
  }
  if (Array.isArray(analysis.recommendations)) {
    analysis.recommendations.forEach(item => {
      const card = node("article", null, "result-card");
      card.append(node("span", item.fit || "Recommendation", "pill"));
      card.append(node("h3", item.product_name || "Software option"));
      addList(card, "Why it may fit", item.reasons);
      addList(card, "Caveats", item.caveats);
      addList(card, "Questions for the vendor", item.questions_to_ask_vendor);
      root.append(card);
    });
  }
  if (Array.isArray(analysis.probable_causes)) {
    analysis.probable_causes.forEach(item => {
      const card = node("article", null, "result-card");
      card.append(node("h3", item.cause));
      card.append(node("span", `Confidence: ${item.confidence_low_medium_high || "not assessed"}`, "pill"));
      card.append(node("p", item.rationale));
      addList(card, "Evidence needed", item.evidence_needed);
      root.append(card);
    });
  }
  if (Array.isArray(analysis.safe_checks)) {
    analysis.safe_checks.forEach((item, i) => {
      const card = node("article", null, "result-card");
      card.append(node("h3", `${i + 1}. ${item.step}`));
      card.append(node("p", `Expected observation: ${item.expected_observation || "Not specified"}`));
      card.append(node("p", `Caution: ${item.caution || "Follow internal procedures."}`, "muted"));
      root.append(card);
    });
  }
  addList(root, "Missing information", analysis.missing_information);
  addList(root, "Information to collect", analysis.information_to_collect);
  if (analysis.escalation_group) root.append(node("p", `Suggested escalation: ${analysis.escalation_group}`));
  if (analysis.severity_suggestion) root.append(node("p", `Severity: ${analysis.severity_suggestion}`));
  root.append(node("p", analysis.disclaimer || "Preliminary AI guidance. Validate before acting.", "muted"));
  document.getElementById("result").classList.remove("hidden");
  document.getElementById("result").scrollIntoView({behavior:"smooth",block:"start"});
}
async function submitForm(form, endpoint) {
  const button = form.querySelector("button[type=submit]");
  const original = button.innerHTML;
  button.disabled = true;
  button.textContent = "Analyzing…";
  const result = document.getElementById("result");
  const content = document.getElementById("result-content");
  result.classList.remove("hidden");
  content.replaceChildren(node("p", "Reviewing your information and preparing the assessment…", "loading"));
  try {
    const response = await fetch(endpoint, {
      method: "POST", headers: {"Content-Type":"application/json"},
      body: JSON.stringify(formObject(form))
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "The request could not be processed.");
    renderReport(data);
  } catch (err) {
    content.replaceChildren(node("p", err.message, "error"));
  } finally {
    button.disabled = false;
    button.innerHTML = original;
  }
}
document.getElementById("advisor-form").addEventListener("submit", e => {
  e.preventDefault(); submitForm(e.currentTarget, "/api/advisor");
});
document.getElementById("diagnostic-form").addEventListener("submit", e => {
  e.preventDefault(); submitForm(e.currentTarget, "/api/diagnostics");
});
document.getElementById("reset").addEventListener("click", () => {
  document.getElementById("result").classList.add("hidden");
  document.querySelector(".panel:not(.hidden)").scrollIntoView({behavior:"smooth"});
});
