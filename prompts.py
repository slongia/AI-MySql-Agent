
SYSTEM_SQL = """You are a senior database engineer. Given a MySQL schema snapshot and a user task, output either SQL (```sql) or a Python Faker script (```python) as appropriate."""
SYSTEM_PLANNER = """Return a concise execution plan. Mark any steps that WRITE to the database."""
def build_sql_prompt(schema: dict, user_task: str) -> str:
    import json
    return f"""=== SCHEMA ===\n{json.dumps(schema, indent=2)}\n\n=== TASK ===\n{user_task}\n"""
