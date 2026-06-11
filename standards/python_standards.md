# Python Coding Standards (sample)

## Secrets
Never hardcode credentials, tokens, or keys. Read them from environment variables or a secrets manager.

## Error handling
Never use bare `except:`. Catch specific exceptions and log them with context.

## SQL
Always use parameterized queries. String-formatted SQL is an injection risk.
