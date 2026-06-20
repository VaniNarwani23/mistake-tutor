# Mistake Tutor

An AI agent system that turns a student's wrong answer into a personalized mini-lesson — built for Kaggle's **AI Agents: Intensive Vibe Coding Capstone Project** (Agents for Good track).

## The Problem

Most AI tutoring tools try to teach an entire subject. That's slow to build well and produces generic content that doesn't address what a specific student actually got wrong.

**Mistake Tutor takes the opposite approach**: instead of building a curriculum, it uses the student's own mistake as the entire input. Paste in a question you got wrong, your answer, and the correct answer — the system figures out *exactly* what kind of mistake it was, explains it in a way targeted to that specific misconception, and generates new practice questions designed to test whether you've actually fixed it.

## Why Agents (Not Just One Prompt)

A single prompt asking an LLM to "explain this mistake and give practice questions" produces inconsistent, unfocused output — the model has to juggle classification, explanation, and question generation all at once, with no structure forcing it to be precise about any one of them.

Splitting this into three specialized agents, each with a narrow job and a forced output format, means:
- The Classifier's output is reliable enough that downstream code can act on it programmatically (e.g. `category: sign_error`)
- The Explainer can focus entirely on clear pedagogy, using the classification as ground truth
- The Practice Generator can target the *exact* skill gap instead of generating generic problems

This is the core argument for multi-agent design over a single mega-prompt: **specialization improves reliability**, and reliability is what lets you build real software on top of an LLM instead of just chatting with one.

## Architecture

```
 Student input (question, wrong answer, correct answer)
          │
          ▼
 ┌─────────────────────┐
 │  sanitize_input()    │  ← security layer: rejects empty/oversized
 │  (security/)         │     input and blocks prompt-injection attempts
 └─────────┬────────────┘
           │ (only runs if input passes)
           ▼
 ┌─────────────────────┐
 │ Error Classifier      │  ADK agent — outputs CATEGORY, CONFIDENCE, HINT
 │ Agent                 │  in a fixed, parseable format
 └─────────┬────────────┘
           ▼
 ┌─────────────────────┐
 │ Explainer Agent        │  ADK agent — writes a short, encouraging,
 │                        │  targeted explanation using the category
 └─────────┬────────────┘
           ▼
 ┌─────────────────────┐
 │ Practice Generator     │  ADK agent — generates 3 new questions
 │ Agent                  │  targeting the same mistake category
 └─────────┬────────────┘
           ▼
   Personalized mini-lesson shown to student
```

All three agents are built with Google's **Agent Development Kit (ADK)**. The orchestration logic in `main.py` calls each agent in sequence using ADK's `Runner` and `InMemorySessionService`, passing the relevant output of each step forward as input to the next.

## Key Concepts Demonstrated

| Concept | Where |
|---|---|
| Multi-agent system (ADK) | `error_classifier_agent/`, `explainer_agent/`, `practice_agent/`, orchestrated in `main.py` |
| Security features | `security/sanitize.py` — input validation and prompt-injection defense, called before any agent runs |
| Agent skills / structured prompting | Each agent's `instruction` enforces a strict output format so downstream code can reliably parse it |

## Security Notes

Every piece of free-text student input passes through `sanitize_input()` before reaching any AI model. This function:
- Rejects empty or whitespace-only input
- Enforces a maximum length (500 characters) to prevent abuse
- Blocks a list of known prompt-injection phrases (e.g. "ignore previous instructions") so a student can't hijack an agent's behavior through the input field

This is a first line of defense, not a complete security solution — each agent's instructions are also written narrowly (e.g. the Classifier is told to only ever output one of six fixed categories), which limits how much a successful injection could actually achieve even if one slipped through.

**No API keys are stored in this repository.** Each agent folder expects a local `.env` file (see Setup) which is excluded via `.gitignore`.

## Setup Instructions

### Prerequisites
- Python 3.10+
- A Google AI Studio API key ([aistudio.google.com](https://aistudio.google.com/app/apikey))

### Installation

```bash
git clone <your-repo-url>
cd mistake-tutor

python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux

pip install google-adk python-dotenv
```

### Configure your API key

Create a `.env` file in the project root:
```
GOOGLE_API_KEY=your_key_here
```

Each agent subfolder (`error_classifier_agent/`, `explainer_agent/`, `practice_agent/`) also needs its own `.env` with the same key — these are created automatically when you run `adk create <agent_name>`, or you can copy the root `.env` into each folder manually.

### Run it

```bash
python main.py
```

You'll be prompted for a question, your wrong answer, and the correct answer. The pipeline runs automatically and prints a personalized explanation plus three new practice questions.

## Project Structure

```
mistake-tutor/
├── main.py                    # Orchestrator - runs all 3 agents in sequence
├── security/
│   └── sanitize.py            # Input validation & prompt-injection defense
├── error_classifier_agent/
│   └── agent.py                # Classifies the type of mistake
├── explainer_agent/
│   └── agent.py                # Writes a targeted explanation
├── practice_agent/
│   └── agent.py                # Generates targeted practice questions
└── README.md
```

## Known Limitations

- Classification accuracy depends on the LLM and isn't perfect — ambiguous mistakes can occasionally be mislabeled (e.g. an early version confused "wrong operation" mistakes with "sign errors" until the agent's instructions were sharpened with explicit examples of each category).
- Currently text-only input; a photo-upload option (e.g. a picture of a graded test) is a natural next step.
- No persistent memory between sessions yet — each run is independent. A real product version would track a student's mistake history over time to spot recurring patterns.

## Built With

- [Google Agent Development Kit (ADK)](https://google.github.io/adk-docs/)
- Gemini (gemini-3.5-flash)
- Python

---

*Built for Kaggle's 5-Day AI Agents: Intensive Vibe Coding Course capstone project — Agents for Good track.*
