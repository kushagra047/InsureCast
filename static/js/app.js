const form = document.querySelector("#prediction-form");
const resultStatus = document.querySelector("#result-status");
const resultContent = document.querySelector("#result-content");
const submitButton = form.querySelector("button[type='submit']");
const buttonLabel = submitButton.querySelector(".button-label");
const fields = ["age", "bmi", "sex", "children", "smoker", "region"];
const touchedFields = new Set();

function showFieldErrors(errors = {}) {
  for (const field of fields) {
    const input = form.elements[field];
    const error = document.querySelector(`#${field}-error`);
    error.textContent = errors[field] || "";
    input.setAttribute("aria-invalid", errors[field] ? "true" : "false");
  }
}

function showMessage(status, title, description, isError = false) {
  resultStatus.textContent = status;
  resultContent.replaceChildren();
  const label = document.createElement("p");
  label.className = "result-label";
  label.textContent = title;
  const message = document.createElement("p");
  message.className = isError ? "result-message error-message" : "result-description";
  message.textContent = description;
  resultContent.append(label, message);
}

function validateClientFields(showAll = false) {
  const errors = {};
  for (const field of fields) {
    const input = form.elements[field];
    if (!input.checkValidity() && (showAll || touchedFields.has(field))) {
      errors[field] = input.validationMessage;
    }
  }
  showFieldErrors(errors);
  return form.checkValidity();
}

form.addEventListener("input", (event) => {
  touchedFields.add(event.target.name);
  validateClientFields();
});
form.addEventListener("change", (event) => {
  touchedFields.add(event.target.name);
  validateClientFields();
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (!validateClientFields(true)) {
    resultStatus.textContent = "CHECK YOUR DETAILS";
    return;
  }

  const data = Object.fromEntries(new FormData(form).entries());
  data.age = Number(data.age);
  data.bmi = Number(data.bmi);
  data.children = Number(data.children);
  submitButton.disabled = true;
  buttonLabel.textContent = "Estimating…";
  showMessage("WORKING", "Calculating your estimate", "This should only take a moment.");

  try {
    const response = await fetch("/api/predict", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
    });
    const body = await response.json();
    if (!response.ok) {
      if (body.errors) showFieldErrors(body.errors);
      throw new Error(body.error || "Please check your information and try again.");
    }

    resultStatus.textContent = "ESTIMATE READY";
    resultContent.replaceChildren();
    const label = document.createElement("p");
    label.className = "result-label";
    label.textContent = "Estimated cost";
    const amount = document.createElement("p");
    amount.className = "result-amount";
    amount.textContent = new Intl.NumberFormat("en-US", {
      style: "currency",
      currency: body.currency,
      maximumFractionDigits: 2,
    }).format(body.predicted_cost);
    const explanation = document.createElement("p");
    explanation.className = "result-description";
    explanation.textContent = "A model estimate based on the submitted details and dataset.";
    resultContent.append(label, amount, explanation);
  } catch (error) {
    showMessage("UNABLE TO ESTIMATE", "We couldn't complete the estimate", error.message, true);
  } finally {
    submitButton.disabled = false;
    buttonLabel.textContent = "Estimate my cost";
  }
});
