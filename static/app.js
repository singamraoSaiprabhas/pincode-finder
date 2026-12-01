const form = document.getElementById("lookupForm");
const pinInput = document.getElementById("pinInput");
const searchBtn = document.getElementById("searchBtn");
const statusMsg = document.getElementById("statusMsg");
const resultPanel = document.getElementById("resultPanel");

const resPin = document.getElementById("resPin");
const resPinBadge = document.getElementById("resPinBadge");
const resRegion = document.getElementById("resRegion");
const resCity = document.getElementById("resCity");
const resState = document.getElementById("resState");

const PIN_REGEX = /^[1-9][0-9]{5}$/;

function showError(message) {
  resultPanel.hidden = true;
  statusMsg.textContent = message;
  statusMsg.classList.add("visible");
}

function clearError() {
  statusMsg.textContent = "";
  statusMsg.classList.remove("visible");
}

async function performLookup(pin) {
  clearError();

  if (!PIN_REGEX.test(pin)) {
    showError("Enter a valid 6-digit Indian PIN code (cannot start with 0).");
    return;
  }

  searchBtn.disabled = true;
  searchBtn.textContent = "Searching...";

  try {
    const response = await fetch(`/api/pincode/${encodeURIComponent(pin)}`, {
      headers: { Accept: "application/json" },
    });
    const data = await response.json();

    if (!response.ok) {
      showError(data.error || "Lookup failed.");
      return;
    }

    // Use textContent strictly to prevent DOM XSS
    resPin.textContent = data.pincode;
    resPinBadge.textContent = data.pincode;
    resRegion.textContent = data.region;
    resCity.textContent = data.city;
    resState.textContent = data.state;
    resultPanel.hidden = false;
  } catch {
    showError("Unable to reach the server. Please try again.");
  } finally {
    searchBtn.disabled = false;
    searchBtn.textContent = "SEARCH";
  }
}

// Keep input restricted to digits as the user types
pinInput.addEventListener("input", () => {
  pinInput.value = pinInput.value.replace(/\D/g, "").slice(0, 6);
});

form.addEventListener("submit", (event) => {
  event.preventDefault();
  performLookup(pinInput.value.trim());
});

document.querySelectorAll(".sample-chip").forEach((chip) => {
  chip.addEventListener("click", () => {
    const pin = chip.dataset.pin;
    pinInput.value = pin;
    performLookup(pin);
  });
});