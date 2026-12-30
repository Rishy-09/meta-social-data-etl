-- Clean old tables if you re-run this file
DROP TABLE IF EXISTS meta_raw_files CASCADE;
DROP TABLE IF EXISTS meta_profiles CASCADE;
DROP TABLE IF EXISTS meta_posts CASCADE;
DROP TABLE IF EXISTS meta_comments CASCADE;
DROP TABLE IF EXISTS meta_likes CASCADE;
DROP TABLE IF EXISTS meta_connections CASCADE;
DROP TABLE IF EXISTS meta_messages CASCADE;

-- 1. Store every original JSON file here
CREATE TABLE meta_raw_files (
    id BIGSERIAL PRIMARY KEY,
    platform TEXT NOT NULL CHECK (platform IN ('instagram', 'facebook')),
    file_path TEXT NOT NULL,
    file_name TEXT NOT NULL,
    json_data JSONB NOT NULL,
    imported_at TIMESTAMPTZ DEFAULT NOW()
);

-- 2. Store profile/account info
CREATE TABLE meta_profiles (
    id BIGSERIAL PRIMARY KEY,
    platform TEXT NOT NULL CHECK (platform IN ('instagram', 'facebook')),
    username TEXT,
    full_name TEXT,
    email TEXT,
    phone_number TEXT,
    raw_data JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- 3. Store posts
CREATE TABLE meta_posts (
    id BIGSERIAL PRIMARY KEY,
    platform TEXT NOT NULL CHECK (platform IN ('instagram', 'facebook')),
    external_id TEXT,
    title TEXT,
    caption TEXT,
    post_type TEXT,
    created_time TIMESTAMPTZ,
    media_uri TEXT,
    source_file TEXT,
    raw_data JSONB
);

-- 4. Store comments
CREATE TABLE meta_comments (
    id BIGSERIAL PRIMARY KEY,
    platform TEXT NOT NULL CHECK (platform IN ('instagram', 'facebook')),
    post_external_id TEXT,
    commenter_name TEXT,
    comment_text TEXT,
    created_time TIMESTAMPTZ,
    source_file TEXT,
    raw_data JSONB
);

-- 5. Store likes/reactions
CREATE TABLE meta_likes (
    id BIGSERIAL PRIMARY KEY,
    platform TEXT NOT NULL CHECK (platform IN ('instagram', 'facebook')),
    target_type TEXT,
    target_name TEXT,
    reaction_type TEXT,
    created_time TIMESTAMPTZ,
    source_file TEXT,
    raw_data JSONB
);

-- 6. Store followers/following/friends
CREATE TABLE meta_connections (
    id BIGSERIAL PRIMARY KEY,
    platform TEXT NOT NULL CHECK (platform IN ('instagram', 'facebook')),
    connection_type TEXT NOT NULL,
    name TEXT,
    username TEXT,
    profile_url TEXT,
    created_time TIMESTAMPTZ,
    source_file TEXT,
    raw_data JSONB
);

-- 7. Store messages
CREATE TABLE meta_messages (
    id BIGSERIAL PRIMARY KEY,
    platform TEXT NOT NULL CHECK (platform IN ('instagram', 'facebook')),
    conversation_name TEXT,
    sender_name TEXT,
    message_text TEXT,
    created_time TIMESTAMPTZ,
    source_file TEXT,
    raw_data JSONB
);

-- Helpful indexes
CREATE INDEX idx_raw_files_platform ON meta_raw_files(platform);
CREATE INDEX idx_raw_files_json ON meta_raw_files USING GIN(json_data);

CREATE INDEX idx_posts_platform ON meta_posts(platform);
CREATE INDEX idx_posts_created_time ON meta_posts(created_time);

CREATE INDEX idx_comments_platform ON meta_comments(platform);
CREATE INDEX idx_comments_created_time ON meta_comments(created_time);

CREATE INDEX idx_likes_platform ON meta_likes(platform);
CREATE INDEX idx_connections_platform_type ON meta_connections(platform, connection_type);

CREATE INDEX idx_messages_platform ON meta_messages(platform);
CREATE INDEX idx_messages_created_time ON meta_messages(created_time);
CREATE INDEX idx_messages_conversation ON meta_messages(conversation_name);