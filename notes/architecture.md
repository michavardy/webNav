System Architecture Overview
This document provides a high-level overview of the proposed multi-agent system architecture, outlining its core components, communication mechanisms, and deployment strategy. The system is designed for intelligent, autonomous automation of complex digital workflows, leveraging a modular and scalable approach.

1. Overall System Vision
The system operates as a collaborative ecosystem of specialized AI agents. A central Planner Agent receives user queries and orchestrates tasks by issuing commands to other specialized agents. These agents, such as the File Manager Agent and the Navigation Agent, execute specific operations and report their results back to the Planner, enabling complex multi-step processes.

2. Core Components (Agents)
The system is composed of several distinct, autonomous agents, each responsible for a specific domain:

2.1. Planner Agent:

Purpose: The "brain" of the operation. Receives high-level user queries, breaks them down into actionable steps, and orchestrates the execution by dispatching commands to other agents. Manages the overall workflow and state of a user's request.

Key Technologies: Large Language Models (LLMs) for reasoning and task decomposition (e.g., via Google Gemini API, OpenAI API), a Python-based framework for agent orchestration (e.g., LangChain, CrewAI, or custom logic).

2.2. File Manager Agent:

Purpose: Handles all file-system related operations. Provides a standardized interface for reading, writing, encoding, decoding, zipping, and unzipping files within its designated directory. Can serve as a data source for other agents.

Key Technologies: Python's built-in os, shutil, pathlib for file operations; base64 for encoding/decoding; zipfile for archiving.

2.3. Navigation Agent:

Purpose: Interacts with web environments. Takes a navigation plan (e.g., URLs, clicks, form fills, data extraction instructions) and executes it, returning HTML content or extracted data.

Key Technologies: Python with Playwright for robust browser automation and JavaScript injection; BeautifulSoup4 or lxml for HTML parsing and data extraction.

3. Communication Layer
Robust and flexible communication between agents is critical for the system's modularity and scalability.

3.1. Standardized Message Format (Pydantic & JSON):

All inter-agent communication uses a structured, standardized format. Pydantic models define the schema for commands and results, providing strong typing and validation. These Pydantic objects are serialized to JSON for transmission. This ensures clear contracts between agents and facilitates debugging.

3 Asynchronous Message Queue RabbitMQ
# to be considered later

4.1. Infra

Each agent (Planner, File Manager, Navigation) will be encapsulated within its own Docker container. This ensures that each agent has its dependencies isolated and runs consistently across different environments. 

4.2. Orchestration (Docker Compose / Kubernetes):

Docker Compose (for Development/Local Deployment):

Used for defining and running multi-container Docker applications. It's ideal for local development and testing, allowing easy setup of the Kafka broker and all agent containers with a single command.

Kubernetes (for Production/Scalable Deployment):

For production environments, Kubernetes is the preferred orchestration tool. It provides robust capabilities for:
