
import time
import traceback
from datetime import datetime

import streamlit as st
from pydantic import BaseModel, Field
from google.genai import types
from google.genai.errors import ServerError

from .ai_engine import client, RULES


# ==========================================
# QUIZ CONFIGURATION
# ==========================================

MAX_QUESTIONS = 50
BATCH_SIZE = 5
MAX_RETRIES = 3


# ==========================================
# LOCAL VALIDATION MODELS
# ==========================================

class Question(BaseModel):

    question: str

    options: list[str] = Field(
        min_length=4,
        max_length=4
    )

    correct_index: int = Field(
        ge=0,
        le=3
    )

    explanation: str


class Quiz(BaseModel):

    questions: list[Question] = Field(
        min_length=1,
        max_length=MAX_QUESTIONS
    )


# ==========================================
# SIMPLIFIED GEMINI RESPONSE SCHEMA
# ==========================================

class AIQuestion(BaseModel):

    question: str
    options: list[str]
    correct_index: int
    explanation: str


class AIQuiz(BaseModel):

    questions: list[AIQuestion]


# ==========================================
# DYNAMIC AI QUIZ GENERATION
# ==========================================

def generate_quiz(
    key,
    model,
    topic,
    lang,
    num_questions=10,
    progress_callback=None
):

    if not key:
        raise ValueError(
            "AI service is not configured."
        )

    if not 1 <= num_questions <= MAX_QUESTIONS:
        raise ValueError(
            f"Question count must be between "
            f"1 and {MAX_QUESTIONS}."
        )

    gemini_client = client(key)

    all_questions = []
    seen_questions = set()

    try:

        while len(all_questions) < num_questions:

            remaining = (
                num_questions - len(all_questions)
            )

            current_batch = min(
                BATCH_SIZE,
                remaining
            )

            previous_questions = "\n".join(
                q.question for q in all_questions
            )

            prompt = f"""
Create exactly {current_batch} distinct
multiple-choice questions.

Topic: {topic}
Language: {lang}

Requirements:

- Exactly {current_batch} questions.
- Exactly 4 distinct options per question.
- Only one correct answer per question.
- correct_index must be 0, 1, 2 or 3.
- Include a concise explanation.
- Use mixed difficulty levels.
- Vary correct answer positions.
- Avoid duplicate questions.
- Use accurate academic information.
- Return structured JSON matching the schema.

Do not repeat these previous questions:

{previous_questions or "None"}
"""

            # ==================================
            # AUTOMATIC RETRY SYSTEM
            # ==================================

            for attempt in range(MAX_RETRIES):

                try:

                    response = (
                        gemini_client.models.generate_content(
                            model=model,
                            contents=prompt,
                            config=types.GenerateContentConfig(
                                system_instruction=RULES,
                                response_mime_type="application/json",
                                response_schema=AIQuiz
                            )
                        )
                    )

                    if not response.text:

                        raise ValueError(
                            "No quiz response received."
                        )

                    # Validate the response locally

                    batch = Quiz.model_validate_json(
                        response.text
                    )

                    if len(batch.questions) != current_batch:

                        raise ValueError(
                            f"Expected {current_batch} "
                            f"questions, but received "
                            f"{len(batch.questions)}."
                        )

                    # Check for duplicate questions
                    # before adding the entire batch

                    batch_seen = set()

                    for question in batch.questions:

                        normalized = " ".join(
                            question.question.casefold().split()
                        )

                        if (
                            normalized in seen_questions
                            or normalized in batch_seen
                        ):

                            raise ValueError(
                                "Duplicate question generated."
                            )

                        batch_seen.add(normalized)

                        normalized_options = {
                            option.strip().casefold()
                            for option in question.options
                        }

                        if (
                            len(normalized_options) != 4
                            or "" in normalized_options
                        ):

                            raise ValueError(
                                "Invalid or duplicate options."
                            )

                    # Add only a fully validated batch

                    all_questions.extend(
                        batch.questions
                    )

                    seen_questions.update(
                        batch_seen
                    )

                    print(
                        f"Quiz progress: "
                        f"{len(all_questions)}"
                        f"/{num_questions}"
                    )

                    if progress_callback:

                        progress_callback(
                            len(all_questions),
                            num_questions
                        )

                    break

                except (ServerError, ValueError) as e:

                    if attempt == MAX_RETRIES - 1:
                        raise

                    wait_time = 2 ** (attempt + 1)

                    print(
                        f"Quiz batch attempt "
                        f"{attempt + 1} failed: "
                        f"{type(e).__name__}"
                    )

                    print(
                        f"Retrying in "
                        f"{wait_time} seconds..."
                    )

                    time.sleep(wait_time)

            # Short delay between successful batches

            if len(all_questions) < num_questions:

                time.sleep(1)

        return Quiz(
            questions=all_questions
        )

    finally:

        gemini_client.close()


# ==========================================
# SCORE CALCULATION
# ==========================================

def score_quiz(answers, questions):

    if (
        len(answers) != len(questions)
        or None in answers
    ):

        raise ValueError(
            "Answer all questions."
        )

    return sum(
        a == q.correct_index
        for a, q in zip(answers, questions)
    )


# ==========================================
# QUIZ ARENA INTERFACE
# ==========================================

def render(run, key, model, lang):

    st.subheader("AI Quiz Arena")

    st.caption(
        "Test your knowledge with AI-generated "
        "multiple-choice questions."
    )

    # ======================================
    # SESSION STATE
    # ======================================

    defaults = {
        "quiz": None,
        "quiz_id": 0,
        "quiz_topic": "",
        "quiz_answers": None,
        "graded": None,
        "scores": []
    }

    for name, value in defaults.items():

        if name not in st.session_state:

            st.session_state[name] = value

    # ======================================
    # QUIZ CONFIGURATION
    # ======================================

    col1, col2 = st.columns([3, 1])

    with col1:

        topic = st.text_input(
            "Quiz topic",
            placeholder="Example: Machine Learning"
        )

    with col2:

        num_questions = st.number_input(
            "Number of questions",
            min_value=1,
            max_value=MAX_QUESTIONS,
            value=10,
            step=1
        )

    st.caption(
        f"Choose between 1 and "
        f"{MAX_QUESTIONS} questions."
    )

    # ======================================
    # GENERATE QUIZ
    # ======================================

    if st.button(
        f"Generate {num_questions} Questions",
        type="primary"
    ):

        if not topic.strip():

            st.warning(
                "Please enter a quiz topic."
            )

        else:

            progress_bar = st.progress(0.0)

            progress_text = st.empty()

            progress_text.info(
                "Initializing AI quiz generation..."
            )

            def update_progress(completed, total):

                progress_bar.progress(
                    completed / total
                )

                progress_text.info(
                    f"Generating questions: "
                    f"{completed}/{total} completed."
                )

            try:

                quiz = generate_quiz(
                    key=key,
                    model=model,
                    topic=topic.strip(),
                    lang=lang,
                    num_questions=int(num_questions),
                    progress_callback=update_progress
                )

                st.session_state.quiz = quiz

                st.session_state.quiz_id += 1

                st.session_state.quiz_topic = (
                    topic.strip()
                )

                st.session_state.graded = None

                st.session_state.quiz_answers = None

                progress_bar.progress(1.0)

                progress_text.empty()

                st.success(
                    f"{len(quiz.questions)} questions "
                    "generated successfully!"
                )

            except Exception as e:

                progress_bar.empty()
                progress_text.empty()

                error_details = traceback.format_exc()

                if key:

                    error_details = error_details.replace(
                        key,
                        "[REDACTED]"
                    )

                print("\nQUIZ GENERATION ERROR")
                print("Model:", model)
                print("Error type:", type(e).__name__)
                print(error_details)

                error_code = getattr(
                    e,
                    "code",
                    None
                )

                if error_code == 429:

                    st.error(
                        "Gemini API quota or rate limit "
                        "reached. Please try again later."
                    )

                elif isinstance(e, ServerError):

                    st.error(
                        "Gemini server is temporarily "
                        "unavailable after multiple retries. "
                        "Please try again later."
                    )

                elif error_code == 400:

                    st.error(
                        "Gemini rejected the quiz request. "
                        "Check the VS Code terminal."
                    )

                else:

                    st.error(
                        f"Quiz generation failed "
                        f"({type(e).__name__}). "
                        "Check the VS Code terminal."
                    )

                if st.session_state.quiz:

                    st.info(
                        "Your previous quiz is still "
                        "available below."
                    )

    # ======================================
    # DISPLAY QUIZ
    # ======================================

    if st.session_state.quiz:

        qs = st.session_state.quiz.questions

        quiz_id = st.session_state.quiz_id

        total = len(qs)

        st.divider()

        st.subheader("Your Quiz")

        st.caption(
            f"Topic: {st.session_state.quiz_topic}"
        )

        a, b, c = st.columns(3)

        a.metric(
            "Total Questions",
            total
        )

        b.metric(
            "Total Marks",
            total
        )

        c.metric(
            "Marks per Question",
            1
        )

        already_graded = (
            st.session_state.graded == quiz_id
        )

        with st.form(f"quiz_form_{quiz_id}"):

            answers = []

            for i, q in enumerate(qs):

                st.markdown(
                    f"**Question {i + 1} of {total}**"
                )

                saved_answers = (
                    st.session_state.quiz_answers
                )

                selected_index = (
                    saved_answers[i]
                    if already_graded
                    and saved_answers is not None
                    else None
                )

                answer = st.radio(
                    q.question,
                    range(4),
                    format_func=lambda j, q=q: q.options[j],
                    index=selected_index,
                    key=f"q{quiz_id}_{i}_{already_graded}",
                    disabled=already_graded
                )

                answers.append(answer)

                st.divider()

            submitted = st.form_submit_button(
                "Submit Quiz",
                type="primary",
                disabled=already_graded
            )

            if submitted:

                if None in answers:

                    st.warning(
                        "Please answer all questions."
                    )

                else:

                    score = score_quiz(
                        answers,
                        qs
                    )

                    if st.session_state.graded != quiz_id:

                        st.session_state.scores.append({

                            "Attempt": len(
                                st.session_state.scores
                            ) + 1,

                            "Score": score,

                            "Total": total,

                            "Time": datetime.now().isoformat(
                                timespec="seconds"
                            )

                        })

                        st.session_state.graded = quiz_id

                        st.session_state.quiz_answers = answers

                        st.rerun()

        # ==================================
        # QUIZ RESULTS
        # ==================================

        if st.session_state.graded == quiz_id:

            saved_answers = (
                st.session_state.quiz_answers
            )

            if saved_answers is not None:

                score = score_quiz(
                    saved_answers,
                    qs
                )

                percentage = round(
                    score / total * 100
                )

                st.divider()

                st.subheader("Quiz Results")

                a, b, c, d = st.columns(4)

                a.metric(
                    "Your Score",
                    f"{score}/{total}"
                )

                b.metric(
                    "Accuracy",
                    f"{percentage}%"
                )

                c.metric(
                    "Correct",
                    score
                )

                d.metric(
                    "Incorrect",
                    total - score
                )

                st.progress(
                    score / total
                )

                if percentage == 100:

                    st.success(
                        "Outstanding! Perfect score."
                    )

                elif percentage >= 80:

                    st.success(
                        "Excellent performance!"
                    )

                elif percentage >= 60:

                    st.info(
                        "Good work! Keep practicing."
                    )

                elif percentage >= 40:

                    st.warning(
                        "You can improve with more practice."
                    )

                else:

                    st.warning(
                        "Review the topic and try again."
                    )

                # ==========================
                # ANSWER EXPLANATIONS
                # ==========================

                st.subheader(
                    "Answer Explanations"
                )

                for i, q in enumerate(qs):

                    with st.container(border=True):

                        st.markdown(
                            f"**Question {i + 1}: "
                            f"{q.question}**"
                        )

                        selected = saved_answers[i]

                        if selected == q.correct_index:

                            st.success(
                                f"Correct: "
                                f"{q.options[selected]}"
                            )

                        else:

                            st.error(
                                f"Your answer: "
                                f"{q.options[selected]}"
                            )

                            st.success(
                                f"Correct answer: "
                                f"{q.options[q.correct_index]}"
                            )

                        st.markdown(
                            "**Explanation:**"
                        )

                        st.write(q.explanation)
