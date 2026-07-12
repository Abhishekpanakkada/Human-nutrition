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

## AI Nutrition Advisor

The app includes an AI-powered Personalized Nutrition Recommendation page. It is available from the frontend header as `AI Nutrition Advisor` and uses a dedicated backend endpoint:

```text
POST /nutrition/ai-advisor
```

The advisor accepts:

- Age
- Gender
- Height in centimeters
- Weight in kilograms
- Activity level: sedentary, lightly active, moderately active, very active
- Goal: weight loss, weight gain, muscle gain, maintenance
- Dietary preference: vegetarian or non-vegetarian

It returns:

- BMI
- BMI category
- Daily calorie target
- Daily protein target
- Personalized nutrition advice summary
- Top recommended foods with calories, protein, carbohydrates, fat, fiber, and a recommendation reason
- Meal-style recommendations grouped into Breakfast, Lunch, and Dinner

### Recommendation Algorithm

The recommendation engine uses the cleaned USDA nutrition dataset at `dataset/foods.csv`. The available nutritional feature columns are:

- `Calories`
- `Protein`
- `Carbohydrates`
- `Fat`
- `Fiber`

For each advisor request, the backend:

1. Loads and cleans the food dataset.
2. Applies dietary filtering.
   - Vegetarian requests include foods classified as vegan or vegetarian by keyword-based food-name matching.
   - Non-vegetarian requests include all available dietary categories.
3. Applies a common-food layer so recommendations favor foods an average person could build meals around, such as chicken, eggs, fish, rice, oats, milk, yogurt, lentils, chickpeas, beans, nuts, potatoes, bread, and similar daily-diet staples.
4. Removes foods that are not useful for normal meal planning, such as beverages, soft drinks, coffee, tea, energy drinks, powders, isolates, sweeteners, raw/unprepared ingredients, rare seafood, specialty USDA entries, and other low-value ingredient rows.
5. Applies goal-specific filters.
   - Muscle gain requires at least 10 g protein and favors protein-dense foods.
   - Weight gain requires at least 100 kcal and favors calorie-dense foods.
   - Weight loss requires meaningful protein and fiber while keeping calories controlled.
   - Maintenance favors balanced foods with meaningful nutrition.
6. Builds a goal-specific nutrient target vector from the user's calorie target and protein target.
7. Scores each food with a weighted formula:

```text
Final Score = (40% Protein Score)
            + (25% Goal Match Score)
            + (20% Fiber Score)
            + (15% Cosine Similarity Score)
```

8. Sorts foods by final score and returns the top matches with a goal-specific explanation and a meal-style grouping.

The current engine is deterministic and does not train or persist a model. It uses filtering plus weighted similarity ranking over the nutrition feature space, which keeps recommendations explainable and lightweight.

### BMI Calculation

BMI is calculated as:

```text
BMI = weight_kg / (height_m ^ 2)
```

Categories:

- Underweight: BMI less than 18.5
- Normal: BMI from 18.5 to less than 25
- Overweight: BMI from 25 to less than 30
- Obese: BMI 30 or higher

### TDEE Calculation

The backend estimates basal metabolic rate with the Mifflin-St Jeor equation:

```text
Male BMR = (10 * weight_kg) + (6.25 * height_cm) - (5 * age) + 5
Female BMR = (10 * weight_kg) + (6.25 * height_cm) - (5 * age) - 161
```

TDEE is calculated as:

```text
TDEE = BMR * activity_multiplier
```

Activity multipliers:

- Sedentary: 1.2
- Lightly active: 1.375
- Moderately active: 1.55
- Very active: 1.9

Goal adjustments:

- Weight loss: TDEE - 500 calories
- Maintenance: TDEE
- Weight gain: TDEE + 300 calories
- Muscle gain: TDEE + 300 calories

Daily protein targets are estimated from body weight and goal-specific grams per kilogram.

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
