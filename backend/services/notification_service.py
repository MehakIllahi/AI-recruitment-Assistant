from sqlalchemy.orm import Session

from models.notification import Notification
from models.user import User


def notify(db: Session, user_id: int, title: str, message: str, type: str, link: str = None):
    n = Notification(
        user_id=user_id,
        title=title,
        message=message,
        type=type,
        link=link,
    )
    db.add(n)
    db.commit()
    db.refresh(n)
    return n


def notify_all_hr(db: Session, title: str, message: str, type: str, link: str = None):
    hr_users = db.query(User).filter(User.role == "hr").all()
    for hr in hr_users:
        notify(db, hr.id, title, message, type, link)
