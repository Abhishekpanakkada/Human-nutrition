# Human Nutrition Recommendation System

A production-oriented full-stack starter project for personalized nutrition recommendations.

The project uses a modular backend layout so the REST API, nutrition calculations, database layer, and future machine learning modules can evolve cleanly.

## Tech Stack

- Frontend: React + Vite
- Backend: FastAPI
- Database: SQLite with SQLAlchemy
- Architecture: REST API
- Environment: Python virtual environment

## Project Structure

```text
Human-nutrition/
|-- backend/
|   |-- app/
|   |   |-- api/
|   |   |-- database/
|   |   |-- ml/
|   |   |-- models/
|   |   |-- nutrition/
|   |   |-- schemas/
|   |   |-- services/
|   |   |-- tests/
|   |   |-- utils/
|   |   |-- config.py
|   |   `-- main.py
|   `-- requirements.txt
|-- dataset/
|   |-- foods.csv
|   `-- raw/
|-- frontend/
|   |-- src/
|   |   |-- assets/
|   |   |-- components/
|   |   |-- hooks/
|   |   |-- pages/
|   |   |-- services/
|   |   |-- App.jsx
|   |   `-- main.jsx
|   |-- index.html
|   |-- package.json
|   `-- vite.config.js
|-- .gitignore
`-- README.md
```

## Dataset

The cleaned food dataset is stored at `dataset/foods.csv`.

Source:

- USDA FoodData Central Data Downloads
- Dataset used: SR Legacy, April 2018 CSV
- Download URL: https://fdc.nal.usda.gov/fdc-datasets/FoodData_Central_sr_legacy_food_csv_2018-04.zip
- Source page: https://fdc.nal.usda.gov/download-datasets/

The cleaned CSV contains these columns only:

- `Food Name`
- `Calories`
- `Protein`
- `Carbohydrates`
- `Fat`
- `Fiber`

Values are extracted from FoodData Central nutrient IDs:

- `1008`: Energy, kcal
- `1003`: Protein, g
- `1005`: Carbohydrate by difference, g
- `1004`: Total lipid/fat, g
- `1079`: Total dietary fiber, g

## Backend Setup

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Frontend Setup

```bash
cd frontend
npm install
npm run dev
```
