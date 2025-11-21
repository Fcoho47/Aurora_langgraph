# Required local assets (not committed)

This folder expects the following files to be present **locally** when you run the graph. They are not included in the repository:

- `NominaSolarity.csv`: HR roster data in CSV.
- `db-structure.sql`: Partial database schema for the Solarity DB.
- `db-view.sql`: Database views/procedures for operational queries.
- `alternativas.json`: Routing options the graph uses to decide which node to call.
- `permisos_alternativas.json`: Options for permission acceptance routing.

Place them here before running the app. Sensitive or proprietary data should remain outside the public repo.
