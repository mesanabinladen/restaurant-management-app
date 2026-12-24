"""API pubblica per la pianificazione dei tavoli."""
from .planner import load_tables, plan_tables

__all__ = ["load_tables", "plan_tables"]
