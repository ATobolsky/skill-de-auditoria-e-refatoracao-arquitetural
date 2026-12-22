from flask import Blueprint

from src.controllers.report_controller import ReportController

report_bp = Blueprint("reports", __name__)

report_bp.add_url_rule(
    "/reports/summary", "summary_report", ReportController.summary_report, methods=["GET"]
)
report_bp.add_url_rule(
    "/reports/user/<int:user_id>",
    "user_report",
    ReportController.user_report,
    methods=["GET"],
)
report_bp.add_url_rule(
    "/categories", "get_categories", ReportController.get_categories, methods=["GET"]
)
report_bp.add_url_rule(
    "/categories", "create_category", ReportController.create_category, methods=["POST"]
)
report_bp.add_url_rule(
    "/categories/<int:cat_id>",
    "update_category",
    ReportController.update_category,
    methods=["PUT"],
)
report_bp.add_url_rule(
    "/categories/<int:cat_id>",
    "delete_category",
    ReportController.delete_category,
    methods=["DELETE"],
)
