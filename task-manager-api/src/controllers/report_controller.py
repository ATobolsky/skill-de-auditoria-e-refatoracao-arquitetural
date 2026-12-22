from datetime import timedelta

from flask import jsonify, request
from sqlalchemy import func

from src.config.settings import Settings
from src.database import db
from src.models.category import Category
from src.models.task import Task, utc_now
from src.models.user import User
from src.utils.helpers import calculate_percentage


class ReportController:
    @staticmethod
    def summary_report():
        total_tasks = Task.query.count()
        total_users = User.query.count()
        total_categories = Category.query.count()

        pending = Task.query.filter_by(status="pending").count()
        in_progress = Task.query.filter_by(status="in_progress").count()
        done = Task.query.filter_by(status="done").count()
        cancelled = Task.query.filter_by(status="cancelled").count()

        priorities = {
            "critical": Task.query.filter_by(priority=1).count(),
            "high": Task.query.filter_by(priority=2).count(),
            "medium": Task.query.filter_by(priority=3).count(),
            "low": Task.query.filter_by(priority=4).count(),
            "minimal": Task.query.filter_by(priority=5).count(),
        }

        now = utc_now()
        overdue_list = []
        for task in Task.query.all():
            if task.is_overdue():
                overdue_list.append(
                    {
                        "id": task.id,
                        "title": task.title,
                        "due_date": str(task.due_date),
                        "days_overdue": (now - task.due_date).days,
                    }
                )

        seven_days_ago = now - timedelta(days=7)
        recent_tasks = Task.query.filter(Task.created_at >= seven_days_ago).count()
        recent_done = Task.query.filter(
            Task.status == "done", Task.updated_at >= seven_days_ago
        ).count()

        user_stats = []
        for user in User.query.all():
            user_tasks = Task.query.filter_by(user_id=user.id).all()
            total = len(user_tasks)
            completed = sum(1 for task in user_tasks if task.status == "done")
            user_stats.append(
                {
                    "user_id": user.id,
                    "user_name": user.name,
                    "total_tasks": total,
                    "completed_tasks": completed,
                    "completion_rate": calculate_percentage(completed, total),
                }
            )

        return jsonify(
            {
                "generated_at": str(now),
                "overview": {
                    "total_tasks": total_tasks,
                    "total_users": total_users,
                    "total_categories": total_categories,
                },
                "tasks_by_status": {
                    "pending": pending,
                    "in_progress": in_progress,
                    "done": done,
                    "cancelled": cancelled,
                },
                "tasks_by_priority": priorities,
                "overdue": {"count": len(overdue_list), "tasks": overdue_list},
                "recent_activity": {
                    "tasks_created_last_7_days": recent_tasks,
                    "tasks_completed_last_7_days": recent_done,
                },
                "user_productivity": user_stats,
            }
        ), 200

    @staticmethod
    def user_report(user_id):
        user = db.session.get(User, user_id)
        if not user:
            return jsonify({"error": "Usuário não encontrado"}), 404

        tasks = Task.query.filter_by(user_id=user_id).all()
        total = len(tasks)
        done = pending = in_progress = cancelled = overdue = high_priority = 0
        for task in tasks:
            if task.status == "done":
                done += 1
            elif task.status == "pending":
                pending += 1
            elif task.status == "in_progress":
                in_progress += 1
            elif task.status == "cancelled":
                cancelled += 1
            if task.priority <= Settings.HIGH_PRIORITY_MAX:
                high_priority += 1
            if task.is_overdue():
                overdue += 1

        return jsonify(
            {
                "user": {"id": user.id, "name": user.name, "email": user.email},
                "statistics": {
                    "total_tasks": total,
                    "done": done,
                    "pending": pending,
                    "in_progress": in_progress,
                    "cancelled": cancelled,
                    "overdue": overdue,
                    "high_priority": high_priority,
                    "completion_rate": calculate_percentage(done, total),
                },
            }
        ), 200

    @staticmethod
    def get_categories():
        categories = Category.query.all()
        counts = dict(
            db.session.query(Task.category_id, func.count(Task.id))
            .group_by(Task.category_id)
            .all()
        )
        result = []
        for category in categories:
            data = category.to_dict()
            data["task_count"] = counts.get(category.id, 0)
            result.append(data)
        return jsonify(result), 200

    @staticmethod
    def create_category():
        data = request.get_json(silent=True)
        if not data:
            return jsonify({"error": "Dados inválidos"}), 400
        name = data.get("name")
        if not name:
            return jsonify({"error": "Nome é obrigatório"}), 400

        category = Category()
        category.name = name
        category.description = data.get("description", "")
        category.color = data.get("color", Settings.DEFAULT_COLOR)
        try:
            db.session.add(category)
            db.session.commit()
            return jsonify(category.to_dict()), 201
        except Exception:
            db.session.rollback()
            return jsonify({"error": "Erro ao criar categoria"}), 500

    @staticmethod
    def update_category(cat_id):
        category = db.session.get(Category, cat_id)
        if not category:
            return jsonify({"error": "Categoria não encontrada"}), 404
        data = request.get_json(silent=True) or {}
        if "name" in data:
            category.name = data["name"]
        if "description" in data:
            category.description = data["description"]
        if "color" in data:
            category.color = data["color"]
        try:
            db.session.commit()
            return jsonify(category.to_dict()), 200
        except Exception:
            db.session.rollback()
            return jsonify({"error": "Erro ao atualizar"}), 500

    @staticmethod
    def delete_category(cat_id):
        category = db.session.get(Category, cat_id)
        if not category:
            return jsonify({"error": "Categoria não encontrada"}), 404
        try:
            db.session.delete(category)
            db.session.commit()
            return jsonify({"message": "Categoria deletada"}), 200
        except Exception:
            db.session.rollback()
            return jsonify({"error": "Erro ao deletar"}), 500
