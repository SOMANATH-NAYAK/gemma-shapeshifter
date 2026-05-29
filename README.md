# ⚡ Gemma 4 Shape-Shifter Core

An Adaptive Incident Command Center and interactive logic workspace powered entirely on the edge by **Gemma 4 (E4B)** and **LM Studio**.

## 🧠 What it does
Instead of forcing engineers to read massive, unstructured blocks of code or server logs, this application uses local AI to evaluate the algorithmic complexity (e.g., $O(n^2)$ vs $O(1)$) and operational state of the input. It then outputs a strict JSON payload that dynamically morphs the Vanilla JS frontend (colors, animations, layout) to visually communicate system health and logic patterns.

## 🛠️ Tech Stack
* **AI Engine:** Gemma 4 E4B (128k context window, running locally)
* **API Gateway:** LM Studio
* **Backend:** Python (Flask)
* **Frontend:** Vanilla HTML/CSS/JavaScript

## 🚀 How to run it locally
1. Clone this repository.
2. Install Python dependencies: `pip install flask flask-cors openai`.
3. Open **LM Studio**, load the `Gemma 4 E4B` model, and start the Local Server on port `1234`. Set temperature to `0.2`.
4. Run the backend: `python app.py`
5. Open `index.html` in any web browser and paste in an algorithm to watch the UI adapt!