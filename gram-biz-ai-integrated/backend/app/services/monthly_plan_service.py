def generate_startup_guidance(
    business_category: str,
    location: str,
    starting_capital: float,
    monthly_revenue: float,
    monthly_expenses: float,
    initial_knowledge: str = "none",
):
    category_advice = {
        "dairy": {
            1: "Check milk demand in the local area and start with a small supply.",
            2: "Build trust with nearby shops and households.",
            3: "Reduce spoilage and improve cold storage.",
            4: "Track daily sales and adjust quantity.",
            5: "Negotiate better supplier rates for fodder and feed.",
            6: "Use local promotion to grow repeat customers.",
            7: "Add paneer, curd, or ghee if demand is stable.",
            8: "Improve packaging and delivery timing.",
            9: "Focus on quality consistency and margins.",
            10: "Build savings and keep emergency veterinary reserve.",
            11: "Prepare for seasonal demand and feed-price changes.",
            12: "Review profits and plan for herd or route expansion.",
        },
        "poultry": {
            1: "Validate local egg/meat demand and verify biosecurity setup.",
            2: "Track feed conversion ratio and daily mortality closely.",
            3: "Secure reliable chick and feed suppliers to control costs.",
            4: "Build direct supply agreements with local shops and eateries.",
            5: "Review vaccination schedule and litter management.",
            6: "Promote farm-fresh produce locally to grow repeat buyers.",
            7: "Optimize batch timing around local festivals and market days.",
            8: "Reduce wastage during handling and transport.",
            9: "Negotiate bulk feed rates to protect margins.",
            10: "Maintain a cash buffer for temperature or disease risks.",
            11: "Prepare shelter ventilation/heating for seasonal weather shifts.",
            12: "Review annual flock profitability and plan next batch scale.",
        },
        "retail": {
            1: "Stock fast-moving daily essentials based on local household demand.",
            2: "Track which items sell fastest and cut slow-moving stock.",
            3: "Build credit discipline—keep receivables small and tracked.",
            4: "Negotiate better wholesale terms with two or more distributors.",
            5: "Improve shelf layout, pricing visibility, and billing speed.",
            6: "Offer local WhatsApp ordering or bundle deals for regulars.",
            7: "Expand high-margin categories carefully based on sales data.",
            8: "Reduce stockouts and spoilage with weekly inventory checks.",
            9: "Review margins per category and adjust pricing where needed.",
            10: "Stock up early for peak festival demand without over-borrowing.",
            11: "Save peak-season profits as working-capital reserve.",
            12: "Audit annual cash flow, supplier terms, and expansion options.",
        },
        "textiles": {
            1: "Start with core products/stitching services matching local demand.",
            2: "Collect feedback on fit, fabric quality, and delivery turnaround.",
            3: "Track raw material costs and minimize fabric offcut waste.",
            4: "Build repeat orders from households, schools, or local shops.",
            5: "Standardize measurements and turnaround schedules.",
            6: "Showcase completed work locally and on WhatsApp/social channels.",
            7: "Add seasonal or custom designs once core workflow is steady.",
            8: "Diversify buyers so you are not dependent on a single customer.",
            9: "Review pricing to protect margins against raw material swings.",
            10: "Plan stock and labor ahead of festival and wedding peaks.",
            11: "Save profits during peak months to cover slower seasons.",
            12: "Evaluate equipment upgrades and annual profitability.",
        },
        "food processing": {
            1: "Test recipes with local customers and confirm basic food-safety compliance.",
            2: "Standardize batch quality, weight, and shelf-life checks.",
            3: "Source raw materials from reliable local farmers/suppliers.",
            4: "Reduce spoilage and refine packaging to keep products fresh.",
            5: "Pitch repeat retail placement with nearby kirana and tea shops.",
            6: "Offer small trial packs to win new households and repeat buyers.",
            7: "Add a complementary variant/flavor once your flagship sells steadily.",
            8: "Improve labeling, expiry tracking, and batch cost records.",
            9: "Review gross margins by SKU and drop unprofitable items.",
            10: "Lock in raw material stock ahead of seasonal price spikes.",
            11: "Build a reserve for licensing renewals and equipment upkeep.",
            12: "Review annual sales, compliance status, and distributor expansion.",
        },
    }

    default_advice = {
        1: "Start small and validate demand.",
        2: "Collect customer feedback.",
        3: "Reduce waste and control cost.",
        4: "Focus on repeat customers.",
        5: "Improve operations.",
        6: "Use local promotion.",
        7: "Expand carefully.",
        8: "Add something new only if stable.",
        9: "Improve margins.",
        10: "Save profit.",
        11: "Plan growth.",
        12: "Review and reset.",
    }

    cat = business_category.strip().lower()
    advice_map = category_advice.get(cat, default_advice)

    total_profit = 0.0
    plan = []

    for month in range(1, 13):
        if month == 1:
            revenue = monthly_revenue * 0.85
            expenses = monthly_expenses * 1.10
        elif month in [2, 3]:
            revenue = monthly_revenue * 0.95
            expenses = monthly_expenses * 1.00
        elif month in [4, 5, 6]:
            revenue = monthly_revenue * 1.05
            expenses = monthly_expenses * 0.98
        elif month in [7, 8, 9]:
            revenue = monthly_revenue * 1.15
            expenses = monthly_expenses * 1.02
        else:
            revenue = monthly_revenue * 1.20
            expenses = monthly_expenses * 0.97

        profit = round(revenue - expenses, 2)
        total_profit += profit

        action = advice_map.get(month, "Keep improving step by step.")

        if profit >= 0:
            if_profit = "Reinvest a part of the profit into growth, marketing, or better stock."
            if_loss = "Reduce costs, validate demand, and improve the offer."
        else:
            if_profit = "Use the profit to strengthen the next month’s plan."
            if_loss = "Cut unnecessary spending and focus on survival first."

        plan.append({
            "month": month,
            "revenue": round(revenue, 2),
            "expenses": round(expenses, 2),
            "profit": profit,
            "action": action,
            "if_profit": if_profit,
            "if_loss": if_loss,
        })

    return round(total_profit, 2), plan
