from task import Task

class ProjectManager:
    def __init__(self):
        self.tasks = []

    def create_task(self, title: str, description: str) -> Task:
        new_task = Task(title=title, description=description)
        self.tasks.append(new_task)
        return new_task
