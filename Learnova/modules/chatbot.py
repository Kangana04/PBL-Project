"""
modules/chatbot.py
AI Educational Chatbot logic for EduBot.

Supports:
  - OpenAI-compatible API (GPT-3.5/4) when OPENAI_API_KEY is set
  - Groq API when GROQ_API_KEY is set
  - Fully offline Demo Mode with rich subject-specific responses when no key is available
"""

import os
import re
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()
GROQ_API_KEY   = os.getenv("GROQ_API_KEY", "").strip()


# ─── Subject keywords for demo-mode routing ───────────────────────────────────

SUBJECTS = [
    "python", "java", "c programming", "html", "css", "javascript",
    "database", "sql", "dbms", "computer networks", "networking",
    "artificial intelligence", "machine learning", "ai", "ml",
    "data structures", "algorithms", "operating systems",
]

# ─── Offline Demo Knowledge Base ──────────────────────────────────────────────

DEMO_KB = {
    "python": {
        "keywords": ["python", "list", "tuple", "dict", "loop", "function", "class", "lambda",
                     "pip", "library", "pandas", "numpy", "print", "variable"],
        "responses": {
            "default": (
                "**Python** is a high-level, interpreted programming language known for its "
                "simple and readable syntax.\n\n"
                "**Key features:**\n"
                "- Easy to learn for beginners\n"
                "- Large standard library\n"
                "- Supports OOP, functional, and procedural styles\n"
                "- Used for web dev, data science, AI, automation\n\n"
                "**Quick example:**\n"
                "```python\n# Hello World\nprint('Hello, World!')\n\n# List example\nfruits = ['apple', 'banana', 'mango']\nfor fruit in fruits:\n    print(fruit)\n```"
            ),
            "list": (
                "A **Python list** is an ordered, mutable collection.\n\n"
                "```python\n# Create a list\nmarks = [85, 90, 78, 92]\n\n# Access elements\nprint(marks[0])   # 85\n\n# Add element\nmarks.append(88)\n\n# Common methods\nmarks.sort()       # sort ascending\nmarks.reverse()    # reverse\nlen(marks)         # length\n```\n\n"
                "**Key properties:** ordered, allows duplicates, mutable (can change)."
            ),
            "function": (
                "A **function** in Python is a reusable block of code.\n\n"
                "```python\ndef greet(name):\n    \"\"\"Returns a greeting message.\"\"\"\n    return f'Hello, {name}!'\n\n# Call the function\nprint(greet('Alice'))  # Hello, Alice!\n\n# Lambda (anonymous) function\nsquare = lambda x: x ** 2\nprint(square(5))  # 25\n```"
            ),
            "class": (
                "**Object-Oriented Programming (OOP) in Python:**\n\n"
                "```python\nclass Student:\n    def __init__(self, name, roll):\n        self.name = name\n        self.roll = roll\n\n    def display(self):\n        print(f'Name: {self.name}, Roll: {self.roll}')\n\n# Create object\ns1 = Student('Alice', 101)\ns1.display()  # Name: Alice, Roll: 101\n```\n\n"
                "**Pillars of OOP:** Encapsulation, Inheritance, Polymorphism, Abstraction."
            ),
        },
    },
    "java": {
        "keywords": ["java", "jvm", "class", "object", "interface", "inheritance",
                     "exception", "thread", "collections", "spring", "maven"],
        "responses": {
            "default": (
                "**Java** is a popular object-oriented, platform-independent language.\n\n"
                "**Key features:**\n"
                "- Write Once, Run Anywhere (JVM-based)\n"
                "- Strongly typed\n"
                "- Rich API and ecosystem\n\n"
                "```java\npublic class HelloWorld {\n    public static void main(String[] args) {\n        System.out.println(\"Hello, World!\");\n    }\n}\n```"
            ),
            "inheritance": (
                "**Inheritance in Java** allows a child class to reuse parent class properties.\n\n"
                "```java\nclass Animal {\n    void speak() { System.out.println(\"Animal sound\"); }\n}\n\nclass Dog extends Animal {\n    @Override\n    void speak() { System.out.println(\"Woof!\"); }\n}\n\npublic class Main {\n    public static void main(String[] args) {\n        Dog d = new Dog();\n        d.speak(); // Woof!\n    }\n}\n```"
            ),
        },
    },
    "html": {
        "keywords": ["html", "tag", "element", "form", "table", "div", "span", "head", "body", "link"],
        "responses": {
            "default": (
                "**HTML (HyperText Markup Language)** is the standard language for web pages.\n\n"
                "```html\n<!DOCTYPE html>\n<html>\n  <head>\n    <title>My Page</title>\n  </head>\n  <body>\n    <h1>Welcome to HTML</h1>\n    <p>This is a paragraph.</p>\n    <a href=\"https://example.com\">Click here</a>\n  </body>\n</html>\n```\n\n"
                "**Common tags:** `<h1>`–`<h6>` headings, `<p>` paragraph, `<a>` link, `<img>` image, `<table>` table, `<form>` form."
            ),
            "form": (
                "**HTML Forms** collect user input.\n\n"
                "```html\n<form action=\"/submit\" method=\"POST\">\n  <label>Name: <input type=\"text\" name=\"name\"></label>\n  <label>Email: <input type=\"email\" name=\"email\"></label>\n  <button type=\"submit\">Submit</button>\n</form>\n```\n\n"
                "**Input types:** text, email, password, number, radio, checkbox, file, submit."
            ),
        },
    },
    "css": {
        "keywords": ["css", "style", "selector", "flexbox", "grid", "margin", "padding",
                     "color", "font", "responsive", "animation", "media query"],
        "responses": {
            "default": (
                "**CSS (Cascading Style Sheets)** controls the visual presentation of HTML.\n\n"
                "```css\n/* Selector { property: value; } */\nbody {\n  font-family: Arial, sans-serif;\n  background-color: #f0f0f0;\n}\n\nh1 {\n  color: #2563eb;\n  text-align: center;\n}\n```\n\n"
                "**Box Model:** content → padding → border → margin."
            ),
            "flexbox": (
                "**CSS Flexbox** is a layout model for aligning items.\n\n"
                "```css\n.container {\n  display: flex;\n  justify-content: center;  /* horizontal */\n  align-items: center;      /* vertical */\n  gap: 16px;\n}\n```\n\n"
                "**Key properties:** `flex-direction`, `justify-content`, `align-items`, `flex-wrap`, `flex-grow`."
            ),
        },
    },
    "javascript": {
        "keywords": ["javascript", "js", "dom", "event", "promise", "async", "fetch",
                     "arrow function", "const", "let", "var", "react", "node"],
        "responses": {
            "default": (
                "**JavaScript** is the scripting language of the web.\n\n"
                "```javascript\n// Variables\nconst name = 'Alice';\nlet age = 20;\n\n// Function\nfunction greet(person) {\n  return `Hello, ${person}!`;\n}\n\n// Arrow function\nconst square = x => x * x;\n\nconsole.log(greet(name)); // Hello, Alice!\nconsole.log(square(5));   // 25\n```"
            ),
            "promise": (
                "**Promises & Async/Await in JS:**\n\n"
                "```javascript\n// Promise\nconst fetchData = () => new Promise((resolve, reject) => {\n  setTimeout(() => resolve('Data loaded!'), 1000);\n});\n\n// Async/Await (cleaner syntax)\nasync function getData() {\n  try {\n    const result = await fetchData();\n    console.log(result);\n  } catch (err) {\n    console.error(err);\n  }\n}\n\ngetData();\n```"
            ),
        },
    },
    "database": {
        "keywords": ["database", "sql", "dbms", "table", "query", "join", "index",
                     "normalization", "primary key", "foreign key", "mysql", "postgres", "sqlite"],
        "responses": {
            "default": (
                "**DBMS (Database Management System)** manages structured data.\n\n"
                "**Types of databases:**\n"
                "- Relational (MySQL, PostgreSQL, SQLite)\n"
                "- NoSQL (MongoDB, Redis, Cassandra)\n\n"
                "**Basic SQL:**\n"
                "```sql\n-- Create table\nCREATE TABLE students (\n  id    INT PRIMARY KEY,\n  name  VARCHAR(100),\n  marks INT\n);\n\n-- Insert\nINSERT INTO students VALUES (1, 'Alice', 92);\n\n-- Query\nSELECT * FROM students WHERE marks > 80;\n```"
            ),
            "join": (
                "**SQL JOINs** combine rows from two or more tables.\n\n"
                "```sql\n-- INNER JOIN: matching rows in both tables\nSELECT s.name, c.course\nFROM students s\nINNER JOIN courses c ON s.id = c.student_id;\n\n-- LEFT JOIN: all rows from left + matched from right\nSELECT s.name, c.course\nFROM students s\nLEFT JOIN courses c ON s.id = c.student_id;\n```\n\n"
                "**Types:** INNER, LEFT, RIGHT, FULL OUTER, CROSS JOIN."
            ),
            "normalization": (
                "**Normalization** reduces data redundancy.\n\n"
                "| Form | Rule |\n"
                "|------|------|\n"
                "| 1NF  | Atomic values, no repeating groups |\n"
                "| 2NF  | 1NF + no partial dependency |\n"
                "| 3NF  | 2NF + no transitive dependency |\n"
                "| BCNF | Stronger version of 3NF |"
            ),
        },
    },
    "networking": {
        "keywords": ["network", "tcp", "ip", "udp", "http", "dns", "osi", "protocol",
                     "router", "switch", "bandwidth", "lan", "wan", "subnet"],
        "responses": {
            "default": (
                "**Computer Networks** allow devices to communicate.\n\n"
                "**OSI Model (7 layers):**\n"
                "1. Physical\n2. Data Link\n3. Network\n4. Transport\n5. Session\n6. Presentation\n7. Application\n\n"
                "**Key protocols:**\n"
                "- **HTTP/HTTPS** – web browsing\n"
                "- **TCP/IP** – reliable data transfer\n"
                "- **DNS** – domain name resolution\n"
                "- **DHCP** – IP address assignment"
            ),
            "tcp": (
                "**TCP (Transmission Control Protocol)** vs **UDP:**\n\n"
                "| Feature | TCP | UDP |\n"
                "|---------|-----|-----|\n"
                "| Connection | Connection-oriented | Connectionless |\n"
                "| Reliability | Guaranteed delivery | No guarantee |\n"
                "| Speed | Slower | Faster |\n"
                "| Use case | Web, email, FTP | Video streaming, gaming, DNS |"
            ),
        },
    },
    "ai_ml": {
        "keywords": ["artificial intelligence", "machine learning", "ai", "ml", "neural network",
                     "deep learning", "regression", "classification", "clustering", "nlp",
                     "supervised", "unsupervised", "reinforcement"],
        "responses": {
            "default": (
                "**Artificial Intelligence (AI)** simulates human intelligence in machines.\n\n"
                "**Machine Learning (ML)** is a subset of AI that learns from data.\n\n"
                "**Types of ML:**\n"
                "- **Supervised Learning** – labelled data (e.g., classification, regression)\n"
                "- **Unsupervised Learning** – unlabelled data (e.g., clustering)\n"
                "- **Reinforcement Learning** – agent learns via rewards\n\n"
                "**Common algorithms:** Linear Regression, Decision Tree, SVM, K-Means, Neural Networks."
            ),
            "neural network": (
                "**Neural Networks** are inspired by the human brain.\n\n"
                "**Structure:** Input layer → Hidden layers → Output layer\n\n"
                "```\nInput  →  [Hidden Layer 1]  →  [Hidden Layer 2]  →  Output\n (features)   (neurons + ReLU)    (neurons + ReLU)    (prediction)\n```\n\n"
                "**Deep Learning** uses many hidden layers.\n"
                "**Applications:** Image recognition, NLP, speech recognition, autonomous driving."
            ),
        },
    },
}


# ─── Helper: detect subject from message ──────────────────────────────────────

def _detect_subject(message: str) -> str:
    msg = message.lower()
    if any(w in msg for w in DEMO_KB["ai_ml"]["keywords"]):
        return "ai_ml"
    if any(w in msg for w in DEMO_KB["networking"]["keywords"]):
        return "networking"
    if any(w in msg for w in DEMO_KB["database"]["keywords"]):
        return "database"
    if any(w in msg for w in DEMO_KB["javascript"]["keywords"]):
        return "javascript"
    if any(w in msg for w in DEMO_KB["css"]["keywords"]):
        return "css"
    if any(w in msg for w in DEMO_KB["html"]["keywords"]):
        return "html"
    if any(w in msg for w in DEMO_KB["java"]["keywords"]):
        return "java"
    if any(w in msg for w in DEMO_KB["python"]["keywords"]):
        return "python"
    return "general"


def _demo_response(message: str) -> str:
    """Return an offline demo answer based on detected subject and keywords."""
    msg = message.lower()
    subject = _detect_subject(message)

    if subject == "general":
        return (
            "👋 I'm **EduBot**, your AI Study Assistant!\n\n"
            "I can help you with:\n"
            "- 🐍 Python, ☕ Java, C Programming\n"
            "- 🌐 HTML, CSS, JavaScript\n"
            "- 🗄️ Database Management (SQL)\n"
            "- 🔗 Computer Networks\n"
            "- 🤖 Artificial Intelligence & Machine Learning\n\n"
            "Try asking: *'Explain Python lists'*, *'What is a SQL JOIN?'*, or *'How do neural networks work?'*\n\n"
            "*(Running in Demo Mode — connect an AI API for unlimited responses.)*"
        )

    kb = DEMO_KB[subject]["responses"]
    # Try to match a specific sub-topic
    for key, response in kb.items():
        if key != "default" and key in msg:
            return response
    return kb["default"]


# ─── API-based response ───────────────────────────────────────────────────────

def _openai_response(messages: list) -> str:
    """Call OpenAI ChatCompletion API."""
    try:
        import openai
        client = openai.OpenAI(api_key=OPENAI_API_KEY)
        resp = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=messages,
            max_tokens=800,
            temperature=0.7,
        )
        return resp.choices[0].message.content.strip()
    except Exception as e:
        return f"⚠️ OpenAI API error: {e}\n\nFalling back to demo mode.\n\n{_demo_response(messages[-1]['content'])}"


def _groq_response(messages: list) -> str:
    """Call Groq API (OpenAI-compatible)."""
    try:
        from groq import Groq
        client = Groq(api_key=GROQ_API_KEY)
        resp = client.chat.completions.create(
            model="llama3-8b-8192",
            messages=messages,
            max_tokens=800,
            temperature=0.7,
        )
        return resp.choices[0].message.content.strip()
    except Exception as e:
        return f"⚠️ Groq API error: {e}\n\nFalling back to demo mode.\n\n{_demo_response(messages[-1]['content'])}"


# ─── System prompt for AI APIs ────────────────────────────────────────────────

SYSTEM_PROMPT = (
    "You are EduBot, a friendly and knowledgeable AI study assistant for college students. "
    "You specialise in computer science subjects: Python, Java, C, HTML, CSS, JavaScript, "
    "DBMS, Computer Networks, AI and Machine Learning. "
    "Always give clear, beginner-friendly explanations with simple code examples where relevant. "
    "Format your responses using Markdown. Keep answers concise but complete."
)


# ─── Public API ───────────────────────────────────────────────────────────────

def get_api_mode() -> str:
    """Return which API mode is active: 'openai', 'groq', or 'demo'."""
    if OPENAI_API_KEY:
        return "openai"
    if GROQ_API_KEY:
        return "groq"
    return "demo"


def build_api_messages(history: list, user_message: str) -> list:
    """
    Build the messages list for API calls.
    history: list of {"role": "user"/"assistant", "content": str}
    """
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    # Include last 6 turns to stay within token limits
    for turn in history[-6:]:
        messages.append({"role": turn["role"], "content": turn["content"]})
    messages.append({"role": "user", "content": user_message})
    return messages


def get_response(user_message: str, history: list) -> str:
    """
    Main entry point. Returns the bot's response string.
    history: list of {"role": "user"/"assistant", "content": str}
    """
    mode = get_api_mode()

    if mode == "demo":
        return _demo_response(user_message)

    messages = build_api_messages(history, user_message)

    if mode == "openai":
        return _openai_response(messages)
    if mode == "groq":
        return _groq_response(messages)

    return _demo_response(user_message)
