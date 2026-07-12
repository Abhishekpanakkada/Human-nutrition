import axios from "axios";

const defaultApiBaseUrl =
  import.meta.env.VITE_API_BASE_URL ??
  `http://${globalThis.location?.hostname ?? "localhost"}:8000`;

const apiClient = axios.create({
  baseURL: defaultApiBaseUrl,
  headers: {
    "Content-Type": "application/json",
  },
});

export async function calculateNutrition(payload) {
  const response = await apiClient.post("/nutrition/calculate", payload);
  return response.data;
}

export async function calculateAINutritionAdvisor(payload) {
  const response = await apiClient.post("/nutrition/ai-advisor", payload);
  return response.data;
}

export function formatNutritionApiError(error) {
  if (error.response?.data?.detail) {
    const { detail } = error.response.data;

    if (Array.isArray(detail)) {
      return detail
        .map((item) => {
          const location = Array.isArray(item.loc) ? item.loc.join(".") : "request";
          return `${location}: ${item.msg}`;
        })
        .join(" ");
    }

    return typeof detail === "string" ? detail : JSON.stringify(detail);
  }

  if (error.response) {
    return `Request failed with HTTP ${error.response.status}.`;
  }

  if (error.request) {
    return `No response from backend at ${defaultApiBaseUrl}. This is usually a network or CORS issue. Confirm FastAPI is running and the frontend origin is allowed.`;
  }

  return error.message || "Unable to calculate nutrition recommendations.";
}
