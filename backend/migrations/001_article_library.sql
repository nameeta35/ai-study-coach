BEGIN;

CREATE TABLE IF NOT EXISTS articles (
    id text PRIMARY KEY,
    title text NOT NULL,
    url text NOT NULL,
    is_starter boolean NOT NULL DEFAULT false
);

CREATE TABLE IF NOT EXISTS library_entries (
    learner_id text NOT NULL,
    article_id text NOT NULL REFERENCES articles (id),
    PRIMARY KEY (learner_id, article_id)
);

INSERT INTO articles (id, title, url, is_starter)
VALUES (
    'article_k8s_health_checks',
    'Kubernetes health checks',
    'https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/',
    true
)
ON CONFLICT (id) DO NOTHING;

COMMIT;
