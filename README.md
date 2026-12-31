# Website Monitor

A small Python app that checks a list of websites every 60 seconds and shows their status and response time. The focus of this project is the delivery process: testing, containerization, infrastructure as code and automated deployment to AWS.

![Application](docs/app.png)

## Architecture

```mermaid
flowchart LR
    Dev[git push] --> Test[GitHub Actions: tests]
    Test -->|OIDC role| SSM[AWS Systems Manager]
    SSM --> EC2[EC2: build and run Docker container]
    User[My IP] -->|HTTP 80| EC2
    EC2 --> Sites[Monitored websites]
```

## Tech stack

Python, Flask, Gunicorn, pytest, Docker, Terraform, GitHub Actions, AWS (EC2, IAM, SSM, S3)

## CI/CD pipeline

1. Every push to `main` and every pull request runs the tests.
2. On `main`, if the tests pass, GitHub Actions assumes an IAM role through OIDC.
3. Through SSM, the EC2 instance pulls that commit, builds the image and restarts the container.
4. The deployment is verified with the `/health` endpoint.

![Pipeline](docs/pipeline.png)
![EC2 instance](docs/ec2.png)

## Security decisions

- No long-lived AWS keys stored in GitHub (OIDC).
- No SSH port open; the instance is managed with SSM.
- HTTP access restricted to a single IP.
- IMDSv2 required and the container runs as a non-root user.
- Sites are defined in `sites.json`, not through the web page, to avoid SSRF.

## Run locally

```bash
docker build -t website-monitor .
docker run --rm -p 8000:8000 website-monitor
```

Open http://localhost:8000.

## Infrastructure

Requires an AWS account, a default VPC and an S3 bucket for the Terraform state (update the backend, region and GitHub repository values for your setup).

```bash
cd terraform
export TF_VAR_my_ip="$(curl -s https://checkip.amazonaws.com)/32"
terraform init
terraform apply
```

Then set the GitHub variables `AWS_ROLE_ARN` and `INSTANCE_ID`. Run `terraform destroy` when finished.

## Limitations and next steps

- No HTTPS.
- Brief downtime during each deployment.
- The image is built on the instance; a registry such as ECR would be better.
- No history or alerts yet.