document.querySelectorAll("[data-password-toggle]").forEach((button) => {
  const input = document.getElementById(button.dataset.target);
  const openEye = button.querySelector("[data-eye-open]");
  const closedEye = button.querySelector("[data-eye-closed]");

  if (!input) {
    return;
  }

  button.addEventListener("click", () => {
    const showPassword = input.type === "password";
    input.type = showPassword ? "text" : "password";
    button.setAttribute("aria-pressed", String(showPassword));
    button.setAttribute(
      "aria-label",
      showPassword ? button.dataset.hideLabel : button.dataset.showLabel,
    );
    openEye.hidden = showPassword;
    closedEye.hidden = !showPassword;
  });
});
