import { useNutritionForm } from "../hooks/useNutritionForm.js";

const selectOptions = {
  gender: [
    ["male", "Male"],
    ["female", "Female"],
  ],
  activity_level: [
    ["sedentary", "Sedentary"],
    ["light", "Light"],
    ["moderate", "Moderate"],
    ["active", "Active"],
    ["very_active", "Very Active"],
  ],
  goal: [
    ["lose_fat", "Lose Fat"],
    ["maintain", "Maintain"],
    ["gain_muscle", "Gain Muscle"],
  ],
  dietary_preference: [
    ["vegetarian", "Vegetarian"],
    ["non_vegetarian", "Non Vegetarian"],
  ],
};

function NutritionForm({ onSubmit, isLoading }) {
  const { values, errors, updateField, handleSubmit } =
    useNutritionForm(onSubmit);

  return (
    <form onSubmit={handleSubmit} className="card animate-fade-up p-5 sm:p-6">
      <div className="mb-6">
        <p className="text-sm font-semibold text-emerald-600 dark:text-emerald-300">
          Nutrition Form
        </p>
        <h2 className="mt-1 text-2xl font-bold">Your profile</h2>
      </div>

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
          onChange={updateField}
          suffix="cm"
        />
        <Input
          label="Weight"
          name="weight_kg"
          type="number"
          value={values.weight_kg}
          error={errors.weight_kg}
          onChange={updateField}
          suffix="kg"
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
        <Select
          label="Dietary Preference"
          name="dietary_preference"
          value={values.dietary_preference}
          options={selectOptions.dietary_preference}
          onChange={updateField}
        />
        <Input
          label="Allergies"
          name="allergies"
          value={values.allergies}
          onChange={updateField}
          placeholder="peanuts, shellfish"
        />
        <div className="sm:col-span-2">
          <Input
            label="Medical Conditions"
            name="medical_conditions"
            value={values.medical_conditions}
            onChange={updateField}
            placeholder="diabetes, hypertension"
          />
        </div>
      </div>

      <button
        type="submit"
        disabled={isLoading}
        className="mt-6 w-full rounded-lg bg-emerald-600 px-5 py-3 text-sm font-semibold text-white shadow-lg shadow-emerald-600/20 transition hover:-translate-y-0.5 hover:bg-emerald-500 disabled:cursor-not-allowed disabled:opacity-60"
      >
        {isLoading ? "Calculating..." : "Calculate Recommendations"}
      </button>
    </form>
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

export default NutritionForm;
