
import os, re, pathlib
from db import fetchall, execute, get_schema_snapshot
from llm import LLM
from prompts import SYSTEM_SQL, SYSTEM_PLANNER, build_sql_prompt
from utils import console
FENCE_SQL = re.compile(r"```sql\s*(.*?)```", re.I|re.S)
FENCE_PY = re.compile(r"```python\s*(.*?)```", re.I|re.S)
class Agent:
    def __init__(self):
        self.llm = LLM(provider=os.getenv("LLM_PROVIDER","openai"))
        self.allow_write = os.getenv("ALLOW_WRITE","false").lower()=="true"
        self.max_rows = int(os.getenv("RESULTS_MAX_ROWS","2000"))
    def plan(self, task: str, proposal: str) -> str:
        p = f"Task: {task}\n\nProposal:\n{proposal}"
        return self.llm.chat(system=SYSTEM_PLANNER, user=p)
    def propose(self, task: str, schema: dict) -> str:
        prompt = build_sql_prompt(schema, task)
        return self.llm.chat(system=SYSTEM_SQL, user=prompt)
    def extract_blocks(self, text: str):
        sql = None; py = None
        m = FENCE_SQL.search(text or ""); 
        if m: sql = m.group(1).strip()
        m = FENCE_PY.search(text or "");
        if m: py = m.group(1).strip()
        return sql, py
    def run_sql(self, sql: str):
        # Normalize and protect against multiple statements returned by the LLM.
        text = sql or ""
        # Split on semicolons to allow multiple statements; simple heuristic (may not handle semicolons inside strings).
        parts = [p.strip() for p in text.split(";") if p.strip()]
        last_select_result = None
        last_write_result = None
        for part in parts:
            lowered = part.lower().strip()
            is_write = lowered.startswith(("insert","update","delete","create","alter","drop","truncate"))
            if is_write and not self.allow_write:
                console.print("[yellow]WRITE blocked (ALLOW_WRITE=false)[/]")
                return None
            if lowered.startswith("select"):
                rows, headers = fetchall(part, max_rows=self.max_rows)
                last_select_result = (rows, headers)
            else:
                # Non-select (DDL/DML) statement
                last_write_result = execute(part)

        # Prefer returning the last select if any, otherwise the last write result
        if last_select_result is not None:
            return last_select_result
        return last_write_result
    def save_script(self, code: str, kind: str="generated"):
        path = pathlib.Path("./artifacts"); path.mkdir(exist_ok=True)
        fp = path / (kind + ".py")
        fp.write_text(code, encoding="utf-8"); return fp
    def run_task(self, task: str, export: str | None = None):
        schema = get_schema_snapshot()
        proposal = self.propose(task, schema); plan = self.plan(task, proposal)
        sql, py = self.extract_blocks(proposal)
        out = {"proposal":proposal,"plan":plan,"sql":sql,"python_script_path":None,"result":None,"headers":None,"export_path":None,"write_executed":False}
        if py: out["python_script_path"]=str(self.save_script(py))
        if sql:
            r = self.run_sql(sql)
            if isinstance(r, tuple):
                rows, headers = r; out["result"]=rows; out["headers"]=headers
            elif isinstance(r, int):
                out["write_executed"]=True; out["result"]=r
        return out
