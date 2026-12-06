-- Vedic Janma Patrika & Namakaran AI : PostgreSQL schema (Neon-compatible)
CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE TABLE IF NOT EXISTS nakshatra_padas (
  id SERIAL PRIMARY KEY,
  nakshatra_number SMALLINT NOT NULL CHECK (nakshatra_number BETWEEN 1 AND 27),
  nakshatra_en TEXT NOT NULL, nakshatra_sa TEXT NOT NULL,
  pada SMALLINT NOT NULL CHECK (pada BETWEEN 1 AND 4),
  syllable_en TEXT NOT NULL, syllable_sa TEXT NOT NULL,
  rashi_en TEXT NOT NULL, rashi_sa TEXT NOT NULL,
  deity_name_en TEXT, deity_name_sa TEXT, deity_image_key TEXT,
  shloka TEXT, shloka_meaning TEXT,
  gana TEXT, nadi TEXT, yoni TEXT, varna TEXT,
  source_reference TEXT, verified BOOLEAN NOT NULL DEFAULT FALSE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE (nakshatra_number, pada)
);

CREATE TABLE IF NOT EXISTS baby_names (
  id SERIAL PRIMARY KEY,
  name_en TEXT NOT NULL, name_sa TEXT NOT NULL,
  gender TEXT NOT NULL CHECK (gender IN ('boy','girl','unisex')),
  syllable_en TEXT, syllable_sa TEXT,
  meaning TEXT NOT NULL, sanskrit_root TEXT, origin TEXT,
  numerology_value SMALLINT, numerology_method TEXT,
  regional_language TEXT, source_reference TEXT,
  verified BOOLEAN NOT NULL DEFAULT FALSE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE (name_en, name_sa)
);
CREATE INDEX IF NOT EXISTS idx_baby_names_gender ON baby_names (gender);
CREATE INDEX IF NOT EXISTS idx_baby_names_syllable ON baby_names (syllable_sa);

CREATE TABLE IF NOT EXISTS generated_patrikas (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  child_name TEXT,
  birth_datetime_local TIMESTAMP NOT NULL, birth_datetime_utc TIMESTAMPTZ NOT NULL,
  timezone TEXT NOT NULL, latitude DOUBLE PRECISION NOT NULL, longitude DOUBLE PRECISION NOT NULL,
  birthplace TEXT, gender TEXT, region TEXT, tradition TEXT, ayanamsa DOUBLE PRECISION,
  panchang_json JSONB, planetary_positions_json JSONB, kundli_json JSONB, naming_recommendations_json JSONB,
  full_report_json JSONB,                    -- complete report so a saved link re-opens exactly
  delete_token_hash TEXT NOT NULL,           -- lets the creator delete the report without an account
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS deities (
  id SERIAL PRIMARY KEY,
  name_en TEXT NOT NULL, name_sa TEXT NOT NULL,
  association_type TEXT NOT NULL, associated_nakshatra TEXT, associated_rashi TEXT,
  artwork_key TEXT, artwork_source TEXT, artwork_license TEXT,
  verified BOOLEAN NOT NULL DEFAULT FALSE
);

CREATE TABLE IF NOT EXISTS sacred_texts (
  id SERIAL PRIMARY KEY,
  content_type TEXT NOT NULL, nakshatra TEXT, deity TEXT,
  text_sa TEXT NOT NULL, transliteration TEXT NOT NULL, meaning_en TEXT NOT NULL,
  source_reference TEXT, verified BOOLEAN NOT NULL DEFAULT FALSE
);
CREATE INDEX IF NOT EXISTS idx_sacred_nakshatra ON sacred_texts (nakshatra);

-- safe upgrade for databases created before saved links stored the full report
ALTER TABLE generated_patrikas ADD COLUMN IF NOT EXISTS full_report_json JSONB;
