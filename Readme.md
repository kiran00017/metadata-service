# Metadata Service 

## Overview

This project is a **Metadata Management Service** built using **FastAPI**, **SQLAlchemy**, **MySQL**, and **Alembic**. It allows users to register datasets, search them using prioritized rules, and track dataset lineage with **cycle detection**.

The service is inspired by real-world data catalog and metadata platforms like **OpenMetadata**, **DataHub**, and **Amundsen**, but implemented in a simplified and clean manner suitable for a fresher-level backend assignment.

---

##  Key Features

### 1. Dataset Management

* Register datasets using a **Fully Qualified Name (FQN)**
* Store dataset metadata such as:

  * Connection name
  * Database name
  * Schema name
  * Table name
  * Columns and data types

### 2. Search API (Priority-based)

Search datasets using a query string with the following priority:

1. Table name match
2. Column name match
3. Schema name match
4. Database name match

The API ensures:

* Case-insensitive search
* No duplicate datasets
* Results ordered by priority

### 3. Lineage Tracking

* Create upstream → downstream dataset relationships
* Fetch upstream and downstream datasets for a given dataset
* Prevent **cyclic lineage** using graph traversal (DFS)

---


## 🔌 API Endpoints

###  Add Dataset

```
POST /datasets
```

Request body:

```json
{
  "fqn": "snowflake_prod.sales.bronze.orders_raw",
  "source_type": "Snowflake",
  "columns": [
    { "name": "order_id", "data_type": "INT" },
    { "name": "created_at", "data_type": "TIMESTAMP" }
  ]
}
```

---

###  Search Datasets

```
GET /search?query=order
```

Response includes datasets ordered by match priority.

---

### Create Lineage

```
POST /lineage
```

```json
{
  "upstream_fqn": "snowflake_prod.sales.bronze.orders_raw",
  "downstream_fqn": "snowflake_prod.sales.silver.orders_clean"
}
```

Cycle detection is enforced. Invalid lineage is rejected.

---

### Get Dataset Lineage

```
GET /lineage/datasets/{fqn}
```

Response:

```json
{
  "upstream": ["dataset_fqn_1"],
  "downstream": ["dataset_fqn_2"]
}
```

---

## Lineage Cycle Detection

Lineage relationships form a directed graph. Before inserting a new relationship, the system checks if a path already exists from downstream → upstream using **Depth First Search (DFS)**.

If a path exists, adding the new edge would form a cycle and is therefore rejected.

---

## Database Migrations

Alembic is used to manage schema evolution.

### Generate migration

```bash
alembic revision --autogenerate -m "message"
```

### Apply migration

```bash
alembic upgrade head
```

Each schema change is versioned and applied incrementally.

---

## Command to Run

### Run locally (without Docker)

1. Install dependencies

```bash
pip install -r requirements.txt
```

2. Apply database migrations

```bash
alembic upgrade head
```

3. Start the application

```bash
uvicorn app.main:app --reload
```

4. Open Swagger UI

```text
http://127.0.0.1:8000/docs
```

---

## Architecture & Design Decisions

* **FastAPI** was chosen for its high performance, built-in validation using Pydantic, and automatic Swagger documentation.
* **SQLAlchemy ORM** is used to model datasets, columns, and lineage relationships in a relational manner.
* **MySQL** is used as the metadata store since the system is metadata-heavy and relational by nature.
* **Alembic** handles schema migrations, allowing safe and versioned database changes as models evolve.
* **Dataset and lineage are modeled as a graph**, where datasets are nodes and lineage relationships are directed edges.
* **Cycle detection** is implemented using Depth First Search (DFS) before inserting lineage to prevent invalid dependency graphs.
* **Search logic is priority-based**, ensuring table matches are returned before column, schema, and database matches, with no duplicates.

---



