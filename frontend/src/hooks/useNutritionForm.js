import { useState } from "react";

const initialValues = {
  age: "",
  gender: "male",
  height_cm: "",
  weight_kg: "",
  activity_level: "moderate",
  goal: "maintain",
  dietary_preference: "vegetarian",
  allergies: "",
  medical_conditions: "",
};

function splitOptionalList(value) {
  return value
    .split(",")
    .map((item) => item.trim())
    .filter(Boolean);
}

function validate(values) {
  const nextErrors = {};
  const numericFields = [
    ["age", "Age"],
    ["height_cm", "Height"],
    ["weight_kg", "Weight"],
  ];

  numericFields.forEach(([field, label]) => {
    const value = Number(values[field]);
    if (!Number.isFinite(value) || value <= 0) {
      nextErrors[field] = `${label} must be greater than zero.`;
    }
  });

  return nextErrors;
}

export function useNutritionForm(onSubmit) {
  const [values, setValues] = useState(initialValues);
  const [errors, setErrors] = useState({});

  const updateField = (event) => {
    const { name, value } = event.target;
    setValues((current) => ({ ...current, [name]: value }));
    setErrors((current) => ({ ...current, [name]: "" }));
  };

  const handleSubmit = (event) => {
    event.preventDefault();
    const nextErrors = validate(values);
    setErrors(nextErrors);

    if (Object.keys(nextErrors).length > 0) {
      return;
    }

    onSubmit({
      ...values,
      age: Number(values.age),
      height_cm: Number(values.height_cm),
      weight_kg: Number(values.weight_kg),
      allergies: splitOptionalList(values.allergies),
      medical_conditions: splitOptionalList(values.medical_conditions),
    });
  };

  return {
    values,
    errors,
    updateField,
    handleSubmit,
  };
}
