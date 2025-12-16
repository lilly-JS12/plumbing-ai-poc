import json
import re
import csv
import os

from utils.file_utils import save_file, read_file_bytes
from services.gemini_service import analyze_with_gemini
from services.legend_service import extract_legend_dynamic


# ============================================================
# LABEL NORMALIZER
# ============================================================

def normalize_label(label: str):
    if not label:
        return ""

    lbl = label.strip()
    lbl = lbl.replace("“", "\"").replace("”", "\"").replace("''", "\"")
    lbl = re.sub(r"\s+", " ", lbl)

    return lbl


def normalize_user_cost_map(cost_map):
    clean = {}
    for k, v in cost_map.items():
        key = normalize_label(k)
        clean[key] = int(str(v).replace("₹", "").strip())
    return clean


# ============================================================
# GEMINI JSON CLEANER
# ============================================================

def clean_json_from_gemini(raw_text: str):
    return raw_text.replace("```json", "").replace("```", "").strip()


# ============================================================
# EXTRACT COUNTS FROM GEMINI RESPONSE
# ============================================================

def extract_counts(gemini_output):
    try:
        text_block = gemini_output["candidates"][0]["content"]["parts"][0]["text"]
        parsed = json.loads(clean_json_from_gemini(text_block))
    except Exception:
        return {}, {}

    raw_components = parsed.get("components", {})
    raw_pipes = parsed.get("pipes", {})

    clean_components = {
        normalize_label(lbl): qty for lbl, qty in raw_components.items()
    }
    clean_pipes = {
        normalize_label(lbl): qty for lbl, qty in raw_pipes.items()
    }

    return clean_components, clean_pipes


# ============================================================
# COST CALCULATION
# ============================================================

def calculate_cost(components, pipes, user_costs=None):
    breakdown = {}
    total = 0

    all_items = {**components, **pipes}

    if user_costs is None:
        user_costs = {}

    for label, qty in all_items.items():
        rate = user_costs.get(label, 0)
        subtotal = qty * rate

        breakdown[label] = {
            "quantity": qty,
            "rate": rate,
            "total": subtotal
        }

        total += subtotal

    return total, breakdown


# ============================================================
# SINGLE CSV REPORT WRITER
# ============================================================

def write_single_report_csv(
    filename,
    summary,
    components,
    pipes,
    cost_breakdown
):
    file_path = os.path.join(os.getcwd(), filename)

    with open(file_path, mode="w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)

        w.writerow(["=== SUMMARY ==="])
        for key, value in summary.items():
            w.writerow([key, value])
        w.writerow([])

        w.writerow(["=== COMPONENTS ==="])
        w.writerow(["Label", "Quantity"])
        for lbl, qty in components.items():
            w.writerow([lbl, qty])
        w.writerow([])

        w.writerow(["=== PIPES ==="])
        w.writerow(["Label", "Quantity"])
        for lbl, qty in pipes.items():
            w.writerow([lbl, qty])
        w.writerow([])

        w.writerow(["=== COST BREAKDOWN ==="])
        w.writerow(["Label", "Quantity", "Rate", "Total"])
        for lbl, row in cost_breakdown.items():
            w.writerow([lbl, row["quantity"], row["rate"], row["total"]])

    return file_path


# ============================================================
# MAIN PROCESS (ANSWER-1 + ANSWER-2)
# ============================================================

async def process_plumbing_plan(legend, flow_diagram, component_costs):

    # ----------------------------
    # SAVE FILES
    # ----------------------------
    legend_path = save_file(legend)
    flow_path = save_file(flow_diagram)

    legend_bytes = read_file_bytes(legend_path)
    flow_bytes = read_file_bytes(flow_path)

    # ----------------------------
    # ANSWER 1: LEGEND EXTRACTION
    # ----------------------------
    legend_sheet_extract = extract_legend_dynamic(legend_bytes)

    # ----------------------------
    # COST JSON (OPTIONAL)
    # ----------------------------
    if component_costs and component_costs.strip():
        try:
            user_cost_map = normalize_user_cost_map(
                json.loads(component_costs)
            )
        except Exception:
            return {"error": "Invalid JSON format for component_costs"}
    else:
        user_cost_map = None

    # ----------------------------
    # ANSWER 2: FLOW DIAGRAM ANALYSIS
    # ----------------------------
    prompt = """
You are a Senior Plumbing Engineer.

Using the legend and flow diagram,
extract component and pipe counts.

Return STRICT JSON only:
{
  "components": { "LABEL": count },
  "pipes": { "LABEL": count }
}
"""

    gemini_res = analyze_with_gemini(
        image_bytes=[legend_bytes, flow_bytes],
        prompt=prompt
    )

    comp_counts, pipe_counts = extract_counts(gemini_res)

    total_cost, cost_breakdown = calculate_cost(
        comp_counts,
        pipe_counts,
        user_cost_map
    )

    # ----------------------------
    # CSV REPORT
    # ----------------------------
    summary_data = {
        "Legend Uploaded": legend.filename,
        "Flow Diagram Uploaded": flow_diagram.filename,
        "Total Components": len(comp_counts),
        "Total Pipes": len(pipe_counts),
        "Total Cost": total_cost
    }

    report_csv = write_single_report_csv(
        "plumbing_report.csv",
        summary_data,
        comp_counts,
        pipe_counts,
        cost_breakdown
    )

    # ----------------------------
    # FINAL RESPONSE
    # ----------------------------
    return {
        # ✅ ANSWER 1
        "legend_sheet_extract": legend_sheet_extract,

        # ✅ ANSWER 2
        "project_analysis": {
            "legend_uploaded": legend.filename,
            "flow_uploaded": flow_diagram.filename,
            "extracted_counts": {
                "components": comp_counts,
                "pipes": pipe_counts
            },
            "cost_breakdown": cost_breakdown,
            "total_cost_rupees": total_cost,
            "csv_report": report_csv
        },

        "note": "Legend extracted dynamically and project analysis completed"
    }
