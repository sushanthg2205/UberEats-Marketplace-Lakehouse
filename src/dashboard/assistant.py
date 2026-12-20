
import re
import uuid

from src.dashboard.connection import execute_sql, query_dataframe

AI_MODEL = "system.ai.meta-llama-3-3-70b-instruct"

SOURCE_TABLES = {
    "marketplace_overview": "main.uber_eats.gold_marketplace_kpis",
    "daily_sales": "main.uber_eats.gold_daily_sales",
    "top_restaurants": "main.uber_eats.gold_restaurant_performance",
    "restaurant_performance": "main.uber_eats.gold_restaurant_performance",
    "cuisine_ranking": "main.uber_eats.gold_cuisine_performance",
    "cuisine_performance": "main.uber_eats.gold_cuisine_performance",
    "customer_segments": "main.uber_eats.gold_customer_performance",
    "payment_summary": "main.uber_eats.gold_payment_performance",
    "delivery_insights": "main.uber_eats.gold_delivery_time_performance",
}


def extract_top_n(question: str, default: int = 10) -> int:
    """Extract a requested Top N value from a natural-language question."""

    question_lower = question.lower()
    numeric_match = re.search(r"\btop\s+(\d+)\b", question_lower)

    if numeric_match:
        return max(1, min(int(numeric_match.group(1)), 100))

    word_numbers = {
        "one": 1,
        "two": 2,
        "three": 3,
        "four": 4,
        "five": 5,
        "six": 6,
        "seven": 7,
        "eight": 8,
        "nine": 9,
        "ten": 10,
        "twenty": 20,
    }

    for word, number in word_numbers.items():
        if re.search(rf"\btop\s+{word}\b", question_lower):
            return number

    return default


def detect_intent(question: str) -> str:
    """Identify the marketplace analytics intent."""

    q = question.lower()
    ranking_words = [
        "highest",
        "lowest",
        "rank",
        "ranking",
        "most",
        "compare",
        "top",
        "best",
        "largest",
        "biggest",
        "greatest",
        "maximum",
        "minimum",
    ]

    if (
        any(word in q for word in ["restaurant", "restaurants"])
        and any(word in q for word in ranking_words)
    ):
        return "top_restaurants"

    if "restaurant" in q:
        return "restaurant_performance"

    if "cuisine" in q and any(word in q for word in ranking_words):
        return "cuisine_ranking"

    if "cuisine" in q:
        return "cuisine_performance"

    if any(
        word in q
        for word in [
            "customer segment",
            "customer segments",
            "vip",
            "premium",
        ]
    ):
        return "customer_segments"

    if any(word in q for word in ["payment", "payments", "transaction"]):
        return "payment_summary"

    if (
        "deliver" in q
        and any(
            word in q
            for word in [
                "time",
                "speed",
                "performance",
                "fast",
                "normal",
                "slow",
                "category",
                "categories",
                "compare",
                "average",
            ]
        )
    ):
        return "delivery_insights"

    if any(
        word in q
        for word in [
            "daily sales",
            "sales trend",
            "sales trends",
            "day-wise sales",
        ]
    ):
        return "daily_sales"

    if any(
        word in q
        for word in [
            "overview",
            "overall performance",
            "marketplace performance",
            "kpi",
        ]
    ):
        return "marketplace_overview"

    return "marketplace_overview"


def get_evidence(intent: str, limit: int = 10):
    """Retrieve structured evidence from Databricks Gold tables."""

    limit = max(1, min(int(limit), 100))

    queries = {
        "marketplace_overview": """
            SELECT *
            FROM main.uber_eats.gold_marketplace_kpis
        """,

        "daily_sales": f"""
            SELECT
                order_day,
                total_orders,
                delivered_orders,
                cancelled_orders,
                delivered_gross_item_value,
                delivered_discounts,
                estimated_net_revenue,
                average_order_value
            FROM main.uber_eats.gold_daily_sales
            ORDER BY order_day DESC
            LIMIT {limit}
        """,

        "top_restaurants": f"""
            SELECT
                restaurant_id,
                restaurant_name,
                cuisine,
                city,
                rating,
                total_orders,
                delivered_orders,
                estimated_net_revenue,
                average_order_value
            FROM main.uber_eats.gold_restaurant_performance
            ORDER BY estimated_net_revenue DESC
            LIMIT {limit}
        """,

        "restaurant_performance": """
            SELECT
                restaurant_id,
                restaurant_name,
                cuisine,
                city,
                rating,
                total_orders,
                delivered_orders,
                cancelled_orders,
                estimated_net_revenue,
                average_order_value
            FROM main.uber_eats.gold_restaurant_performance
            ORDER BY estimated_net_revenue DESC
            LIMIT 20
        """,

        "cuisine_ranking": """
            SELECT
                cuisine,
                total_restaurants,
                total_orders,
                delivered_orders,
                estimated_net_revenue,
                average_restaurant_rating,
                average_order_value
            FROM main.uber_eats.gold_cuisine_performance
            ORDER BY estimated_net_revenue DESC
        """,

        "cuisine_performance": """
            SELECT *
            FROM main.uber_eats.gold_cuisine_performance
            ORDER BY estimated_net_revenue DESC
        """,

        "customer_segments": """
            SELECT
                customer_segment,
                COUNT(DISTINCT customer_id) AS total_customers,
                SUM(total_orders) AS total_orders,
                SUM(delivered_orders) AS delivered_orders,
                SUM(cancelled_orders) AS cancelled_orders,
                ROUND(SUM(estimated_net_revenue), 2) AS estimated_net_revenue
            FROM main.uber_eats.gold_customer_performance
            GROUP BY customer_segment
            ORDER BY estimated_net_revenue DESC
        """,

        "payment_summary": """
            SELECT
                payment_method,
                payment_status,
                total_transactions,
                total_payment_amount,
                average_payment_amount
            FROM main.uber_eats.gold_payment_performance
            ORDER BY payment_method, payment_status
        """,

        "delivery_insights": """
            SELECT
                delivery_time_category,
                SUM(total_deliveries) AS total_deliveries,
                ROUND(
                    SUM(average_delivery_minutes * total_deliveries)
                    / NULLIF(SUM(total_deliveries), 0),
                    2
                ) AS average_delivery_minutes,
                MIN(minimum_delivery_minutes) AS minimum_delivery_minutes,
                MAX(maximum_delivery_minutes) AS maximum_delivery_minutes
            FROM main.uber_eats.gold_delivery_time_performance
            GROUP BY delivery_time_category
            ORDER BY average_delivery_minutes
        """,
    }

    if intent not in queries:
        raise ValueError(f"Unsupported analytics intent: {intent}")

    return query_dataframe(queries[intent])


def format_currency(value) -> str:
    """Format a numeric value as Indian Rupees."""

    return f"₹{float(value):,.2f}"


def generate_deterministic_answer(question: str, evidence, intent: str):
    """Generate deterministic ranking answers without an LLM."""

    if intent == "top_restaurants":
        if evidence.empty:
            return "No restaurant records were found."

        lines = ["Top restaurants ranked by estimated net revenue:"]

        for index, row in enumerate(evidence.iterrows(), start=1):
            _, restaurant = row

            lines.append(
                f"{index}. {restaurant['restaurant_name']} "
                f"({restaurant['restaurant_id']}) — "
                f"{format_currency(restaurant['estimated_net_revenue'])}"
            )

        return "\n".join(lines)

    if intent == "cuisine_ranking":
        if evidence.empty:
            return "No cuisine records were found."

        lines = ["Cuisine ranking by estimated net revenue:"]

        for index, row in enumerate(evidence.iterrows(), start=1):
            _, cuisine = row

            lines.append(
                f"{index}. {cuisine['cuisine']} — "
                f"{format_currency(cuisine['estimated_net_revenue'])}"
            )

        return "\n".join(lines)

    return None


def generate_ai_answer(question: str, evidence, intent: str) -> str:
    """Generate an evidence-grounded response using Databricks ai_query."""

    evidence_json = evidence.to_json(
        orient="records",
        date_format="iso",
    )

    prompt = f"""
You are an AI data analyst for a food delivery marketplace.

Answer the user's question using ONLY the structured evidence provided.

USER QUESTION:
{question}

DETECTED INTENT:
{intent}

STRUCTURED EVIDENCE:
{evidence_json}

INSTRUCTIONS:
1. Answer the exact question.
2. Use only values present in the evidence.
3. Do not invent missing metrics or facts.
4. Format currency values in Indian Rupees (₹).
5. Explain important business observations in simple language.
6. Clearly distinguish estimated net revenue from payment amounts.
7. Do not describe payment collections as marketplace revenue.
8. For daily sales, report dates, delivered orders and estimated net revenue.
9. For delivery analytics, compare categories using weighted average times.
10. Keep the answer clear and suitable for a business analytics dashboard.

Provide the answer in readable Markdown.
"""

    escaped_prompt = prompt.replace("'", "''")

    result = query_dataframe(
        f"""
        SELECT ai_query(
            '{AI_MODEL}',
            '{escaped_prompt}'
        ) AS ai_response
        """
    )

    if result.empty:
        return "The AI model did not return an answer."

    return str(result.iloc[0]["ai_response"])


def log_agent_query(
    question: str,
    intent: str,
    status: str,
    source_table: str,
    records_analyzed: int,
    ai_model: str,
    requested_limit: int,
    error_message: str = None,
):
    """Insert an assistant execution record into the Delta audit table."""

    execution_id = str(uuid.uuid4())

    values = {
        "execution_id": execution_id,
        "question": question,
        "intent": intent,
        "status": status,
        "source_table": source_table,
        "ai_model": ai_model,
        "error_message": error_message or "",
    }

    escaped = {
        key: str(value).replace("'", "''")
        for key, value in values.items()
    }

    limit_sql = str(requested_limit) if requested_limit is not None else "NULL"

    execute_sql(
        f"""
        INSERT INTO main.uber_eats.agent_query_log (
            execution_id,
            question,
            intent,
            status,
            source_table,
            records_analyzed,
            ai_model,
            requested_limit,
            executed_at,
            error_message
        )
        VALUES (
            '{escaped["execution_id"]}',
            '{escaped["question"]}',
            '{escaped["intent"]}',
            '{escaped["status"]}',
            '{escaped["source_table"]}',
            {int(records_analyzed)},
            '{escaped["ai_model"]}',
            {limit_sql},
            current_timestamp(),
            '{escaped["error_message"]}'
        )
        """
    )

    return execution_id


def ask_marketplace_assistant(question: str) -> dict:
    """Run the complete marketplace analytics assistant workflow."""

    intent = detect_intent(question)
    requested_limit = extract_top_n(question)

    source_table = SOURCE_TABLES.get(
        intent,
        "main.uber_eats.gold_marketplace_kpis",
    )

    try:
        evidence = get_evidence(intent, requested_limit)

        deterministic_answer = generate_deterministic_answer(
            question,
            evidence,
            intent,
        )

        if deterministic_answer is not None:
            answer = deterministic_answer
            ai_model = "deterministic_spark"
        else:
            answer = generate_ai_answer(
                question,
                evidence,
                intent,
            )
            ai_model = "meta-llama-3-3-70b-instruct"

        execution_id = log_agent_query(
            question=question,
            intent=intent,
            status="SUCCESS",
            source_table=source_table,
            records_analyzed=len(evidence),
            ai_model=ai_model,
            requested_limit=requested_limit,
        )

        return {
            "answer": answer,
            "intent": intent,
            "status": "SUCCESS",
            "source_table": source_table,
            "records_analyzed": len(evidence),
            "ai_model": ai_model,
            "execution_id": execution_id,
            "requested_limit": requested_limit,
        }

    except Exception as error:
        error_message = str(error)

        try:
            execution_id = log_agent_query(
                question=question,
                intent=intent,
                status="LLM_ERROR",
                source_table=source_table,
                records_analyzed=0,
                ai_model=AI_MODEL,
                requested_limit=requested_limit,
                error_message=error_message,
            )
        except Exception:
            execution_id = None

        return {
            "answer": f"Unable to process your question: {error_message}",
            "intent": intent,
            "status": "ERROR",
            "source_table": source_table,
            "records_analyzed": 0,
            "ai_model": AI_MODEL,
            "execution_id": execution_id,
            "requested_limit": requested_limit,
        }
