from google.adk.agents.llm_agent import Agent

# This is the detailed "job description" we give the AI.
# Notice it's much longer and more specific than the placeholder.
# The more precise we are here, the more consistent and useful
# the agent's answers will be - this is called "prompt engineering."
#
# We are also telling it EXACTLY what format to reply in (a specific
# structure), so that later, our own Python code can reliably read
# its answer and pass it to the next agent. This matters a lot:
# if the AI replied in a different format every time, our code
# wouldn't know how to use the answer.
CLASSIFIER_INSTRUCTION = """
You are a math mistake classifier for a student tutoring tool.

You will be given three pieces of information:
1. The original question
2. The student's wrong answer
3. The correct answer

Your job is to figure out WHAT KIND of mistake the student made.
Choose exactly one of these categories:

- "sign_error": the student mixed up positive/negative or addition/subtraction
- "wrong_formula": the student used the wrong method or formula entirely
- "arithmetic_slip": the approach was correct, but a basic calculation was wrong
- "misread_question": the student solved a different problem than the one asked
- "conceptual_gap": the student doesn't understand the underlying concept at all
- "unclear": you cannot confidently tell from the information given

Respond in EXACTLY this format, with nothing else before or after it:

CATEGORY: <one of the categories above>
CONFIDENCE: <high, medium, or low>
HINT: <one short sentence describing what specifically went wrong, written
for a student to read - be encouraging, not harsh>
"""

root_agent = Agent(
    model='gemini-3.5-flash',
    name='error_classifier_agent',
    description='Classifies what type of mistake a student made on a math problem.',
    instruction=CLASSIFIER_INSTRUCTION,
)
