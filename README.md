# AI MySQL Agent

AI MySQL Agent is a natural language-to-SQL project that combines a FastAPI backend with a Gradio web UI, allowing an LLM-powered agent to query and (optionally) write to a MySQL database. It makes it easy to prototype and interact with databases using plain English.

## Key Components

- **`api.py`** — FastAPI endpoints for programmatic access to the agent
- **`ui_gradio.py`** — Gradio-based web UI for browser interaction
- **`agent.py`** — Core logic that composes tasks, runs SQL, and orchestrates outputs
- **`db.py`** — Database helpers (connect, fetchall, execute)
- **`llm.py`** — LLM integration for natural language processing
- **`prompts.py`** — Prompt templates for the agent
- **`utils.py`** — Utility functions

## Prerequisites

- Python 3.10+ 
- MySQL server with accessible credentials
- Virtual environment (recommended)

## Installation

1. **Create and activate a virtual environment:**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. **Install dependencies:**

```powershell
pip install -r requirements.txt
```

Or use the VS Code task: `Install deps`

## Configuration

Create a `.env` file in the project root with your database credentials and settings:

```env
# Database connection
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=your_username
MYSQL_PASSWORD=your_password
MYSQL_DATABASE=your_database

# Agent settings
ALLOW_WRITE=false
MAX_ROWS=100

# LLM settings (OpenAI, Azure, etc.)
OPENAI_API_KEY=your_api_key

# UI settings
GRADIO_PORT=7860
```

**Important variables:**
- `ALLOW_WRITE` — Set to `true` to allow INSERT/UPDATE/DELETE queries (use with caution)
- `GRADIO_PORT` — Port for Gradio UI (default: 7860)
- `MAX_ROWS` — Maximum rows returned from SELECT queries

## Running the Application

### API (FastAPI / uvicorn)

```powershell
# Run on localhost:8000
uvicorn api:app --reload --port 8000
```

Or use the VS Code task: `Run API`

### UI (Gradio)

```powershell
# Run Gradio interface
python ui_gradio.py
```

Or use the VS Code task: `Run UI`

The Gradio UI will be available at `http://localhost:7860` (or your configured `GRADIO_PORT`).

### Using VS Code Launch Configurations

Open the Debug panel and select:
- **Python: Run API** — Debug the FastAPI server
- **Python: Run UI** — Debug the Gradio interface

## Usage

### Gradio Web UI

1. Launch the UI with `python ui_gradio.py`
2. Enter your natural language request (e.g., "Show me the top 10 customers by revenue")
3. Toggle **Allow write operations** if you need to modify data
4. Select an export format (CSV or JSON) if you want to save results
5. Click **Run** to execute
6. View results in the output panels:
   - **Model Proposal** — The agent's interpretation
   - **Plan** — Execution plan
   - **Detected SQL** — Generated SQL query
   - **Query Results** — Data preview table
   - **Exported Results** — Path to saved file (if export selected)

### API Endpoints

The FastAPI server provides REST endpoints at `http://localhost:8000`:

- `POST /query` — Execute natural language queries
- `GET /schema` — Retrieve database schema
- `GET /docs` — Interactive API documentation (Swagger UI)

Example API request:
```powershell
Invoke-RestMethod -Uri "http://localhost:8000/query" -Method Post -ContentType "application/json" -Body '{"prompt":"List all tables","allow_write":false}'
```

## Development

- The project uses `.vscode/launch.json` for debugging configurations
- `agent.run_task()` returns a payload dictionary with keys: `proposal`, `plan`, `sql`, `headers`, `result`, `python_script_path`, `export_path`
- Headers and rows are normalized to lists before display in Gradio

## Troubleshooting

### Port Binding Errors (WinError 10013)

If you get "socket access forbidden" errors when starting servers:

**Check what's using the port:**
```powershell
Get-NetTCPConnection -LocalPort 8080 -State Listen | Select LocalAddress,LocalPort,OwningProcess
Get-Process -Id <OwningProcess>
```

**Solutions:**
- **Bind to localhost only:** `uvicorn api:app --reload --host 127.0.0.1 --port 8000`
- **Use a different port:** `uvicorn api:app --reload --port 8081`
- **Check URL reservations (admin):** `netsh http show urlacl`
- If PID 4 (System) owns the port, an OS service is listening — use a different port or bind to 127.0.0.1

### TypeError: List/Tuple Concatenation

If you see errors about concatenating lists and tuples in the Gradio UI, ensure you're using the latest version of `ui_gradio.py` which normalizes headers and rows to lists.

### MySQL Connection Errors

- Verify your `.env` file has correct credentials
- Ensure MySQL server is running and accessible
- Check firewall rules if connecting to a remote MySQL server
- Test connection: `mysql -h <host> -u <user> -p`

### SQL Syntax Errors (1064)

If the LLM generates invalid SQL:
- The agent may produce multiple statements separated by semicolons — the latest version of `agent.py` handles this
- Check that `ALLOW_WRITE` is enabled if trying to run INSERT/UPDATE/DELETE
- Review the **Detected SQL** output in the UI to see what was generated

## Contributing

- Open issues for bugs or feature requests
- Submit pull requests with clear descriptions
- Include tests for database-related changes
- Update the README if you add new configuration options

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

You are free to use, modify, and distribute this code for personal or commercial purposes with attribution.

## Contact

For questions or issues, please open a GitHub issue with:
- Clear description of the problem
- Steps to reproduce
- Relevant terminal output or error messages
