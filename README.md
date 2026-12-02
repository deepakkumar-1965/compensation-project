# Employee Compensation Prediction AI (CompensaAI)

A complete educational full-stack Machine Learning project. It predicts estimated employee compensation in INR per annum and per month using a Random Forest Regression model.

## Features
- Modern responsive HR analytics dashboard
- Employee profile form and live salary prediction (per annum + per month)
- Random Forest Regression model trained from the included CSV dataset
- Model evaluation metrics: R², MAE and RMSE
- Average compensation by job role chart
- Dashboard shows average compensation per annum and per month
- Prediction history displays both annual and monthly estimates
- Prediction history saved to `data/prediction_history.csv`
- Flask backend and HTML/CSS/JavaScript frontend

## Requirements
- Python 3.9 or newer
- Internet connection for the Google Fonts and Chart.js CDN assets (the prediction backend itself runs locally)

## Run on Windows
1. Extract the ZIP file.
2. Open the extracted `employee_compensation_prediction_ai` folder in VS Code.
3. Open Terminal in that folder.
4. Create and activate a virtual environment (recommended):

   ```powershell
   python -m venv venv
   .\venv\Scripts\activate
   ```

5. Install packages:

   ```powershell
   pip install -r requirements.txt
   ```

6. Start the application:

   ```powershell
   python app.py
   ```

7. Open this address in Chrome:

   `http://127.0.0.1:5000`

The first run trains the model and creates `models/compensation_model.joblib` and `models/metrics.json`. Keep the terminal running while using the website.

## Run on macOS / Linux
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```
Then visit `http://127.0.0.1:5000`.

## Important: opening index.html directly
For the full AI prediction to work, start Flask using `python app.py` and open the local server URL above. Do not double-click `templates/index.html`; it needs the Flask backend and API routes.

## Dataset
`data/employee_compensation_dataset.csv` contains 700 synthetic example records. The dataset is generated for this educational project and is not real employee/payroll data. Replace it with a properly licensed, representative dataset before any serious use.

## Model
The training pipeline one-hot encodes education, job role and location, then trains a RandomForestRegressor. The app reports test-set R², MAE and RMSE. These scores measure fit on the included synthetic sample only and do not establish real-world accuracy.

## Project structure
```
employee_compensation_prediction_ai/
├── app.py
├── requirements.txt
├── README.md
├── data/
│   └── employee_compensation_dataset.csv
├── models/                 # trained model files are created on first run
├── static/
│   ├── app.js
│   └── style.css
└── templates/
    └── index.html
```

## Responsible use
Compensation is influenced by many factors not represented here. This synthetic model can encode unrealistic patterns and should only be used for learning and demonstration. Do not use its output to make actual hiring, promotion or pay decisions. Review fairness, validate with lawful and representative data, and keep human oversight.
