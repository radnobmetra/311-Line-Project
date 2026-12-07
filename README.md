# 311-Line-Project / Team Rollback Netcode CSC-190/191 Senior Project

<p align = "center">
<img width="452" height="175" alt="City of Sacramento logo" src="https://github.com/user-attachments/assets/46e78be7-c650-4997-b7c1-e8561b6b29dd" />
</p>
<p align="center">
<img width="300" height="300" alt="rollback_logo" src="https://github.com/user-attachments/assets/9438d33b-9ba9-4cdf-8d3d-f302bf3b4c10" />
</p>

# Overview

### What is contained in this repository?

The 311 Line Project is an AI-powered text line for the City of Sacramento's 311 Service Center. The application is designed to reduce response times for the 311 Service Line by helping residents quickly and easily access information about municipal services. This repository contains the source code for the application and its administrator portal.

### Team Rollback Net Code

This project was developed by Team Rollback Net Code. We are a team of computer science students at Sacramento State who developed this application for our senior project.

# Project Breakdown

Our project focuses on shortening response time for users when they ask the City of Sacramento's 311 Department questions. Often when callers have a question, they have to deal with long wait times for reasons like staff shortages and the information not being immediately available. By utilizing Gemini with Twilio residents can text the SMS line and get information about a ticket as well as general questions and answers.

## AI Agents

Currently there are multiple agents that each handle their own responsibities and link together as follows.

### Overseer / Receptionist Agent

This agent acts as the main orchestrator and coordinates whether or not a request is valid. It also handles greeting the user by using the greeting agent tool. It runs multiple security functions to avoid spam issues such as spamming numbers or other characters.

### Ticket Lookup Agent

This agent finds the reference ticket number in the user's message. If there are multiple valid tickets inside the message then it will ask which one you want. It then uses a lookup tool to get information from the City's ArcGIS Database that is publicly available information.

### Q&A Agent

This agent answers general questions about the City of Sacramento. It utilizes a RAG pipeline based on ElasticSearch, which allows it to provide fast, accurate and up-to-date results for residents. The Q&A utilizes multiple sub-agents to draft and review answers and ask for clarification from the user if necessary.

### Municipal Service Reporting Agents

The municipal service agents include the Pothole Reporting Agent, Streetlight Reporting Agent, and Parking Meter Agent. When a user reports a broken streetlight, broken parking meter, or pothole to the application, the relevant reporting agent asks the user to provide additional information, verifies that the issue is within the City's jurisdiction, and drafts a report detailing the issue.

### Admin Dashboard

The Admin Dashboard allows administrators to view and export session and user data, generate graphs, and test the agent application from a web interface. The dashboard was developed using Angular.

## External APIs:

### Sacramento 311 ArcGIS

The City of Sacramento holds a public ArcGIS endpoint that allows people to see noted requests. This is linked into our system so you can see the status of a ticket via a simple text.

### Elasticsearch

By querying the City's internal Elasticsearch database, the Q&A agent finds information that is relevant a resident's query and responds accurately. Elasticsearch integration minimizes hallucinations and ensures that answers are relevant and specific.

### Twilio

Twilio is used to send and receive SMS messages.

### Firebase

Firebase is used to authenticate Admin Dashboard users.

## Application Screenshots

<img width="548" height="218" alt="agent_general_question" src="https://github.com/user-attachments/assets/4facb3cb-5785-45e0-8fe9-ba3ae40666e2" />

The agent's response to a question about municipal services.

<img width="727" height="220" alt="agent_ticket" src="https://github.com/user-attachments/assets/e92ac860-b1ff-4a76-8c8b-3cfd5d85bb1a" />

The agent's response to a question about a 311 ticket's status. The agent uses ArcGIS to retrieve publicly available information about service tickets.

<img width="781" height="410" alt="parking_meter_report" src="https://github.com/user-attachments/assets/288f0921-0964-4090-9d27-56debb94d83b" />

Users can report issues such as broken parking meters.

### Prototypes & Mockups

Here are our mockup / prototype documents from Figma.

<img width="1094" height="581" alt="image" src="https://github.com/user-attachments/assets/7e2d2c67-c6c4-42e2-802a-3af084672ca3" />
<img width="1309" height="614" alt="image" src="https://github.com/user-attachments/assets/6951642b-6ddc-422b-94c0-3cf1f609404c" />
<img width="1062" height="643" alt="image" src="https://github.com/user-attachments/assets/c7a33455-5ff7-4d26-bdbc-ddead3a7eb30" />

### ERD Diagram

Here is our ERD for storing users sessions. We will be storing the session, time start, time end, outcome of the session (i.e are the agent helping people out or getting stuck or having some sort of error).

<img width="1280" height="720" alt="image" src="https://github.com/user-attachments/assets/a90bcaf5-ed06-413c-8237-55d5f770abcf" />

# Testing

### Frontend Testing

The Python scripts in the `selenium_tests` folder can be used to run automated functional tests for the admin dashboard.
Before running a Selenium test, configure the Selenium test credentials by creating the `admin_credentials.json` file in the `selenium_tests` directory and pasting the following lines into the file. Replace the values of `USERNAME` and `PASSWORD` with valid credentials that Selenium can use to log into the admin dashboard.

`{
    "USERNAME": "valid_admin_username",
    "PASSWORD": "valid_admin_password"
}`

To execute an individual Selenium test, run this command from the `selenium_tests` folder: `pytest name_of_test -v`

To execute the entire Selenium test suite, run this command from the `selenium_tests` folder: `pytest -v`

Some of the Selenium test scripts are configured to test the admin dashboard when it is running locally at localhost:4200, while other scripts test the deployed dashboard. It may be necessary to modify scripts to ensure that Selenium searches for the dashboard using the correct URL.

### Backend Testing

Python unit tests can be found in the `tests` folder.
To run a unit test, run the following command from the project root:

`python -m pytest tests/filename_of_test -v`

Python evaluation scripts are used to determine whether ADK agents respond correctly to user messages. Evaluation scripts can be found in the `evaluation` folder, and the results from previous evaluations can be found in the `evaluation_results` folder.

# Deployment

The agent runtime — the Google ADK multi-agent system plus the Flask + Twilio SMS webhook —
is deployed as a Docker image built from the included [`Dockerfile`](Dockerfile) and run with
Docker Compose. The image bundles every runtime dependency (agent stack, webhook,
Elasticsearch/Vertex AI ranking tools and Geo tooling), so the exact same environment runs
locally, in CI and on a server. For detailed operator instructions, see
[`DOCKERINFO.md`](DOCKERINFO.md).

### Files added & modified to make deployment possible

The following files were added and are the only files
required to build, run and publish the agent runtime (no existing source files had to change):

| File | Purpose |
| [`Dockerfile`](Dockerfile) | Runtime image (`python:3.14-slim`): pinned dependencies, application code, healthcheck, non-root user, starts Gunicorn on port 3000 (`reply_sms:app`) |
| [`docker-compose.yml`](docker-compose.yml) | Orchestrates the `api` webhook service and the optional `adk-web` dev UI (profile `dev`); injects `.env` secrets and mounts `sa-key.json` |
| [`requirements.txt`](requirements.txt) | Pinned Python dependencies (`google-adk`, `google-genai`, `flask`, `twilio`, `elasticsearch`, `geopandas`, ...) |
| [`.dockerignore`](.dockerignore) | Keeps secrets (`.env`, `sa-key.json`), the Angular `frontend/`, `.venv` and runtime state out of the image |
| [`.github/workflows/docker-ci.yml`](.github/workflows/docker-ci.yml) | GitHub Actions: builds and pushes the image to Docker Hub on every push to `main` |
| [`DOCKERINFO.md`](DOCKERINFO.md) | Operator docs for building, running and verifying the image, including the `adk` CLI / web UI inside the container |

### Prerequisites

- Install [Docker](https://docs.docker.com/get-docker/) and [Docker Compose](https://docs.docker.com/compose/install/).
- Install the [Google Cloud CLI](https://docs.cloud.google.com/sdk/docs/install-sdk#windows) and authenticate
  (needed for Vertex AI application-default credentials):
  ```bash
  gcloud auth application-default login
  ```
- Create a `.env` file (git-ignored) with the credentials the runtime reads:
  ```
  GOOGLE_GENAI_USE_VERTEXAI=true
  GOOGLE_CLOUD_PROJECT=<gcp-project-id>
  GOOGLE_CLOUD_LOCATION=<region>
  GOOGLE_APPLICATION_CREDENTIALS=sa-key.json
  ELASTIC_API_ENDPOINT=<elastic-endpoint>
  ELASTIC_API_KEY=<elastic-api-key>
  TWILIO_SID=<twilio-account-sid>
  TWILIO_TOKEN=<twilio-auth-token>
  TWILIO_NUMBER=<twilio-phone-number>
  PORT=3000
  ```
- Place the Google service-account key at `sa-key.json` (also git-ignored). It is injected at
  runtime as a mounted volume (`:ro`), never baked into the image.

### Steps to deploy

1. Clone the repository and enter the project root:
   ```bash
   git clone https://github.com/radnobmetra/311-Line-Project.git
   cd 311-Line-Project
   ```
2. Create `.env` and add `sa-key.json` as described in **Prerequisites**.
3. Build the image and start the agent runtime in the background:
   ```bash
   docker compose up --build -d
   ```
4. Verify the webhook is up (healthcheck + smoke test):
   ```bash
   docker inspect --format "{{.State.Health.Status}}" 311-line-api
   curl -X POST http://localhost:3000/reply_sms -d "From=%2B15551234567&Body=hello"
   ```
5. Point the Twilio phone number's **"A message comes in"** webhook at
   `https://<host>/reply_sms` (served by Gunicorn on port `3000`).

To pull up the ADK dev UI / web playground instead, start the optional `dev` profile service
(`docker compose --profile dev up -d adk-web` → `http://localhost:8000`).

### Files packaged together in the image

`COPY . .` in the [`Dockerfile`] combines with the `.dockerignore` rules to bundle
the following into the image:

- **Agent runtime** – `my_agent/`, `modelarmor_agent/` (ADK multi-agent system)
- **Webhook & session management** – `reply_sms.py`, `twilio_server/`, `session_manager.py`,
  `timerloop.py`, `timertracker.py`
- **Agent tools & data** – `my_agent/subagents/tools/`, `data.txt`, `emergency_cases.json`,
  `tickets.json`

# Developer Instructions

### Setting up the development environment

Follow this guide to install Google Cloud CLI:

https://docs.cloud.google.com/sdk/docs/install-sdk#windows

After installing Google Cloud CLI, run the following command in Google Cloud CLI.
`gcloud auth application-default login`

Before running the application, add the secret files `sa-key.json` and `.env` as described in the Deployment: Prerequisites section.
In addition, create a file, `runtime_id.txt`, that contains the runtime ID of the deployed Agent Engine application.

Next, create a Python virtual environment in the project root with the following command:

`python -m venv .venv`

Activate the virtual environment by running:

`.\venv\Scripts\Activate.ps1 `

Install the dependencies using the requirements file in the project root:

`pip install -r requirements.txt`

Install the admin dashboard backend dependencies with the following commands:

`cd backend`
`pip install -r requirements.txt`

Install the admin dashboard frontend dependencies with the following commands:

`cd frontend`

`npm install --legacy-peer-deps`

After installing all the necessary dependencies, you're good to go.

### Running the application locally

To run the backend of the admin dashboard locally, open a terminal in VS Code and run the following commands.

`cd backend`

`flask --app app run --debug`

To run the frontend of the admin dashboard locally, open another terminal in VS Code and run the following commands.

`cd frontend`

`ng serve --proxy-config proxy.conf.json`

When both the frontend and backend are running, visit localhost:4200 in a web browser to view the dashboard.

The Google ADK Web debug application can be used to locally test the agents. To run ADK Web, open a terminal in VS Code and run the following command in the project root.

`adk web`

# Contributors

**Artem Bondar**

- Github: https://github.com/radnobmetra

**Coel Miller**

- Github: https://github.com/millercoel

**Lordsble Orji**

- Github: https://github.com/beezynoodlez

**Ahmed Khalaf**

- Github: https://github.com/AhmedKhalaf-97

**Tobenna Igwe**

- Github: https://github.com/StormyDMG

**Ann Pruett**

- Github: https://github.com/gannonier

**Jimson Sou**

- Github: https://github.com/soujimson

**Kyra Hodgson**

- Github: https://github.com/khodgson2
