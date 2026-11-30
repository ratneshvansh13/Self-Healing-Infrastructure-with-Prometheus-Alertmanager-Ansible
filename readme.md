# Self-Healing Infrastructure

## Overview

An automated infrastructure monitoring and recovery
project using Prometheus, Alertmanager, Ansible,
Python Flask, Docker, and Ubuntu Linux.

The system detects NGINX application failures and
automatically recovers the service using Ansible.

## Architecture

NGINX
|
Blackbox Exporter
|
Prometheus
|
Alertmanager
|
Python Flask Webhook
|
Ansible Playbook
|
Docker Restart
|
NGINX Recovered

## Technologies

- Ubuntu Linux
- Docker and Docker Compose
- NGINX
- Prometheus
- Blackbox Exporter
- Node Exporter
- Alertmanager
- Ansible
- Python Flask
- Shell Scripting

## Features

- Automated HTTP health monitoring
- CPU utilization monitoring
- Prometheus alert rules
- Alertmanager webhook integration
- Automated NGINX container recovery
- Ansible-based recovery automation
- Recovery logging and verification

## Deployment

Clone the repository:

git clone YOUR_GITHUB_REPOSITORY_URL

cd self-healing-infrastructure

Start monitoring infrastructure:

docker compose up -d

Start webhook:

webhook/venv/bin/python webhook/app.py

## Failure Simulation

Stop NGINX:

docker stop nginx

Prometheus detects the failure and sends an
alert to Alertmanager.

Alertmanager triggers the Python webhook.

The webhook executes the Ansible playbook.

Ansible restarts the NGINX container and verifies
that HTTP service is available again.

## Verification

curl http://localhost:8080

Check recovery logs:

cat logs/healing.log

## Project Status

Completed after successful end-to-end
failure detection and automatic recovery testing.
