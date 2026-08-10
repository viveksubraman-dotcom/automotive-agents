#!/usr/bin/env python3
"""
BigQuery Property Graph Automated Builder Script.
Builds a property graph on top of the BigQuery automotive dataset.
"""

import json
import os
import pandas as pd
from google.cloud import bigquery
import vertexai
from vertexai.generative_models import GenerativeModel, GenerationConfig

# Auto-detect gcloud legacy credentials if not already set
if "GOOGLE_APPLICATION_CREDENTIALS" not in os.environ:
    legacy_dir = os.path.expanduser("~/.config/gcloud/legacy_credentials")
    if os.path.exists(legacy_dir):
        for root, dirs, files in os.walk(legacy_dir):
            if "adc.json" in files:
                adc_path = os.path.join(root, "adc.json")
                os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = adc_path
                print(f"Auto-configured GOOGLE_APPLICATION_CREDENTIALS from: {adc_path}")
                break


# Project and Dataset configuration
PROJECT_ID = "genial-union-475913-i7"
DATASET_ID = "automotive_dataset"
BQ_LOCATION = "us-central1"
GRAPH_NAME = "automotive_graph"
VERTEXAI_LOCATION = "us-central1"

DOMAIN_CONTEXT = (
    "Federated APQC automotive data model tracking vehicle programs, "
    "engineering BOM parts, assembly torque anomalies, thermal telemetry decay, "
    "dealership allocation, warranty claims, and customer finance."
)

BUSINESS_QUESTIONS = [
    "Which vehicle models or trims have the highest rate of torque defects and subsequent battery temperature thermal anomalies?",
    "Which suppliers provided the BOM parts that were most frequently replaced during warranty service appointments?",
    "Which dealerships have stocked the most vehicles that were subject to post-sales warranty repair claims?",
    "What is the correlation between dealership sales region, customer credit score, and warranty claims?",
    "Which customers have purchased financed vehicles with high temperature telemetry decay records?"
]

KNOWN_EDGE_TABLES = []
EXCLUDE_COLUMNS = []

def extract_schema(client: bigquery.Client) -> dict:
    """
    Extracts table/view schemas and sample rows from BigQuery INFORMATION_SCHEMA.
    """
    print("Executing column-level schema extraction...")
    
    # We query INFORMATION_SCHEMA.COLUMNS and TABLES to get types
    schema_query = f"""
        SELECT
            t.table_name,
            t.table_type,
            c.column_name,
            c.data_type,
            c.is_nullable,
            c.ordinal_position
        FROM `{PROJECT_ID}.{DATASET_ID}.INFORMATION_SCHEMA.TABLES` t
        JOIN `{PROJECT_ID}.{DATASET_ID}.INFORMATION_SCHEMA.COLUMNS` c
            ON t.table_name = c.table_name
        WHERE t.table_type IN ('BASE TABLE', 'VIEW')
        ORDER BY t.table_name, c.ordinal_position
    """
    
    schema_df = client.query(
        schema_query, 
        location=BQ_LOCATION
    ).to_dataframe()

    # Pull row counts where available
    print("Extracting table storage row counts...")
    try:
        row_counts_query = f"""
            SELECT table_name, row_count
            FROM `{PROJECT_ID}.{DATASET_ID}.INFORMATION_SCHEMA.TABLE_STORAGE`
        """
        row_counts_df = client.query(
            row_counts_query, 
            location=BQ_LOCATION
        ).to_dataframe()
        row_counts = dict(zip(row_counts_df["table_name"], row_counts_df["row_count"]))
    except Exception as e:
        print(f"Warning: Failed to fetch row counts from TABLE_STORAGE: {e}")
        row_counts = {}

    schema = {}
    unique_tables = schema_df["table_name"].unique()
    
    for i, table in enumerate(unique_tables, 1):
        print(f"[{i}/{len(unique_tables)}] Processing metadata for: {table}")
        table_rows = schema_df[schema_df["table_name"] == table]
        table_type = table_rows["table_type"].iloc[0]

        cols = table_rows[
            ["column_name", "data_type", "is_nullable"]
        ].to_dict("records")

        if EXCLUDE_COLUMNS:
            cols = [c for c in cols if c["column_name"] not in EXCLUDE_COLUMNS]

        # Extract sample rows
        try:
            sample_query = f"SELECT * FROM `{PROJECT_ID}.{DATASET_ID}.{table}` LIMIT 3"
            sample_df = client.query(sample_query, location=BQ_LOCATION).to_dataframe()
            # Convert timestamp or date fields to strings to avoid JSON serialisation errors
            for col in sample_df.columns:
                if pd.api.types.is_datetime64_any_dtype(sample_df[col]):
                    sample_df[col] = sample_df[col].astype(str)
            sample = sample_df.to_dict("records")
        except Exception as e:
            print(f"Warning: Could not fetch sample rows for {table}: {e}")
            sample = []

        schema[table] = {
            "type": table_type,
            "columns": cols,
            "row_count": int(row_counts.get(table, 0)) if table_type == "BASE TABLE" else "view",
            "sample_rows": sample,
        }

    return schema

def filter_graph_candidates(schema: dict, model: GenerativeModel) -> dict:
    """
    Evaluates each table/view for graph suitability using Gemini.
    """
    print("Sending candidate schemas to Gemini for suitability analysis...")
    
    compact_schema = {
        name: {
            "type": info["type"],
            "columns": [c["column_name"] for c in info["columns"]],
            "sample": info["sample_rows"][:1]
        }
        for name, info in schema.items()
    }

    questions_str = "\n".join([f"  - {q}" for q in BUSINESS_QUESTIONS])

    prompt = f"""
You are a BigQuery Property Graph expert evaluating which tables and views from a dataset
are suitable for inclusion in a Property Graph.

DOMAIN CONTEXT:
{DOMAIN_CONTEXT}

BUSINESS QUESTIONS TO ANSWER:
{questions_str}

TABLES AND VIEWS TO EVALUATE:
{json.dumps(compact_schema, indent=2, default=str)}

For each table/view, evaluate its suitability for a Property Graph using these criteria:

GOOD candidates (include):
- Entity tables: represent real-world objects with a clear identity (users, sessions, products, pages, channels)
- Relationship tables: connect two entities with foreign keys (junction tables, fact tables)
- Dimensional tables: describe attributes of an entity (device info, geography, campaign details)

BAD candidates (exclude):
- Pre-aggregated metrics: KPI summaries, daily rollups, bounce rates, growth metrics
- Time-series tables: data aggregated by day/week/month with no entity key
- Analytical views: designed for dashboards, not for traversal
- Duplicate/redundant views: if two views expose the same underlying entity, keep only the most complete one

Return ONLY valid JSON:
{{
  "evaluations": [
    {{
      "table": "table_name",
      "suitable": true,
      "role": "node | edge | either | exclude",
      "reasoning": "one sentence explanation",
      "suggested_label": "NodeLabel or EDGE_LABEL if suitable, null if not"
    }}
  ],
  "summary": "Brief summary of what was included and excluded and why"
}}

CRITICAL negative constraints - follow these strictly:
- Exactly zero en-dashes, em-dashes, or double-hyphens (zero occurrences of '\u2013', '\u2014', or '-\x2d') in the output.
- Exactly zero occurrences of these banned vocabulary words: 'del' 've', 'tape' 'stry', 'ele' 'vate', 'en' 'hance', 'cru' 'cial', 'test' 'ament', 'bea' 'con', 'exempli' 'fied', 'more' 'over'.
"""

    response = model.generate_content(
        prompt,
        generation_config=GenerationConfig(response_mime_type="application/json")
    )
    return json.loads(response.text)

def identify_graph_structure(schema: dict, model: GenerativeModel) -> dict:
    """
    Uses Gemini to identify nodes and edges from the filtered schemas.
    """
    print("Determining Property Graph structural layout (Nodes & Edges)...")
    
    questions_str = "\n".join([f"  - {q}" for q in BUSINESS_QUESTIONS])
    hints_text = (
        f"The following tables are known relationship/bridge tables: {KNOWN_EDGE_TABLES}"
        if KNOWN_EDGE_TABLES else ""
    )

    prompt = f"""
You are a BigQuery Property Graph expert. Analyze the following BigQuery table schemas
and design a Property Graph to best answer the given business questions.

DOMAIN CONTEXT:
{DOMAIN_CONTEXT}

BUSINESS QUESTIONS TO ANSWER:
{questions_str}

TABLE SCHEMAS (with sample data):
{json.dumps(schema, indent=2, default=str)}

{hints_text}

DESIGN RULES:
1. Node tables represent real-world entities with a clear primary key and descriptive attributes.
2. Edge tables represent relationships - they typically connect two entity tables via foreign keys.
3. A table CAN serve as both a node AND an edge source if it represents both an entity
   and a relationship. In this case, include it once in nodes and once in edges with a different alias.
   CRITICAL: If any table is used as an edge table multiple times in EDGE TABLES (e.g., mfg_vehicles used as an edge source multiple times), you MUST provide a unique, descriptive alias for EACH of those edge definitions using the 'alias' field (e.g., 'mfg_vehicles_has_trim', 'mfg_vehicles_produced_at') so that every edge table in the DDL has a unique name or alias.
4. Edge direction should reflect the natural business flow (Customer PLACED Order, not reverse).
5. Use UPPER_SNAKE_CASE for edge labels (PLACED, HAS, VISITED, BOUGHT_TOGETHER).
   CRITICAL: NEVER use standard SQL or GQL reserved keywords (such as CONTAINS, KEY, REFERENCES, LABEL, PROPERTIES, SOURCE, DESTINATION, BY, WITH, FOR) as edge or node labels. For example, instead of 'CONTAINS', use 'CONTAINS_PART' or 'HAS_PART' or 'INCLUDES'.
6. Use PascalCase for node labels (Customer, Order, Product).
7. Only expose properties useful for filtering or querying. Exclude raw join keys where possible.
8. If a table is used as both a node and an edge, or is used multiple times in the graph, always give it a unique, descriptive alias.

Return ONLY valid JSON:
{{
  "nodes": [
    {{
      "table": "exact_table_name",
      "alias": "optional_alias_only_if_table_used_multiple_times",
      "label": "NodeLabel",
      "key_column": "primary_key_column",
      "properties": ["col1", "col2"],
      "reasoning": "why this is a node"
    }}
  ],
  "edges": [
    {{
      "table": "exact_table_name",
      "alias": "descriptive_alias",
      "label": "EDGE_LABEL",
      "key_column": "key_column_or_composite",
      "source_key": "foreign_key_column",
      "source_node_table": "references_this_table",
      "destination_key": "foreign_key_column",
      "destination_node_table": "references_this_table",
      "properties": ["col1"],
      "reasoning": "why this is an edge and explanation of direction"
    }}
  ],
  "graph_summary": "A paragraph summarising the graph structure and the questions it can answer."
}}

CRITICAL negative constraints - follow these strictly:
- Exactly zero en-dashes, em-dashes, or double-hyphens (zero occurrences of '\u2013', '\u2014', or '-\x2d') in the output.
- Exactly zero occurrences of these banned vocabulary words: 'del' 've', 'tape' 'stry', 'ele' 'vate', 'en' 'hance', 'cru' 'cial', 'test' 'ament', 'bea' 'con', 'exempli' 'fied', 'more' 'over'.
"""

    response = model.generate_content(
        prompt,
        generation_config=GenerationConfig(response_mime_type="application/json")
    )
    return json.loads(response.text)

def sanitize_key_string(key_str: str) -> str:
    """
    Sanitizes key strings to ensure they contain only pure column names.
    Converts expressions like CONCAT(col1, '_', col2) into col1, col2.
    """
    import re
    if not key_str:
        return ""
    
    key_str_upper = key_str.upper()
    if "CONCAT" in key_str_upper:
        match = re.search(r"CONCAT\s*\((.*)\)", key_str, re.IGNORECASE)
        if match:
            args = [arg.strip() for arg in match.group(1).split(",")]
            cols = [arg for arg in args if not (arg.startswith("'") or arg.startswith('"') or arg.isdigit())]
            return ", ".join(cols)
            
    key_str = re.sub(r"[a-zA-Z0-9_]+\s*\(([^)]+)\)", r"\1", key_str)
    parts = [p.strip() for p in key_str.split(",")]
    parts = [p for p in parts if not (p.startswith("'") or p.startswith('"') or p.isdigit())]
    return ", ".join(parts)

def generate_ddl(graph_structure: dict) -> str:
    """Converts the structure dictionary into a CREATE PROPERTY GRAPH DDL statement."""
    print("Generating Property Graph DDL statement...")

    used_names = set()
    
    # Construct node metadata mapping for robust REFERENCES resolution
    node_metadata = {}
    for n in graph_structure["nodes"]:
        alias_name = n.get("alias")
        identifier = alias_name if alias_name else f"`{PROJECT_ID}.{DATASET_ID}.{n['table']}`"
        key_col = sanitize_key_string(n['key_column'])
        
        meta = {
            "identifier": identifier,
            "key_column": key_col
        }
        node_metadata[n["label"].lower()] = meta
        node_metadata[n["table"].lower()] = meta

    def node_clause(n: dict) -> str:
        alias_name = n.get("alias")
        if alias_name:
            used_names.add(alias_name)
        else:
            used_names.add(n["table"])
            
        alias = f" AS {alias_name}" if alias_name else ""
        props = (
            f"PROPERTIES ({', '.join(n['properties'])})"
            if n.get("properties") else "PROPERTIES ALL COLUMNS"
        )
        key_col = sanitize_key_string(n['key_column'])
        return (
            f"  `{PROJECT_ID}.{DATASET_ID}.{n['table']}`{alias}\n"
            f"    KEY ({key_col}) LABEL {n['label']} {props}"
        )

    # Compile nodes first to populate used_names
    nodes_clauses = [node_clause(n) for n in graph_structure["nodes"]]

    def edge_clause(e: dict) -> str:
        alias_name = e.get("alias")
        
        # If no alias provided, or if it's already used by a node or another edge,
        # or if it's just the table name and that table name is already used (e.g. as a node):
        if not alias_name or alias_name in used_names or alias_name == e["table"]:
            alias_name = f"{e['table']}_{e['label'].lower()}"
            
        # Deduplicate the alias_name against all used names to guarantee absolute uniqueness
        base_alias = alias_name
        counter = 1
        while alias_name in used_names:
            alias_name = f"{base_alias}_{counter}"
            counter += 1
            
        used_names.add(alias_name)
        
        alias = f" AS {alias_name}"
        props = (
            f"PROPERTIES ({', '.join(e['properties'])})"
            if e.get("properties") else "PROPERTIES ALL COLUMNS"
        )
        
        # Sanitize keys
        key_col = sanitize_key_string(e['key_column'])
        src_key = sanitize_key_string(e['source_key'])
        dest_key = sanitize_key_string(e['destination_key'])
        
        # Resolve source and destination
        src_meta = node_metadata.get(e["source_node_table"].lower())
        if src_meta:
            src_ref = f"{src_meta['identifier']}({src_meta['key_column']})"
        else:
            # Fallback
            src_ref = f"`{PROJECT_ID}.{DATASET_ID}.{e['source_node_table']}`({src_key})"
            
        dest_meta = node_metadata.get(e["destination_node_table"].lower())
        if dest_meta:
            dest_ref = f"{dest_meta['identifier']}({dest_meta['key_column']})"
        else:
            # Fallback
            dest_ref = f"`{PROJECT_ID}.{DATASET_ID}.{e['destination_node_table']}`({dest_key})"
        
        return (
            f"  `{PROJECT_ID}.{DATASET_ID}.{e['table']}`{alias}\n"
            f"    KEY ({key_col})\n"
            f"    SOURCE KEY ({src_key}) REFERENCES {src_ref}\n"
            f"    DESTINATION KEY ({dest_key}) REFERENCES {dest_ref}\n"
            f"    LABEL {e['label']} {props}"
        )

    edges_clauses = [edge_clause(e) for e in graph_structure["edges"]]

    nodes_ddl = ",\n".join(nodes_clauses)
    edges_ddl = ",\n".join(edges_clauses)

    return (
        f"CREATE OR REPLACE PROPERTY GRAPH "
        f"`{PROJECT_ID}.{DATASET_ID}.{GRAPH_NAME}`\n"
        f"NODE TABLES (\n{nodes_ddl}\n)\n"
        f"EDGE TABLES (\n{edges_ddl}\n);"
    )

def generate_sample_questions(graph_structure: dict, model: GenerativeModel) -> list:
    """
    Uses Gemini to generate sample NL questions + GQL queries for the property graph.
    """
    print("Generating sample GQL queries for golden reference dataset...")
    questions_str = "\n".join([f"  - {q}" for q in BUSINESS_QUESTIONS])

    prompt = f"""
You are a BigQuery GQL expert. Given the property graph structure below, generate
5 sample business questions ordered from simple to complex, each with a correct GQL query.

GRAPH STRUCTURE:
{json.dumps(graph_structure, indent=2)}

PROJECT:    {PROJECT_ID}
DATASET:    {DATASET_ID}
GRAPH NAME: {GRAPH_NAME}

BUSINESS QUESTIONS TO DRAW FROM:
{questions_str}

GQL RULES - follow these exactly:
1. Always use this pattern:
   SELECT ... FROM GRAPH_TABLE(`{PROJECT_ID}.{DATASET_ID}.{GRAPH_NAME}` MATCH ... RETURN ...)
2. Aggregations (COUNT, SUM, STRING_AGG, etc.) must go in the outer SQL - NOT inside GRAPH_TABLE.
3. Return tabular results only - never use TO_JSON or path objects.
4. Always use explicit column aliases in the RETURN clause.
5. To filter on a node property use inline syntax: {{property_name: 'value'}}
6. For multi-hop queries use WITH to carry variables between MATCH clauses.
7. Use UPPER_SNAKE_CASE edge labels and PascalCase node labels exactly as defined in the graph.
8. Queries should return meaningful results, not just IDs.

Return ONLY a valid JSON array:
[
  {{
    "question": "The natural language question a business user would ask",
    "complexity": "simple | medium | complex",
    "hops": 1,
    "gql": "The complete, runnable SQL/GQL query",
    "why_gql": "One sentence on why GQL expresses this better than SQL"
  }}
]

CRITICAL negative constraints - follow these strictly:
- Exactly zero en-dashes, em-dashes, or double-hyphens (zero occurrences of '\u2013', '\u2014', or '-\x2d') in the output. This includes comments inside GQL queries (never use '-\x2d' for comments, use '/*' and '*/' or '//' or no comments).
- Exactly zero occurrences of these banned vocabulary words: 'del' 've', 'tape' 'stry', 'ele' 'vate', 'en' 'hance', 'cru' 'cial', 'test' 'ament', 'bea' 'con', 'exempli' 'fied', 'more' 'over'.
"""

    response = model.generate_content(
        prompt,
        generation_config=GenerationConfig(response_mime_type="application/json")
    )
    return json.loads(response.text)

def generate_agent_instructions(
    graph_structure: dict,
    schema: dict,
    sample_questions: list,
    model: GenerativeModel
) -> str:
    """
    Uses Gemini to generate a complete set of NL2GQL agent instructions.
    """
    print("Synthesising NL2GQL Agent Instructions...")
    
    prompt = f"""
You are an expert at configuring NL2GQL agents that convert natural language questions
into BigQuery GQL queries.

Given the following property graph structure and sample queries, generate a complete set
of agent instructions that will help an LLM accurately convert natural language questions
into correct GQL queries for this specific graph.

DOMAIN CONTEXT:
{DOMAIN_CONTEXT}

GRAPH STRUCTURE:
{json.dumps(graph_structure, indent=2)}

FULL SCHEMA (for reference data):
{json.dumps(schema, indent=2, default=str)}

PROJECT:    {PROJECT_ID}
DATASET:    {DATASET_ID}
GRAPH NAME: {GRAPH_NAME}

Generate agent instructions covering ALL of the following sections:

1. **Graph & Query Structure** - how to always structure queries (GRAPH_TABLE pattern,
   where aggregations go, always use tabular output with aliases).

2. **Nodes & Properties** - for each node: what properties are exposed, which are
   safe to filter on, which are keys vs. queryable properties. Flag any node that
   only exposes limited properties (e.g. a Customer node that only exposes 'company').

3. **Edges & Traversal Patterns** - list each edge label, its direction, and when
   to use it. Include the full multi-hop pattern for impact analysis questions
   (e.g. if X changes, who is affected).

4. **Filtering Syntax** - how to filter on node properties using inline syntax,
   how to filter on edge properties, case sensitivity notes.

5. **Output Formatting** - what to always include in results for different question types.
   How to use STRING_AGG for returning multiple values per row.

6. **Reference Data** - list all unique values for key categorical fields extracted
   from the schema and sample data. Include all unique entity names, categories,
   types, and statuses visible in the data. This helps the agent use exact values
   rather than guessing.

7. **Common Mistakes to Avoid** - list 3-5 specific pitfalls based on this graph
   (e.g. using a property that isn't exposed, wrong edge direction, aggregating
   inside GRAPH_TABLE instead of the outer SQL).

Format the output as clean markdown with bold section headers.
Be specific and concrete - reference actual table names, column names, edge labels,
and property names from this graph. Do not give generic advice.

CRITICAL negative constraints - follow these strictly:
- Exactly zero en-dashes, em-dashes, or double-hyphens (zero occurrences of '\u2013', '\u2014', or '-\x2d') in the output.
- Exactly zero occurrences of these banned vocabulary words: 'del' 've', 'tape' 'stry', 'ele' 'vate', 'en' 'hance', 'cru' 'cial', 'test' 'ament', 'bea' 'con', 'exempli' 'fied', 'more' 'over'.
"""

    response = model.generate_content(prompt)
    return response.text

def main():
    print("==================================================")
    print("🏎️ Starting Automotive Property Graph Auto-Builder")
    print("==================================================")
    print(f"Project ID: {PROJECT_ID}")
    print(f"Dataset ID: {DATASET_ID}")
    print(f"Location:   {BQ_LOCATION}")
    print(f"Graph Name: {GRAPH_NAME}")
    print("==================================================")

    bq_client = bigquery.Client(project=PROJECT_ID)
    vertexai.init(project=PROJECT_ID, location=VERTEXAI_LOCATION)
    model = GenerativeModel("gemini-2.5-flash")

    # Step 1: Extract schema
    print("\n=== Step 1: Extracting Schemas & Sample Rows ===")
    schema = extract_schema(bq_client)
    print(f"Successfully extracted schema metadata for {len(schema)} objects.")

    # Step 1b: Suitability filtering
    print("\n=== Step 1b: Evaluating Graph Suitability ===")
    evaluation = filter_graph_candidates(schema, model)
    selected_tables = [e["table"] for e in evaluation["evaluations"] if e["suitable"]]
    print(f"Included: {len(selected_tables)} tables/views")
    print(f"Excluded: {len(schema) - len(selected_tables)} tables/views")
    print(f"Summary: {evaluation['summary']}")

    filtered_schema = {k: v for k, v in schema.items() if k in selected_tables}

    # Step 2: Identify structural elements
    print("\n=== Step 2: Designing Nodes & Edges ===")
    graph_structure = identify_graph_structure(filtered_schema, model)
    print(f"Structure includes {len(graph_structure['nodes'])} nodes and {len(graph_structure['edges'])} edges.")
    print("Graph Structure JSON:")
    print(json.dumps(graph_structure, indent=2))

    # Step 3: DDL Statement compilation
    print("\n=== Step 3: Compiling Property Graph DDL ===")
    ddl = generate_ddl(graph_structure)
    print("\nGenerated DDL Statement:")
    print(ddl)

    # Step 4: Execute DDL
    print("\n=== Step 4: Deploying Property Graph ===")
    print("Applying CREATE OR REPLACE PROPERTY GRAPH statement to BigQuery...")
    bq_client.query(ddl).result()
    print("Property Graph deployed successfully.")

    # Step 5: Sample Questions & Queries
    print("\n=== Step 5: Generating Golden Sample GQL Queries ===")
    sample_questions = generate_sample_questions(graph_structure, model)
    print(f"Successfully generated {len(sample_questions)} golden question-query templates.")

    # Step 6: Test GQL execution
    print("\n=== Step 6: Verifying Graph Traversal Query ===")
    first_query = sample_questions[0]["gql"]
    print(f"Running Test Query: {sample_questions[0]['question']}")
    print(f"SQL/GQL:\n{first_query}")
    test_df = bq_client.query(first_query).to_dataframe()
    print("\nQuery Result Preview:")
    print(test_df.head(5))

    # Step 7: NL2GQL Agent Instructions Compilation
    print("\n=== Step 7: Compiling Agent Guidelines & Markdown Export ===")
    agent_instructions = generate_agent_instructions(
        graph_structure, schema, sample_questions, model
    )

    # Save to workspace root
    output_path = f"{GRAPH_NAME}_agent_instructions.md"
    print(f"Saving compiled rules and examples to: {output_path}")
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(f"# NL2GQL Agent Instructions\n")
        f.write(f"**Graph:** `{PROJECT_ID}.{DATASET_ID}.{GRAPH_NAME}`\n\n")
        f.write(agent_instructions)
        f.write("\n\n***\n## Golden Query Examples\n\n")
        for i, q in enumerate(sample_questions, 1):
            f.write(f"### Q{i} [{q['complexity'].upper()} : {q['hops']}-hop]\n")
            f.write(f"**Question:** {q['question']}\n\n")
            f.write(f"**Why GQL:** {q['why_gql']}\n\n")
            f.write(f"```sql\n{q['gql']}\n```\n\n")

    print("\n==================================================")
    print("🎉 Pipeline Completed Successfully!")
    print("==================================================")

if __name__ == "__main__":
    main()
