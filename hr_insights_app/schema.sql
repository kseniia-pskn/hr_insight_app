-- Minimal schema for the dashboard

CREATE TABLE reviews (
  review_id        UNIQUEIDENTIFIER DEFAULT NEWID() PRIMARY KEY,
  employee_id      NVARCHAR(64),
  respondent_group NVARCHAR(32),        -- teammates | other_employees | clients
  review_date      DATE,
  review_cycle     NVARCHAR(32),
  score_overall    DECIMAL(4,2) NULL,
  score_technical  DECIMAL(4,2) NULL,
  score_leadership DECIMAL(4,2) NULL,
  free_text        NVARCHAR(MAX),
  source_system    NVARCHAR(64),
  pii_redacted     BIT DEFAULT 1
);

CREATE TABLE survey_responses (
  response_id     UNIQUEIDENTIFIER DEFAULT NEWID() PRIMARY KEY,
  employee_id     NVARCHAR(64),
  respondent_group NVARCHAR(32),
  survey_name     NVARCHAR(64),
  question_id     NVARCHAR(64),
  question_text   NVARCHAR(4000),
  answer_text     NVARCHAR(MAX) NULL,
  answer_numeric  DECIMAL(6,3) NULL,
  submitted_at    DATETIME2,
  source_system   NVARCHAR(64),
  pii_redacted    BIT DEFAULT 1
);

CREATE TABLE transcript_chunks (
  chunk_id         UNIQUEIDENTIFIER DEFAULT NEWID() PRIMARY KEY,
  meeting_id       NVARCHAR(64),
  employee_id      NVARCHAR(64) NULL,
  respondent_group NVARCHAR(32),
  start_time_s     INT DEFAULT 0,
  end_time_s       INT DEFAULT 0,
  text             NVARCHAR(MAX),
  language         NVARCHAR(16),
  sentiment_score  DECIMAL(6,4) NULL,
  key_phrases      NVARCHAR(MAX) NULL,
  adjectives_json  NVARCHAR(MAX) NULL,
  pii_redacted     BIT DEFAULT 1,
  created_at       DATETIME2 DEFAULT SYSUTCDATETIME()
);

CREATE TABLE adjective_counts (
  bucket_date     DATE,
  respondent_group NVARCHAR(32),
  adjective       NVARCHAR(64),
  count           INT,
  PRIMARY KEY (bucket_date, respondent_group, adjective)
);

CREATE TABLE score_timeseries (
  bucket_date   DATE,
  respondent_group NVARCHAR(32),
  metric        NVARCHAR(64),       -- overall | technical | leadership | sentiment | etc.
  value         DECIMAL(6,3),
  PRIMARY KEY (bucket_date, respondent_group, metric)
);
