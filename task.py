import uuid
import datetime

class Task:
    def __init__(self, title: str, description: str):
        self.id = uuid.uuid4()
        self.title = title
        self.description = description
        self.status = "To Do"
        self.created_at = datetime.datetime.now(datetime.timezone.utc)
        self.updated_at = self.created_at
