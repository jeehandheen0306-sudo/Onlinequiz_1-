(() => {
  const questionList = document.getElementById("question-list");
  const addButton = document.getElementById("add-question");
  const countLabel = document.getElementById("question-count");

  if (!questionList || !addButton || !countLabel) {
    return;
  }

  function makeElement(tagName, className, text) {
    const element = document.createElement(tagName);

    if (className) {
      element.className = className;
    }

    if (text !== undefined) {
      element.textContent = text;
    }

    return element;
  }

  function makeOption(questionIndex, optionIndex) {
    const letter = String.fromCharCode(65 + optionIndex);
    const label = makeElement("label", "option-edit");
    const heading = makeElement("span", "", `OPTION ${letter}`);
    const textInput = makeElement("input");
    const correctPick = makeElement("span", "correct-pick");
    const radio = makeElement("input");

    textInput.name = `option_${questionIndex}_${optionIndex}`;
    textInput.placeholder = "Write an answer";
    textInput.required = true;

    radio.type = "radio";
    radio.name = `correct_${questionIndex}`;
    radio.value = String(optionIndex);
    radio.required = true;
    radio.checked = optionIndex === 0;

    correctPick.append(radio, document.createTextNode(" Correct"));
    label.append(heading, textInput, correctPick);

    return label;
  }

  function makeQuestionCard(questionIndex) {
    const card = makeElement("section", "panel question-edit-card");
    const heading = makeElement("div", "question-edit-head");
    const number = makeElement(
      "span",
      "question-number",
      String(questionIndex + 1).padStart(2, "0"),
    );
    const title = makeElement("strong", "", `Question ${questionIndex + 1}`);
    const removeButton = makeElement("button", "remove-question", "Remove");
    const questionLabel = makeElement("label");
    const questionLabelText = document.createTextNode("Question text");
    const questionInput = makeElement("textarea");
    const optionGrid = makeElement("div", "option-edit-grid");
    const marksLabel = makeElement("label", "marks-input");
    const marksLabelText = document.createTextNode("Marks");
    const marksInput = makeElement("input");

    removeButton.type = "button";
    removeButton.setAttribute("aria-label", "Remove question");

    questionInput.name = "question_text[]";
    questionInput.rows = 2;
    questionInput.placeholder = "What would you like learners to think about?";
    questionInput.required = true;

    for (let optionIndex = 0; optionIndex < 4; optionIndex += 1) {
      optionGrid.append(makeOption(questionIndex, optionIndex));
    }

    marksInput.type = "number";
    marksInput.name = `marks_${questionIndex}`;
    marksInput.value = "1";
    marksInput.min = "1";
    marksInput.max = "100";
    marksInput.required = true;

    heading.append(number, title, removeButton);
    questionLabel.append(questionLabelText, questionInput);
    marksLabel.append(marksLabelText, marksInput);
    card.append(heading, questionLabel, optionGrid, marksLabel);

    removeButton.addEventListener("click", () => {
      if (questionList.children.length > 1) {
        card.remove();
        renumberQuestions();
        updateCount();
      }
    });

    return card;
  }

  function addQuestion() {
    const questionIndex = questionList.children.length;
    questionList.append(makeQuestionCard(questionIndex));
    updateCount();
  }

  function updateCount() {
    const count = questionList.children.length;
    countLabel.textContent = `${count} QUESTION${count === 1 ? "" : "S"}`;
  }

  function renumberQuestions() {
    [...questionList.children].forEach((card, questionIndex) => {
      const title = card.querySelector(".question-edit-head > strong");
      const number = card.querySelector(".question-number");
      title.textContent = `Question ${questionIndex + 1}`;
      number.textContent = String(questionIndex + 1).padStart(2, "0");

      card.querySelectorAll(".option-edit").forEach((option, optionIndex) => {
        const textInput = option.querySelector('input:not([type="radio"])');
        const radio = option.querySelector('input[type="radio"]');
        textInput.name = `option_${questionIndex}_${optionIndex}`;
        radio.name = `correct_${questionIndex}`;
      });

      const marksInput = card.querySelector('input[name^="marks_"]');
      marksInput.name = `marks_${questionIndex}`;
    });
  }

  addButton.addEventListener("click", addQuestion);
  addQuestion();
})();
