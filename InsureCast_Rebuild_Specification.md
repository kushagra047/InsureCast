# InsureCast — Rebuild Specification

> **Purpose:** This document is the source of truth for rebuilding InsureCast from scratch with an AI coding assistant.
>
> **Known historical facts:** InsureCast was a Python + Flask machine-learning application intended to estimate insurance costs. The original project files, dataset, exact model, metrics, and frontend implementation are currently unavailable.
>
> **Important:** Treat all implementation choices below as a proposed rebuild plan, not as claims about what the original project used. Do not fabricate model accuracy, dataset size, training results, or deployment status.

---

## 1. Project summary

**Project name:** InsureCast  
**Project category:** Machine Learning / Predictive Analytics  
**Application type:** Web application  
**Core purpose:** Estimate an individual's insurance cost from relevant input attributes using a trained machine-learning regression model.

### User journey

1. The user opens the InsureCast web application.
2. The user enters the required personal and insurance-related attributes.
3. The frontend validates the inputs.
4. The frontend sends the data to the Flask backend.
5. The backend validates and preprocesses the data in the same way as during model training.
6. The trained regression model predicts an estimated insurance cost.
7. The application displays the estimate with a clear explanation that it is not an official insurance quote.

---

## 2. Proposed technology stack

Keep the rebuild close to the known original stack unless there is a strong technical reason to change it.

| Layer | Proposed technology |
|---|---|
| Programming language | Python |
| Backend/API | Flask |
| Machine learning | scikit-learn |
| Data handling | pandas, NumPy |
| Model persistence | joblib |
| Frontend | HTML, CSS, JavaScript |
| Charts (optional) | Chart.js |
| Testing | pytest |
| Version control | Git |

Do not introduce React, Next.js, a database, authentication, Docker, or cloud services unless they solve a demonstrated requirement. Build a working and understandable MVP first.

---

## 3. Prediction inputs

The following are **proposed features** based on a common public insurance-cost regression dataset. Verify that the chosen dataset actually contains these columns before implementing the model.

| Feature | Suggested input | Validation |
|---|---|---|
| Age | Number | Positive integer within dataset-supported range |
| Sex | Select | Only categories present in the dataset |
| BMI | Number | Positive; enforce a sensible documented range |
| Children/dependents | Number | Non-negative integer |
| Smoker | Select | Only categories present in the dataset |
| Region | Select | Only categories present in the dataset |

Do not silently assume these are the original InsureCast fields. If a different dataset is selected, update the form, preprocessing, documentation, and tests to match it.

### Input validation

- Reject missing required values.
- Reject non-numeric values for numeric fields.
- Reject negative age, BMI, or dependent counts.
- Reject unsupported category values.
- Return clear, field-specific error messages.
- Never trust frontend validation alone; validate again in Flask.

---

## 4. Dataset and data governance

The original dataset is unavailable. Select a legitimate, documented dataset suitable for educational insurance-cost prediction.

Before training:

1. Record the dataset name and original source URL in `data/README.md`.
2. Record the dataset license or usage terms where available.
3. Keep the original downloaded file unchanged in `data/raw/`.
4. Store cleaned or transformed data separately in `data/processed/`.
5. Inspect column names, data types, missing values, duplicates, category values, and target distribution.
6. Confirm the target column represents insurance charges/cost.
7. Do not create fake records and present them as real data.
8. Do not claim that the dataset represents all insurers, policies, or populations.

If the original data cannot legally or reliably be obtained, document the limitation and use a clearly labelled educational sample dataset only for development.

---

## 5. Machine-learning workflow

Build a reproducible training pipeline.

### Step 1: Exploratory data analysis

- Inspect dataset shape and column types.
- Check missing values and duplicate rows.
- Review numerical distributions and categorical frequencies.
- Examine relationships between input features and the target.
- Identify unusual values and possible outliers.
- Create a small set of useful visualizations.

### Step 2: Preprocessing

Use a scikit-learn `Pipeline` and `ColumnTransformer` where appropriate.

- Handle missing numerical and categorical values explicitly.
- Scale numerical features if required by the selected algorithm.
- One-hot encode categorical features.
- Ensure training and prediction use exactly the same preprocessing.
- Fit preprocessing only on the training data to avoid data leakage.

### Step 3: Train baseline models

Start with a simple baseline, then compare a small number of suitable regression algorithms, for example:

- Linear Regression
- Random Forest Regressor
- Gradient Boosting Regressor

Do not add algorithms merely to make the project look advanced.

### Step 4: Evaluation

Use a reproducible train/test split. Consider cross-validation on the training data for model selection.

Report at least:

- MAE (Mean Absolute Error)
- RMSE (Root Mean Squared Error)
- R² score

Explain what each metric means. Compare models on the same split or validation strategy. Select a model based on measured performance and reasonable complexity, not on the highest-looking score alone.

**Never hardcode or invent evaluation metrics.** Generate them from the actual training run and save the results.

### Step 5: Save the model

Save the complete fitted preprocessing-and-model pipeline as one artifact where possible.

Suggested artifact:
`models/insurance_cost_pipeline.joblib`

Also save a machine-readable training report containing:

- Dataset source and version/date accessed
- Target column
- Feature columns
- Train/test split details
- Random seed
- Model name and configuration
- Evaluation metrics
- Training timestamp
- Package versions

Only load trusted model artifacts. Do not load arbitrary `.joblib` files from untrusted sources.

---

## 6. Flask backend requirements

Create a Flask application with a clean separation between routes, validation, prediction logic, and configuration.

### Suggested API

#### `GET /api/health`

Returns whether the API is running and whether the model artifact loaded successfully.

Example response:

```json
{
  "status": "ok",
  "model_loaded": true
}
```

#### `POST /api/predict`

Accepts validated JSON input and returns a prediction.

Example request (illustrative only; categories must match the selected dataset):

```json
{
  "age": 30,
  "sex": "male",
  "bmi": 25.5,
  "children": 1,
  "smoker": "no",
  "region": "northwest"
}
```

Example response (illustrative format only; do not copy the number as a real result):

```json
{
  "predicted_cost": 1234.56,
  "currency": "USD"
}
```

### Backend behaviour

- Load the trained pipeline once when the application starts.
- Validate request structure and values.
- Use the exact feature names and order expected by the pipeline.
- Return JSON consistently.
- Use appropriate HTTP status codes.
- Handle missing model files with a clear server-side error.
- Do not expose stack traces, local paths, secrets, or internal exceptions to users.
- Log useful diagnostic details without logging unnecessary personal input data.
- Do not retrain the model every time a prediction is requested.

Suggested status codes:

| Status | Meaning |
|---|---|
| 200 | Prediction successful |
| 400 | Invalid or missing input |
| 404 | Unknown API route |
| 405 | Unsupported HTTP method |
| 500 | Unexpected server-side failure |
| 503 | Model unavailable |

---

## 7. Frontend requirements

Build a clean, responsive interface with a professional insurance/finance visual identity.

### Required screens or sections

1. **Header:** InsureCast name and simple navigation.
2. **Hero section:** Explain that the app estimates insurance costs using machine learning.
3. **Prediction form:** Clearly labelled fields, sensible defaults only where safe, and inline validation.
4. **Result area:** Display the predicted cost prominently after a successful API response.
5. **Explanation:** State that the result is an estimate based on the selected dataset and model.
6. **Footer:** Include project attribution and a concise educational-use disclaimer.

### UX requirements

- Show loading feedback while the prediction is running.
- Prevent accidental repeated submissions while a request is in progress.
- Display understandable validation and server errors.
- Preserve user inputs if the API request fails.
- Work on desktop and mobile screens.
- Use accessible labels, keyboard-friendly controls, and sufficient contrast.
- Do not display fake prediction results before the user submits the form.
- Do not imply that InsureCast sells insurance or provides an official insurer quote.

### Result presentation

Display:
- Estimated cost
- Currency and time basis only if supported by the dataset/documentation
- A short explanation of what the estimate represents
- A visible disclaimer

Do not invent a monthly/annual basis or currency. Determine these from the dataset and document them. If the dataset target is in USD, label it USD; do not silently convert it to INR.

---

## 8. Suggested project structure

```text
InsureCast/
│
├── app.py
├── config.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── README.md
│
├── notebooks/
│   └── exploratory_analysis.ipynb
│
├── src/
│   ├── __init__.py
│   ├── data_preprocessing.py
│   ├── train.py
│   ├── evaluate.py
│   ├── predict.py
│   └── validation.py
│
├── models/
│   └── insurance_cost_pipeline.joblib
│
├── reports/
│   └── model_metrics.json
│
├── templates/
│   └── index.html
│
├── static/
│   ├── css/
│   │   └── style.css
│   ├── js/
│   │   └── app.js
│   └── images/
│
└── tests/
    ├── test_validation.py
    ├── test_prediction.py
    └── test_api.py
```

This is a proposed structure. Keep it simple if a smaller structure is clearer, but do not mix model training, prediction logic, and HTTP route code into one giant file.

---

## 9. Testing checklist

### Data and model

- [ ] Dataset loads successfully.
- [ ] Required columns and target exist.
- [ ] Missing values are handled.
- [ ] Training pipeline runs from a clean environment.
- [ ] Evaluation metrics are generated from real predictions.
- [ ] Saved pipeline can be loaded in a separate process.
- [ ] Prediction output is finite and valid.

### API

- [ ] Health endpoint works.
- [ ] Valid input returns a prediction.
- [ ] Missing fields return a 400 response.
- [ ] Invalid numeric values return a 400 response.
- [ ] Unsupported categories return a 400 response.
- [ ] Missing model artifact is handled safely.
- [ ] Unexpected errors do not expose stack traces.

### Frontend

- [ ] Form fields match backend feature requirements.
- [ ] Invalid input is explained clearly.
- [ ] Loading state works.
- [ ] Prediction result renders correctly.
- [ ] API failure is handled gracefully.
- [ ] Layout works on mobile and desktop.

---

## 10. Security and quality requirements

- Keep secrets and local environment files out of Git.
- Add a `.gitignore` for virtual environments, caches, local data, and secrets.
- Pin or document tested dependency versions.
- Avoid unsafe dynamic code execution.
- Validate all incoming API data.
- Set sensible request-size limits.
- Configure CORS only if frontend and backend are served from different origins.
- Do not collect or store user data unless there is a real requirement and a clear privacy notice.
- Add clear error handling and useful logs.
- Keep functions small and give them descriptive names.

---

## 11. README requirements

The final README must explain:

1. What InsureCast does.
2. The problem it addresses.
3. Features and user workflow.
4. Technology stack.
5. Dataset source, license, target, and feature descriptions.
6. Project folder structure.
7. Environment setup.
8. How to train the model.
9. How to evaluate the model.
10. How to run the Flask application.
11. API request/response examples.
12. Actual evaluation results.
13. Known limitations.
14. Disclaimer.

A new developer should be able to clone the repository, follow the instructions, train the model, and run the application without guessing missing steps.

---

## 12. Build sequence for the AI coding assistant

Work in small, verifiable phases. Do not generate the entire application in one giant step.

### Phase 1 — Inspect and plan
- Confirm the working directory.
- Check available Python version.
- Create the project structure.
- Explain the files that will be created.
- Identify any unresolved dataset decisions.

### Phase 2 — Dataset
- Find and document a suitable dataset.
- Inspect its real columns and target.
- Build data validation and exploratory analysis.
- Do not proceed with assumed columns if the dataset differs.

### Phase 3 — Model
- Build preprocessing and training pipeline.
- Train baseline models.
- Compare real evaluation metrics.
- Save the selected complete pipeline and metrics report.

### Phase 4 — Backend
- Build Flask app and API endpoints.
- Integrate the saved pipeline.
- Add server-side validation and error handling.
- Test endpoints.

### Phase 5 — Frontend
- Build the responsive interface.
- Connect the form to the Flask API.
- Add loading, validation, success, and error states.

### Phase 6 — Integration and testing
- Run the complete application.
- Test valid and invalid inputs.
- Fix integration issues.
- Verify the prediction pipeline works from a clean start.

### Phase 7 — Documentation and delivery
- Complete README and dataset documentation.
- Add actual model metrics.
- Verify setup instructions.
- Review `.gitignore` and repository contents.
- Provide a concise completion report listing implemented features, test results, and known limitations.

---

## 13. Rules for the AI coding assistant

1. **Do not assume historical details.** The original InsureCast source files and exact implementation are missing.
2. **Do not fabricate results.** Never invent dataset size, model accuracy, R², MAE, RMSE, or screenshots.
3. **Inspect before editing.** Read existing files and understand the current project state before changing anything.
4. **Explain consequential decisions.** Briefly explain dataset, target, algorithm, and architecture choices.
5. **Build incrementally.** Complete and verify one phase before moving to the next.
6. **Run the code.** Do not claim a feature works merely because code was generated.
7. **Keep the stack lean.** Avoid unnecessary dependencies and infrastructure.
8. **Maintain consistency.** The dataset columns, preprocessing pipeline, API schema, and frontend form must agree.
9. **Document limitations.** A model trained on a limited public dataset is an educational estimator, not a real underwriting system.
10. **Ask before making major scope changes.** Do not replace Flask or add authentication, payments, a database, or external services without a clear reason.

---

## 14. Definition of done

InsureCast is ready for its first complete rebuild release when:

- [ ] A documented dataset is available.
- [ ] The training pipeline runs reproducibly.
- [ ] Real evaluation metrics are recorded.
- [ ] The fitted pipeline is saved and reloads successfully.
- [ ] Flask serves a working prediction API.
- [ ] The frontend submits inputs and displays actual API predictions.
- [ ] Invalid input and server failures are handled.
- [ ] Automated tests pass.
- [ ] README setup instructions work from a clean environment.
- [ ] The app clearly communicates its limitations.

**Final principle:** Build a small, real, reproducible machine-learning product. A working end-to-end application with honest metrics is more valuable than a visually impressive interface backed by an unverified or hardcoded prediction.
