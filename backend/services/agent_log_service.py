
from backend.database.db import SessionLocal
from backend.database.models import AgentExecutionLog


def save_agent_log(
    session_id: str,
    agent_name: str,
    action: str,
    input_text: str,
    output_text: str,
    status: str = "Success"
):
    """Save AI agent execution details."""

    db = SessionLocal()

    try:
        log = AgentExecutionLog(
            session_id=session_id,
            agent_name=agent_name,
            action=action,
            input_text=input_text,
            output_text=output_text,
            status=status
        )

        db.add(log)
        db.commit()
        db.refresh(log)

        return {
            "log_id": log.id,
            "agent_name": log.agent_name,
            "status": log.status,
            "message": "Agent execution log saved successfully."
        }

    finally:
        db.close()


def get_agent_logs(session_id: str = None):
    """Retrieve agent execution logs."""

    db = SessionLocal()

    try:
        query = db.query(AgentExecutionLog)

        if session_id:
            query = query.filter(
                AgentExecutionLog.session_id == session_id
            )

        logs = query.order_by(
            AgentExecutionLog.timestamp.desc()
        ).all()

        return [
            {
                "log_id": log.id,
                "session_id": log.session_id,
                "agent_name": log.agent_name,
                "action": log.action,
                "input_text": log.input_text,
                "output_text": log.output_text,
                "status": log.status,
                "timestamp": log.timestamp.isoformat()
            }
            for log in logs
        ]

    finally:
        db.close()
