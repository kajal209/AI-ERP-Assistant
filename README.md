# AI ERP Assistant

**An AI-powered Enterprise Resource Planning system for intelligent business management and decision support.**

AI ERP Assistant is a web-based business management application that combines traditional ERP functionality with Artificial Intelligence and Machine Learning. It helps businesses manage products, customers, sales, and inventory while providing conversational business insights and sales forecasting.

---

## About the Project

Traditional ERP systems help businesses organize their operations, but understanding business performance often requires navigating multiple reports and dashboards.

AI ERP Assistant aims to simplify this process by integrating an AI-powered assistant into a centralized business management system.

Users can manage business information through an interactive dashboard, ask questions about their business in natural language, and explore future sales estimates through a machine learning forecasting module.

This project was developed as a 7th-semester Computer Engineering academic project.

## Key Features

### 1. ERP Management

- Product management
- Customer management
- Sales transaction management
- Inventory and stock monitoring
- Business dashboard and reports

### 2. AI Business Assistant

- Natural-language questions about business data
- Revenue and sales analysis
- Customer purchase analysis
- Customer spending comparisons
- Inventory and stock insights
- Business recommendations based on available data

### 3. Machine Learning Sales Forecasting

- Synthetic sales dataset generation
- Historical sales data processing
- Feature engineering
- Random Forest Regression
- Seven-day sales forecasting
- Model evaluation using Mean Absolute Error (MAE)

**Note:** The current forecasting model uses synthetic sample sales data, not actual PostgreSQL business transactions. Its evaluation results should therefore be interpreted as prototype results rather than real-world forecasting accuracy.

## Technology Stack

| Technology              | Purpose                                    |
| ----------------------- | ------------------------------------------ |
| Python                  | Backend development and AI/ML              |
| FastAPI                 | REST API development                       |
| PostgreSQL              | Relational database                        |
| React                   | Frontend development                       |
| Vite                    | Frontend development server and build tool |
| Ollama                  | Local language model runtime               |
| Llama 3.2               | AI chatbot language model                  |
| Pandas                  | Data processing                            |
| Scikit-learn            | Machine learning                           |
| Random Forest Regressor | Sales forecasting                          |
| Recharts                | Dashboard visualizations                   |
| Git and GitHub          | Version control                            |

## System Architecture

The application follows a frontend-backend architecture.

1. **React Frontend:** Provides the interactive ERP dashboard and AI chat interface.
2. **FastAPI Backend:** Handles API requests, business logic, database operations, AI integration, and forecasting.
3. **PostgreSQL Database:** Stores products, customers, sales, and sale items.
4. **Ollama and Llama 3.2:** Generate conversational responses using business context provided by the backend.
5. **Machine Learning Module:** Processes synthetic sales data and generates seven-day forecasts using Random Forest Regression.

## Project Structure

```text
AI-ERP-Assistant/
│
├── backend/
│   └── app/
│       ├── database.py
│       ├── forecasting.py
│       └── main.py
│
├── datasets/
│   ├── generate_sample_sales.py
│   └── sample_sales.csv
│
├── docs/
│   └── Project_Planning.md
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   └── index.css
│   ├── package.json
│   └── vite.config.js
│
├── notebooks/
│   └── sales_forecasting.py
│
├── .gitignore
├── .python-version
├── pyproject.toml
├── uv.lock
└── README.md
```

## Getting Started

### Prerequisites

Install the following software before running the project:

- Python
- uv
- Node.js and npm
- PostgreSQL
- Ollama

### 1. Clone the repository

```bash
git clone https://github.com/kajal209/AI-ERP-Assistant.git

cd AI-ERP-Assistant
```

### 2. Set up the Python environment

```bash
uv sync
```

This installs the Python dependencies specified by the project configuration.

### 3. Configure PostgreSQL

Create a PostgreSQL database named:

```text
ai_erp
```

Create a `.env` file in the project root and configure the database connection variables expected by `backend/app/database.py`.

Ensure the required database tables are created before starting the backend.

**Important:** Never upload your `.env` file, database passwords, or other private credentials to GitHub.

### 4. Set up Ollama

Install and run Ollama.

Download the language model used by the project:

```bash
ollama pull llama3.2:3b
```

Make sure the Ollama service is running before testing AI chat functionality.

### 5. Start the backend

From the project root, run:

```bash
uv run uvicorn backend.app.main:app --reload
```

Backend URLs:

- API: http://127.0.0.1:8000/
- API documentation: http://127.0.0.1:8000/docs

### 6. Start the frontend

Open a second terminal and navigate to the frontend directory:

```bash
cd frontend
```

Install frontend dependencies:

```bash
npm install
```

Start the development server:

```bash
npm run dev
```

Open the frontend in your browser:

http://localhost:5173/

## Machine Learning Workflow

The sales forecasting module follows these steps:

1. Generate synthetic sales data.
2. Load and preprocess the dataset using Pandas.
3. Extract useful time-based and historical sales features.
4. Divide the dataset chronologically into training and testing sets.
5. Train a Random Forest Regressor.
6. Evaluate the model using Mean Absolute Error.
7. Generate predictions for the next seven days.

## Testing and Verification

The following major components have been manually tested during development:

- FastAPI application startup
- API documentation
- Product, customer, and sales endpoints
- Sales forecasting endpoint
- AI chatbot responses
- Customer purchase analysis
- Daily, weekly, and monthly sales analysis
- Inventory recommendations
- React dashboard and its major sections
- Frontend-backend integration
- Application restart and functionality checks

These tests represent manual functional verification, not comprehensive automated, security, or performance testing.

## Current Limitations

- Sales forecasting currently uses synthetic data.
- Production-grade authentication and authorization are not yet implemented.
- The application is an academic prototype and is not intended for production deployment without further security and reliability improvements.
- Forecasting performance needs evaluation using real business sales data.

## Future Enhancements

- Secure user authentication and role-based access control
- Real business data integration for machine learning
- Improved sales forecasting
- Advanced customer analytics
- Intelligent inventory demand prediction
- Automated business reporting
- Production deployment and security improvements

## Author

**Kajal Mandal**

Computer Engineering Student

**Project:** AI ERP Assistant  
**Domain:** Artificial Intelligence, Machine Learning, and Enterprise Resource Planning

## License

This project is currently an academic project. A suitable open-source license may be added when public distribution terms are decided.
