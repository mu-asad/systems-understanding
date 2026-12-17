# Repository discovery by stack

Use only sections supported by the repository. For each finding, pair a declaration with the code or configuration that makes it active. Record unresolved environment choices.

## Java and Spring

Compare build modules and runnable targets with application entry points. Follow component scans, profile conditions, bean registration and imported configuration. Identify which modules register controllers, listeners or scheduled work and which only supply shared types.

## Python

Compare package entry points, application factories, router inclusion and worker registrations. Confirm which modules a launch command imports. Check whether configuration changes the set of registered tasks or routes.

## TypeScript and JavaScript

Follow workspace scripts and package exports to the actual application entry. Trace mounted routers, lazy-loaded pages and generated clients. Check runtime endpoint configuration and proxy rewrites independently of compile-time types.

## Builds and deployment

For GitHub Actions, follow reusable workflows, matrix inputs, branch conditions and artifact outputs. Match image references and launch arguments to deployment templates and environment overrides. Keep a build or deployment definition separate from proof of execution.

## Storage and reporting

For Liquibase, resolve the active root changelog, include order, contexts and labels. Match changed tables to ORM mappings, SQL writers and reader queries. A migration in the tree can be inactive.

For analytical models, match ETL outputs to imported tables, joins, row grain and refresh schedules. Follow Power Query steps and DAX measure dependencies when available. Identify any report filters or missing definitions that limit the trace.
