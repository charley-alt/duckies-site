// Web3Forms access key — public by design (an alias for the receiving inbox).
// Receiving inbox: duckiespreschool@gmail.com
const WEB3FORMS_KEY = "YOUR_ACCESS_KEY_HERE";

document.querySelectorAll("form[data-web3forms]").forEach((form) => {
  const status = form.querySelector(".form-status");
  const button = form.querySelector('[type="submit"]');
  const buttonText = button ? button.textContent : "";

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    if (!form.checkValidity()) { form.reportValidity(); return; }

    // Preview mode: the key hasn't been added yet, so explain kindly instead of failing
    if (WEB3FORMS_KEY === "YOUR_ACCESS_KEY_HERE") {
      if (status) {
        status.classList.add("is-preview");
        status.textContent = "Thanks! This form will be switched on when the new site goes live. For now, please call us on 07534 347346 or email duckiespreschool@gmail.com.";
      }
      return;
    }

    const data = new FormData(form);
    data.set("access_key", WEB3FORMS_KEY);
    data.delete("redirect"); // JS path shows an inline message instead

    if (button) { button.disabled = true; button.textContent = "Sending…"; }
    if (status) status.textContent = "";
    form.classList.remove("is-sent");

    try {
      const res = await fetch("https://api.web3forms.com/submit", {
        method: "POST",
        headers: { "Content-Type": "application/json", Accept: "application/json" },
        body: JSON.stringify(Object.fromEntries(data)),
      });
      const json = await res.json();
      if (res.ok && json.success) {
        form.reset();
        form.classList.add("is-sent");
        if (status) status.textContent = "Thank you! Your request is on its way and we'll be in touch soon to arrange your visit.";
      } else {
        throw new Error(json.message || "Submission failed");
      }
    } catch (err) {
      if (status) status.textContent = "Sorry, something went wrong. Please try again, call us on 07534 347346 or email duckiespreschool@gmail.com.";
      console.error("Web3Forms:", err);
    } finally {
      if (button) { button.disabled = false; button.textContent = buttonText; }
    }
  });
});
