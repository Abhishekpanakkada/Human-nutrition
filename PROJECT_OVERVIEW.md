# Project Overview

## Purpose

Human Nutrition Recommendation System is a full-stack nutrition planner. Users enter body metrics, activity level, goal, dietary preference, allergies, and medical conditions. The app returns BMI, BMR, TDEE, calorie and macronutrient targets, daily totals, charts, and a generated meal plan.

## Project Structure

```text
backend/   FastAPI application, nutrition logic, schemas, service layer, database scaffolding
frontend/  React + Vite + Tailwind single-page application
dataset/   Cleaned USDA food CSV plus raw FoodData Central downloads
```

Key files:

- `backend/app/main.py`: FastAPI app setup, CORS, router registration, health check, dietary food error handler.
- `backend/app/api/nutrition.py`: Nutrition API route.
- `backend/app/schemas/nutrition.py`: Pydantic request and response schemas.
- `backend/app/services/nutrition_service.py`: Coordinates nutrition calculations and meal-plan generation.
- `backend/app/nutrition/`: BMI/BMR/TDEE/macros, food loading, filtering, classification, and meal optimization.
- `frontend/src/App.jsx`: Main UI composition and API submission flow.
- `frontend/src/services/nutritionApi.js`: Axios client and API error formatting.
- `frontend/src/components/`: Form, dashboard, totals, charts, meal plan, header, hero, loading, and error UI.
- `dataset/foods.csv`: Cleaned food dataset used by the backend.

## Frontend

The frontend is a React 19 single-page app built with Vite, Tailwind CSS, Axios, and Recharts.

Current UI features:

- Sticky header with light/dark mode toggle.
- Hero section with a call-to-action that scrolls to the form.
- Nutrition profile form for age, gender, height, weight, activity level, goal, dietary preference, allergies, and medical conditions.
- Client-side validation for positive age, height, and weight.
- Loading state while recommendations are calculated.
- API error display, including FastAPI validation errors and network/CORS failures.
- Results dashboard for BMI, BMI category, BMR, TDEE, target calories, protein, carbohydrates, and fat.
- Daily totals cards for calories, protein, carbohydrates, fat, and fiber.
- Recharts macronutrient pie chart and calories-by-meal bar chart.
- Meal-plan cards for Breakfast, Lunch, Snack, and Dinner with food quantity and nutrient details.

The frontend posts to `POST /nutrition/calculate`. The API base URL defaults to `http://<current-hostname>:8000` and can be overridden with `VITE_API_BASE_URL`.

Note: the frontend form currently offers `vegetarian` and `non_vegetarian`; the backend schema also supports `vegan`.

## Backend

The backend is a FastAPI app with a modular layout.

Implemented backend areas:

- `main.py` creates the FastAPI app using settings from `config.py`.
- CORS allows `http://localhost:5173` and `http://127.0.0.1:5173`.
- `InsufficientDietaryFoodsError` is mapped to HTTP 422.
- `/health` returns `{"status": "ok"}`.
- Nutrition calculation is routed through `app.services.nutrition_service.calculate_nutrition_recommendation`.

Nutrition logic:

- BMI and BMI category are calculated from height and weight.
- BMR uses the Mifflin-St Jeor equation.
- TDEE applies activity multipliers for sedentary, light, moderate, active, and very active levels.
- Target calories adjust TDEE by goal: lose fat, maintain, or gain muscle.
- Macronutrients are calculated from body weight and target calories.
- Food data is loaded from `dataset/foods.csv`, validated, converted to numeric nutrient values, and cached.
- Foods are cleaned by removing missing nutrients, zero-calorie rows, and duplicate names.
- Dietary filtering is keyword-based and classifies foods as Vegan, Vegetarian, or Non-Vegetarian.
- Foods are categorized as High Protein, High Carbohydrate, Healthy Fat, High Fiber, or Balanced Foods.
- Meal generation splits daily targets across Breakfast, Lunch, Snack, and Dinner.
- Serving quantities are optimized with projected gradient descent against calorie, protein, carbohydrate, and fat targets.

## APIs

### `GET /health`

Returns backend health status.

Response:

```json
{"status": "ok"}
```

### `POST /nutrition/calculate`

Calculates nutrition recommendations and generates a meal plan.

Request body:

```json
{
  "age": 30,
  "gender": "male",
  "height_cm": 175,
  "weight_kg": 75,
  "activity_level": "moderate",
  "goal": "maintain",
  "dietary_preference": "vegetarian",
  "allergies": [],
  "medical_conditions": []
}
```

Supported enum values:

- `gender`: `male`, `female`
- `activity_level`: `sedentary`, `light`, `moderate`, `active`, `very_active`
- `goal`: `lose_fat`, `maintain`, `gain_muscle`
- `dietary_preference`: `vegetarian`, `vegan`, `non_vegetarian`

Response includes:

- `bmi`
- `bmi_category`
- `bmr`
- `tdee`
- `target_calories`
- `protein_grams`
- `carbohydrates_grams`
- `fat_grams`
- `meal_plan`
- `daily_totals`

## Database Models

The project has database scaffolding but no implemented database models yet.

- `backend/app/database/base.py` defines a SQLAlchemy `DeclarativeBase`.
- `backend/app/database/session.py` creates an engine and `SessionLocal`.
- Default `DATABASE_URL` is `sqlite:///./nutrition.db`.
- `backend/app/models/` contains only placeholder files.
- No API route currently reads from or writes to the database.
- The active food source is the CSV file at `dataset/foods.csv`.

## Data

The cleaned dataset is `dataset/foods.csv` with these columns:

- `Food Name`
- `Calories`
- `Protein`
- `Carbohydrates`
- `Fat`
- `Fiber`

Raw USDA FoodData Central archives and extracted CSVs are stored under `dataset/raw/`.

## Current Feature Status

Implemented:

- Full-stack nutrition recommendation flow.
- BMI, BMR, TDEE, calorie target, and macronutrient calculations.
- CSV-backed food loading and validation.
- Dietary preference filtering.
- Deterministic meal-plan generation with optimized gram quantities.
- Results dashboard, daily totals, charts, meal cards, loading states, error states, and dark mode.

Scaffolded or not yet implemented:

- SQLAlchemy database models.
- Persistence of users, recommendations, foods, or meal plans.
- Automated tests beyond empty test package scaffolding.
- Allergy and medical-condition filtering in the meal generator; these fields are accepted by the API but not currently used in recommendation logic.
- Machine learning modules; `backend/app/ml/` exists as a placeholder.
