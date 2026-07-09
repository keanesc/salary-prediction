import type { CategoryOptions } from "./types";

const optionOrder: Partial<Record<keyof CategoryOptions, string[]>> = {
  education_level: ["High School", "Diploma", "Bachelor", "Master", "PhD"],
  company_size: ["Startup", "Small", "Medium", "Large", "Enterprise"],
  remote_work: ["No", "Hybrid", "Yes"],
};

const optionLabels: Partial<Record<keyof CategoryOptions, Record<string, string>>> = {
  remote_work: {
    No: "On-site",
    Yes: "Remote",
  },
};

function orderValues(field: keyof CategoryOptions, values: string[]) {
  const preferredOrder = optionOrder[field];
  if (!preferredOrder) return values;

  const rank = new Map(preferredOrder.map((value, index) => [value, index]));
  return [...values].sort((a, b) => {
    const aRank = rank.get(a) ?? Number.MAX_SAFE_INTEGER;
    const bRank = rank.get(b) ?? Number.MAX_SAFE_INTEGER;
    if (aRank !== bRank) return aRank - bRank;
    return a.localeCompare(b);
  });
}

export function orderCategoryOptions(options: CategoryOptions): CategoryOptions {
  return {
    job_title: orderValues("job_title", options.job_title),
    education_level: orderValues("education_level", options.education_level),
    industry: orderValues("industry", options.industry),
    company_size: orderValues("company_size", options.company_size),
    location: orderValues("location", options.location),
    remote_work: orderValues("remote_work", options.remote_work),
  };
}

export function getOptionLabel(field: keyof CategoryOptions, value: string) {
  return optionLabels[field]?.[value] ?? value;
}
