# ReviewSense Pro — Amazon Product Review Sentiment Analyzer

An AI-powered Amazon product review sentiment analyzer featuring dual-dashboards for customers and employees. It processes review datasets to classify sentiments, monitor defect clusters, track seller risks, and run live AI-based classifications.

## 🚀 Features
- **Dual Dashboards**: Mode switches between a client-focused review viewer and an internal employee monitoring tool.
- **Sentiment Analytics**: Doughnut & line charts visualization using Chart.js. Includes interactive filters (All, Positive, Negative, Neutral).
- **Automated Defect Clustering**: Groups negative reviews into actionable defect types (build quality, connectivity, safety, etc.).
- **Live AI Classifier**: Evaluates custom-input reviews to output instant sentiment, aspects, and product verdicts.
- **Data Export**: Generates and downloads defect analysis reviews as CSV.

---

## 🛠️ Setup & Running

### Prerequisites
- Python 3.9+ installed and in system PATH.

### 1. One-time Installation
Double-click `setup.bat` or run:
```bash
pip install -r requirements.txt
python -c "import nltk; nltk.download('stopwords'); nltk.download('punkt')"
```

### 2. Start the Server
Double-click `start_server.bat` or run:
```bash
cd backend
python app.py
```
The Flask API starts at `http://localhost:5000/api`.

### 3. Open Frontend
Open `frontend/index.html` in any browser.

---

## 📁 Repository Structure
- `backend/`: Flask API, preprocessors, ML models (VADER sentiment & clustering).
- `frontend/`: Single Page Application (HTML, CSS, Vanilla JS, Chart.js).
- `requirements.txt`: Python package requirements.
- `setup.bat` & `start_server.bat`: Quick execution batch files.
