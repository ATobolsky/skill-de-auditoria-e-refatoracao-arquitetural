from flask import jsonify, request
from sqlalchemy.orm import joinedload

from src.config.settings import Settings
from src.database import db
from src.models.category import Category
from src.models.task import Task, utc_now
from src.models.user import User
from src.utils.helpers import parse_date


def _serialize_task(task, include_relations=False):
    data = task.to_dict()
    data["overdue"] = task.is_overdue()
    if include_relations:
        data["user_name"] = task.user.name if task.user else None
        data["category_name"] = task.category.name if task.category else None
    return data


class TaskController:
    @staticmethod
    def list_tasks():
        tasks = Task.query.options(
            joinedload(Task.user), joinedload(Task.category)
        ).all()
        return jsonify([_serialize_task(task, include_relations=True) for task in tasks]), 200

    @staticmethod
    def get_task(task_id):
        task = db.session.get(Task, task_id)
        if not task:
            return jsonify({"error": "Task não encontrada"}), 404
        return jsonify(_serialize_task(task)), 200

    @staticmethod
    def create_task():
        data = request.get_json(silent=True)
        if not data:
            return jsonify({"error": "Dados inválidos"}), 400

        title = data.get("title")
        if not title:
            return jsonify({"error": "Título é obrigatório"}), 400
        if len(title) < Settings.MIN_TITLE_LENGTH:
            return jsonify({"error": "Título muito curto"}), 400
        if len(title) > Settings.MAX_TITLE_LENGTH:
            return jsonify({"error": "Título muito longo"}), 400

        status = data.get("status", "pending")
        priority = data.get("priority", Settings.DEFAULT_PRIORITY)
        user_id = data.get("user_id")
        category_id = data.get("category_id")
        due_date = data.get("due_date")
        tags = data.get("tags")

        if status not in Settings.VALID_STATUSES:
            return jsonify({"error": "Status inválido"}), 400
        if priority < Settings.MIN_PRIORITY or priority > Settings.MAX_PRIORITY:
            return jsonify({"error": "Prioridade deve ser entre 1 e 5"}), 400
        if user_id and not db.session.get(User, user_id):
            return jsonify({"error": "Usuário não encontrado"}), 404
        if category_id and not db.session.get(Category, category_id):
            return jsonify({"error": "Categoria não encontrada"}), 404

        task = Task()
        task.title = title
        task.description = data.get("description", "")
        task.status = status
        task.priority = priority
        task.user_id = user_id
        task.category_id = category_id

        if due_date:
            parsed = parse_date(due_date)
            if not parsed:
                return jsonify({"error": "Formato de data inválido. Use YYYY-MM-DD"}), 400
            task.due_date = parsed

        if tags:
            task.tags = ",".join(tags) if isinstance(tags, list) else tags

        try:
            db.session.add(task)
            db.session.commit()
            return jsonify(task.to_dict()), 201
        except Exception:
            db.session.rollback()
            return jsonify({"error": "Erro ao criar task"}), 500

    @staticmethod
    def update_task(task_id):
        task = db.session.get(Task, task_id)
        if not task:
            return jsonify({"error": "Task não encontrada"}), 404

        data = request.get_json(silent=True)
        if not data:
            return jsonify({"error": "Dados inválidos"}), 400

        if "title" in data:
            if len(data["title"]) < Settings.MIN_TITLE_LENGTH:
                return jsonify({"error": "Título muito curto"}), 400
            if len(data["title"]) > Settings.MAX_TITLE_LENGTH:
                return jsonify({"error": "Título muito longo"}), 400
            task.title = data["title"]

        if "description" in data:
            task.description = data["description"]

        if "status" in data:
            if data["status"] not in Settings.VALID_STATUSES:
                return jsonify({"error": "Status inválido"}), 400
            task.status = data["status"]

        if "priority" in data:
            if data["priority"] < Settings.MIN_PRIORITY or data["priority"] > Settings.MAX_PRIORITY:
                return jsonify({"error": "Prioridade deve ser entre 1 e 5"}), 400
            task.priority = data["priority"]

        if "user_id" in data:
            if data["user_id"] and not db.session.get(User, data["user_id"]):
                return jsonify({"error": "Usuário não encontrado"}), 404
            task.user_id = data["user_id"]

        if "category_id" in data:
            if data["category_id"] and not db.session.get(Category, data["category_id"]):
                return jsonify({"error": "Categoria não encontrada"}), 404
            task.category_id = data["category_id"]

        if "due_date" in data:
            if data["due_date"]:
                parsed = parse_date(data["due_date"])
                if not parsed:
                    return jsonify({"error": "Formato de data inválido"}), 400
                task.due_date = parsed
            else:
                task.due_date = None

        if "tags" in data:
            tags = data["tags"]
            task.tags = ",".join(tags) if isinstance(tags, list) else tags

        task.updated_at = utc_now()

        try:
            db.session.commit()
            return jsonify(task.to_dict()), 200
        except Exception:
            db.session.rollback()
            return jsonify({"error": "Erro ao atualizar"}), 500

    @staticmethod
    def delete_task(task_id):
        task = db.session.get(Task, task_id)
        if not task:
            return jsonify({"error": "Task não encontrada"}), 404
        try:
            db.session.delete(task)
            db.session.commit()
            return jsonify({"message": "Task deletada com sucesso"}), 200
        except Exception:
            db.session.rollback()
            return jsonify({"error": "Erro ao deletar"}), 500

    @staticmethod
    def search_tasks():
        query = request.args.get("q", "")
        status = request.args.get("status", "")
        priority = request.args.get("priority", "")
        user_id = request.args.get("user_id", "")

        tasks = Task.query
        if query:
            like = f"%{query}%"
            tasks = tasks.filter(
                db.or_(Task.title.like(like), Task.description.like(like))
            )
        if status:
            tasks = tasks.filter(Task.status == status)
        if priority:
            tasks = tasks.filter(Task.priority == int(priority))
        if user_id:
            tasks = tasks.filter(Task.user_id == int(user_id))

        return jsonify([task.to_dict() for task in tasks.all()]), 200

    @staticmethod
    def task_stats():
        total = Task.query.count()
        pending = Task.query.filter_by(status="pending").count()
        in_progress = Task.query.filter_by(status="in_progress").count()
        done = Task.query.filter_by(status="done").count()
        cancelled = Task.query.filter_by(status="cancelled").count()
        overdue_count = sum(1 for task in Task.query.all() if task.is_overdue())
        return jsonify(
            {
                "total": total,
                "pending": pending,
                "in_progress": in_progress,
                "done": done,
                "cancelled": cancelled,
                "overdue": overdue_count,
                "completion_rate": round((done / total) * 100, 2) if total > 0 else 0,
            }
        ), 200
