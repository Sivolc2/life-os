Of course. Here is a README draft for the MVP of your LifeOS social graph project.

---

# LifeOS: The Personal Social Graph

LifeOS transforms your unstructured personal data—like transcripts, text messages, and notes—into an organized and explorable "social graph." The goal is to create a living wiki of the people you know, helping you remember, understand, and deepen your relationships while automating key tasks.

This system is built as an extension of the `Exocortex` framework, leveraging its data aggregation and AI-first architecture.

## MVP Core Features

The Minimum Viable Product focuses on three key pillars to create the foundation for the social graph.

### 1. Automated Ingestion & Profiling Pipeline

The core of the system is a data pipeline that constantly learns from your interactions.

*   **Multi-Source Ingestion:** The pipeline connects to `Exocortex` data sources (transcripts, messages, etc.) to process new information daily.
*   **Entity Recognition:** It automatically scans unstructured text to identify mentions of people.
*   **Create or Update:**
    *   If a person is new, the system creates a new profile for them in the central database.
    *   If the person already exists, the pipeline enriches their profile with the new context, facts, or interaction details.
*   **Structured Storage:** All extracted information is stored in a robust SQLite database, providing a structured backend for all other features.

### 2. Claude-Powered Profile Expansion

Once a profile exists, a Claude-powered agent can be used to deepen the available knowledge.

*   **Contextual Analysis:** The agent takes the raw text associated with a person and intelligently extracts key details based on a predefined schema (e.g., professional background, stated goals, key relationships).
*   **Schema-Driven Enrichment:** It populates the structured fields in the database, turning scattered mentions into a coherent profile.
*   **Future-Ready for Expansion:** This feature is designed to be extensible. In the future, this same agent will be able to perform more complex tasks, such as comparing profiles, identifying relationship patterns, or performing automated research.

### 3. Personal Wiki Generation

To make the social graph tangible and useful, LifeOS generates human-readable wiki pages for each person.

*   **Dynamic Markdown Pages:** The system creates a clean, browsable Markdown file for each person in your graph. These can be stored locally, perhaps within an Obsidian vault, for easy access.
*   **Template-Based Generation:** Each page is generated from a template, ensuring consistency and clarity. The template includes sections for:
    *   Relationship to You
    *   Key Information
    *   Professional Background
    *   Recent Interactions
*   **Database-Backed:** These pages are a direct reflection of the data in the SQLite database. Any updates made by the ingestion pipeline will be reflected in the wiki, ensuring it remains a living document.

---

## Future Development & Vision

The MVP is the foundation. The following features are planned next and the current architecture leaves dedicated space for them.

### Relational Graph Visualization

*   **The Goal:** To move beyond individual wiki pages to a fully interactive, visual graph. This will allow you to explore the relationships *between* people in your network, not just your relationship with them.
*   **Current State:** The SQLite database schema is designed with this in mind, using a nodes-and-edges structure (`people` table, `relationships` table) that can be readily fed into a graph visualization library like D3.js or React Flow.

### Action Triggers & TODO Generation

*   **The Goal:** To make the social graph proactive. The system will identify commitments, follow-ups, and important dates from your interactions to automatically generate tasks.
*   **Current State:** The ingestion pipeline can already identify "actionable intelligence." The next step is to build the mechanism that turns this intelligence into concrete TODOs and triggers Claude agents to execute on them (e.g., "Draft an email to John about the proposal we discussed").