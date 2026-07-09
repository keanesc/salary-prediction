import { useEffect, useState } from 'react';
import { AnimatePresence } from 'framer-motion';
import StepOne from './components/StepOne';
import StepTwo from './components/StepTwo';
import StepThree from './components/StepThree';
import ResultStep from './components/ResultStep';
import { fetchMetadata, fetchPrediction } from './api';
import { orderCategoryOptions } from './options';
import type { CategoryOptions, PredictionResponse, SalaryFormData } from './types';
import './App.css';

const emptyOptions: CategoryOptions = {
  job_title: [],
  education_level: [],
  industry: [],
  company_size: [],
  location: [],
  remote_work: [],
};

function App() {
  const [step, setStep] = useState(1);
  const [prediction, setPrediction] = useState<PredictionResponse | null>(null);
  const [options, setOptions] = useState<CategoryOptions>(emptyOptions);
  const [isLoading, setIsLoading] = useState(false);
  const [isMetadataLoading, setIsMetadataLoading] = useState(true);
  const [metadataError, setMetadataError] = useState<string | null>(null);
  const [predictionError, setPredictionError] = useState<string | null>(null);

  const [formData, setFormData] = useState<SalaryFormData>({
    job_title: "",
    education_level: "",
    industry: "",
    company_size: "",
    location: "",
    remote_work: "",
    experience_years: 5,
    skills_count: 10,
    certifications: 2
  });

  useEffect(() => {
    let isCurrent = true;

    fetchMetadata()
      .then((data) => {
        if (!isCurrent) return;
        setOptions(orderCategoryOptions({ ...emptyOptions, ...data.categories }));
      })
      .catch((err: unknown) => {
        if (!isCurrent) return;
        setMetadataError(err instanceof Error ? err.message : "Failed to load prediction metadata.");
      })
      .finally(() => {
        if (isCurrent) setIsMetadataLoading(false);
      });

    return () => {
      isCurrent = false;
    };
  }, []);

  const updateField = <K extends keyof SalaryFormData>(field: K, value: SalaryFormData[K]) => {
    setFormData(prev => ({ ...prev, [field]: value }));
  };

  const submitForm = async () => {
    setIsLoading(true);
    setPredictionError(null);
    try {
      const data = await fetchPrediction(formData);
      setPrediction(data);
      setStep(4);
    } catch (err: unknown) {
      setPredictionError(err instanceof Error ? err.message : 'An unexpected error occurred');
      setStep(4);
    } finally {
      setIsLoading(false);
    }
  };

  const nextStep = () => setStep(s => Math.min(s + 1, 3));
  const prevStep = () => setStep(s => Math.max(s - 1, 1));
  const resetFlow = () => {
    setPrediction(null);
    setPredictionError(null);
    setStep(1);
  };

  return (
    <div className="app-container">
      <div className="header">
        <div className="eyebrow">Salary Intelligence</div>
        <h1>Know your worth.</h1>
      </div>

      <div className="wizard-card">
        <AnimatePresence mode="wait">
          {step === 1 && (
            <StepOne 
              key="step1"
              formData={formData} 
              options={options}
              updateField={updateField} 
              nextStep={nextStep} 
              isMetadataLoading={isMetadataLoading}
              metadataError={metadataError}
            />
          )}
          {step === 2 && (
            <StepTwo 
              key="step2"
              formData={formData} 
              updateField={updateField} 
              nextStep={nextStep} 
              prevStep={prevStep}
            />
          )}
          {step === 3 && (
            <StepThree 
              key="step3"
              formData={formData} 
              options={options}
              updateField={updateField} 
              prevStep={prevStep} 
              submitForm={submitForm}
              isLoading={isLoading}
            />
          )}
          {step === 4 && (
            <ResultStep 
              key="result"
              prediction={prediction}
              error={predictionError}
              resetFlow={resetFlow}
            />
          )}
        </AnimatePresence>
      </div>

      {step < 4 && (
        <div className="global-footer">
          STEP {step} OF 3
        </div>
      )}
    </div>
  );
}

export default App;
