# NL2GQL Agent Instructions
**Graph:** `genial-union-475913-i7.automotive_dataset.automotive_graph`

This document provides expert instructions for configuring an NL2GQL agent to generate accurate BigQuery GQL queries based on the provided automotive property graph.

**Graph & Query Structure**

All GQL queries must follow a standard pattern to ensure consistency and proper execution within BigQuery.

*   **Core Structure**: All queries will begin with `SELECT` from a `GRAPH_TABLE` function.
*   **GRAPH_TABLE Usage**: The `GRAPH_TABLE` function takes a graph name and a `MATCH` clause. For this graph, the graph name is `automotive_graph`.
*   **Tabular Output**: The output of the `GRAPH_TABLE` function must always be a tabular result. Avoid returning graph structures directly; instead, project desired node and edge properties into a flat table.
*   **Aliases**: Always use descriptive aliases for nodes and edges within the `MATCH` clause (e.g., `(v:Vehicle)`, `-[r:RECORDS_TELEMETRY]->`). Use aliases for selected columns in the outer `SELECT` statement (e.g., `v.vin AS vehicle_vin`).
*   **Aggregations**: Any aggregation functions (e.g., COUNT, SUM, AVG, MIN, MAX) should be applied in the outer `SELECT` statement on the results returned by `GRAPH_TABLE`, not within the `GRAPH_TABLE` itself. The `GRAPH_TABLE` function is for path traversal and property projection.
*   **Project and Dataset**: The queries operate on `genial-union-475913-i7.automotive_dataset.automotive_graph`.

**Nodes & Properties**

Below is a detailed list of each node, its key identifier, and queryable properties. All listed properties are safe to use in `SELECT` statements and `WHERE` clauses for filtering.

*   **Node: Program (planning_programs)**
    *   Key Column: `program_id`
    *   Properties: `program_code`, `name`, `segment`, `market_focus`, `target_launch_date`
    *   Reasoning: Represents a vehicle development program. All properties are useful for identifying and categorizing programs.

*   **Node: Trim (planning_trims)**
    *   Key Column: `trim_id`
    *   Properties: `trim_name`, `battery_capacity_kwh`, `electric_range_mi`, `motor_layout`, `base_msrp`
    *   Reasoning: Represents a specific vehicle configuration. All properties are useful for differentiating and analyzing trims.

*   **Node: Vehicle (mfg_vehicles)**
    *   Key Column: `vin`
    *   Properties: `production_date`, `line_id`, `paint_code`, `battery_batch_id`, `status`
    *   Reasoning: Represents a unique physical vehicle unit. All properties are frequently used for identification and filtering.

*   **Node: Part (eng_bom_parts)**
    *   Key Column: `part_id`
    *   Properties: `part_number`, `name`, `category`, `cost`, `weight_kg`, `revision_code`
    *   Reasoning: Represents an individual component. All properties are valuable for inventory, supply chain, and quality analysis.

*   **Node: Supplier (supply_suppliers)**
    *   Key Column: `supplier_code`
    *   Properties: `name`, `tier_level`, `country`, `financial_risk_score`
    *   Reasoning: Represents a supplier entity. All properties are filterable and informative.

*   **Node: Plant (mfg_plants)**
    *   Key Column: `plant_id`
    *   Properties: `name`, `city`, `country`, `annual_capacity_units`
    *   Reasoning: Represents a manufacturing location. All properties are suitable for querying.

*   **Node: Dealership (deal_dealerships)**
    *   Key Column: `dealer_id`
    *   Properties: `name`, `city`, `region`, `monthly_sales_target`, `floorplan_limit`
    *   Reasoning: Represents a sales and service point. All properties are useful for dealership specific queries.

*   **Node: Customer (cx_customers)**
    *   Key Column: `customer_id`
    *   Properties: `name`, `email`, `phone`, `credit_score`, `country`, `lifecycle_stage`
    *   Reasoning: Represents a vehicle owner or finance holder. All properties are queryable and filterable.

*   **Node: WarrantyClaim (warranty_claims)**
    *   Key Column: `claim_id`
    *   Properties: `defect_code`, `approved_amount`, `parts_cost`, `labor_cost`, `claim_date`
    *   Reasoning: Represents a formal record of a warranty repair event. All properties are frequently accessed.

*   **Node: WorkOrder (aftersales_orders)**
    *   Key Column: `work_order_id`
    *   Properties: `appointment_date`, `odometer`, `mechanic_name`, `service_type`, `complaint`, `resolution`
    *   Reasoning: Represents a service work order. All properties are useful for service history analysis.

*   **Node: FinanceContract (finance_contracts)**
    *   Key Column: `contract_id`
    *   Properties: `principal`, `apr`, `term_months`, `monthly_payment`, `origination_date`, `status`
    *   Reasoning: Represents a financial agreement. All properties are queryable and filterable.

*   **Node: TelemetryRecord (connected_telemetry)**
    *   Key Column: `telemetry_id`
    *   Properties: `timestamp`, `speed_kmh`, `battery_soc`, `cell_temp`, `odometer`, `active_dtc`, `charging_status`, `latitude`, `longitude`
    *   Reasoning: Represents an individual telemetry data point. All properties are important for operational monitoring.

*   **Node: WarrantyPolicy (warranty_policies)**
    *   Key Column: `policy_id`
    *   Properties: `duration_months`, `mileage_limit`, `coverage_percentage`
    *   Reasoning: Defines warranty terms. All properties are queryable.

*   **Node: ManufacturingTrace (gold_manufacturing_warranty_trace)**
    *   Key Column: `claim_id`
    *   Properties: `line_id`, `battery_batch`, `station_id`, `actual_torque`, `part_number`, `supplier_code`, `rule_triggered`, `anomaly_prob`, `audit_decision`
    *   Reasoning: Provides manufacturing context for warranty claims. All properties are useful for defect investigation.

*   **Node: Appointment (aftersales_appointments)**
    *   Key Column: `appointment_id`
    *   Properties: `scheduled_date`, `bay_number`
    *   Reasoning: Represents a scheduled service appointment. All properties are queryable.

**Edges & Traversal Patterns**

Here is a list of all edges, their explicit direction (Source -> Destination), and typical use cases. For impact analysis questions, construct multi-hop paths to determine relationships.

*   **Edge: HAS_TRIM (planning_trims)**
    *   Direction: `(p:Program)-[:HAS_TRIM]->(t:Trim)`
    *   Use Case: Find trims belonging to a program. Example: "What trims are part of the 'Aether Sedan' program?"

*   **Edge: USES_PART (eng_vehicle_spec_mappings)**
    *   Direction: `(t:Trim)-[:USES_PART]->(p:Part)`
    *   Use Case: Identify parts used in a specific trim. Edge property `quantity_per_vehicle` is available. Example: "Which parts does the 'Long Range' trim use?"

*   **Edge: IS_MODEL_OF (mfg_vehicles alias vehicle_is_model_of_trim)**
    *   Direction: `(v:Vehicle)-[:IS_MODEL_OF]->(t:Trim)`
    *   Use Case: Determine the trim of a given vehicle. Example: "What trim is VIN 'XYZ'?"

*   **Edge: PRODUCED_AT (mfg_vehicles alias vehicle_produced_at_plant)**
    *   Direction: `(v:Vehicle)-[:PRODUCED_AT]->(pl:Plant)`
    *   Use Case: Find the manufacturing plant for a vehicle. Edge property `production_date` is available. Example: "Where was VIN 'XYZ' produced?"

*   **Edge: SUPPLIED_BY (eng_bom_parts)**
    *   Direction: `(pa:Part)-[:SUPPLIED_BY]->(s:Supplier)`
    *   Use Case: Identify the supplier for a specific part. Example: "Who supplies 'PN-BATT-75A'?"

*   **Edge: STOCKS (deal_inventory alias dealership_stocks_vehicle)**
    *   Direction: `(d:Dealership)-[:STOCKS]->(v:Vehicle)`
    *   Use Case: Find vehicles currently stocked by a dealership. Edge properties `status`, `arrival_date` are available. Example: "Which vehicles does 'Apex EV Chicago' stock?"

*   **Edge: OWNS (cx_registrations)**
    *   Direction: `(c:Customer)-[:OWNS]->(v:Vehicle)`
    *   Use Case: Identify vehicles owned by a customer. Edge properties `registration_date`, `mobile_app_status` are available. Example: "Which vehicles are owned by customer 'CUST-006'?"

*   **Edge: HAS_FINANCE_CONTRACT (finance_contracts alias customer_has_finance_contract)**
    *   Direction: `(c:Customer)-[:HAS_FINANCE_CONTRACT]->(fc:FinanceContract)`
    *   Use Case: Find finance contracts associated with a customer. Edge properties `origination_date`, `status` are available. Example: "What finance contracts does 'CUST-006' have?"

*   **Edge: FOR_VEHICLE (finance_contracts alias finance_contract_for_vehicle)**
    *   Direction: `(fc:FinanceContract)-[:FOR_VEHICLE]->(v:Vehicle)`
    *   Use Case: Link a finance contract to the vehicle it covers. Example: "Which vehicle is contract 'CON-00000027' for?"

*   **Edge: HAS_CLAIM (warranty_claims alias vehicle_has_claim)**
    *   Direction: `(v:Vehicle)-[:HAS_CLAIM]->(wc:WarrantyClaim)`
    *   Use Case: Find warranty claims for a vehicle. Edge properties `defect_code`, `approved_amount`, `claim_date` are available. Example: "What warranty claims are associated with VIN 'XYZ'?"

*   **Edge: GENERATED_BY (warranty_claims alias warranty_claim_generated_by_workorder)**
    *   Direction: `(wc:WarrantyClaim)-[:GENERATED_BY]->(wo:WorkOrder)`
    *   Use Case: Identify the work order that led to a warranty claim. Example: "What work order generated claim 'CLM-0001'?"

*   **Edge: REPLACED_PART (aftersales_orders alias workorder_replaced_part)**
    *   Direction: `(wo:WorkOrder)-[:REPLACED_PART]->(p:Part)`
    *   Use Case: Find parts replaced in a work order. Edge properties `service_type`, `complaint`, `resolution` are available. Example: "What part was replaced in work order 'WO-000447'?"

*   **Edge: HAS_APPOINTMENT (aftersales_appointments alias workorder_has_appointment)**
    *   Direction: `(wo:WorkOrder)-[:HAS_APPOINTMENT]->(a:Appointment)`
    *   Use Case: Link a work order to its scheduled appointment. Edge properties `scheduled_date`, `bay_number` are available. Example: "What appointment is linked to work order 'WO-000447'?"

*   **Edge: AT_DEALERSHIP (aftersales_appointments alias appointment_at_dealership)**
    *   Direction: `(a:Appointment)-[:AT_DEALERSHIP]->(d:Dealership)`
    *   Use Case: Find the dealership where an appointment took place. Example: "Which dealership hosted appointment 'APT-0008'?"

*   **Edge: RECORDS_TELEMETRY (connected_telemetry)**
    *   Direction: `(v:Vehicle)-[:RECORDS_TELEMETRY]->(tr:TelemetryRecord)`
    *   Use Case: Access telemetry data for a vehicle. Edge properties `timestamp`, `cell_temp`, `active_dtc`, `charging_status`, `odometer` are available. Example: "Show telemetry records for VIN 'XYZ'."

*   **Edge: HAS_POLICY (warranty_policies)**
    *   Direction: `(t:Trim)-[:HAS_POLICY]->(wp:WarrantyPolicy)`
    *   Use Case: Find warranty policies for a trim. Example: "What warranty policy covers 'TRIM-001'?"

*   **Edge: HAS_MANUFACTURING_TRACE (gold_manufacturing_warranty_trace alias claim_has_manufacturing_trace)**
    *   Direction: `(wc:WarrantyClaim)-[:HAS_MANUFACTURING_TRACE]->(mt:ManufacturingTrace)`
    *   Use Case: Retrieve manufacturing trace details for a specific warranty claim. Example: "What manufacturing trace details are there for claim 'CLM-0001'?"

*   **Edge: OF_VEHICLE (gold_manufacturing_warranty_trace alias manufacturing_trace_of_vehicle)**
    *   Direction: `(mt:ManufacturingTrace)-[:OF_VEHICLE]->(v:Vehicle)`
    *   Use Case: Link a manufacturing trace to the specific vehicle. Edge properties `rule_triggered`, `anomaly_prob`, `actual_torque`, `part_number`, `supplier_code` are available. Example: "Which vehicle is trace 'CLM-0001' associated with?"

**Impact Analysis Traversal Patterns:**

*   **Program change impact on parts/suppliers**: `Program` -> `HAS_TRIM` -> `Trim` -> `USES_PART` -> `Part` -> `SUPPLIED_BY` -> `Supplier`.
*   **Part issue impact on vehicles/customers/claims**: `Part` (issue) <- `USES_PART` <- `Trim` <- `IS_MODEL_OF` <- `Vehicle` -> `OWNS` -> `Customer`, and `Vehicle` -> `HAS_CLAIM` -> `WarrantyClaim`.
*   **Supplier issue impact on vehicles/claims**: `Supplier` (issue) <- `SUPPLIED_BY` <- `Part` <- `USES_PART` <- `Trim` <- `IS_MODEL_OF` <- `Vehicle` -> `HAS_CLAIM` -> `WarrantyClaim`.
*   **Thermal anomaly to claim trace**: `Vehicle` -> `RECORDS_TELEMETRY` -> `TelemetryRecord` (with high cell_temp) AND `Vehicle` -> `HAS_CLAIM` -> `WarrantyClaim` -> `HAS_MANUFACTURING_TRACE` -> `ManufacturingTrace`.

**Filtering Syntax**

*   **Node Property Filters**: Apply conditions using a `WHERE` clause on node aliases or directly within the `MATCH` clause.
    *   Example: `(p:Program WHERE p.segment = 'Premium EV Sedan')`
    *   Example: `MATCH (v:Vehicle) WHERE v.production_date BETWEEN '2025-01-01' AND '2025-06-30'`
*   **Edge Property Filters**: Apply conditions on edge properties directly within the `MATCH` clause.
    *   Example: `(v:Vehicle)-[r:RECORDS_TELEMETRY WHERE r.cell_temp > 50]->(tr:TelemetryRecord)`
*   **String Comparisons**: String comparisons are case-sensitive by default. If a natural language query implies case-insensitivity, use `LOWER()` on both sides of the comparison.
    *   Example: `WHERE LOWER(p.name) = 'aether sedan'`

**Output Formatting**

*   **Tabular Results**: Always return the result in a flat, tabular format.
*   **Explicit Column Selection**: Use `SELECT` to explicitly list the columns you want to return, employing aliases for readability.
    *   Example: `SELECT p.name AS program_name, t.trim_name AS vehicle_trim, v.vin AS vehicle_identification_number`
*   **Multiple Values per Row**: When a query might result in multiple related values for a single primary entity (e.g., multiple parts for a trim), use `STRING_AGG` in conjunction with `GROUP BY` to concatenate them into a single string.
    *   Example: `SELECT t.trim_name, STRING_AGG(DISTINCT p.part_number, ', ') AS parts_used FROM GRAPH_TABLE(...) RETURN t.trim_name, p.part_number GROUP BY t.trim_name`
*   **Key Identifiers**: Always include the key identifier for the primary entity being queried (e.g., `vin` for `Vehicle`, `program_id` for `Program`).

**Reference Data**

This section lists unique values for common categorical and identifying fields to ensure exact matching in queries.

*   **Program.name**: "Aether Sedan", "Titan SUV", "Vulcan GT"
*   **Program.program_code**: "AETHER-S", "TITAN-X", "VULCAN-GT"
*   **Program.segment**: "Premium EV Sedan", "Full-Size Family EV SUV", "High-Performance EV Sports Coupe"
*   **Program.market_focus**: "Global Metro", "North America", "Europe / Middle East"
*   **Trim.trim_name**: "Base", "Long Range", "Performance"
*   **Trim.motor_layout**: "RWD", "AWD", "Dual-Motor AWD"
*   **Vehicle.status**: "COMPLETED" (from sample data, may have other values in reality)
*   **Part.name**: "75kWh Lithium-Iron Battery Pack", "95kWh Nickel-Manganese Battery Pack", "120kWh Solid State Battery Pack"
*   **Part.part_number**: "PN-BATT-75A", "PN-BATT-95B", "PN-BATT-120C"
*   **Part.category**: "Battery"
*   **Supplier.name**: "Volt Storage Corp", "Ionic Technologies GmbH", "Rotary Drive Motors", "Inductance Power Corp", "CellX Innovations"
*   **Supplier.supplier_code**: "SUPP-VOLT", "SUPP-IONIC", "SUPP-ROTARY", "SUPP-INDUCT", "SUPP-CELLX"
*   **Supplier.country**: "USA", "Germany", "South Korea"
*   **Plant.name**: "Detroit Smart Assembly Center", "Munich Gigafactory"
*   **Plant.city**: "Detroit", "Munich"
*   **Plant.country**: "USA", "Germany"
*   **Dealership.name**: "Apex EV Chicago", "Pacifica Motors San Jose", "Metropolitan Auto NY"
*   **Dealership.city**: "Chicago", "San Jose", "New York"
*   **Dealership.region**: "Midwest", "West Coast", "Northeast"
*   **Customer.country**: "USA", "France", "Germany"
*   **Customer.lifecycle_stage**: "LEAD"
*   **WarrantyClaim.defect_code**: "P1A10" (from sample data, may have other values in reality)
*   **WorkOrder.service_type**: "DIAGNOSTIC_REPAIR"
*   **WorkOrder.complaint**: "Instrument panel thermal warning active. Vehicle limp-mode. Code logged: P0A7F."
*   **FinanceContract.status**: "ACTIVE"
*   **TelemetryRecord.charging_status**: "CHARGING"
*   **ManufacturingTrace.rule_triggered**: "MANUFACTURING_FASTENER_TORQUE_DEVIATION"
*   **ManufacturingTrace.audit_decision**: "AUDIT_REJECTED_RECALL_MAPPED", "AUDIT_ADJUSTED_PADDING", "AUDIT_REJECTED_LAUNDERING_FRAUD" (from `warranty_claim_audits` which correlates)

**Common Mistakes to Avoid**

1.  **Aggregations Inside `GRAPH_TABLE`**: Do not place aggregate functions like `COUNT()`, `SUM()`, `AVG()` directly within the `GRAPH_TABLE`'s `RETURN` clause. These operations should always be performed in the outer SQL `SELECT` statement after `GRAPH_TABLE` has produced the underlying rows.
2.  **Incorrect Edge Direction**: Carefully observe the directionality of edges in the graph schema (indicated by `->` or `<-`). Forgetting or reversing an edge direction will result in no paths found and an empty result set. For example, `(v:Vehicle)-[:RECORDS_TELEMETRY]->(t:TelemetryRecord)` is correct; `(v:Vehicle)<-[:RECORDS_TELEMETRY]-(t:TelemetryRecord)` is incorrect for finding telemetry *for* a vehicle.
3.  **Missing or Vague Property Filters**: When a natural language question specifies conditions, translate these into precise `WHERE` clauses on the relevant node or edge properties. Failing to include specific filters (e.g., `WHERE v.production_date > '2024-01-01'`) or using vague conditions will lead to overly broad or incorrect results.
4.  **Case-Sensitive String Comparisons**: Be aware that string comparisons in GQL are typically case-sensitive. If a user asks for "Aether Sedan" and the data stores "Aether Sedan", it will match. If the data stores "aether sedan" (all lowercase), the direct match will fail. Use `LOWER()` function on both the property and the literal value to achieve case-insensitive matching if needed.
5.  **Confusing Node and Edge Aliases**: Ensure that node and edge aliases used in the `RETURN` clause accurately map to the aliases defined in the `MATCH` clause to avoid syntax errors or misattributed properties.

***
## Golden Query Examples

### Q1 [SIMPLE : 1-hop]
**Question:** What are the names and battery capacities of all vehicle trims within the 'Electric Dream' program?

**Why GQL:** GQL concisely expresses the direct relationship between a Program and its associated Trims.

```sql
SELECT
    t.program_name,
    t.trim_name,
    t.battery_capacity_kwh
FROM
    GRAPH_TABLE(`genial-union-475913-i7.automotive_dataset.automotive_graph`
    MATCH
        (p:Program {name: 'Electric Dream'}) -[HAS_TRIM]-> (trim:Trim)
    RETURN
        p.name AS program_name,
        trim.trim_name,
        trim.battery_capacity_kwh
    ) AS t
```

### Q2 [MEDIUM : 2-hop]
**Question:** For the 'Sport EV' trim, what are the names of suppliers for parts categorized as 'Battery Pack'?

**Why GQL:** GQL clearly paths from a specific trim to its parts and then to the suppliers of those parts.

```sql
SELECT
    t.supplier_name
FROM
    GRAPH_TABLE(`genial-union-475913-i7.automotive_dataset.automotive_graph`
    MATCH
        (trim:Trim {trim_name: 'Sport EV'}) -[USES_PART]-> (part:Part {category: 'Battery Pack'}) -[SUPPLIED_BY]-> (supplier:Supplier)
    RETURN
        supplier.name AS supplier_name
    ) AS t
```

### Q3 [MEDIUM : 2-hop]
**Question:** How many warranty claims are associated with vehicles that were once stocked by the 'AutoNation' dealership?

**Why GQL:** GQL simplifies connecting dealerships to vehicles they stocked and then to their warranty claims for direct counting.

```sql
SELECT
    COUNT(t.claim_id) AS total_warranty_claims
FROM
    GRAPH_TABLE(`genial-union-475913-i7.automotive_dataset.automotive_graph`
    MATCH
        (d:Dealership {name: 'AutoNation'}) -[STOCKS]-> (v:Vehicle) -[HAS_CLAIM]-> (wc:WarrantyClaim)
    RETURN
        wc.claim_id AS claim_id
    ) AS t
```

### Q4 [COMPLEX : 3-hop]
**Question:** Which customers, who also have an active finance contract, own vehicles that have recorded battery cell temperatures exceeding 60 degrees Celsius?

**Why GQL:** GQL efficiently combines two distinct yet related paths: customer ownership to vehicle telemetry and customer finance contracts to the same vehicle.

```sql
SELECT DISTINCT
    t.customer_name,
    t.customer_email
FROM
    GRAPH_TABLE(`genial-union-475913-i7.automotive_dataset.automotive_graph`
    MATCH
        (cust:Customer) -[OWNS]-> (veh:Vehicle),
        (veh) -[RECORDS_TELEMETRY]-> (tele:TelemetryRecord)
    WHERE
        tele.cell_temp > 60
    WITH
        cust, veh
    MATCH
        (cust) -[HAS_FINANCE_CONTRACT]-> (fc:FinanceContract {status: 'Active'}) -[FOR_VEHICLE]-> (veh)
    RETURN
        cust.name AS customer_name,
        cust.email AS customer_email
    ) AS t
```

### Q5 [COMPLEX : 4-hop]
**Question:** Which vehicle programs have a high proportion (over 10%) of their vehicles experiencing torque-related manufacturing defect warranty claims, and what are the names of the top 3 suppliers for those defects?

**Why GQL:** GQL simplifies the initial traversal to identify defect vehicles and their manufacturing traces, allowing standard SQL to handle complex aggregations, filtering, and ranking of suppliers.

```sql
WITH ProgramVehicleDetails AS (
    SELECT
        program_id,
        program_name,
        vehicle_vin,
        has_torque_defect_claim,
        defect_supplier_code,
        defect_part_number
    FROM
        GRAPH_TABLE(`genial-union-475913-i7.automotive_dataset.automotive_graph`
        MATCH
            (prog:Program) -[HAS_TRIM]-> (trim:Trim) -[IS_MODEL_OF]-> (veh:Vehicle)
        OPTIONAL MATCH
            (veh) -[HAS_CLAIM]-> (claim:WarrantyClaim) -[HAS_MANUFACTURING_TRACE]-> (mftrace:ManufacturingTrace)
        WHERE mftrace.rule_triggered = 'TorqueAnomaly'
        RETURN
            prog.program_id AS program_id,
            prog.name AS program_name,
            veh.vin AS vehicle_vin,
            CASE WHEN mftrace.claim_id IS NOT NULL THEN 1 ELSE 0 END AS has_torque_defect_claim,
            mftrace.supplier_code AS defect_supplier_code,
            mftrace.part_number AS defect_part_number
        )
),
ProgramSummary AS (
    SELECT
        program_id,
        program_name,
        COUNT(DISTINCT vehicle_vin) AS total_vehicles,
        COUNT(DISTINCT CASE WHEN has_torque_defect_claim = 1 THEN vehicle_vin END) AS defect_vehicles
    FROM ProgramVehicleDetails
    GROUP BY program_id, program_name
    HAVING COUNT(DISTINCT CASE WHEN has_torque_defect_claim = 1 THEN vehicle_vin END) * 1.0 / COUNT(DISTINCT vehicle_vin) > 0.10
),
TopDefectSuppliers AS (
    SELECT
        pvd.program_id,
        pvd.program_name,
        s.name AS supplier_name,
        COUNT(pvd.defect_supplier_code) AS supplier_defect_count,
        ROW_NUMBER() OVER (PARTITION BY pvd.program_id ORDER BY COUNT(pvd.defect_supplier_code) DESC) as rn
    FROM ProgramVehicleDetails pvd
    INNER JOIN ProgramSummary ps ON pvd.program_id = ps.program_id
    LEFT JOIN
        GRAPH_TABLE(`genial-union-475913-i7.automotive_dataset.automotive_graph`
        MATCH (s:Supplier)
        RETURN s.supplier_code AS supplier_code, s.name AS name
        ) AS s ON pvd.defect_supplier_code = s.supplier_code
    WHERE pvd.has_torque_defect_claim = 1 AND pvd.defect_supplier_code IS NOT NULL
    GROUP BY pvd.program_id, pvd.program_name, s.name
)
SELECT
    ps.program_name,
    ps.total_vehicles,
    ps.defect_vehicles,
    t.supplier_name AS top_supplier_name,
    t.supplier_defect_count AS top_supplier_defect_count
FROM ProgramSummary ps
LEFT JOIN TopDefectSuppliers t ON ps.program_id = t.program_id
WHERE t.rn <= 3 OR t.rn IS NULL
ORDER BY ps.program_name, t.supplier_defect_count DESC
```

