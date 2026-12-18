import csv
import json
import re
from pathlib import Path
from datetime import datetime

from rag import PolicySearch

# AI-assisted (ChatGPT); Checked by me.
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_order",
            "description": "Retrieve order details and delivery delay.",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "string",
                        "description": "Order ID such as KTS1004"
                    }
                },
                "required": ["order_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "check_pincode",
            "description": "Check delivery availability and fee.",
            "parameters": {
                "type": "object",
                "properties": {
                    "pincode": {
                        "type": "string",
                        "description": "Six-digit delivery pincode"
                    }
                },
                "required": ["pincode"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_policy",
            "description": "Search company policy documents.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Customer policy question"
                    }
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "calculate_refund",
            "description": "Calculate the eligible refund amount.",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "string",
                        "description": "Customer order ID"
                    },
                    "reason": {
                        "type": "string",
                        "description": "Reason for requesting a refund",
                        "enum": ["late", "quality", "wrong_item"]
                    }
                },
                "required": ["order_id", "reason"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "issue_refund",
            "description": "Record a simulated refund for an order.",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "string",
                        "description": "Customer order ID"
                    },
                    "amount": {
                        "type": "integer",
                        "description": "Refund amount in rupees"
                    }
                },
                "required": ["order_id", "amount"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "escalate_to_human",
            "description": "Escalate an issue to a supervisor.",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "string",
                        "description": "Customer order ID"
                    },
                    "summary": {
                        "type": "string",
                        "description": "Summary of the customer issue"
                    }
                },
                "required": ["order_id", "summary"]
            }
        }
    }
]

# AI-assisted (ChatGPT); Checked by me.
class Toolbox:

    def __init__(self, data_dir="data", docs_dir="docs"):
        data_path = Path(data_dir)

        with open(
            data_path / "orders.csv",
            encoding="utf-8",
            newline=""
        ) as file:
            self.orders = {
                row["order_id"]: row
                for row in csv.DictReader(file)
            }

        with open(
            data_path / "zones.csv",
            encoding="utf-8",
            newline=""
        ) as file:
            self.zones = {
                row["pincode"]: row
                for row in csv.DictReader(file)
            }

        self.search = PolicySearch(docs_dir)
        self.refunds = []
        self.escalations = []

            # AI-assisted (ChatGPT); Checked by me.
    def get_order(self, order_id):
        order_id = order_id.strip().upper()

        if order_id not in self.orders:
            return {"error": f"order {order_id} not found"}

        row = self.orders[order_id]

        promised = row["promised_time"]
        delivered = row["delivered_time"] or None

        late_minutes = None

        if delivered is not None:
            promised_dt = datetime.strptime(
                promised, "%H:%M"
            )

            delivered_dt = datetime.strptime(
                delivered, "%H:%M"
            )

            late_minutes = int(
                (delivered_dt - promised_dt)
                .total_seconds() / 60
            )

        return {
            "order_id": order_id,
            "customer_id": row["customer_id"],
            "items": row["items"],
            "payment": row["payment"],
            "status": row["status"],
            "promised_time": promised,
            "amount": int(row["amount"]),
            "delivered_time": delivered,
            "late_minutes": late_minutes
        }
        # AI-assisted (ChatGPT); Checked by me.
    def check_pincode(self, pincode):

        if not re.fullmatch(r"[0-9]{6}", pincode):
            return {"error": "pincode must have 6 digits"}

        row = self.zones.get(pincode)

        if row is None:
            return {
                "pincode": pincode,
                "area": None,
                "serviceable": False,
                "delivery_fee": None
            }

        serviceable = (
            row["serviceable"].strip().lower()
            in {"yes", "true", "1"}
        )

        return {
            "pincode": pincode,
            "area": row["area"],
            "serviceable": serviceable,
            "delivery_fee": (
                int(row["delivery_fee"])
                if serviceable else None
            )
        }
    def search_policy(self, query):
        return {
            "query": query,
            "results": self.search.search(query, k=3)
        }
        # AI-assisted (ChatGPT); Checked by me.
    def calculate_refund(self, order_id, reason):

        order = self.get_order(order_id)

        if "error" in order:
            return order

        order_id = order["order_id"]

        if order["status"] != "Delivered":
            return {
                "error": (
                    f"order {order_id} is "
                    f"{order['status']}; "
                    "only delivered orders can be refunded"
                )
            }

        if reason == "late":
            late = order["late_minutes"] or 0

            if late >= 60:
                percent = 50
            elif late >= 30:
                percent = 25
            else:
                percent = 0

        elif reason == "quality":
            percent = 50

        elif reason == "wrong_item":
            percent = 100

        else:
            return {
                "error": "reason must be one of: late, quality, wrong_item"
            }

        refund = (
            order["amount"] * percent + 50
        ) // 100

        return {
            "order_id": order_id,
            "reason": reason,
            "percent": percent,
            "refund": refund,
            "needs_approval": refund > 300
        }
        # AI-assisted (ChatGPT); Checked by me.
    def issue_refund(self, order_id, amount):

        order_id = order_id.strip().upper()

        if order_id not in self.orders:
            return {"error": f"order {order_id} not found"}

        for refund in self.refunds:
            if refund["order_id"] == order_id:
                return {
                    "error": f"order {order_id} already refunded"
                }

        record = {
            "order_id": order_id,
            "amount": amount,
            "refund_id": f"RF-{order_id}"
        }

        self.refunds.append(record)

        return record.copy()
        # AI-assisted (ChatGPT); Checked by me.
    def escalate_to_human(self, order_id, summary):

        order_id = order_id.strip().upper()

        ticket = f"ESC-{len(self.escalations) + 1:03d}"

        result = {
            "ticket": ticket,
            "message": (
                "A supervisor will call you within 2 hours."
            )
        }

        self.escalations.append({
            "order_id": order_id,
            "summary": summary,
            **result
        })

        return result
        # AI-assisted (ChatGPT); Checked by me.
    def call(self, name, arguments):

        try:
            schemas = {
                tool["function"]["name"]:
                tool["function"]["parameters"]
                for tool in TOOLS
            }

            if name not in schemas:
                return {"error": f"unknown tool: {name}"}

            if isinstance(arguments, str):
                try:
                    arguments = json.loads(arguments)
                except json.JSONDecodeError:
                    return {
                        "error": "arguments are not valid JSON"
                    }

            if not isinstance(arguments, dict):
                return {
                    "error": "arguments must be an object"
                }

            schema = schemas[name]
            properties = schema["properties"]

            for arg in schema["required"]:
                if arg not in arguments:
                    return {
                        "error": f"missing argument: {arg}"
                    }

            for arg, value in arguments.items():

                if arg not in properties:
                    return {
                        "error": f"unexpected argument: {arg}"
                    }

                expected = properties[arg]["type"]

                if expected == "string":
                    valid = isinstance(value, str)

                elif expected == "integer":
                    valid = (
                        isinstance(value, int)
                        and not isinstance(value, bool)
                    )

                else:
                    valid = False

                if not valid:
                    return {
                        "error": (
                            f"argument {arg} must be {expected}"
                        )
                    }

                allowed = properties[arg].get("enum")

                if allowed and value not in allowed:
                    return {
                        "error": (
                            f"{arg} must be one of: "
                            + ", ".join(allowed)
                        )
                    }

            method = getattr(self, name)

            return method(**arguments)

        except Exception as exc:
            return {
                "error": f"tool failed: {type(exc).__name__}"
            }