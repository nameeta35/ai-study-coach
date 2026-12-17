import os
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from unittest import TestCase, skipUnless
from uuid import UUID, uuid4

from sqlalchemy import delete, event, select
from sqlalchemy.exc import IntegrityError, OperationalError
from sqlalchemy.orm import Session

from study_coach.db import database_engine
from study_coach.exceptions import DatabaseUnavailable, IdempotencyConflict, SessionNotFound
from study_coach.models import LibraryEntry, StudySession
from study_coach.models.study_session import RecallQuestion
from study_coach.repositories.study_sessions import load_session, start_session

DATABASE_URL = os.getenv("STUDY_COACH_TEST_DATABASE_URL")
STARTER_ID = UUID("6138fc2e-e324-4f9f-b260-2863725a5261")


@skipUnless(DATABASE_URL, "set STUDY_COACH_TEST_DATABASE_URL to a migrated test database")
class StartSessionPostgresTest(TestCase):
    def setUp(self):
        self.engine = database_engine(DATABASE_URL)
        self.learner_id = f"test-{uuid4()}"
        self.addCleanup(self.remove_test_rows)

    def remove_test_rows(self):
        with Session(self.engine) as db, db.begin():
            db.execute(delete(StudySession).where(StudySession.learner_id == self.learner_id))
            db.execute(delete(LibraryEntry).where(LibraryEntry.learner_id == self.learner_id))

    def test_concurrent_retries_commit_one_session_and_library_entry(self):
        ready = Barrier(2)

        def synchronize_inserts(_conn, _cursor, statement, *_):
            if statement.startswith("INSERT INTO study_sessions"):
                ready.wait(timeout=10)

        event.listen(self.engine, "before_cursor_execute", synchronize_inserts)
        try:
            with ThreadPoolExecutor(max_workers=2) as pool:
                futures = [
                    pool.submit(start_session, DATABASE_URL, self.learner_id, STARTER_ID, "key")
                    for _ in range(2)
                ]
                first, second = [future.result() for future in futures]
        finally:
            event.remove(self.engine, "before_cursor_execute", synchronize_inserts)

        self.assertEqual(first, second)
        with Session(self.engine) as db:
            stored = db.scalars(
                select(StudySession).where(StudySession.learner_id == self.learner_id)
            ).one()
            self.assertEqual(stored.id, first)
            self.assertEqual(stored.stage, "mental_map")
            self.assertIsNotNone(db.get(LibraryEntry, (self.learner_id, STARTER_ID)))

        with self.assertRaises(IdempotencyConflict):
            start_session(DATABASE_URL, self.learner_id, uuid4(), "key")

    def test_library_write_failure_rolls_back_session(self):
        def fail_library_insert(_conn, _cursor, statement, *_):
            if statement.startswith("INSERT INTO library_entries"):
                raise OperationalError(None, None, OSError("simulated library write failure"))

        event.listen(self.engine, "before_cursor_execute", fail_library_insert)
        try:
            with self.assertRaises(DatabaseUnavailable) as error:
                start_session(DATABASE_URL, self.learner_id, STARTER_ID, "key")
            self.assertIsInstance(error.exception.__cause__, OperationalError)
        finally:
            event.remove(self.engine, "before_cursor_execute", fail_library_insert)

        with Session(self.engine) as db:
            self.assertIsNone(
                db.scalar(select(StudySession.id).where(StudySession.learner_id == self.learner_id))
            )
            self.assertIsNone(db.get(LibraryEntry, (self.learner_id, STARTER_ID)))

    def test_resume_is_repeatable_and_owner_scoped(self) -> None:
        session_id = start_session(DATABASE_URL, self.learner_id, STARTER_ID, "resume")
        snapshots = []
        for _ in range(2):
            session, content = load_session(DATABASE_URL, self.learner_id, session_id)
            self.assertEqual(session.id, session_id)
            self.assertEqual(session.stage, "mental_map")
            self.assertEqual(content.article_id, STARTER_ID)
            self.assertEqual(set(content.mental_map), {"startup", "readiness", "liveness"})
            questions = content.recall_questions
            self.assertEqual([q.position for q in questions], [1, 2, 3])
            snapshots.append([(q.id, q.question_text) for q in questions])
        self.assertEqual(snapshots[0], snapshots[1])
        with self.assertRaises(SessionNotFound):
            load_session(DATABASE_URL, "other", session_id)
        with self.assertRaises(SessionNotFound):
            load_session(DATABASE_URL, self.learner_id, uuid4())

    def test_duplicate_article_position_is_rejected(self) -> None:
        with Session(self.engine) as db:
            db.add(RecallQuestion(article_id=STARTER_ID, position=1, question_text="Duplicate"))
            with self.assertRaises(IntegrityError) as error:
                db.flush()
            self.assertEqual(
                error.exception.orig.diag.constraint_name, "uq_question_article_position"
            )
