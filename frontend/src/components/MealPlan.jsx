const meals = ["Breakfast", "Lunch", "Snack", "Dinner"];

function MealPlan({ mealPlan }) {
  return (
    <section className="animate-fade-up">
      <div className="mb-5">
        <p className="text-sm font-semibold text-emerald-600 dark:text-emerald-300">
          Meal Plan
        </p>
        <h2 className="mt-1 text-2xl font-bold">Recommended foods</h2>
      </div>

      <div className="grid gap-5 lg:grid-cols-2">
        {meals.map((meal) => (
          <article key={meal} className="card p-5">
            <h3 className="text-xl font-bold">{meal}</h3>
            <div className="mt-4 space-y-3">
              {(mealPlan?.[meal] ?? []).length ? (
                mealPlan[meal].map((food) => (
                  <FoodRow key={`${meal}-${food["Food Name"] ?? food.food_name}`} food={food} />
                ))
              ) : (
                <p className="rounded-lg border border-dashed border-slate-200 p-4 text-sm text-slate-500 dark:border-slate-700 dark:text-slate-400">
                  Meal foods will appear when the backend response includes meal
                  plan data.
                </p>
              )}
            </div>
          </article>
        ))}
      </div>
    </section>
  );
}

function FoodRow({ food }) {
  const name = food["Food Name"] ?? food.food_name;
  const quantity = food["Quantity (grams)"] ?? food.quantity_grams;

  return (
    <div className="rounded-lg border border-slate-100 bg-slate-50 p-4 dark:border-slate-800 dark:bg-slate-950">
      <div className="flex flex-col gap-2 sm:flex-row sm:items-start sm:justify-between">
        <p className="font-semibold">{name}</p>
        <p className="rounded-lg bg-emerald-100 px-3 py-1 text-xs font-bold text-emerald-800 dark:bg-emerald-400/10 dark:text-emerald-200">
          {quantity ?? "--"}g
        </p>
      </div>
      <div className="mt-3 grid grid-cols-3 gap-2 text-xs text-slate-600 dark:text-slate-300 sm:grid-cols-6">
        <Nutrient label="Cal" value={food.Calories ?? food.calories} />
        <Nutrient label="Protein" value={food.Protein ?? food.protein} />
        <Nutrient label="Carbs" value={food.Carbohydrates ?? food.carbohydrates} />
        <Nutrient label="Fat" value={food.Fat ?? food.fat} />
        <Nutrient label="Fiber" value={food.Fiber ?? food.fiber} />
      </div>
    </div>
  );
}

function Nutrient({ label, value }) {
  return (
    <div>
      <p className="text-slate-400">{label}</p>
      <p className="font-semibold text-slate-800 dark:text-slate-100">
        {value === undefined ? "--" : Number(value).toFixed(1)}
      </p>
    </div>
  );
}

export default MealPlan;
