
import os
import gradio as gr
from dotenv import load_dotenv
from agent import Agent
from db import get_schema_snapshot

load_dotenv()
agent = Agent()

def run_agent(prompt, allow_write, export_fmt):
    os.environ["ALLOW_WRITE"] = "true" if allow_write else "false"
    payload = agent.run_task(prompt, export=export_fmt if export_fmt in {"csv","json"} else None)
    proposal = payload.get("proposal") or ""
    plan = payload.get("plan") or ""
    sql = payload.get("sql") or ""
    py_path = payload.get("python_script_path") or ""
    export_path = payload.get("export_path") or ""
    headers = payload.get("headers")
    rows = payload.get("result")
    table = None
    if headers and rows:
        # Ensure headers is a list (payload may return a tuple)
        header_row = list(headers) if not isinstance(headers, list) else headers
        # Ensure each row is a list (rows may be list/tuple of tuples)
        rows_list = []
        for r in rows:
            if isinstance(r, (list, tuple)):
                rows_list.append(list(r))
            else:
                # single value -> make it a single-element row
                rows_list.append([r])
        table = [header_row] + rows_list
    return proposal, plan, sql, py_path, export_path, table

def show_schema():
    schema = get_schema_snapshot()
    lines = []
    for t, cols in schema.items():
        lines.append(f"### {t}")
        for c in cols:
            lines.append(f"- **{c['name']}**: {c['type']}  (nullable={c['nullable']}, key={c['key']}, default={c['default']})")
    return "\n".join(lines)

with gr.Blocks(title="AI MySQL Agent") as demo:
    gr.Markdown("# AI MySQL Agent")
    with gr.Row():
        with gr.Column(scale=2):
            prompt = gr.Textbox(label="Your request", placeholder="e.g., List top 10 customers by spend in 2024", lines=4)
            with gr.Row():
                allow_write = gr.Checkbox(label="Allow write operations", value=False)
                export_fmt = gr.Dropdown(label="Export SELECT results", choices=["none","csv","json"], value="none")
            run_btn = gr.Button("Run", variant="primary")
            schema_btn = gr.Button("Show current DB schema")
        with gr.Column(scale=3):
            proposal = gr.Code(label="Model Proposal")
            plan = gr.Code(label="Plan")
            sql = gr.Code(label="Detected SQL")
            py_path = gr.Textbox(label="Generated Python Script (saved path)", interactive=False)
            export_path = gr.Textbox(label="Exported Results (saved path)", interactive=False)
            table = gr.Dataframe(label="Query Results (preview)", interactive=False)

    run_btn.click(run_agent, inputs=[prompt, allow_write, export_fmt], outputs=[proposal, plan, sql, py_path, export_path, table])
    schema_btn.click(show_schema, inputs=None, outputs=proposal)

if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=int(os.getenv("GRADIO_PORT", "7860")))
