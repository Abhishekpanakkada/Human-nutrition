import { useMemo, useRef, useState } from "react";

import ChartsSection from "./components/ChartsSection.jsx";
import DailyTotals from "./components/DailyTotals.jsx";
import ErrorAlert from "./components/ErrorAlert.jsx";
import Header from "./components/Header.jsx";
import Hero from "./components/Hero.jsx";
import LoadingSpinner from "./components/LoadingSpinner.jsx";
import MealPlan from "./components/MealPlan.jsx";
import NutritionForm from "./components/NutritionForm.jsx";
import ResultsDashboard from "./components/ResultsDashboard.jsx";
import AINutritionAdvisor from "./pages/AINutritionAdvisor.jsx";
import {
  calculateNutrition,
  formatNutritionApiError,
} from "./services/nutritionApi.js";

const emptyMealPlan = {
  Breakfast: [],
  Lunch: [],
  Snack: [],
  Dinner: [],
};

function App() {
  const formRef = useRef(null);
  const [activePage, setActivePage] = useState("planner");
  const [isDarkMode, setIsDarkMode] = useState(false);
  const [recommendation, setRecommendation] = useState(null);
  const [mealPlan, setMealPlan] = useState(emptyMealPlan);
  const [dailyTotals, setDailyTotals] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState("");

  const pageClassName = useMemo(
    () => (isDarkMode ? "dark min-h-screen" : "min-h-screen"),
    [isDarkMode],
  );

  const handleGetStarted = () => {
    formRef.current?.scrollIntoView({ behavior: "smooth", block: "start" });
  };

  const handleSubmit = async (payload) => {
    setIsLoading(true);
    setError("");

    try {
      const response = await calculateNutrition(payload);
      setRecommendation(response);
      setMealPlan(response.meals ?? response.meal_plan ?? emptyMealPlan);
      setDailyTotals(response.daily_totals ?? null);
    } catch (apiError) {
      setError(formatNutritionApiError(apiError));
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className={pageClassName}>
      <main className="min-h-screen bg-slate-50 text-slate-950 transition-colors duration-500 dark:bg-slate-950 dark:text-white">
        <Header
          activePage={activePage}
          isDarkMode={isDarkMode}
          onNavigate={setActivePage}
          onToggleDarkMode={() => setIsDarkMode((current) => !current)}
        />
        {activePage === "ai-advisor" ? (
          <AINutritionAdvisor />
        ) : (
          <>
            <Hero onGetStarted={handleGetStarted} />

            <section
              ref={formRef}
              className="mx-auto grid w-full max-w-7xl gap-6 px-4 py-10 sm:px-6 lg:grid-cols-[0.95fr_1.05fr] lg:px-8"
            >
              <NutritionForm onSubmit={handleSubmit} isLoading={isLoading} />

              <div className="space-y-6">
                {error ? <ErrorAlert message={error} /> : null}
                {isLoading ? <LoadingSpinner /> : null}
                <ResultsDashboard recommendation={recommendation} />
                <DailyTotals
                  recommendation={recommendation}
                  dailyTotals={dailyTotals}
                />
              </div>
            </section>

            <section className="mx-auto w-full max-w-7xl px-4 pb-12 sm:px-6 lg:px-8">
              <ChartsSection recommendation={recommendation} mealPlan={mealPlan} />
            </section>

            <section className="mx-auto w-full max-w-7xl px-4 pb-16 sm:px-6 lg:px-8">
              <MealPlan mealPlan={mealPlan} />
            </section>
          </>
        )}
      </main>
    </div>
  );
}

export default App;
