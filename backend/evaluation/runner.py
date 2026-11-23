"""Evaluation runner for App Compiler.

Generates a suite of prompts, runs them through the pipeline, collects metrics,
attempts safe repairs, and writes a comprehensive JSON report.
"""

from __future__ import annotations

import json
import logging
import sys
import time
from copy import deepcopy
from pathlib import Path
from statistics import mean, median
from typing import List, Dict, Any

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from backend.pipeline.stage1_intent import extract_intent
from backend.pipeline.stage2_design import generate_design
from backend.pipeline.stage3_schemas import enrich_schemas
from backend.pipeline.stage4_validator import check_consistency
from backend.pipeline.stage5_assembly import assemble_final

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)


def generate_prompts() -> List[Dict[str, Any]]:
    """Return 20 realistic prompts covering required categories.

    Each prompt is a dict with `id`, `category`, and `text`.
    """
    prompts = [
        # Task Management
        {"category": "Task Management", "text": "Build a team task manager with user roles, kanban board, due dates, and notifications."},
        {"category": "Task Management", "text": "Create a personal to-do app with recurring tasks, priorities, and project grouping."},

        # E-Commerce
        {"category": "E-Commerce", "text": "Create an online marketplace for handmade goods with product listings, shopping cart, and Stripe payments."},
        {"category": "E-Commerce", "text": "Build a digital storefront for ebooks with download links, licensing, and order history."},

        # Healthcare
        {"category": "Healthcare", "text": "Design a patient appointment system with secure patient records, appointment booking, and role-based access for doctors and staff."},
        {"category": "Healthcare", "text": "Create a medication tracker app with prescription management, reminders, and adherence reporting for doctors."},

        # Education
        {"category": "Education", "text": "Build a course management system with lessons, quizzes, student enrollments, and grading."},
        {"category": "Education", "text": "Create a tutoring platform where students book sessions, leave reviews, and tutors manage schedules."},

        # Social Media
        {"category": "Social Media", "text": "Create a photo-sharing app with profiles, follow/unfollow, likes, comments, and privacy controls."},
        {"category": "Social Media", "text": "Build a local events social network where users post events, RSVP, and message attendees."},

        # CRM
        {"category": "CRM", "text": "Build a CRM with contacts, lead pipelines, notes, activity logging, and role-based access for sales teams."},
        {"category": "CRM", "text": "Create a small-business CRM with contact import, tagging, and scheduled follow-ups."},

        # Finance
        {"category": "Finance", "text": "Create a personal finance tracker with accounts, transactions, budgets, and exportable reports."},
        {"category": "Finance", "text": "Build an invoicing system for freelancers with clients, invoice templates, payments, and tax reports."},

        # Booking Systems
        {"category": "Booking Systems", "text": "Design a hotel booking system with room inventory, availability calendar, and payment integration."},
        {"category": "Booking Systems", "text": "Create an appointment booking app for salons with service types, staff schedules, and reminder emails."},

        # Inventory Systems
        {"category": "Inventory Systems", "text": "Build an inventory management system with warehouses, stock counts, reorder alerts, and barcode scanning."},
        {"category": "Inventory Systems", "text": "Create a supply chain tracker that records shipments, inventory levels, and supplier contacts."},

        # SaaS Applications
        {"category": "SaaS Applications", "text": "Build a subscription-based SaaS analytics dashboard with multi-tenant data separation and billing plans."},
        {"category": "SaaS Applications", "text": "Create a project reporting SaaS with team accounts, usage-based billing, and admin analytics."},
    ]

    # Add stable ids
    for i, p in enumerate(prompts, start=1):
        p["id"] = f"tc_{i:03}"
    return prompts


def run_single(prompt_obj: Dict[str, Any], apply_repairs: bool = True) -> Dict[str, Any]:
    """Run one prompt through the full pipeline, collect metrics and attempt repairs.

    Returns a result dict ready for JSON serialization.
    """
    start = time.perf_counter()
    prompt_id = prompt_obj["id"]
    text = prompt_obj["text"]

    result: Dict[str, Any] = {
        "prompt_id": prompt_id,
        "category": prompt_obj.get("category"),
        "prompt_text": text,
        "stage1_success": False,
        "stage2_success": False,
        "stage3_success": False,
        "stage4_validation_before": None,
        "stage4_validation_after": None,
        "stage5_success": False,
        "consistency_score_before": None,
        "consistency_score_after": None,
        "validation_issues_before": 0,
        "validation_issues_after": 0,
        "validation_passed_before": False,
        "validation_passed_after": False,
        "validation_auto_fixes_applied": [],
        "total_latency_ms": None,
        "error": None,
    }

    try:
        # Stage 1
        intent = extract_intent(text)
        result["stage1_success"] = True

        # Stage 2
        design = generate_design(intent)
        result["stage2_success"] = True

        # Stage 3
        design_enriched = enrich_schemas(design)
        result["stage3_success"] = True

        # Baseline validation (no fixes)
        design_copy = deepcopy(design_enriched)
        val_before = check_consistency(intent, design_copy, apply_fixes=False)
        result["stage4_validation_before"] = json.loads(val_before.model_dump_json()) if hasattr(val_before, 'model_dump_json') else val_before.__dict__
        result["consistency_score_before"] = val_before.consistency_score
        result["validation_issues_before"] = len(val_before.issues)
        result["validation_passed_before"] = val_before.validation_passed

        # Attempt repairs if enabled
        design_for_fix = deepcopy(design_enriched)
        val_after = check_consistency(intent, design_for_fix, apply_fixes=apply_repairs)
        result["stage4_validation_after"] = json.loads(val_after.model_dump_json()) if hasattr(val_after, 'model_dump_json') else val_after.__dict__
        result["consistency_score_after"] = val_after.consistency_score
        result["validation_issues_after"] = len(val_after.issues)
        result["validation_passed_after"] = val_after.validation_passed
        result["validation_auto_fixes_applied"] = val_after.auto_fixes

        # Stage 5 — assemble using post-fix design (if repairs applied) otherwise enriched design
        final_design = design_for_fix if apply_repairs else design_enriched
        final = assemble_final(intent, final_design, val_after)
        result["stage5_success"] = True
        result["final_output"] = json.loads(final.model_dump_json()) if hasattr(final, 'model_dump_json') else final.__dict__

    except Exception as e:
        logger.exception("Error running pipeline for prompt %s", prompt_id)
        result["error"] = str(e)

    finally:
        elapsed = (time.perf_counter() - start) * 1000.0
        result["total_latency_ms"] = round(elapsed, 2)

    return result


def aggregate_results(results: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Compute aggregated metrics and failure reports."""
    total = len(results)
    latencies = [r["total_latency_ms"] for r in results if r.get("total_latency_ms") is not None]
    scores_before = [r["consistency_score_before"] for r in results if r.get("consistency_score_before") is not None]
    scores_after = [r["consistency_score_after"] for r in results if r.get("consistency_score_after") is not None]

    validation_before_pass = sum(1 for r in results if r.get("validation_passed_before"))
    validation_after_pass = sum(1 for r in results if r.get("validation_passed_after"))

    # repair success: count prompts where issues decreased after repair
    repaired_count = sum(1 for r in results if r.get("validation_issues_before", 0) > r.get("validation_issues_after", 0))
    failed_prompts = [r for r in results if r.get("error")]

    return {
        "total_prompts": total,
        "avg_latency_ms": round(mean(latencies), 2) if latencies else None,
        "median_latency_ms": round(median(latencies), 2) if latencies else None,
        "consistency_score_before_avg": round(mean(scores_before), 2) if scores_before else None,
        "consistency_score_after_avg": round(mean(scores_after), 2) if scores_after else None,
        "validation_success_rate_before": round(validation_before_pass / total, 3),
        "validation_success_rate_after": round(validation_after_pass / total, 3),
        "repair_success_rate": round(repaired_count / total, 3),
        "failed_prompts": [{"prompt_id": p["prompt_id"], "error": p.get("error")} for p in failed_prompts],
    }


def run_evaluation(save_path: Path | None = None, apply_repairs: bool = True) -> Dict[str, Any]:
    prompts = generate_prompts()
    results = []
    for p in prompts:
        logger.info("Running prompt %s (%s)", p["id"], p.get("category"))
        res = run_single(p, apply_repairs=apply_repairs)
        results.append(res)

    agg = aggregate_results(results)
    report = {
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "summary": agg,
        "results": results,
    }

    out = save_path or (Path(__file__).parent / "evaluation_report.json")
    out.write_text(json.dumps(report, indent=2))
    logger.info("Wrote evaluation report to %s", out)
    return report


if __name__ == "__main__":
    run_evaluation()
