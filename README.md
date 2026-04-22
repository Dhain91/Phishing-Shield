# Phishing Shield

Phishing Shield is a web application that uses machine learning to analyze URLs and determine their risk of being phishing attempts. It evaluates the lexical features of a given URL and provides a risk score, confidence level, and clear reasoning for its prediction.

## Project Structure

The repository is divided into three main components:

- **`backend/`**: A Python-based FastAPI application. It handles incoming URL analysis requests, extracts lexical features, checks against a local whitelist, and queries a pre-trained machine learning model to generate phishing probabilities.
- **`frontend/`**: A modern user interface built with Vue 3, Vite, and Tailwind CSS. It allows users to input URLs, displays the analysis results interactively, and provides visual cues based on the calculated risk score.
- **`research/`**: Contains Jupyter notebooks (e.g., `Data_Exploration.ipynb`) used for initial data exploration, feature engineering, and training the machine learning model using the PhiUSIIL Phishing URL Dataset.

## Key Features

- **Machine Learning Analysis**: Extracts lexical properties (like URL length, special characters, digit ratios, and obfuscation markers) to predict if a URL is malicious.
- **Global Whitelist Guard**: A fast-pass system that immediately verifies and trusts known safe domains, saving computation time and preventing false positives.
- **Nuanced Risk Scoring**: Provides not just a binary "safe/unsafe" label, but a detailed risk score and confidence metric.
- **Modern UI**: A responsive and clean interface built with Vue 3 and Tailwind CSS.

## Getting Started

### Prerequisites

- Node.js (for the frontend)
- Python 3.8+ (for the backend and research notebooks)

### Backend Setup

1. Navigate to the `backend` directory:
   ```bash
   cd backend
   ```
2. Install the required Python packages (it is recommended to use a virtual environment):
   ```bash
   pip install fastapi uvicorn pydantic joblib pandas scikit-learn
   ```
3. Start the FastAPI development server:
   ```bash
   uvicorn main:app --reload
   ```
   The backend API will be available at `http://127.0.0.1:8000`.

### Frontend Setup

1. Navigate to the `frontend` directory:
   ```bash
   cd frontend
   ```
2. Install the Node.js dependencies:
   ```bash
   npm install
   ```
3. Start the Vite development server:
   ```bash
   npm run dev
   ```
   The frontend will be accessible in your browser.

## How It Works

1. The user inputs a URL in the Vue frontend.
2. The frontend sends a POST request to the `/analyze` endpoint on the FastAPI backend.
3. The backend first checks if the domain is in the `whitelist.py`. If it is, it returns a 0% risk score immediately.
4. If not whitelisted, the backend parses the URL to extract various lexical features (e.g., `IsHTTPS`, `NoOfSubDomain`, `ObfuscationRatio`).
5. These features are formatted into a Pandas DataFrame and passed to the loaded Scikit-Learn model (`phishing_model_lexical.pkl`).
6. The model returns a probability, which is scaled into a risk score and returned to the frontend to be displayed to the user.
