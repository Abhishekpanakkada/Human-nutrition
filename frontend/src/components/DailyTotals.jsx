const totalCards = [
  ["Calories", "Total Calories", "target_calories", "Calories", ""],
  ["Protein", "Total Protein", "protein_grams", "Protein", "g"],
  [
    "Carbohydrates",
    "Total Carbohydrates",
    "carbohydrates_grams",
    "Carbohydrates",
    "g",
  ],
  ["Fat", "Total Fat", "fat_grams", "Fat", "g"],
  ["Fiber", "Total Fiber", null, "Fiber", "g"],
];

function DailyTotals({ recommendation, dailyTotals }) {
  return (
    <section className="card animate-fade-up p-5 sm:p-6">
      <p className="text-sm font-semibold text-emerald-600 dark:text-emerald-300">
        Daily Totals
      </p>
      <div className="mt-4 grid gap-3 sm:grid-cols-5">
        {totalCards.map(([apiKey, legacyKey, fallbackKey, label, suffix]) => {
          const value =
            dailyTotals?.[apiKey] ??
            dailyTotals?.[legacyKey] ??
            recommendation?.[fallbackKey];
          return (
            <div
              key={label}
              className="rounded-lg border border-slate-100 bg-slate-50 p-3 dark:border-slate-800 dark:bg-slate-950"
            >
              <p className="text-xs text-slate-500 dark:text-slate-400">{label}</p>
              <p className="mt-1 text-lg font-bold">
                {value === undefined || value === null
                  ? "--"
                  : `${Number(value).toFixed(1)}${suffix}`}
              </p>
            </div>
          );
        })}
      </div>
    </section>
  );
}

export default DailyTotals;
