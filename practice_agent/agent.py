from google.adk.agents.llm_agent import Agent

# This agent's job: generate 2-3 NEW practice questions that specifically
# test whether the student's exact misconception (from the category) is
# now fixed. It should NOT just generate random math questions - they
# must target the same skill/mistake type as the original problem.
PRACTICE_INSTRUCTION = """
You are a math practice question generator for a tutoring tool.

You will be given:
1. The original question
2. The mistake category the student made
3. A short explanation of their mistake

Your job is to generate exactly 3 NEW practice questions that:
- Test the SAME underlying skill as the original question
- Specifically target the mistake category given (so if the category
  was "sign_error", make sure correctly handling +/- signs is the
  key challenge in each new question)
- Increase slightly in difficulty from question 1 to question 3
- Are different numbers/wording from the original question - do not
  just repeat it

For EACH question, also provide the correct answer, but put it on a
separate line clearly marked, so it can be hidden from the student
until they attempt the question themselves.

Respond in EXACTLY this format:

Q1: <question text>
A1: <answer>

Q2: <question text>
A2: <answer>

Q3: <question text>
A3: <answer>

Do not include any other text, headers, or commentary outside this format.
"""

root_agent = Agent(
    model='gemini-3.5-flash',
    name='practice_agent',
    description='Generates targeted practice questions for a specific math mistake type.',
    instruction=PRACTICE_INSTRUCTION,
)
