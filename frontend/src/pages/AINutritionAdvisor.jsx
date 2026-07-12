import { useState } from "react";

import ErrorAlert from "../components/ErrorAlert.jsx";
import LoadingSpinner from "../components/LoadingSpinner.jsx";
import {
  calculateAINutritionAdvisor,
  formatNutritionApiError,
} from "../services/nutritionApi.js";

const initialValues = {
  age: "",
  gender: "male",
  height_cm: "",
  weight_kg: "",
  activity_level: "moderate",
  goal: "maintenance",
  dietary_preference: "vegetarian",
};

const selectOptions = {
  gender: [
    ["male", "Male"],
    ["female", "Female"],
  ],
  activity_level: [
    ["sedentary", "Sedentary"],
    ["light", "Lightly Active"],
    ["moderate", "Moderately Active"],
    ["very_active", "Very Active"],
  ],
  goal: [
    ["weight_loss", "Weight Loss"],
    ["weight_gain", "Weight Gain"],
    ["muscle_gain", "Muscle Gain"],
    ["maintenance", "Maintenance"],
  ],
  dietary_preference: [
    ["vegetarian", "Vegetarian"],
    ["non_vegetarian", "Non-Vegetarian"],
  ],
};

function AINutritionAdvisor() {
  const [values, setValues] = useState(initialValues);
  const [errors, setErrors] = useState({});
  const [recommendation, setRecommendation] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [apiError, setApiError] = useState("");

  const updateField = (event) => {
    const { name, value } = event.target;
    setValues((current) => ({ ...current, [name]: value }));
    setErrors((current) => ({ ...current, [name]: "" }));
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    const nextErrors = validate(values);
    setErrors(nextErrors);

    if (Object.keys(nextErrors).length > 0) {
      return;
    }

    setIsLoading(true);
    setApiError("");

    try {
      const response = await calculateAINutritionAdvisor({
        ...values,
        age: Number(values.age),
        height_cm: Number(values.height_cm),
        weight_kg: Number(values.weight_kg),
      });
      setRecommendation(response);
    } catch (error) {
      setApiError(formatNutritionApiError(error));
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="mx-auto w-full max-w-7xl px-4 py-10 sm:px-6 lg:px-8">
      <section className="mb-8">
        <p className="text-sm font-semibold text-emerald-600 dark:text-emerald-300">
          AI Nutrition Advisor
        </p>
        <h2 className="mt-2 max-w-3xl text-3xl font-bold tracking-normal sm:text-4xl">
          Personalized food recommendations from your nutrition profile.
        </h2>
      </section>

      <div className="grid gap-6 lg:grid-cols-[0.9fr_1.1fr]">
        <form onSubmit={handleSubmit} className="card p-5 sm:p-6">
          <div className="grid gap-4 sm:grid-cols-2">
            <Input
              label="Age"
              name="age"
              type="number"
              value={values.age}
              error={errors.age}
              onChange={updateField}
            />
            <Select
              label="Gender"
              name="gender"
              value={values.gender}
              options={selectOptions.gender}
              onChange={updateField}
            />
            <Input
              label="Height"
              name="height_cm"
              type="number"
              value={values.height_cm}
              error={errors.height_cm}
              suffix="cm"
              onChange={updateField}
            />
            <Input
              label="Weight"
              name="weight_kg"
              type="number"
              value={values.weight_kg}
              error={errors.weight_kg}
              suffix="kg"
              onChange={updateField}
            />
            <Select
              label="Activity Level"
              name="activity_level"
              value={values.activity_level}
              options={selectOptions.activity_level}
              onChange={updateField}
            />
            <Select
              label="Goal"
              name="goal"
              value={values.goal}
              options={selectOptions.goal}
              onChange={updateField}
            />
            <div className="sm:col-span-2">
              <Select
                label="Dietary Preference"
                name="dietary_preference"
                value={values.dietary_preference}
                options={selectOptions.dietary_preference}
                onChange={updateField}
              />
            </div>
          </div>

          <button
            type="submit"
            disabled={isLoading}
            className="mt-6 w-full rounded-lg bg-emerald-600 px-5 py-3 text-sm font-semibold text-white shadow-lg shadow-emerald-600/20 transition hover:-translate-y-0.5 hover:bg-emerald-500 disabled:cursor-not-allowed disabled:opacity-60"
          >
            {isLoading ? "Generating..." : "Generate AI Recommendations"}
          </button>
        </form>

        <div className="space-y-6">
          {apiError ? <ErrorAlert message={apiError} /> : null}
          {isLoading ? <LoadingSpinner /> : null}
          <SummaryCards recommendation={recommendation} />
          <NutritionAdvice summary={recommendation?.nutrition_summary} />
          <MealRecommendations
            meals={recommendation?.meal_recommendations ?? null}
          />
          <RecommendedFoods foods={recommendation?.recommended_foods ?? []} />
        </div>
      </div>
    </div>
  );
}

function validate(values) {
  const nextErrors = {};
  [
    ["age", "Age"],
    ["height_cm", "Height"],
    ["weight_kg", "Weight"],
  ].forEach(([field, label]) => {
    const value = Number(values[field]);
    if (!Number.isFinite(value) || value <= 0) {
      nextErrors[field] = `${label} must be greater than zero.`;
    }
  });
  return nextErrors;
}

function SummaryCards({ recommendation }) {
  const cards = [
    ["BMI", recommendation?.bmi, ""],
    ["BMI Category", recommendation?.bmi_category, ""],
    ["Daily Calories", recommendation?.daily_calorie_target, " kcal"],
    ["Daily Protein", recommendation?.daily_protein_target, "g"],
  ];

  return (
    <section className="card p-5 sm:p-6">
      <p className="text-sm font-semibold text-emerald-600 dark:text-emerald-300">
        Recommendation Summary
      </p>
      <div className="mt-4 grid gap-3 sm:grid-cols-2">
        {cards.map(([label, value, suffix]) => (
          <div
            key={label}
            className="rounded-lg border border-slate-100 bg-slate-50 p-4 dark:border-slate-800 dark:bg-slate-950"
          >
            <p className="text-xs font-medium uppercase text-slate-500 dark:text-slate-400">
              {label}
            </p>
            <p className="mt-2 text-2xl font-bold">
              {formatSummaryValue(value, suffix)}
            </p>
          </div>
        ))}
      </div>
    </section>
  );
}

function NutritionAdvice({ summary }) {
  return (
    <section className="card p-5 sm:p-6">
      <p className="text-sm font-semibold text-emerald-600 dark:text-emerald-300">
        Personalized Advice
      </p>
      <p className="mt-3 text-sm leading-6 text-slate-600 dark:text-slate-300">
        {summary ??
          "Your nutrition advice summary will appear after recommendations are generated."}
      </p>
    </section>
  );
}

function MealRecommendations({ meals }) {
  const mealNames = ["Breakfast", "Lunch", "Dinner"];

  return (
    <section>
      <div className="mb-4">
        <p className="text-sm font-semibold text-emerald-600 dark:text-emerald-300">
          Meal-Style Recommendations
        </p>
        <h3 className="mt-1 text-2xl font-bold">Build your day</h3>
      </div>

      <div className="grid gap-4">
        {mealNames.map((mealName) => {
          const foods = meals?.[mealName] ?? [];
          return (
            <article key={mealName} className="card p-5">
              <h4 className="text-lg font-bold">{mealName}</h4>
              <div className="mt-3 space-y-3">
                {foods.length ? (
                  foods.map((food) => (
                    <CompactFood key={`${mealName}-${food.food_name}`} food={food} />
                  ))
                ) : (
                  <p className="text-sm text-slate-500 dark:text-slate-400">
                    Foods will appear after calculation.
                  </p>
                )}
              </div>
            </article>
          );
        })}
      </div>
    </section>
  );
}

function CompactFood({ food }) {
  return (
    <div className="rounded-lg border border-slate-100 bg-slate-50 p-3 dark:border-slate-800 dark:bg-slate-950">
      <div className="flex flex-col gap-2 sm:flex-row sm:items-start sm:justify-between">
        <p className="font-semibold">{food.food_name}</p>
        <p className="text-xs font-bold text-emerald-700 dark:text-emerald-300">
          {Number(food.calories).toFixed(0)} kcal
        </p>
      </div>
      <p className="mt-1 text-xs text-slate-500 dark:text-slate-400">
        {Number(food.protein).toFixed(1)}g protein ·{" "}
        {Number(food.fiber).toFixed(1)}g fiber
      </p>
    </div>
  );
}

function RecommendedFoods({ foods }) {
  return (
    <section>
      <div className="mb-4">
        <p className="text-sm font-semibold text-emerald-600 dark:text-emerald-300">
          Top Recommended Foods
        </p>
        <h3 className="mt-1 text-2xl font-bold">Food matches</h3>
      </div>

      <div className="grid gap-4">
        {foods.length ? (
          foods.map((food) => <FoodCard key={food.food_name} food={food} />)
        ) : (
          <div className="card p-5 text-sm text-slate-500 dark:text-slate-400">
            Recommended foods will appear after calculation.
          </div>
        )}
      </div>
    </section>
  );
}

function FoodCard({ food }) {
  return (
    <article className="card p-5">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
        <div>
          <h4 className="text-lg font-bold">{food.food_name}</h4>
          <p className="mt-2 text-sm leading-6 text-slate-600 dark:text-slate-300">
            {food.reason}
          </p>
        </div>
        <span className="w-fit rounded-lg bg-emerald-100 px-3 py-1 text-xs font-bold text-emerald-800 dark:bg-emerald-400/10 dark:text-emerald-200">
          {Number(food.calories).toFixed(1)} kcal
        </span>
      </div>

      <div className="mt-4 grid grid-cols-2 gap-3 text-sm sm:grid-cols-4">
        <Nutrient label="Protein" value={food.protein} suffix="g" />
        <Nutrient label="Carbs" value={food.carbohydrates} suffix="g" />
        <Nutrient label="Fat" value={food.fat} suffix="g" />
        <Nutrient label="Fiber" value={food.fiber} suffix="g" />
      </div>
    </article>
  );
}

function Nutrient({ label, value, suffix }) {
  return (
    <div className="rounded-lg border border-slate-100 bg-slate-50 p-3 dark:border-slate-800 dark:bg-slate-950">
      <p className="text-xs text-slate-500 dark:text-slate-400">{label}</p>
      <p className="mt-1 font-bold">
        {Number(value).toFixed(1)}
        {suffix}
      </p>
    </div>
  );
}

function Input({ label, error, suffix, ...props }) {
  return (
    <label className="block">
      <span className="label">{label}</span>
      <div className="relative mt-1">
        <input className="field" {...props} />
        {suffix ? (
          <span className="pointer-events-none absolute right-3 top-1/2 -translate-y-1/2 text-xs font-medium text-slate-400">
            {suffix}
          </span>
        ) : null}
      </div>
      {error ? <span className="mt-1 block text-xs text-rose-500">{error}</span> : null}
    </label>
  );
}

function Select({ label, options, ...props }) {
  return (
    <label className="block">
      <span className="label">{label}</span>
      <select className="field mt-1" {...props}>
        {options.map(([value, text]) => (
          <option key={value} value={value}>
            {text}
          </option>
        ))}
      </select>
    </label>
  );
}

function formatSummaryValue(value, suffix) {
  if (value === undefined || value === null || value === "") {
    return "--";
  }
  if (typeof value === "string") {
    return value;
  }
  return `${Number(value).toLocaleString(undefined, {
    maximumFractionDigits: 1,
  })}${suffix}`;
}

export default AINutritionAdvisor;
