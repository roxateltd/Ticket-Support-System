-- Create calls table for storing agent call logs
CREATE TABLE IF NOT EXISTS calls (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    caller_name VARCHAR(255) NOT NULL,
    caller_number VARCHAR(20) NOT NULL,
    caller_job_number VARCHAR(50),
    agent_id UUID REFERENCES hr_users(id) ON DELETE SET NULL,
    ticket_id UUID REFERENCES tickets(id) ON DELETE SET NULL,
    call_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
    duration_seconds INTEGER DEFAULT 0,
    transcript TEXT,
    recording_url VARCHAR(500),
    status VARCHAR(50) DEFAULT 'completed' CHECK (status IN ('incoming', 'answered', 'missed', 'completed')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL
);

-- Create indexes for faster queries
CREATE INDEX IF NOT EXISTS idx_calls_caller_name ON calls(caller_name);
CREATE INDEX IF NOT EXISTS idx_calls_call_timestamp ON calls(call_timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_calls_agent_id ON calls(agent_id);
CREATE INDEX IF NOT EXISTS idx_calls_ticket_id ON calls(ticket_id);
CREATE INDEX IF NOT EXISTS idx_calls_status ON calls(status);

-- Grant permissions
GRANT SELECT, INSERT, UPDATE, DELETE ON calls TO husain;
