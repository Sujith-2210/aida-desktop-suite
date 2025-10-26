-- Demo SQL file
CREATE TABLE demo_users (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT UNIQUE
);

INSERT INTO demo_users (name, email) VALUES ('Demo User', 'demo@aida.com');