# Security Standards
All services authenticate via JWT issued by the identity gateway. Tokens
expire after 60 minutes. Database access uses role-scoped IAM policies with
least privilege. Secrets live in AWS Secrets Manager, never in environment
files committed to source control.
