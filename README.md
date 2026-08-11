# Cipher AI — Ask. Query. Visualize. Understand.
**Sairam iTech AI Innovation Hackathon 2026 Submission**

Cipher AI is a Mistral-powered conversational database agent that empowers non-technical users to query, analyze, and visualize databases using natural language. The system securely generates SQLite queries, executes them in a read-only context, creates interactive Plotly charts and Mermaid.js diagrams, and explains statistical insights.

---

## 🚀 Key Features

1. **Intelligent SQL Agent**: Translates complex questions into valid, optimized SQL queries without requiring database expertise.
2. **Mandatory 5-Tool Integration**:
   - `get_schema()`: Dynamic relational database discovery.
   - `execute_query()`: Secure, audited query executor.
   - `generate_chart()`: Plotly visualizations (Bar, Line, Pie, Scatter).
   - `generate_flowchart()`: Dynamic Mermaid.js ER diagrams and Process workflows.
   - `explain_data()`: Factual, grounded data interpretation without hallucinations.
3. **AST SQL Security Guard**: Validates SQL statements on the backend using Abstract Syntax Trees (AST). Restricts mutations (`UPDATE`, `DELETE`, `DROP`) and enforces maximum row limits.
4. **Context Memory**: Remembers conversational history to resolve follow-up questions ("Show their monthly trend").
5. **Modern Interface**: Premium ChatGPT-style dark theme with a schema tree navigator, "View SQL" query drawers, and direct CSV exporting.

---

## 🛠️ Tech Stack

- **Frontend**: React, Vite, Tailwind CSS, Lucide Icons, Plotly.js, Mermaid.js
- **Backend**: Python 3.11+, FastAPI, SQLAlchemy, Pandas, SQLGlot, Pytest
- **AI Engine**: Mistral SDK with tool-calling function execution
- **Database**: SQLite (Pre-populated sample e-commerce datasets)

---

## 📦 Local Installation & Setup

### 1. Backend Server Setup
From the repository root:
```bash
# Move to backend directory
cd backend

# Install dependencies
pip install -r requirements.txt

# Run database setup & populate mock data
python scripts/seed_db.py

# Start local FastAPI web server
uvicorn app.main:app --reload --port 8000
```
API Documentation will be accessible at: [http://localhost:8000/docs](http://localhost:8000/docs)

### 2. Frontend React Setup
Open a new terminal window from the repository root:
```bash
# Move to frontend directory
cd frontend

# Install package dependencies
npm install

# Launch Vite hot-reload dev server
npm run dev
```
Open your browser and navigate to: [http://localhost:5173](http://localhost:5173)

---

## 🐋 Run with Docker Compose

Ensure Docker and Docker Compose are installed on your machine, then run:
```bash
# Build and run containers
docker-compose up --build
```
- Frontend: [http://localhost:5173](http://localhost:5173)
- Backend API: [http://localhost:8000](http://localhost:8000)

---

## 🧪 Running Test Suites

Validate the system sanity and security logic:

**Backend Tests**:
```bash
cd backend
$env:PYTHONPATH="backend"
python -m pytest backend/tests
```

---

## 🛡️ Security Model: "Safe SELECT"

To protect backend datasets from unauthorized modification:
- The backend parser rejects multi-statement commands (`WITH ...; DROP TABLE`).
- Rejects destructive keywords: `CREATE`, `DROP`, `UPDATE`, `DELETE`, `INSERT`, `ALTER`.
- Restricts max rows to `100` via automated AST query interception.
