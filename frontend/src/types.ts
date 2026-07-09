export type SalaryFormData = {
  job_title: string;
  education_level: string;
  industry: string;
  company_size: string;
  location: string;
  remote_work: string;
  experience_years: number;
  skills_count: number;
  certifications: number;
};

export type CategoryOptions = {
  job_title: string[];
  education_level: string[];
  industry: string[];
  company_size: string[];
  location: string[];
  remote_work: string[];
};

export type MetadataResponse = {
  categories: Partial<CategoryOptions>;
  metrics: Record<string, number | string>;
  feature_columns: string[];
  categorical_columns: string[];
};

export type PredictionResponse = {
  predicted_salary: number;
  source: "model" | "gemini";
  confidence: "high" | "medium" | "low";
  warnings: string[];
  unknown_categories: Record<string, string>;
  model_prediction: number | null;
};

export type UpdateField = <K extends keyof SalaryFormData>(
  field: K,
  value: SalaryFormData[K],
) => void;
