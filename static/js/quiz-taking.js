(() => {
  const form = document.getElementById("taking-form");

  if (!form) {
    return;
  }

  const questions = [...form.querySelectorAll(".question-card")];
  const progressFill = document.getElementById("progress-fill");
  const progressText = document.getElementById("progress-text");
  let timeExpired = false;

  function updateProgress() {
    const answeredCount = questions.filter((question) =>
      question.querySelector("input:checked"),
    ).length;

    progressText.textContent = `${answeredCount} of ${questions.length} answered`;
    progressFill.style.width = questions.length
      ? `${(answeredCount / questions.length) * 100}%`
      : "0%";
  }

  form.addEventListener("change", updateProgress);

  form.addEventListener("submit", (event) => {
    if (timeExpired) {
      return;
    }

    const unansweredQuestion = questions.find(
      (question) => !question.querySelector("input:checked"),
    );

    if (unansweredQuestion) {
      event.preventDefault();
      unansweredQuestion.scrollIntoView({ behavior: "smooth", block: "center" });
      unansweredQuestion.classList.add("needs-answer");
    }
  });

  questions.forEach((question) => {
    question.addEventListener("change", () => {
      question.classList.remove("needs-answer");
    });
  });

  updateProgress();

  const timer = document.getElementById("timer");

  if (!timer) {
    return;
  }

  let secondsRemaining = Number(timer.dataset.minutes) * 60;

  function drawTimer() {
    const minutes = String(Math.floor(secondsRemaining / 60)).padStart(2, "0");
    const seconds = String(secondsRemaining % 60).padStart(2, "0");
    timer.textContent = `${minutes}:${seconds}`;
  }

  drawTimer();

  const interval = window.setInterval(() => {
    secondsRemaining = Math.max(0, secondsRemaining - 1);
    drawTimer();

    if (secondsRemaining === 0) {
      timeExpired = true;
      window.clearInterval(interval);
      form.requestSubmit();
    }
  }, 1000);
})();
