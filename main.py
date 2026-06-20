exit"""
main.py - The Orchestrator (v2 - fixed text extraction)

This is the heart of the project. It runs all three agents in order,
automatically, with no manual chatting required:

    student input
        -> sanitize (security check)
        -> Error Classifier agent
        -> Explainer agent
        -> Practice Generator agent
        -> final result shown to student

Run this file directly with: python main.py

WHAT CHANGED FROM v1:
The first version used run_debug() and converted the WHOLE response
object to text with str(response). That object contains a lot of
internal debugging info (token counts, internal IDs, etc.) - not
just the agent's actual reply. This version uses the proper Runner +
run_async() pattern and pulls out ONLY the clean reply text.
"""

import asyncio
import re
import uuid
from dotenv import load_dotenv
from google.genai import types
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService

# Our own security function, built earlier
from security.sanitize import sanitize_input

# Each agent's root_agent object, imported from its own folder.
from error_classifier_agent.agent import root_agent as classifier_agent
from explainer_agent.agent import root_agent as explainer_agent
from practice_agent.agent import root_agent as practice_agent

load_dotenv()

# A single shared session service for this whole script run.
# Think of this as "memory storage" that the Runner uses - we keep
# one of these and create a fresh session per agent call, since
# each of our three agents is a separate, independent conversation
# (they don't need to remember each other's chat history - we pass
# everything they need to know explicitly in the prompt text instead).
session_service = InMemorySessionService()


async def ask_agent(agent, message: str) -> str:
    """
    Sends one message to one agent and returns ONLY the clean text
    reply - no debug metadata, no internal objects.

    This is the corrected version of our helper function.
    """
    app_name = f"{agent.name}_app"
    user_id = "student_user"
    # A random session ID - we don't need to reuse sessions between
    # calls here, since each agent call is a fresh, independent task.
    session_id = str(uuid.uuid4())

    await session_service.create_session(
        app_name=app_name,
        user_id=user_id,
        session_id=session_id,
    )

    runner = Runner(
        agent=agent,
        app_name=app_name,
        session_service=session_service,
    )

    user_message = types.Content(
        role="user",
        parts=[types.Part(text=message)],
    )

    # run_async streams back a series of "events" as the agent works.
    # We only care about the FINAL response event - earlier events
    # can include intermediate tool calls, which we don't have here
    # anyway since none of our agents use tools yet.
    final_text = ""
    async for event in runner.run_async(
        user_id=user_id,
        session_id=session_id,
        new_message=user_message,
    ):
        if event.is_final_response() and event.content and event.content.parts:
            final_text = event.content.parts[0].text

    return final_text.strip()


def parse_classifier_output(raw_text: str) -> dict:
    """
    Turns the Classifier agent's structured text reply into a proper
    Python dictionary, so the rest of our code can use it cleanly
    instead of re-reading raw text everywhere.
    """
    category_match = re.search(r"CATEGORY:\s*(\w+)", raw_text)
    confidence_match = re.search(r"CONFIDENCE:\s*(\w+)", raw_text)
    hint_match = re.search(r"HINT:\s*(.+)", raw_text)

    return {
        "category": category_match.group(1) if category_match else "unclear",
        "confidence": confidence_match.group(1) if confidence_match else "low",
        "hint": hint_match.group(1).strip() if hint_match else "",
    }


async def run_pipeline(question: str, wrong_answer: str, correct_answer: str):
    """
    Runs the full three-agent pipeline for one mistake.
    """

    # --- SECURITY STEP ---
    for label, text in [
        ("question", question),
        ("wrong_answer", wrong_answer),
        ("correct_answer", correct_answer),
    ]:
        check = sanitize_input(text)
        if not check["is_safe"]:
            print(f"\n[BLOCKED] Input '{label}' was rejected: {check['reason']}")
            return

    print("\n[Security check passed - all input is clean]\n")

    # --- STEP 1: Classifier agent ---
    classifier_prompt = (
        f"Question: {question}\n"
        f"Wrong answer: {wrong_answer}\n"
        f"Correct answer: {correct_answer}"
    )
    print("Step 1/3: Classifying the mistake...")
    classifier_raw = await ask_agent(classifier_agent, classifier_prompt)
    classification = parse_classifier_output(classifier_raw)
    print(f"  -> Category: {classification['category']} "
          f"(confidence: {classification['confidence']})")

    # --- STEP 2: Explainer agent ---
    explainer_prompt = (
        f"Question: {question}\n"
        f"Wrong answer: {wrong_answer}\n"
        f"Correct answer: {correct_answer}\n"
        f"Mistake category: {classification['category']}\n"
        f"Hint: {classification['hint']}"
    )
    print("Step 2/3: Writing a tailored explanation...")
    explanation = await ask_agent(explainer_agent, explainer_prompt)

    # --- STEP 3: Practice Generator agent ---
    practice_prompt = (
        f"Original question: {question}\n"
        f"Mistake category: {classification['category']}\n"
        f"Explanation of mistake: {explanation}"
    )
    print("Step 3/3: Generating targeted practice questions...")
    practice_questions = await ask_agent(practice_agent, practice_prompt)

    # --- Final output, shown to the student ---
    print("\n" + "=" * 60)
    print("YOUR PERSONALIZED MINI-LESSON")
    print("=" * 60)
    print(f"\nWhat went wrong ({classification['category']}):\n")
    print(explanation)
    print("\nPractice these to check your understanding:\n")
    print(practice_questions)
    print("=" * 60)


def main():
    print("=== Mistake Tutor ===")
    print("Paste in a question you got wrong, your answer, and the correct answer.\n")

    question = input("Question: ")
    wrong_answer = input("Your (wrong) answer: ")
    correct_answer = input("Correct answer: ")

    asyncio.run(run_pipeline(question, wrong_answer, correct_answer))


if __name__ == "__main__":
    main()
