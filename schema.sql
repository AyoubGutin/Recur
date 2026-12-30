BEGIN TRANSACTION;
CREATE TABLE IF NOT EXISTS "bkt_params" (
	"bkt_id"	TEXT NOT NULL,
	"concept_id"	TEXT NOT NULL,
	"model_version"	TEXT NOT NULL,
	"p_initial"	REAL NOT NULL CHECK("p_initial" BETWEEN 0 AND 1),
	"p_transit"	REAL NOT NULL CHECK("p_transit" BETWEEN 0 AND 1),
	"p_slip"	REAL NOT NULL CHECK("p_slip" > 0 AND "p_slip" < 1),
	"p_guess"	REAL NOT NULL CHECK("p_guess" > 0 AND "p_guess" < 1),
	"extra_params"	TEXT,
	PRIMARY KEY("bkt_id"),
	UNIQUE("concept_id","model_version"),
	FOREIGN KEY("concept_id") REFERENCES "concept"("concept_id"),
	CHECK("p_slip" + "p_guess" < 1)
);
CREATE TABLE IF NOT EXISTS "concept" (
	"concept_id"	TEXT NOT NULL,
	"course_id"	TEXT NOT NULL,
	"name"	TEXT NOT NULL,
	"description"	TEXT,
	PRIMARY KEY("concept_id"),
	FOREIGN KEY("course_id") REFERENCES "course"("course_id")
);
CREATE TABLE IF NOT EXISTS "concept_hierarchy" (
	"concept_id"	TEXT NOT NULL,
	"prereq_concept_id"	TEXT NOT NULL,
	"strength"	REAL NOT NULL CHECK("strength" BETWEEN 0 AND 1),
	PRIMARY KEY("concept_id","prereq_concept_id"),
	FOREIGN KEY("concept_id") REFERENCES "concept"("concept_id"),
	FOREIGN KEY("prereq_concept_id") REFERENCES "concept"("concept_id")
);
CREATE TABLE IF NOT EXISTS "course" (
	"course_id"	TEXT NOT NULL,
	"name"	TEXT NOT NULL,
	"description"	TEXT,
	PRIMARY KEY("course_id")
);
CREATE TABLE IF NOT EXISTS "enrollment" (
	"learner_id"	TEXT NOT NULL,
	"course_id"	TEXT NOT NULL,
	"enrolled_at"	TEXT,
	"diagnostic_completed"	INTEGER NOT NULL DEFAULT 0 CHECK("diagnostic_completed" IN (0, 1)),
	PRIMARY KEY("learner_id","course_id"),
	FOREIGN KEY("course_id") REFERENCES "course"("course_id"),
	FOREIGN KEY("learner_id") REFERENCES "learner"("learner_id")
);
CREATE TABLE IF NOT EXISTS "learner" (
	"learner_id"	TEXT NOT NULL,
	"created_at"	TEXT,
	PRIMARY KEY("learner_id")
);
CREATE TABLE IF NOT EXISTS "mastery" (
	"mastery_id"	TEXT NOT NULL,
	"learner_id"	TEXT NOT NULL,
	"concept_id"	TEXT NOT NULL,
	"q_attempt_id"	TEXT NOT NULL,
	"probability"	REAL NOT NULL CHECK("probability" BETWEEN 0 AND 1),
	"recorded_at"	TEXT NOT NULL,
	UNIQUE("concept_id","q_attempt_id"),
	PRIMARY KEY("mastery_id"),
	FOREIGN KEY("concept_id") REFERENCES "concept"("concept_id"),
	FOREIGN KEY("learner_id") REFERENCES "learner"("learner_id"),
	FOREIGN KEY("q_attempt_id") REFERENCES "question_attempts"("q_attempt_id")
);
CREATE TABLE IF NOT EXISTS "question" (
	"question_id"	TEXT NOT NULL,
	"concept_id"	TEXT NOT NULL,
	"prompt"	TEXT NOT NULL,
	"explanation"	TEXT NOT NULL,
	"type"	TEXT NOT NULL CHECK("type" IN ('predict', 'diagnose', 'fill-in-gaps')),
	PRIMARY KEY("question_id"),
	FOREIGN KEY("concept_id") REFERENCES "concept"("concept_id")
);
CREATE TABLE IF NOT EXISTS "question_answers" (
	"question_answer_id"	TEXT NOT NULL,
	"question_id"	TEXT NOT NULL,
	"answer"	TEXT NOT NULL,
	PRIMARY KEY("question_answer_id"),
	FOREIGN KEY("question_id") REFERENCES "question"("question_id")
);
CREATE TABLE IF NOT EXISTS "question_attempts" (
	"q_attempt_id"	TEXT NOT NULL,
	"t_attempt_id"	TEXT NOT NULL,
	"question_id"	TEXT NOT NULL,
	"started_at"	TEXT NOT NULL,
	"completed_at"	TEXT NOT NULL,
	"is_correct"	INTEGER NOT NULL CHECK("is_correct" IN (0, 1)),
	"flagged"	INTEGER NOT NULL DEFAULT 0 CHECK("flagged" IN (0, 1)),
	PRIMARY KEY("q_attempt_id"),
	UNIQUE("t_attempt_id","question_id"),
	FOREIGN KEY("question_id") REFERENCES "question"("question_id"),
	FOREIGN KEY("t_attempt_id") REFERENCES "task_attempts"("t_attempt_id")
);
CREATE TABLE IF NOT EXISTS "question_lines" (
	"question_id"	TEXT NOT NULL,
	"line_idx"	INTEGER NOT NULL CHECK("line_idx" >= 0),
	"content"	TEXT NOT NULL,
	"indentation_level"	INTEGER NOT NULL CHECK("indentation_level" >= 0),
	PRIMARY KEY("question_id","line_idx"),
	FOREIGN KEY("question_id") REFERENCES "question"("question_id")
);
CREATE TABLE IF NOT EXISTS "question_options" (
	"question_id"	TEXT NOT NULL,
	"content"	TEXT NOT NULL,
	"order_idx"	INTEGER NOT NULL CHECK("order_idx" >= 0),
	PRIMARY KEY("question_id","order_idx"),
	FOREIGN KEY("question_id") REFERENCES "question"("question_id")
);
CREATE TABLE IF NOT EXISTS "sub_lessons" (
	"task_id"	TEXT NOT NULL,
	"content"	TEXT NOT NULL,
	"order_idx"	INTEGER NOT NULL CHECK("order_idx" >= 0),
	"diagram_path"	TEXT,
	PRIMARY KEY("task_id","order_idx"),
	FOREIGN KEY("task_id") REFERENCES "task"("task_id")
);
CREATE TABLE IF NOT EXISTS "task" (
	"task_id"	TEXT NOT NULL,
	"type"	TEXT NOT NULL CHECK("type" IN ('diagnostic', 'review', 'quick_review', 'lesson')),
	"name"	TEXT NOT NULL,
	"description"	TEXT,
	PRIMARY KEY("task_id")
);
CREATE TABLE IF NOT EXISTS "task_attempts" (
	"t_attempt_id"	TEXT NOT NULL,
	"learner_id"	TEXT NOT NULL,
	"task_id"	TEXT NOT NULL,
	"started_at"	TEXT NOT NULL,
	"completed_at"	TEXT,
	"score"	INTEGER CHECK("score" >= 0),
	PRIMARY KEY("t_attempt_id"),
	FOREIGN KEY("learner_id") REFERENCES "learner"("learner_id"),
	FOREIGN KEY("task_id") REFERENCES "task"("task_id")
);
CREATE TABLE IF NOT EXISTS "task_concepts" (
	"task_id"	TEXT NOT NULL,
	"concept_id"	TEXT NOT NULL,
	PRIMARY KEY("task_id","concept_id"),
	FOREIGN KEY("concept_id") REFERENCES "concept"("concept_id"),
	FOREIGN KEY("task_id") REFERENCES "task"("task_id")
);
CREATE TABLE IF NOT EXISTS "task_questions" (
	"task_id"	TEXT NOT NULL,
	"question_id"	TEXT NOT NULL,
	"order_idx"	INTEGER NOT NULL CHECK("order_idx" >= 0),
	UNIQUE("task_id","order_idx"),
	PRIMARY KEY("task_id","question_id"),
	FOREIGN KEY("question_id") REFERENCES "question"("question_id"),
	FOREIGN KEY("task_id") REFERENCES "task"("task_id")
);
COMMIT;
