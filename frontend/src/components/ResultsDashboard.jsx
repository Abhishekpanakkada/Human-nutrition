const metrics = [
  ["bmi", "BMI"],
  ["bmi_category", "BMI Category"],
  ["bmr", "BMR"],
  ["tdee", "TDEE"],
  ["target_calories", "Calories"],
  ["protein_grams", "Protein"],
  ["carbohydrates_grams", "Carbohydrates"],
  ["fat_grams", "Fat"],
];

function ResultsDashboard({ recommendation }) {
  return (
    <section className="card animate-fade-up p-5 sm:p-6">
      <div className="mb-5 flex items-center justify-between">
        <div>
          <p className="text-sm font-semibold text-emerald-600 dark:text-emerald-300">
            Results
          </p>
          <h2 className="mt-1 text-2xl font-bold">Dashboard</h2>
        </div>
      </div>

      <div className="grid gap-3 sm:grid-cols-2">
        {metrics.map(([key, label]) => (
          <div
            key={key}
            className="rounded-lg border border-slate-100 bg-slate-50 p-4 dark:border-slate-800 dark:bg-slate-950"
          >
            <p className="text-xs font-medium uppercase text-slate-500 dark:text-slate-400">
              {label}
            </p>
            <p className="mt-2 text-2xl font-bold">
              {formatValue(key, recommendation?.[key])}
            </p>
          </div>
        ))}
      </div>
    </section>
  );
}

function formatValue(key, value) {
  if (value === undefined || value === null || value === "") {
    return "--";
  }
  if (key === "bmi_category") {
    return value;
  }
  const suffix = key.includes("grams") ? "g" : "";
  return `${Number(value).toLocaleString(undefined, {
    maximumFractionDigits: 1,
  })}${suffix}`;
}

export default ResultsDashboard;
