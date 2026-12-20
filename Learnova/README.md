# 🎓 Learnova – AI-Powered Study Assistant

A complete, modern, and fully functional AI-powered study assistant built with **Python** and **Streamlit**. Designed for B.Tech / B.Sc Computer Science students to learn smarter.

---

## ✨ Features

| Feature | Description |
|---|---|
| 🤖 AI Chatbot | Ask CS questions; get clear, beginner-friendly answers with code examples |
| 📝 Notes Summarizer | Paste notes → get bullet-point summary + keywords |
| 📋 MCQ Generator | Auto-generate multiple-choice questions per subject & difficulty |
| 🎯 Quiz Practice | Interactive quizzes with scoring, grades, and answer review |
| 📅 Study Planner | Schedule tasks, set goals, track completion with charts |
| 📊 Dashboard | Analytics: score trends, subject distribution, task progress |

---

## 🛠️ Technology Stack

- **Python 3.10+**
- **Streamlit** – Web UI
- **Pandas / NumPy** – Data handling
- **Plotly** – Interactive charts
- **SQLite** – Persistent storage (quiz history, study tasks)
- **python-dotenv** – Environment variable management
- **OpenAI / Groq API** *(optional)* – AI-powered responses

---

## 📁 Project Structure

```
Learnova/
├── app.py                  # Main Streamlit application
├── requirements.txt        # Python dependencies
├── README.md               # This file
├── .env.example            # Environment variable template
├── gitignore.txt           # Git ignore rules (rename to .gitignore)
├── database/
│   └── db_manager.py       # SQLite operations (quiz history, tasks)
├── modules/
│   ├── chatbot.py          # AI chatbot logic + demo knowledge base
│   ├── summarizer.py       # Notes summarizer (extractive + API)
│   ├── mcq_generator.py    # MCQ question bank + API generation
│   ├── quiz_manager.py     # Quiz state management and scoring
│   ├── study_planner.py    # Study planner business logic
│   └── analytics.py       # Dashboard analytics aggregation
├── dataset/
│   └── sample_questions.csv  # 40+ pre-written MCQs
├── assets/                 # Static assets (screenshots, etc.)
└── tests/                  # Unit tests
```

---

## 🚀 Installation & Setup

### 1. Prerequisites
- Python 3.10 or higher
- pip (Python package manager)

### 2. Clone or Download the Project
```bash
# If using git
git clone <repository_url>
cd Learnova

# Or simply navigate to the EduBot folder
cd path/to/Learnova
```

### 3. Create a Virtual Environment (Recommended)
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 4. Install Dependencies
```bash
pip install -r requirements.txt
```

### 5. Configure API Keys (Optional)
Copy the example environment file and add your keys:

```bash
# Windows
copy .env.example .env

# macOS / Linux
cp .env.example .env
```

Edit `.env`:
```
# For OpenAI GPT-3.5 / GPT-4
OPENAI_API_KEY=sk-...

# OR for Groq (free tier with LLaMA3)
GROQ_API_KEY=gsk_...
```

> **Note:** Learnova works perfectly without any API key in **Demo Mode**, using its built-in educational knowledge base.

### 6. Run the Application
```bash
streamlit run app.py
```

The application will open automatically at **http://localhost:8501**

---

## 🎮 Usage Guide

### AI Chatbot
1. Click **🤖 AI Chatbot** in the sidebar
2. Type any CS question in the input box
3. Use quick-topic buttons for fast access
4. Click **Clear Chat** to reset the conversation

### Notes Summarizer
1. Click **📝 Notes Summarizer**
2. Paste your study notes in the text area
3. Adjust the number of key points with the slider
4. Click **Generate Summary**
5. Download the summary as a `.txt` file

### MCQ Generator
1. Click **📋 MCQ Generator**
2. Select subject, difficulty, and number of questions
3. Click **Generate MCQs**
4. View questions with correct answers and explanations

### Quiz Practice
1. Click **🎯 Quiz Practice**
2. Configure subject, difficulty, and question count
3. Click **Start Quiz**
4. Answer each question and navigate with Previous/Next
5. Click **Submit Quiz** when done
6. Review your answers and see your grade

### Study Planner
1. Click **📅 Study Planner**
2. Expand **Add New Study Task**
3. Fill in subject, topic, date, and goal
4. Use **Mark Done** to complete tasks
5. View progress charts by subject

### Dashboard
1. Click **📊 Dashboard**
2. View all analytics: score trends, subject distribution, task completion

---

## 🔧 Troubleshooting

| Issue | Solution |
|---|---|
| `ModuleNotFoundError` | Run `pip install -r requirements.txt` |
| App not loading | Ensure you're running `streamlit run app.py` from the `Learnova/` folder |
| API errors | Check your `.env` file; the app falls back to Demo Mode automatically |
| Database errors | Delete `database/learnova.db` and restart to reset |

---

## 📚 Supported Subjects

- 🐍 Python Programming
- ☕ Java Programming
- 🌐 HTML & CSS
- 📜 JavaScript
- 🗄️ Database Management (SQL / DBMS)
- 🔗 Computer Networks
- 🤖 Artificial Intelligence & Machine Learning

---

## 🎯 Demo Mode

When no API key is configured, EduBot runs in **Demo Mode**:
- Rich, pre-written answers for all supported subjects
- Code examples included in responses
- Full quiz and planner functionality
- Clearly labelled with a 🔶 badge in the sidebar

---

## 📄 License

This project is developed for educational purposes. Free to use and modify for academic submissions.

---

## 👨‍💻 Developed By

**Learnova Development Team**  
B.Tech Information Technology  
© 2026 Learnova – AI-Powered Study Assistant
