import unittest
import uuid
import datetime
from project_manager import ProjectManager
from task import Task

class TestProjectManager(unittest.TestCase):

    def test_create_task(self):
        project_manager = ProjectManager()
        title = "Test Task"
        description = "This is a test task"
        
        returned_task = project_manager.create_task(title, description)
        
        self.assertEqual(len(project_manager.tasks), 1)
        self.assertIs(project_manager.tasks[0], returned_task)
        self.assertIsInstance(returned_task, Task)
        self.assertEqual(returned_task.title, title)
        self.assertEqual(returned_task.description, description)
        self.assertEqual(returned_task.status, "To Do")
        self.assertIsNotNone(returned_task.id)
        self.assertIsInstance(returned_task.id, uuid.UUID)
        self.assertIsNotNone(returned_task.created_at)
        self.assertIsInstance(returned_task.created_at, datetime.datetime)
        self.assertIsNotNone(returned_task.updated_at)
        self.assertIsInstance(returned_task.updated_at, datetime.datetime)
        self.assertEqual(returned_task.updated_at, returned_task.created_at)

    def test_create_multiple_tasks(self):
        project_manager = ProjectManager()
        
        title1 = "Task 1"
        description1 = "Desc 1"
        task1 = project_manager.create_task(title1, description1)
        
        title2 = "Task 2"
        description2 = "Desc 2"
        task2 = project_manager.create_task(title2, description2)
        
        self.assertEqual(len(project_manager.tasks), 2)
        self.assertIs(project_manager.tasks[0], task1)
        self.assertIs(project_manager.tasks[1], task2)
        self.assertNotEqual(task1.id, task2.id)

if __name__ == '__main__':
    unittest.main()
