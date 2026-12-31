import os
from pathlib import Path
import tempfile
import unittest

from fastapi.testclient import TestClient

from app import config
from app.database import database
from app.main import app
from app.services.ai_engine.advisory_chatbot import chatbot_response, generate_chat_response
from app.services.ai_engine.financial_structure import (
    calculate_financial_structure,
    get_schemes,
)
from app.services.ai_engine.location_lookup import resolve_market_context
from app.services.ai_engine.market_analysis import analyze_market
from app.services.ai_engine.swot import generate_swot
from app.services.monthly_plan_service import generate_startup_guidance


class TestAIEngines(unittest.TestCase):
    def test_schemes_loaded_from_json(self):
        schemes = get_schemes()
        self.assertGreaterEqual(len(schemes), 2)
        names = {s["scheme_name"] for s in schemes}
        self.assertIn("Micro Finance Scheme", names)
        self.assertIn("Term Loan Scheme", names)

    def test_financial_structure_tiers(self):
        micro = calculate_financial_structure(10000)
        self.assertEqual(micro["scheme_name"], "Micro Finance Scheme")
        self.assertEqual(micro["project_cost"], 100000.0)
        self.assertEqual(micro["loan_amount"], 90000.0)
        self.assertGreater(micro["emi"], 0)

        term = calculate_financial_structure(50000)
        self.assertEqual(term["scheme_name"], "Term Loan Scheme")
        self.assertEqual(term["project_cost"], 500000.0)
        self.assertEqual(term["loan_amount"], 450000.0)
        self.assertGreater(term["emi"], 0)

        above = calculate_financial_structure(1000000)
        self.assertEqual(above["scheme_name"], "Above Scheme Limit")
        self.assertEqual(above["emi"], 0.0)

        with self.assertRaises(ValueError):
            calculate_financial_structure(0)

    def test_swot_competition_score_direction(self):
        # competition_score=90 means LOW competition (favorable).
        low_comp = generate_swot({
            "business": "Dairy",
            "demand_score": 90,
            "competition_score": 90,
            "risk_score": 25,
            "profit_margin": 25,
            "available_margin": 100000,
        })
        self.assertIn("Relatively low local competition.", low_comp["strengths"])
        self.assertIn("Potential to differentiate in an underserved niche.", low_comp["opportunities"])
        self.assertNotIn("High competition may reduce market share.", low_comp["weaknesses"])
        self.assertNotIn("Increasing competition from existing businesses.", low_comp["threats"])

        # competition_score=30 means HIGH competition (unfavorable).
        high_comp = generate_swot({
            "business": "Retail",
            "demand_score": 65,
            "competition_score": 30,
            "risk_score": 55,
            "profit_margin": 8,
            "available_margin": 20000,
        })
        self.assertIn("High competition may reduce market share.", high_comp["weaknesses"])
        self.assertIn("Increasing competition from existing businesses.", high_comp["threats"])
        self.assertNotIn("Relatively low local competition.", high_comp["strengths"])

    def test_location_lookup_and_market_analysis(self):
        matched = resolve_market_context("Sulur, Coimbatore, Tamil Nadu", "Dairy")
        self.assertTrue(matched["matched"])
        self.assertEqual(matched["location_matched"], "Sulur")

        unmatched = resolve_market_context("UnknownVillage", "Dairy")
        self.assertFalse(unmatched["matched"])
        self.assertEqual(unmatched["demand_level"], "MEDIUM")

        market = analyze_market("Sulur", "Dairy", demand_level="HIGH", competitors=2, estimated_customers=500)
        self.assertEqual(market["competition"], "LOW")
        self.assertEqual(market["competition_score"], 90)
        self.assertEqual(market["opportunity"], "HIGH")

    def test_monthly_plan_category_advice_coverage(self):
        dairy_profit, dairy_plan = generate_startup_guidance("Dairy", "Sulur", 100000, 30000, 15000)
        retail_profit, retail_plan = generate_startup_guidance("Retail", "Sulur", 100000, 30000, 15000)
        poultry_profit, poultry_plan = generate_startup_guidance("Poultry", "Sulur", 100000, 30000, 15000)
        self.assertEqual(len(dairy_plan), 12)
        self.assertEqual(len(retail_plan), 12)
        self.assertEqual(len(poultry_plan), 12)
        self.assertGreater(dairy_profit, 0)
        self.assertEqual(dairy_profit, retail_profit)
        self.assertEqual(retail_profit, poultry_profit)
        self.assertNotEqual(dairy_plan[0]["action"], retail_plan[0]["action"])
        self.assertNotEqual(retail_plan[0]["action"], poultry_plan[0]["action"])

    def test_chatbot_with_and_without_context(self):
        fallback = generate_chat_response("hello")
        self.assertIn("assessment", fallback.lower())
        reply = chatbot_response({"monthly_revenue": 42000}, "What is my revenue?")
        self.assertIn("42,000.00", reply)


class TestAPIEndpoints(unittest.TestCase):
    def setUp(self):
        self._tmpdir = tempfile.TemporaryDirectory()
        self._orig_db_path = config.DB_PATH
        config.DB_PATH = Path(self._tmpdir.name) / "test_grambiz.db"
        database.init_db(config.DB_PATH)
        self.client_cm = TestClient(app)
        self.client = self.client_cm.__enter__()

    def tearDown(self):
        self.client_cm.__exit__(None, None, None)
        config.DB_PATH = self._orig_db_path
        self._tmpdir.cleanup()

    def test_root_health_and_metadata(self):
        root = self.client.get("/")
        self.assertEqual(root.status_code, 200)
        self.assertIn("X-Process-Time-Ms", root.headers)

        health = self.client.get("/health")
        self.assertEqual(health.status_code, 200)
        body = health.json()
        self.assertEqual(body["status"], "ok")
        self.assertEqual(body["database"]["status"], "ok")
        self.assertGreaterEqual(body["datasets"]["locations"], 3)

        self.assertEqual(self.client.get("/metadata/locations").status_code, 200)
        self.assertEqual(self.client.get("/metadata/businesses").status_code, 200)
        self.assertEqual(self.client.get("/metadata/schemes").status_code, 200)

    def test_assessment_crud_and_persistence(self):
        payload = {
            "location": "Sulur",
            "business_category": "Dairy",
            "margin_capital": 25000,
            "monthly_revenue": 45000,
            "monthly_expenses": 20000,
        }
        create_res = self.client.post("/assessment/", json=payload)
        self.assertEqual(create_res.status_code, 200)
        created = create_res.json()
        self.assertIsNotNone(created["id"])
        self.assertIsNotNone(created["created_at"])
        self.assertEqual(created["market"]["data_source"], "mapping_dataset")

        list_res = self.client.get("/assessment/")
        self.assertEqual(list_res.status_code, 200)
        items = list_res.json()
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["id"], created["id"])

        get_res = self.client.get(f"/assessment/{created['id']}")
        self.assertEqual(get_res.status_code, 200)
        self.assertEqual(get_res.json()["financial"]["scheme_name"], created["financial"]["scheme_name"])

        del_res = self.client.delete(f"/assessment/{created['id']}")
        self.assertEqual(del_res.status_code, 200)
        self.assertTrue(del_res.json()["deleted"])

        missing_res = self.client.get(f"/assessment/{created['id']}")
        self.assertEqual(missing_res.status_code, 404)

    def test_other_endpoints_and_validation(self):
        fin = self.client.post("/financial/", json={
            "location": "Sulur",
            "business_category": "Dairy",
            "margin_capital": 15000,
        })
        self.assertEqual(fin.status_code, 200)
        self.assertEqual(fin.json()["project_cost"], 150000.0)

        biz = self.client.post("/business/", json={
            "location": "Sulur",
            "business_category": "Dairy",
            "margin_capital": 15000,
        })
        self.assertEqual(biz.status_code, 200)
        self.assertIn("strengths", biz.json())

        plan = self.client.post("/monthly-plan/", json={
            "business_category": "Retail",
            "location": "Sulur",
            "starting_capital": 100000,
            "monthly_revenue": 30000,
            "monthly_expenses": 18000,
        })
        self.assertEqual(plan.status_code, 200)
        self.assertEqual(len(plan.json()["monthly_plan"]), 12)

        chat = self.client.post("/chatbot/", json={"message": "What is my EMI?"})
        self.assertEqual(chat.status_code, 200)
        self.assertIn("reply", chat.json())

        bad_margin = self.client.post("/assessment/", json={
            "location": "Sulur",
            "business_category": "Dairy",
            "margin_capital": 0,
        })
        self.assertEqual(bad_margin.status_code, 422)

        bad_risk = self.client.post("/assessment/", json={
            "location": "Sulur",
            "business_category": "Dairy",
            "margin_capital": 10000,
            "seasonal_risk": 150,
        })
        self.assertEqual(bad_risk.status_code, 422)

        bad_chat = self.client.post("/chatbot/", json={"message": "   "})
        self.assertEqual(bad_chat.status_code, 422)


if __name__ == "__main__":
    unittest.main()
