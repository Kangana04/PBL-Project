"""
modules/mcq_generator.py
MCQ Generator for EduBot.

Provides a large bank of pre-written MCQs across subjects and difficulty levels.
When an AI API is configured it will also generate custom questions on-the-fly.
"""

import os
import random
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()
GROQ_API_KEY   = os.getenv("GROQ_API_KEY", "").strip()

# ─── Static Question Bank ─────────────────────────────────────────────────────
# Format: { "subject": { "difficulty": [ {q, options, answer, explanation}, ... ] } }

QUESTION_BANK = {
    "Python": {
        "Easy": [
            {
                "question": "Which keyword is used to define a function in Python?",
                "options": ["func", "def", "function", "define"],
                "answer": "def",
                "explanation": "`def` is used to declare a function in Python. Example: `def my_func():`"
            },
            {
                "question": "What is the output of `print(type([]))`?",
                "options": ["<class 'list'>", "<class 'array'>", "<class 'tuple'>", "<class 'dict'>"],
                "answer": "<class 'list'>",
                "explanation": "`[]` creates an empty list; `type([])` returns `<class 'list'>`."
            },
            {
                "question": "Which of the following is a valid Python variable name?",
                "options": ["2name", "my-var", "_myVar", "class"],
                "answer": "_myVar",
                "explanation": "Variable names can start with a letter or underscore. `2name` starts with a digit, `my-var` has a hyphen, and `class` is a reserved keyword."
            },
            {
                "question": "What does `len('hello')` return?",
                "options": ["4", "5", "6", "Error"],
                "answer": "5",
                "explanation": "The string 'hello' has 5 characters, so `len()` returns 5."
            },
            {
                "question": "Which data type is immutable in Python?",
                "options": ["list", "dict", "set", "tuple"],
                "answer": "tuple",
                "explanation": "Tuples are immutable — once created, their elements cannot be changed."
            },
        ],
        "Medium": [
            {
                "question": "What is the output of `[x**2 for x in range(4)]`?",
                "options": ["[1, 4, 9, 16]", "[0, 1, 4, 9]", "[0, 2, 4, 6]", "[1, 2, 3, 4]"],
                "answer": "[0, 1, 4, 9]",
                "explanation": "`range(4)` gives 0,1,2,3. Squaring each: 0,1,4,9."
            },
            {
                "question": "What does `*args` allow in a function?",
                "options": [
                    "Only keyword arguments",
                    "Any number of positional arguments",
                    "Only two arguments",
                    "Default argument values"
                ],
                "answer": "Any number of positional arguments",
                "explanation": "`*args` lets a function accept any number of positional arguments, stored as a tuple."
            },
            {
                "question": "What is the output of `bool(0)` in Python?",
                "options": ["True", "False", "0", "Error"],
                "answer": "False",
                "explanation": "In Python, `0`, empty strings, `None`, and empty collections are falsy."
            },
            {
                "question": "Which module is used for regular expressions in Python?",
                "options": ["regex", "re", "regexp", "string"],
                "answer": "re",
                "explanation": "The `re` module provides regular expression operations in Python."
            },
            {
                "question": "What is a lambda function?",
                "options": [
                    "A function defined with def",
                    "A multi-line anonymous function",
                    "A single-expression anonymous function",
                    "A built-in Python function"
                ],
                "answer": "A single-expression anonymous function",
                "explanation": "Lambda creates small anonymous functions: `lambda x: x * 2`."
            },
        ],
        "Hard": [
            {
                "question": "What does `__slots__` do in a Python class?",
                "options": [
                    "Defines class methods",
                    "Prevents adding new attributes dynamically",
                    "Creates private attributes",
                    "Enables multiple inheritance"
                ],
                "answer": "Prevents adding new attributes dynamically",
                "explanation": "`__slots__` restricts the attributes a class instance can have, saving memory."
            },
            {
                "question": "What is the GIL in Python?",
                "options": [
                    "Global Import Library",
                    "General Iteration Loop",
                    "Global Interpreter Lock",
                    "Generator Internal Logic"
                ],
                "answer": "Global Interpreter Lock",
                "explanation": "The GIL is a mutex that allows only one thread to execute Python bytecode at a time."
            },
            {
                "question": "Which of the following creates a generator?",
                "options": [
                    "def f(): return [x for x in range(10)]",
                    "def f(): yield x for x in range(10)",
                    "def f():\n    for x in range(10): yield x",
                    "f = lambda: range(10)"
                ],
                "answer": "def f():\n    for x in range(10): yield x",
                "explanation": "A function containing `yield` becomes a generator function."
            },
        ],
    },
    "Java": {
        "Easy": [
            {
                "question": "Which method is the entry point of a Java program?",
                "options": ["start()", "main()", "run()", "init()"],
                "answer": "main()",
                "explanation": "Every Java application starts with `public static void main(String[] args)`."
            },
            {
                "question": "Which keyword is used to create an object in Java?",
                "options": ["create", "object", "new", "make"],
                "answer": "new",
                "explanation": "`new` allocates memory and creates an instance: `Dog d = new Dog();`"
            },
            {
                "question": "What is the size of an `int` in Java?",
                "options": ["2 bytes", "4 bytes", "8 bytes", "Depends on the system"],
                "answer": "4 bytes",
                "explanation": "In Java, `int` is always 4 bytes (32 bits), regardless of the platform."
            },
            {
                "question": "Which of these is NOT a Java access modifier?",
                "options": ["public", "private", "protected", "friend"],
                "answer": "friend",
                "explanation": "Java does not have a `friend` keyword; it uses `public`, `private`, `protected`, and default."
            },
            {
                "question": "What does JVM stand for?",
                "options": [
                    "Java Virtual Memory",
                    "Java Variable Machine",
                    "Java Virtual Machine",
                    "Just Verified Model"
                ],
                "answer": "Java Virtual Machine",
                "explanation": "The JVM runs Java bytecode, enabling platform independence."
            },
        ],
        "Medium": [
            {
                "question": "Which interface must be implemented for a class to be sortable by `Collections.sort()`?",
                "options": ["Sortable", "Comparable", "Comparator", "Iterable"],
                "answer": "Comparable",
                "explanation": "Implementing `Comparable<T>` and its `compareTo()` method enables natural ordering."
            },
            {
                "question": "What is method overloading?",
                "options": [
                    "Same method name, different class",
                    "Same method name, different parameters in the same class",
                    "Changing an inherited method",
                    "Calling a method multiple times"
                ],
                "answer": "Same method name, different parameters in the same class",
                "explanation": "Overloading allows multiple methods with the same name but different parameter lists."
            },
        ],
        "Hard": [
            {
                "question": "What is the output when `String a = 'abc'; String b = 'abc'; System.out.println(a == b);`?",
                "options": ["true", "false", "Compilation error", "Runtime error"],
                "answer": "true",
                "explanation": "String literals are pooled. `a` and `b` reference the same object in the string pool, so `==` returns true."
            },
        ],
    },
    "HTML": {
        "Easy": [
            {
                "question": "What does HTML stand for?",
                "options": [
                    "Hyper Text Markup Language",
                    "High Text Machine Language",
                    "Hyper Transfer Markup Language",
                    "Home Text Markup Language"
                ],
                "answer": "Hyper Text Markup Language",
                "explanation": "HTML is the standard markup language for creating web pages."
            },
            {
                "question": "Which tag creates the largest heading?",
                "options": ["<h6>", "<heading>", "<h1>", "<head>"],
                "answer": "<h1>",
                "explanation": "`<h1>` creates the largest heading; `<h6>` is the smallest."
            },
            {
                "question": "Which attribute specifies the URL of an `<a>` link?",
                "options": ["src", "link", "href", "url"],
                "answer": "href",
                "explanation": "The `href` attribute defines the destination URL: `<a href='url'>text</a>`."
            },
            {
                "question": "Which tag is used to insert an image?",
                "options": ["<image>", "<img>", "<src>", "<picture>"],
                "answer": "<img>",
                "explanation": "`<img src='path' alt='text'>` embeds an image in a webpage."
            },
        ],
        "Medium": [
            {
                "question": "Which HTML5 element is used to play audio?",
                "options": ["<media>", "<sound>", "<audio>", "<mp3>"],
                "answer": "<audio>",
                "explanation": "The `<audio>` element embeds sound content. Use `controls` attribute for a player."
            },
            {
                "question": "What is the purpose of the `<!DOCTYPE html>` declaration?",
                "options": [
                    "Defines the character set",
                    "Links an external stylesheet",
                    "Tells the browser the HTML version",
                    "Creates the page title"
                ],
                "answer": "Tells the browser the HTML version",
                "explanation": "`<!DOCTYPE html>` informs the browser that the document uses HTML5."
            },
        ],
        "Hard": [
            {
                "question": "Which attribute makes a form input field required?",
                "options": ["mandatory", "validate", "required", "must"],
                "answer": "required",
                "explanation": "The `required` attribute prevents form submission if the field is empty."
            },
        ],
    },
    "CSS": {
        "Easy": [
            {
                "question": "Which CSS property changes the text color?",
                "options": ["font-color", "text-color", "color", "foreground"],
                "answer": "color",
                "explanation": "The `color` property sets the foreground (text) color: `color: blue;`."
            },
            {
                "question": "How do you select an element with id `main` in CSS?",
                "options": [".main", "#main", "*main", "main"],
                "answer": "#main",
                "explanation": "`#id` is the ID selector. `.class` is for class selectors."
            },
            {
                "question": "Which property sets the space between the border and the content?",
                "options": ["margin", "spacing", "padding", "border-spacing"],
                "answer": "padding",
                "explanation": "Padding is the space inside the border. Margin is outside the border."
            },
        ],
        "Medium": [
            {
                "question": "What does `display: flex` do?",
                "options": [
                    "Hides the element",
                    "Makes children flexible using the Flexbox model",
                    "Floats the element",
                    "Gives the element a fixed width"
                ],
                "answer": "Makes children flexible using the Flexbox model",
                "explanation": "Flexbox makes it easy to align and distribute space among items in a container."
            },
            {
                "question": "Which unit is relative to the font size of the root element?",
                "options": ["em", "rem", "px", "vh"],
                "answer": "rem",
                "explanation": "`rem` is relative to the root `<html>` font size; `em` is relative to the parent."
            },
        ],
        "Hard": [
            {
                "question": "What is the specificity of `#nav .item a`?",
                "options": ["0,1,1,1", "0,1,1,0", "0,0,2,1", "1,1,1,0"],
                "answer": "0,1,1,1",
                "explanation": "1 ID (#nav) = 0,1,0,0; 1 class (.item) = 0,0,1,0; 1 element (a) = 0,0,0,1. Total: 0,1,1,1."
            },
        ],
    },
    "JavaScript": {
        "Easy": [
            {
                "question": "Which keyword declares a block-scoped variable in modern JavaScript?",
                "options": ["var", "let", "variable", "dim"],
                "answer": "let",
                "explanation": "`let` is block-scoped. `var` is function-scoped and prone to hoisting issues."
            },
            {
                "question": "How do you write 'Hello World' to the browser console?",
                "options": [
                    "print('Hello World')",
                    "echo 'Hello World'",
                    "console.log('Hello World')",
                    "document.write('Hello World')"
                ],
                "answer": "console.log('Hello World')",
                "explanation": "`console.log()` outputs messages to the browser's developer console."
            },
            {
                "question": "Which operator checks both value AND type equality?",
                "options": ["==", "=", "===", "!="],
                "answer": "===",
                "explanation": "`===` (strict equality) checks value AND type. `==` only checks value after type coercion."
            },
        ],
        "Medium": [
            {
                "question": "What does `Array.map()` return?",
                "options": [
                    "A new filtered array",
                    "A new array with transformed elements",
                    "The index of a found element",
                    "A boolean"
                ],
                "answer": "A new array with transformed elements",
                "explanation": "`map()` applies a function to each element and returns a new array of same length."
            },
            {
                "question": "What is a closure in JavaScript?",
                "options": [
                    "A way to close the browser",
                    "A function that accesses variables from its outer scope",
                    "An arrow function",
                    "A method to end a loop"
                ],
                "answer": "A function that accesses variables from its outer scope",
                "explanation": "A closure allows a function to remember and access its lexical scope even when invoked outside it."
            },
        ],
        "Hard": [
            {
                "question": "What is the output of `typeof null`?",
                "options": ["null", "undefined", "object", "boolean"],
                "answer": "object",
                "explanation": "This is a known JavaScript bug. `typeof null` returns `'object'` due to legacy reasons."
            },
        ],
    },
    "Database": {
        "Easy": [
            {
                "question": "What does SQL stand for?",
                "options": [
                    "Structured Query Language",
                    "Simple Query Logic",
                    "System Query Language",
                    "Standard Question Language"
                ],
                "answer": "Structured Query Language",
                "explanation": "SQL is used to communicate with relational databases."
            },
            {
                "question": "Which SQL command retrieves data from a table?",
                "options": ["GET", "FETCH", "SELECT", "RETRIEVE"],
                "answer": "SELECT",
                "explanation": "`SELECT * FROM table;` retrieves all records from a table."
            },
            {
                "question": "Which constraint ensures all values in a column are unique?",
                "options": ["NOT NULL", "PRIMARY KEY", "UNIQUE", "DEFAULT"],
                "answer": "UNIQUE",
                "explanation": "The UNIQUE constraint prevents duplicate values in a column."
            },
            {
                "question": "What does DML stand for?",
                "options": [
                    "Data Manipulation Language",
                    "Data Management Logic",
                    "Database Memory Level",
                    "Data Modeling Language"
                ],
                "answer": "Data Manipulation Language",
                "explanation": "DML includes INSERT, UPDATE, DELETE, and SELECT statements."
            },
        ],
        "Medium": [
            {
                "question": "Which JOIN returns all records from both tables?",
                "options": ["INNER JOIN", "LEFT JOIN", "RIGHT JOIN", "FULL OUTER JOIN"],
                "answer": "FULL OUTER JOIN",
                "explanation": "FULL OUTER JOIN returns all rows from both tables, with NULLs where there's no match."
            },
            {
                "question": "What is a primary key?",
                "options": [
                    "A key that links two tables",
                    "A unique identifier for each record in a table",
                    "The first column in a table",
                    "An encrypted password column"
                ],
                "answer": "A unique identifier for each record in a table",
                "explanation": "A primary key uniquely identifies each row and cannot be NULL or duplicate."
            },
            {
                "question": "What does the GROUP BY clause do?",
                "options": [
                    "Sorts the result set",
                    "Groups rows with the same value for aggregate functions",
                    "Filters rows after grouping",
                    "Joins multiple tables"
                ],
                "answer": "Groups rows with the same value for aggregate functions",
                "explanation": "GROUP BY is used with aggregate functions (COUNT, SUM, AVG) to group results."
            },
        ],
        "Hard": [
            {
                "question": "In which normal form is a relation if it has no transitive dependencies?",
                "options": ["1NF", "2NF", "3NF", "BCNF"],
                "answer": "3NF",
                "explanation": "3NF eliminates transitive dependencies: non-key attributes depend only on the primary key."
            },
            {
                "question": "What is a deadlock in a database?",
                "options": [
                    "When a table is deleted",
                    "When two transactions wait for each other's locks",
                    "When a query takes too long",
                    "When the database crashes"
                ],
                "answer": "When two transactions wait for each other's locks",
                "explanation": "A deadlock occurs when Transaction A waits for Transaction B's lock, and B waits for A's."
            },
        ],
    },
    "Computer Networks": {
        "Easy": [
            {
                "question": "What does IP stand for?",
                "options": ["Internet Protocol", "Internal Process", "Input Port", "Integrated Program"],
                "answer": "Internet Protocol",
                "explanation": "IP is the principal protocol for routing data packets across networks."
            },
            {
                "question": "How many layers does the OSI model have?",
                "options": ["4", "5", "6", "7"],
                "answer": "7",
                "explanation": "The OSI model has 7 layers: Physical, Data Link, Network, Transport, Session, Presentation, Application."
            },
            {
                "question": "What does DNS stand for?",
                "options": [
                    "Domain Name System",
                    "Data Network Service",
                    "Digital Node Switch",
                    "Direct Name Server"
                ],
                "answer": "Domain Name System",
                "explanation": "DNS translates human-readable domain names (like google.com) to IP addresses."
            },
        ],
        "Medium": [
            {
                "question": "Which protocol is connection-oriented?",
                "options": ["UDP", "ICMP", "TCP", "ARP"],
                "answer": "TCP",
                "explanation": "TCP establishes a connection (3-way handshake) before data transfer, ensuring reliability."
            },
            {
                "question": "What is the default port for HTTPS?",
                "options": ["80", "21", "443", "22"],
                "answer": "443",
                "explanation": "HTTPS uses port 443. HTTP uses port 80, FTP uses 21, SSH uses 22."
            },
            {
                "question": "What is subnetting?",
                "options": [
                    "Dividing a network into smaller sub-networks",
                    "Connecting two networks via a bridge",
                    "Encrypting network packets",
                    "Increasing network bandwidth"
                ],
                "answer": "Dividing a network into smaller sub-networks",
                "explanation": "Subnetting partitions a network to improve performance, security, and IP address management."
            },
        ],
        "Hard": [
            {
                "question": "Which algorithm is used for shortest path routing in OSPF?",
                "options": ["Bellman-Ford", "Dijkstra's", "Floyd-Warshall", "Prim's"],
                "answer": "Dijkstra's",
                "explanation": "OSPF uses Dijkstra's Shortest Path First algorithm to calculate the best route."
            },
        ],
    },
    "AI & Machine Learning": {
        "Easy": [
            {
                "question": "Which of the following is a supervised learning algorithm?",
                "options": ["K-Means", "DBSCAN", "Linear Regression", "PCA"],
                "answer": "Linear Regression",
                "explanation": "Linear Regression is supervised — it learns from labelled (input, output) pairs."
            },
            {
                "question": "What does 'overfitting' mean in machine learning?",
                "options": [
                    "Model is too simple",
                    "Model performs well on training but poorly on new data",
                    "Model has too few parameters",
                    "Model trains too slowly"
                ],
                "answer": "Model performs well on training but poorly on new data",
                "explanation": "Overfitting means the model memorises training data and fails to generalise."
            },
            {
                "question": "Which activation function outputs values between 0 and 1?",
                "options": ["ReLU", "Tanh", "Sigmoid", "Softmax"],
                "answer": "Sigmoid",
                "explanation": "Sigmoid maps any value to (0, 1), useful for binary classification output layers."
            },
        ],
        "Medium": [
            {
                "question": "What is the purpose of a train/test split?",
                "options": [
                    "To speed up training",
                    "To evaluate model performance on unseen data",
                    "To reduce the dataset size",
                    "To visualise data"
                ],
                "answer": "To evaluate model performance on unseen data",
                "explanation": "Holding out a test set ensures evaluation on data the model has never seen."
            },
            {
                "question": "Which technique prevents overfitting by randomly dropping neurons during training?",
                "options": ["Batch Normalization", "Early Stopping", "Dropout", "Weight Decay"],
                "answer": "Dropout",
                "explanation": "Dropout randomly sets neuron outputs to 0 during training, forcing the network to learn robust features."
            },
            {
                "question": "What does CNN stand for?",
                "options": [
                    "Clustered Neural Network",
                    "Convolutional Neural Network",
                    "Connected Node Network",
                    "Cyclic Neural Network"
                ],
                "answer": "Convolutional Neural Network",
                "explanation": "CNNs use convolutional layers to automatically detect spatial features in images."
            },
        ],
        "Hard": [
            {
                "question": "What is the vanishing gradient problem?",
                "options": [
                    "Gradients become very large during backprop",
                    "Gradients become near zero in early layers, slowing learning",
                    "The loss function becomes 0 too quickly",
                    "The model forgets earlier training examples"
                ],
                "answer": "Gradients become near zero in early layers, slowing learning",
                "explanation": "In deep networks, gradients shrink as they propagate back, making early layers learn very slowly. ReLU and residual connections help."
            },
        ],
    },
}

SUBJECT_LIST = list(QUESTION_BANK.keys())
DIFFICULTY_LIST = ["Easy", "Medium", "Hard"]


def get_questions(subject: str, difficulty: str, num_questions: int) -> list:
    """
    Return a list of MCQ dicts for the given subject and difficulty.
    Falls back to available questions if requested count exceeds the bank.
    """
    pool = QUESTION_BANK.get(subject, {}).get(difficulty, [])
    if not pool:
        # Fallback: gather all difficulties for this subject
        all_q = []
        for d in DIFFICULTY_LIST:
            all_q.extend(QUESTION_BANK.get(subject, {}).get(d, []))
        pool = all_q

    if not pool:
        return []

    # Shuffle and pick
    sampled = random.sample(pool, min(num_questions, len(pool)))
    return sampled


def _api_generate(subject: str, difficulty: str, num_questions: int) -> list | None:
    """
    Try to generate MCQs via AI API.
    Returns list of dicts or None on failure.
    """
    prompt = (
        f"Generate {num_questions} multiple-choice questions about '{subject}' "
        f"at '{difficulty}' difficulty level for college students.\n\n"
        "Format each question EXACTLY like this JSON array:\n"
        '[\n  {"question": "...", "options": ["A", "B", "C", "D"], "answer": "A", "explanation": "..."}\n]\n\n'
        "Return ONLY valid JSON, nothing else."
    )
    raw = None
    try:
        if OPENAI_API_KEY:
            import openai, json
            client = openai.OpenAI(api_key=OPENAI_API_KEY)
            resp = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=1200,
                temperature=0.7,
            )
            raw = resp.choices[0].message.content.strip()
        elif GROQ_API_KEY:
            from groq import Groq
            import json
            client = Groq(api_key=GROQ_API_KEY)
            resp = client.chat.completions.create(
                model="llama3-8b-8192",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=1200,
                temperature=0.7,
            )
            raw = resp.choices[0].message.content.strip()

        if raw:
            import json, re
            # Extract JSON array from the response
            match = re.search(r'\[.*\]', raw, re.DOTALL)
            if match:
                questions = json.loads(match.group())
                return questions
    except Exception:
        pass
    return None


def generate_mcqs(subject: str, difficulty: str, num_questions: int, use_api: bool = True) -> dict:
    """
    Main MCQ generation entry point.
    Returns:
      - questions: list of dicts
      - mode: 'api' | 'bank'
      - subject, difficulty
    """
    questions = None
    mode = "bank"

    if use_api and (OPENAI_API_KEY or GROQ_API_KEY):
        questions = _api_generate(subject, difficulty, num_questions)
        if questions:
            mode = "api"

    if not questions:
        questions = get_questions(subject, difficulty, num_questions)
        mode = "bank"

    return {
        "questions": questions,
        "mode": mode,
        "subject": subject,
        "difficulty": difficulty,
    }
