BEGIN IMMEDIATE;

INSERT INTO enquiries (name, email, service, message, user_id, created_at)
SELECT 'Sample Submission (Demo)', 'sample+website@example.invalid', 'Website Development',
       'SAMPLE DATA ONLY: Demo enquiry for Website Development. This is not a real customer request.',
       NULL, CURRENT_TIMESTAMP
WHERE NOT EXISTS (
    SELECT 1 FROM enquiries
    WHERE email = 'sample+website@example.invalid'
      AND service = 'Website Development'
      AND message LIKE 'SAMPLE DATA ONLY:%'
);

INSERT INTO enquiries (name, email, service, message, user_id, created_at)
SELECT 'Sample Submission (Demo)', 'sample+software@example.invalid', 'Software Development',
       'SAMPLE DATA ONLY: Demo enquiry for Software Development. This is not a real customer request.',
       NULL, CURRENT_TIMESTAMP
WHERE NOT EXISTS (
    SELECT 1 FROM enquiries
    WHERE email = 'sample+software@example.invalid'
      AND service = 'Software Development'
      AND message LIKE 'SAMPLE DATA ONLY:%'
);

INSERT INTO enquiries (name, email, service, message, user_id, created_at)
SELECT 'Sample Submission (Demo)', 'sample+python@example.invalid', 'Python Programming',
       'SAMPLE DATA ONLY: Demo enquiry for Python Programming. This is not a real customer request.',
       NULL, CURRENT_TIMESTAMP
WHERE NOT EXISTS (
    SELECT 1 FROM enquiries
    WHERE email = 'sample+python@example.invalid'
      AND service = 'Python Programming'
      AND message LIKE 'SAMPLE DATA ONLY:%'
);

INSERT INTO enquiries (name, email, service, message, user_id, created_at)
SELECT 'Sample Submission (Demo)', 'sample+other@example.invalid', 'Other',
       'SAMPLE DATA ONLY: Demo enquiry for Other. This is not a real customer request.',
       NULL, CURRENT_TIMESTAMP
WHERE NOT EXISTS (
    SELECT 1 FROM enquiries
    WHERE email = 'sample+other@example.invalid'
      AND service = 'Other'
      AND message LIKE 'SAMPLE DATA ONLY:%'
);

COMMIT;
