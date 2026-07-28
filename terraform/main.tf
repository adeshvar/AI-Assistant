# ECS Fargate deployment behind an ALB, images in ECR, least-privilege IAM
terraform {
  required_providers { aws = { source = "hashicorp/aws", version = "~> 5.0" } }
}
provider "aws" { region = var.region }
variable "region" { default = "us-east-2" }

resource "aws_ecr_repository" "app" { name = "agentic-assistant" }

resource "aws_ecs_cluster" "main" { name = "agentic-assistant" }

resource "aws_iam_role" "task" {
  name = "agentic-assistant-task"
  assume_role_policy = jsonencode({
    Version = "2012-10-17",
    Statement = [{ Action = "sts:AssumeRole", Effect = "Allow",
                   Principal = { Service = "ecs-tasks.amazonaws.com" } }]
  })
}

# Role-scoped: only the secrets this service needs
resource "aws_iam_role_policy" "task_secrets" {
  role = aws_iam_role.task.id
  policy = jsonencode({
    Version = "2012-10-17",
    Statement = [{
      Effect   = "Allow",
      Action   = ["secretsmanager:GetSecretValue"],
      Resource = "arn:aws:secretsmanager:*:*:secret:agentic-assistant/*"
    }]
  })
}

resource "aws_ecs_task_definition" "app" {
  family                   = "agentic-assistant"
  cpu                      = 512
  memory                   = 1024
  network_mode             = "awsvpc"
  requires_compatibilities = ["FARGATE"]
  task_role_arn            = aws_iam_role.task.arn
  execution_role_arn       = aws_iam_role.task.arn
  container_definitions = jsonencode([{
    name  = "app",
    image = "${aws_ecr_repository.app.repository_url}:latest",
    portMappings = [{ containerPort = 8080 }],
    secrets = [
      { name = "ANTHROPIC_API_KEY",
        valueFrom = "arn:aws:secretsmanager:us-east-2:000000000000:secret:agentic-assistant/llm-key" },
      { name = "JWT_SECRET",
        valueFrom = "arn:aws:secretsmanager:us-east-2:000000000000:secret:agentic-assistant/jwt" }
    ]
  }])
}
# (ALB, VPC, service definition omitted for brevity -- see infra/ in full deploy)
