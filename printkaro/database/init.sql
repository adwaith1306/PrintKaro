CREATE TABLE IF NOT EXISTS uploads (
 id UUID PRIMARY KEY,
 status VARCHAR(20) NOT NULL DEFAULT 'pending' CHECK (status IN ('pending','done')),
 created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
 completed_at TIMESTAMPTZ
);
