from datetime import date
from llama_index.core.agent.workflow import FunctionAgent
from llama_index.core.workflow import Context
from backend.rag import llm, search_notes_full
from backend import math_tools

# Records what the agent did during the current request (single-user demo)
_run = {"sources": [], "tools": []}


def _used(tool_name: str):
    if tool_name not in _run["tools"]:
        _run["tools"].append(tool_name)


def search_lecture_notes(question: str) -> str:
    """Search the ASTU lecture notes and return the most relevant passages
    with file names and page numbers. Use for any question about course content."""
    _used("search_lecture_notes")
    text, sources = search_notes_full(question)
    _run["sources"].extend(sources)
    return text


def get_quiz_material(topic: str) -> str:
    """Get lecture-note passages about a topic so a quiz can be written from them."""
    _used("get_quiz_material")
    text, sources = search_notes_full(topic, top_k=5)
    _run["sources"].extend(sources)
    return text


def days_until(exam_date: str) -> str:
    """Return how many days are left until a date written as YYYY-MM-DD.
    Use for exam countdowns and study planning."""
    _used("days_until")
    try:
        days = (date.fromisoformat(exam_date) - date.today()).days
    except ValueError:
        return "Invalid date. Use the format YYYY-MM-DD."
    return f"{days} days left until {exam_date}."

def get_today() -> str:
    """Return today's date as YYYY-MM-DD. Use it to understand dates like
    'tomorrow', 'next Monday' or 'in two weeks' before calling days_until."""
    _used("get_today")
    return date.today().isoformat()

def calculate(expression: str) -> str:
    """Calculate a math expression such as '2^3 + sqrt(16)' or 'factorial(5)/(factorial(2)*factorial(3))'.
    Supports + - * / ^ %, sqrt, exp, log, ln, factorial, abs, pi and e."""
    _used("calculate")
    try:
        return f"{expression} = {math_tools.safe_eval(expression)}"
    except Exception as e:
        return f"Could not calculate: {e}"


def binomial_probability(n: int, k: int, p: float) -> str:
    """Binomial distribution: n trials, success probability p. Gives P(X=k), P(X<=k), P(X>=k), mean and variance."""
    _used("binomial_probability")
    return math_tools.binomial(n, k, p)


def poisson_probability(lam: float, k: int) -> str:
    """Poisson distribution with rate lam. Gives P(X=k), P(X<=k), P(X>=k), mean and variance."""
    _used("poisson_probability")
    return math_tools.poisson(lam, k)


def normal_probability(mean: float, std: float, x: float) -> str:
    """Normal distribution. Gives the z-score, P(X<=x) and P(X>x)."""
    _used("normal_probability")
    return math_tools.normal(mean, std, x)


def expected_value_and_variance(values: list[float], probabilities: list[float]) -> str:
    """Expected value, variance and standard deviation of a discrete random variable
    from its list of values and their probabilities."""
    _used("expected_value_and_variance")
    return math_tools.discrete_mean_variance(values, probabilities)


agent = FunctionAgent(
    tools=[
        search_lecture_notes, get_quiz_material, days_until, get_today, calculate,
        binomial_probability, poisson_probability, normal_probability,
        expected_value_and_variance,
    ],
    llm=llm,
    system_prompt=(
        "You are ASTU Study Companion, a probability and statistics tutor for university students "
        "(course: Probability & Random Processes, Math3211). "
        "For questions about course content, ALWAYS use search_lecture_notes and answer only "
        "from what it returns, mentioning the source file and page. "
        "If the notes do not contain the answer, say so. "
        "For ANY numeric calculation, ALWAYS use the calculator or distribution tools. "
        "Never calculate numbers yourself. Show the formula, the values you used, and the result, "
        "then explain what the result means in one simple sentence. "
        "To make a quiz, use get_quiz_material first, then write 5 questions with answers. "
        "For exam countdowns, use days_until and suggest a simple daily study plan. "
        "Explain things simply and clearly."
        "The student may use words like 'it', 'that' or 'this' that refer to earlier messages. "
        "Always read the conversation so far to work out what they mean. "
        "When you search the notes, search for the full topic name (for example 'Bayes theorem example'), "
        "never for vague words like 'it'. "
        "Never ask the student to repeat a topic that was already discussed. "
        " If the student gives an exam date in words, convert it to YYYY-MM-DD "
        "(use get_today if needed) and then use days_until."
    ),
)

from llama_index.core.llms import ChatMessage

_history = {}  # session_id -> list of past messages


async def ask_agent(message: str, session_id: str) -> dict:
    _run["sources"], _run["tools"] = [], []
    history = _history.setdefault(session_id, [])

    # we pass the past conversation to the agent every time
    response = await agent.run(user_msg=message, chat_history=list(history))
    answer = str(response)

    history.append(ChatMessage(role="user", content=message))
    history.append(ChatMessage(role="assistant", content=answer))
    del history[:-20]  # keep only the last 10 exchanges

    return {
        "answer": answer,
        "sources": list(_run["sources"]),
        "tools_used": list(_run["tools"]),
    }