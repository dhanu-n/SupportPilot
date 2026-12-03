SupportPilot: AI-Powered Customer Support Platform with Ticket Resolution Agent 

Project Overview

SupportPilot is an AI-powered IT support platform developed to streamline ticket management and automate the initial troubleshooting process. The system allows users to submit technical issues, track ticket progress, and receive AI-assisted resolution suggestions.

The platform combines core ticket management functionality with intelligent ticket classification, knowledge-based retrieval, and automated resolution analysis. It also supports human escalation for issues that require manual assistance.

Project Objectives

- Provide a centralized platform for managing IT support tickets.
- Automate ticket identification and classification.
- Generate AI-assisted troubleshooting suggestions.
- Retrieve relevant information from a predefined knowledge base.
- Track ticket status and resolution progress.
- Identify issues that require human intervention.

Project Development

Milestone 1 – Core Ticket Management

The first milestone focuses on building the foundation of the SupportPilot application.

Implemented Features:

- Flask-based web application.
- User ticket submission interface.
- Automatic ticket ID generation.
- Ticket storage using SQLite database.
- Ticket history management.
- Ticket status tracking.
- Dashboard for monitoring ticket information.

Milestone 2 – AI-Based Ticket Resolution

The second milestone introduces intelligent ticket analysis and AI-assisted troubleshooting capabilities.

Implemented Features:

- Automatic ticket classification.
- Category, severity, and priority identification.
- Knowledge base integration.
- Retrieval-Augmented Generation (RAG) workflow.
- AI-based troubleshooting suggestions.
- Resolution analysis and status identification.
- Automatic and human-assisted resolution handling.
- Escalation of unresolved tickets to human support.
- Resolution and time tracking.
- Integration of AI resolution information with the dashboard.

Key Functionalities

1. Ticket Management

Allows users to submit technical issues and maintain their ticket records.

2. Intelligent Ticket Classification

Analyzes submitted issues and identifies relevant ticket categories and priority information.

3. Knowledge Base Integration

Uses stored troubleshooting information to find relevant solutions for submitted tickets.

4. AI-Assisted Resolution

Provides suggested troubleshooting steps based on the retrieved knowledge.

5. Resolution Analysis

Analyzes the ticket resolution process and identifies its current resolution status.

6. Human Escalation

Identifies issues that require human assistance instead of relying only on automated resolution.

7. Ticket Tracking and Dashboard

Displays ticket history, resolution information, and ticket status for monitoring support activities.

Technologies Used

- Python – Core programming language
- Flask – Web application framework
- HTML & CSS – User interface development
- SQLite – Database management
- Machine Learning – Ticket classification
- RAG – Knowledge-based information retrieval and resolution workflow
- JSON – Knowledge base and training data storage

Project Structure

SupportPilot/
│
├── app.py
├── classifier.py
│
├── rag/
│   ├── analyzer.py
│   ├── generator.py
│   ├── pipeline.py
│   └── retriever.py
│
├── data/
│   ├── knowledge_base.json
│   └── training_data.json
│
├── models/
│
├── templates/
│
└── requirements.txt

Application Workflow

1. User submits an IT support ticket.
2. The application generates a unique ticket ID.
3. Ticket information is stored in the database.
4. The classification module identifies the ticket category and priority.
5. The RAG workflow retrieves relevant knowledge base information.
6. AI-assisted troubleshooting suggestions are generated.
7. The analyzer evaluates the resolution outcome.
8. Unresolved issues are escalated to human support.
9. Ticket status and resolution details are tracked through the dashboard.
