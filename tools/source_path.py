"""Single source of truth for the PC plugin location (SketchUp 2024)."""
import os

PLUGIN_DIR = (
    r"C:\Users\user\AppData\Roaming\SketchUp\SketchUp 2024\SketchUp\Plugins"
    r"\vrz_lower_cabinet_step_final_v140"
)

CARD05_WORKFLOW = os.path.join(PLUGIN_DIR, "docs", "vrz_05_workflow.json")
SHARED_UI = os.path.join(PLUGIN_DIR, "docs", "vrz_json_card_shared_ui.json")
MAIN_DIALOG = os.path.join(PLUGIN_DIR, "ui", "main_dialog.html")
