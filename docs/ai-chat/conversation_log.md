# AI Conversation Log (Claude Code)

This is the log of my conversation with **Claude Code** (Anthropic's AI coding assistant) while building this project.
The original conversation was in Turkish.

- **My messages** are copied word for word (original Turkish), with an English translation.
- **The AI's replies** are summarised, because some of them were long code explanations.

The full code explanation the AI gave me (line by line, in Turkish) is summarised in step 8.

---

## 1. Understanding the assignment

**Me:** *(pasted the capstone assignment text)* "hoca böyle bir şey verdi napmamızı istiyo"
> *The teacher gave us this. What does he want us to do?*

**AI:** Explained the requirements: a useful Python application, GenAI allowed but I am responsible for the result, and the deliverables (source code, README, GenAI evidence, video or written guide). It also said the defense will include questions about every line, and that my existing repository (`alo-paket`, a Next.js project) is not suitable because the project must be in Python.

## 2. The AI interviews me (I asked it to)

**Me:** "bana önce sıra sıra soru sor hoca ne istiyomuş nasıl yapalım diye"
> *First ask me questions one by one about what the teacher wants and how we should do it.*

**AI asked, I answered:**

| Question | My answer |
|---|---|
| Alone or in a group? | Alone |
| Python level? | Beginner |
| Topic idea? | I have my own idea |
| Interface? | Web interface |
| Use an AI API inside the app? | Yes, a paid API |
| Time until the deadline? | Less than 1 week |
| Presentation format? | Video (2-4 min) |

## 3. My project idea

**Me:** "dropshipping yapanlar için trend ürün bulma uygulaması"
> *A trend product finder app for people who do dropshipping.*

**AI asked, I decided:**

| Question | My decision |
|---|---|
| Where does the trend data come from? | **CSV + Google Trends** (I rejected the "AI-only" option because the AI could invent products) |
| Which features? | Trend score + ranking, profit calculator, AI product analysis |
| Which AI API? | **Claude (Anthropic)** |
| Interface language? | **English** |

**AI:** Proposed the plan: Streamlit app with 3 tabs, the score formula (40% trend + 35% margin + 25% low competition), the folder structure, and a fallback to CSV data when Google Trends is blocked.

## 4. Repository

**AI:** Asked whether to use a new GitHub repository or a folder in my old repository.

**Me:** "yeni repo açalım" *(Let's open a new repository.)*

I created `trend-product-finder` on GitHub. The GitHub mobile app gave an error ("The data couldn't be read because it is missing"), so I created it in the browser instead.

## 5. Building the app

**AI:** Wrote the code in the structure we planned (`app.py`, `src/` modules, demo CSV with 20 products, tests, README).
It ran the 10 tests (all passed) and opened the app in a browser to check all 3 tabs.
It reported honestly what it could **not** test: live Google Trends (blocked on its server; the fallback to CSV worked) and the Claude API call (no API key available).

## 6. Understanding the code

**Me:** "kodu satır satır türkçe açıkla"
> *Explain the code line by line in Turkish.*

**AI:** Explained every file block by block (see step 8 for a summary), and listed 5 likely defense questions.

## 7. Deploying online

**Me:** "telefonla nasıl çalıştırırım bu kodu" *(How do I run this code on my phone?)*

**AI:** Suggested Streamlit Community Cloud. I signed up with Google, connected GitHub, and deployed the app.
The "Create app" button did not work on my phone, so the AI gave me a direct deploy link, which worked.

**Me:** "açıldı çalışıyor" *(It opened, it works.)*

Live app: <https://cc7jgcghg4-cell-trend-product-finder-app-rgcn5m.streamlit.app/>

**Me:** "bilgisayarda nasıl açıcam kodu" *(How do I open the code on a computer?)*

**AI:** Gave step-by-step Windows/Mac instructions (install Python with "Add to PATH", download the ZIP, `pip install -r requirements.txt`, `streamlit run app.py`) and common errors.

## 8. Summary of the code explanation

| File | What I learned |
|---|---|
| `src/data_loader.py` | `Path(__file__)` avoids hard-coded paths; the CSV is validated (missing columns, non-numbers, wrong competition values, price > 0) with a custom `ProductDataError` |
| `src/trends.py` | Google Trends accepts max 5 keywords per request, so keywords are sent in batches; any error falls back to the CSV values so the app never crashes |
| `src/scoring.py` | All three parts are normalised to 0-100 before the weighted sum; trend has the highest weight because the goal is finding *trending* products |
| `src/profit.py` | `@dataclass` for a clean result object; "max ad cost per sale" = net profit + current ad cost |
| `src/ai_analyzer.py` | System prompt with fixed sections; errors are caught from most specific (invalid key, rate limit) to most general; `stop_reason == "refusal"` is checked |
| `app.py` | Streamlit re-runs the whole script on every click, so `@st.cache_data` stops repeated Google requests and `st.session_state` keeps the AI answer |
| `tests/test_core.py` | Tests run without internet or cost; `pytest.raises` checks that wrong input gives an error |

## 9. Submission

**Me:** "kaynak kodları olarak verileceğine emin misin biz derste diğer assignmentları böyle vermiyoduk"
> *Are you sure it should be submitted as source code? We didn't submit the other assignments like this.*

**AI:** Quoted the assignment ("repository or archive") and compared it with my previous assignment (a single Colab script). Its conclusion: this project needs a structured package with README and `requirements.txt`, so the main submission is the GitHub repository or a ZIP, plus the live link and the video. It also suggested asking the teacher if I am unsure.

---

## My role as the manager of the process

- **I chose** the topic, the data source, the features, the AI provider, the interface and the language.
- **I rejected** the AI-only product suggestion idea because its results could not be verified.
- **I asked** for a line-by-line explanation so I understand and can defend every part of the code.
- **I tested** the app myself on my phone (live deployment) and on my computer.
