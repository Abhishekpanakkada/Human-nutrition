import {
  Bar,
  BarChart,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

const colors = ["#10b981", "#0ea5e9", "#f59e0b"];

function ChartsSection({ recommendation, mealPlan }) {
  const macroData = [
    { name: "Protein", value: Number(recommendation?.protein_grams ?? 0) },
    {
      name: "Carbohydrates",
      value: Number(recommendation?.carbohydrates_grams ?? 0),
    },
    { name: "Fat", value: Number(recommendation?.fat_grams ?? 0) },
  ].filter((item) => item.value > 0);

  const mealCalories = Object.entries(mealPlan).map(([meal, foods]) => ({
    meal,
    calories: foods.reduce((sum, food) => sum + Number(food.Calories ?? food.calories ?? 0), 0),
  }));

  return (
    <div className="grid gap-6 lg:grid-cols-2">
      <ChartCard title="Macronutrient Pie Chart">
        {macroData.length ? (
          <ResponsiveContainer width="100%" height={280}>
            <PieChart>
              <Pie data={macroData} dataKey="value" nameKey="name" outerRadius={92}>
                {macroData.map((entry, index) => (
                  <Cell key={entry.name} fill={colors[index % colors.length]} />
                ))}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        ) : (
          <EmptyChart />
        )}
      </ChartCard>

      <ChartCard title="Calories by Meal">
        {mealCalories.some((item) => item.calories > 0) ? (
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={mealCalories}>
              <XAxis dataKey="meal" />
              <YAxis />
              <Tooltip />
              <Bar dataKey="calories" fill="#10b981" radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        ) : (
          <EmptyChart />
        )}
      </ChartCard>
    </div>
  );
}

function ChartCard({ title, children }) {
  return (
    <section className="card animate-fade-up p-5 sm:p-6">
      <h2 className="text-xl font-bold">{title}</h2>
      <div className="mt-4">{children}</div>
    </section>
  );
}

function EmptyChart() {
  return (
    <div className="flex h-[280px] items-center justify-center rounded-lg border border-dashed border-slate-200 text-sm text-slate-500 dark:border-slate-700 dark:text-slate-400">
      Chart appears after calculation data is available.
    </div>
  );
}

export default ChartsSection;
