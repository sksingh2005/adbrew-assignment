"""Integration tests for MongoTodoRepository against a real MongoDB.

They use a dedicated throwaway database and are skipped when MongoDB is
not reachable, so the unit test suite still runs anywhere.
"""
from datetime import datetime, timedelta, timezone
from unittest import SkipTest

from django.conf import settings
from django.test import SimpleTestCase
from pymongo import MongoClient
from pymongo.errors import PyMongoError

from todos.entities import NewTodo
from todos.repository import MongoTodoRepository

TEST_DB_NAME = "todos_integration_tests"
CREATED_AT = datetime(2026, 12, 4, 10, 30, tzinfo=timezone.utc)


class MongoTodoRepositoryTests(SimpleTestCase):
    @classmethod
    def setUpClass(cls):
        # Check availability before super(): if we skip, tearDownClass does not
        # run, so nothing must have been set up yet.
        cls.mongo_client = MongoClient(
            host=settings.MONGO["HOST"],
            port=settings.MONGO["PORT"],
            serverSelectionTimeoutMS=1000,
            tz_aware=True,
        )
        try:
            cls.mongo_client.admin.command("ping")
        except PyMongoError:
            cls.mongo_client.close()
            raise SkipTest("MongoDB is not reachable")
        super().setUpClass()

    @classmethod
    def tearDownClass(cls):
        cls.mongo_client.drop_database(TEST_DB_NAME)
        cls.mongo_client.close()
        super().tearDownClass()

    def setUp(self):
        collection = self.mongo_client[TEST_DB_NAME]["todos"]
        collection.delete_many({})
        self.repository = MongoTodoRepository(collection)

    def test_add_then_list_round_trips_todo(self):
        saved = self.repository.add(NewTodo(description="Learn Mongo", created_at=CREATED_AT))

        self.assertTrue(saved.id)
        self.assertEqual(self.repository.list_all(), [saved])

    def test_list_all_returns_newest_first(self):
        older = self.repository.add(NewTodo("older", CREATED_AT))
        newer = self.repository.add(NewTodo("newer", CREATED_AT + timedelta(seconds=1)))

        self.assertEqual(self.repository.list_all(), [newer, older])
