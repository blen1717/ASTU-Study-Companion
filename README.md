# 🎓 ASTU Study Companion

An AI study agent for the course **Probability & Random Processes (Math3211)**.
It answers questions from the lecture notes (RAG) and cites the pages, solves probability
problems with calculator tools, makes quizzes, plans exam study time, and remembers the
conversation.

Built for the **ASTU Excellence Club AI Bootcamp**.

![ASTU Study Companion home screen](docs/images/home.png)

## Features

- 💬 **Tutor chat**: answers from the lecture notes, cites the file and page, and remembers earlier messages
- 🧮 **Probability calculators**: binomial, Poisson, normal, expected value and variance, plus a safe expression calculator. The agent shows the formula, the values and the result
- 🎲 **Probability Lab**: sliders that redraw a distribution graph live (works without internet)
- 📝 **Quiz generator** built from the lecture notes
- 📅 **Exam planner**: pick any exam date and get a day-by-day or week-by-week study plan
- 📚 **Sources and pages** under every answer, with a PDF download
- ⬇️ **Download the chat as study notes** (Markdown)
- 🔧 **Tools used** shown under each answer, so you can see how the agent decided

## Screenshots

| Tutor answer with sources | Probability Lab |
|---|---|
| ![Tutor answer](docs/images/tutor-answer.png) | ![Probability Lab](docs/images/probability-lab.png) |

![FastAPI docs](docs/images/api-docs.png)

## How it works

![Architecture](docs/images/architecture.png)

1. The student types a message in the **Streamlit** frontend.
2. The frontend sends it to the **FastAPI** backend (`POST /chat`) together with a session id.
3. The backend gives the message and the earlier conversation to the **agent**
   (LlamaIndex `FunctionAgent` with Gemini).
4. The agent decides which **tool** to use: search the lecture notes, run a calculator,
   build a quiz, or count days to an exam.
5. The answer, the sources (file and pages) and the list of tools used go back to the frontend.

### Agent tools

| Tool | What it does |
|---|---|
| `search_lecture_notes` | Searches the saved index and returns passages with file and page |
| `get_quiz_material` | Gets passages about a topic so a quiz can be written |
| `calculate` | Safe math expression calculator (no `eval`) |
| `binomial_probability` | P(X=k), P(X<=k), P(X>=k), mean and variance |
| `poisson_probability` | P(X=k), P(X<=k), P(X>=k), mean and variance |
| `normal_probability` | z-score, P(X<=x) and P(X>x) |
| `expected_value_and_variance` | E[X], Var(X) and standard deviation of a discrete variable |
| `get_today`, `days_until` | Date handling for the exam planner |

## Project structure

```
ASTU-Study-Companion/
├── backend/
│   ├── main.py            # FastAPI routes: /chat, /lab, /files/{name}, /health
│   ├── agent.py           # agent, tools and conversation history
│   ├── rag.py             # loads the saved index and searches it
│   └── math_tools.py      # probability and calculator functions
├── frontend/
│   └── streamlit_app.py   # user interface (Tutor and Probability Lab)
├── src/
│   └── rag_pipeline.py    # builds the index from the files in data/
├── scripts/
│   └── evaluate_retrieval.py
├── tests/
│   └── test_math_tools.py
├── docs/images/           # screenshots and diagram used in this README
├── .streamlit/config.toml # app colours
├── data/                  # your PDF/TXT notes (not included in the repo)
├── storage/               # the saved index (created by rag_pipeline.py)
└── requirements.txt
```

## Setup

You need Python 3.12 or newer and a free API key from [Google AI Studio](https://aistudio.google.com).

**1. Clone the project and install the libraries**

```
git clone https://github.com/blen1717/ASTU-Study-Companion
cd ASTU-Study-Companion
python -m venv .venv
.\.venv\Scripts\Activate.ps1        # Windows (Mac/Linux: source .venv/bin/activate)
pip install -r requirements.txt
```

**2. Add your API key.** Create a file named `.env` in the project folder:

```
GEMINI_API_KEY=your_key_here
GOOGLE_API_KEY=your_key_here
```

**3. Add your notes.** Put your PDF or TXT files in the `data/` folder.

**4. Build the index** (takes a few minutes because the free Gemini tier limits embeddings per minute):

```
python src/rag_pipeline.py
```

**5. Start the backend**

```
uvicorn backend.main:app --reload
```

The API docs are at <http://127.0.0.1:8000/docs>.

**6. Start the frontend** in a second terminal (activate the virtual environment first):

```
streamlit run frontend/streamlit_app.py
```

The app opens at <http://localhost:8501>.

## Evaluation

| Check | How to run | Result |
|---|---|---|
| Calculator correctness | `python -m pytest tests -q` | 7 unit tests, values checked against known results |
| Retrieval quality | `python -m scripts.evaluate_retrieval` | 10 questions, top-3 retrieval, **100% hit rate** |
| Agent behaviour | Checked by hand | Notes questions, calculations, quizzes and exam plans each use the expected tool |

The retrieval test set is small. One question was replaced during testing because its topic
does not appear in the slides, so the test was unfair rather than the retriever wrong.

## Limitations

- Conversation history and source tracking are kept in backend memory. This is fine for one
  user at a time, and it is cleared when the server restarts.
- Answers need an internet connection (Gemini). The calculators and the Probability Lab work offline.
- The free Gemini tier limits how fast the index can be built.

## Future work

- Fully offline mode with local models (Ollama)
- Deployment (backend on Render, frontend on Streamlit Community Cloud)
- Per-user sessions stored in a database

Built by Blen Assefa for the ASTU Excellence Club AI Bootcamp.