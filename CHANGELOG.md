# Changelog

## v5.0.0 - ?

- Fix compatibility with versions of inmanta-core that no longer support V1 modules.
- Require pytest-inmanta 5.
- Drop support for V1 modules, and for orchestrators older than iso7.
- Use `inmanta.util.to_json` when inmanta-core has it, inmanta-core 21 deprecates its other json encoders.

### Updating

- Convert a V1 module to a V2 module with `inmanta module v1tov2` before testing it with this version, or keep using `pytest-inmanta-lsm<5` for it.
- Follow the upgrade notes of pytest-inmanta 5.0.0: it removes the `--install-mode`, `--module-repo` and `--use-module-in-place` options.

## v4.4.0 - 2026-12-07

- Describe where the documentation of this repo goes in the product documentation.
- Add `module_versions` to `RemoteOrchestrator.sync_project` and `export_service_entities`, to install released modules from the package index.
- Add `RemoteOrchestrator.trigger_full_compile` and `update_service_catalog`, to run a full compile of the synced project, optionally after a catalog update.
- Add `--lsm-dump-dir` option, to save the support archives of `--lsm-dump-on-failure` in a given directory instead of the temporary directory of the host, e.g. a CI workspace from which they are collected as build artifacts.

## v4.3.2 - 2026-11-24

- Support services whose binding defines a `relation_to_owner` without `owner` in `LsmProject.post_partial_compile_validation`: lsm adds the resources of such a service to the `owned_resources` of the plain entity at the end of that relation, which emits a resource set that several services can share.  `LsmProject.get_owner` doesn't treat that relation as an ownership relation anymore, and the name of the resource set is resolved with the new `LsmProject.resource_set_resolver` attribute.  The new `LsmProject.get_resource_set` method returns the resource set a service contributes to.
- Fill in the `service_identity_attribute_value` of the service instances created with `LsmProject.create_service`, as the server does.
- Parse service entities exported to the mocked catalog as the server does, which avoids pydantic serializer warnings.
- Speed up compiler reuse (`--lsm-reuse-compiler`) by sharing typed programs across tests and excluding them from garbage collection.  The number of programs kept is set with the new `--lsm-reuse-compiler-cache-size` option.
- Fix compiler reuse leaving a stale `main.cf` and stale plugin and resource registries when it reuses a program after a compile of another model.

## v4.3.1 - 2026-08-26

- Report the resources which don't comply with their desired state when a service instance or an order goes into a bad state or times out: such a resource doesn't fail, it reports a diff, which the diagnosis of the service instance doesn't cover, but which can be what made the instance transfer to a failure state.  The new `RemoteOrder.diagnose_non_compliance` method returns that report for every failing item of an order, and the new `RemoteServiceInstance.resources`, `RemoteServiceInstance.diagnose_non_compliance` and `RemoteServiceInstance.format_failure` methods expose it for a single service instance.
- Identify the failing service instances by the value of their service identity, next to their id, in the failure report of an order and in the logs about a single service instance.
- Report the order items which are not done yet, and the state of the service instance each of them is about, when an order times out: those hanging services are the ones the order was waiting for, and no failure is reported about them.  The summary is logged, and is part of the message of the `OrderStateTimeoutError`, whose new `pending` attribute exposes it as structured data.  The new `RemoteOrder.diagnose_pending` and `RemoteOrder.log_pending` methods allow to trigger the same reporting on demand, for orders which take a long time.
- Fix the report about the pending items of an order breaking on an orchestrator which reports the state of an order item as a plain string instead of an enum value (iso8).  A failure to build that report doesn't shadow the timeout it is about anymore.
- Honor a timeout which is shorter than the interval between two polls in `RemoteOrder.wait_for_state`: we used to sleep a full interval before looking at the timeout again, and to report an order which completed in the meantime as successful.


## v4.3.0 - 2026-08-06

- Extend `LsmProject.post_partial_compile_validation` to support services which are owned by another service: such services don't have a resource set of their own, they are now validated against the resource set of the root of their ownership tree.  `LsmProject.get_owner`, `LsmProject.get_owner_root` and `LsmProject.exporting_resource_sets` are exposed to allow custom validation logic to resolve the same ownership relations.
- Support partial compiles which pull in services outside of the ownership tree of the service they are triggered for in `LsmProject.post_partial_compile_validation`.  The resource sets of those services are tolerated by default, and their resources are matched against the owned resource patterns.  The new `additional_services` argument allows to be exact instead: when a sequence of service ids is provided, even an empty one, the emitted resource sets must be exactly the ones of the validated service and of these additional services.
- Fix `LsmProject.update_service` using the default version of the service entity instead of the version of the instance being updated, which made it impossible to update an instance whose `service_entity_version` is not the default one.
- Add `RemoteOrder` (and its async variant `remote_order_async.RemoteOrder`) to create, update and delete service instances through the orchestrator order API.
- Report the diagnosis of every failing service instance when an order goes into a bad state or times out.  The new `RemoteOrder.log_failures` and `RemoteOrder.diagnose_failures` methods allow to trigger the same reporting on demand, for orders whose failures are handled by the caller.
- Fix compiler reuse (`--lsm-reuse-compiler`) breaking dataclass entities in tests that compile more than one model text: the pairing between a dsl dataclass entity and its python counterpart is restored before every reused compile, and two model texts that only differ in their surrounding newlines (as produced by `LsmProject.post_partial_compile_validation`) now share a single cached program.
- Add opt-in compiler reuse for the `lsm_project` fixture (`--lsm-reuse-compiler` / `INMANTA_LSM_REUSE_COMPILER` / `lsm_reuse_compiler` fixture): parse and type-check the model only once and reuse the typed program for every subsequent compile of that same model, significantly speeding up model tests that perform many compiles. While active, it also disables the redundant on-disk parser cache, removing the cost of writing every module's `.cfc` during the cold compile.


## v4.2.0 - 2026-04-29

- Bump minimal required python version to 3.12
- Add `max_concurrency` parameter to `execute_scenarios` and `sync_execute_scenarios` to cap the number of scenarios running in parallel.
- Make sure `RemoteOrchestrator.run_command` doesn't fallback to the access user `HOME` when the `cwd` folder doesn't exist.

## v4.1.0 - 2026-02-12

- Extend LsmProject and RemoteServiceInstance to support service creation in alternative initial state. (inmanta-lsm>=5.2.0)
- Dropped the pkg_resources package
- Fix bug related to requests CA
- Added support to retrieve statistics for the orchestrator container spinned up by pytest-inmanta-lsm
- Extend LsmProject.lsm_services_list supported parameter: handle include_deleted

## v4.0.0 - 2025-11-19

- Fix bug in `wait_until_deployment_finishes` method. It will now correctly wait for the version to be scheduled.
- Fetch postgres version from the compatibility.json file in the containers. This only works for orchestrator versions released in or after November 2025. For older versions, use `--lsm-ctr-db-version` or the associated environment variable.

## v3.14.0 - 2025-08-26

- Allow to configure `PIP_CONSTRAINT` environment variable on the remote host during project install, using the `--pip-constraint` pytest option.
- Fix format of inmanta config saved in the project synced to remote orchestrator.
- Improve export_service_entities functionality in LsmProject and RemoteOrchestrator to mimic the lsm extension better.

## v3.13.0 - 2025-06-19

- Addressed memory leak caused by LsmProject monkeypatching.
- Add more explicit LsmProject.exporting_compile and LsmProject.validating_compile methods.
- Fix usage of pytest-inmanta-lsm with an orchestrator that has authentication enabled.
- Fix usage of sync_execute_scenarios with async functions which return a non-None value.

## v3.12.0 - 2025-04-09

- Automatically resolve postgres container version required by product container image.
- Added support for multi-version lsm on the mock.
- Fixed wait_until_deployment_finishes for iso8

## v3.11.0 - 2024-12-13

- Fix rsync for iso8 project, add .env-py* to excluded paths.
- Explicitly reject multi-version lsm requests in mock, waiting for proper support.

## v3.10.0 - 2024-11-26

- Make sure protected environments can never be cleaned up by pytest-inmanta-lsm fixtures.
- Fix bug in script that determines the disk layout version.

## v3.9.0 - 2024-10-29

- Add support for iso 8 new on-disk layout.
- Extends the mocking mechanism to support the LSM Transfer Optimization feature
- Allow iso 7-dev containers to be deployed with latest docker-compose file.
- Add init process and healthcheck to orchestrator containers started by pytest-inmanta-lsm
- Allow `docker-compose` and `docker compose` commands
- Make sure that auto-started containerized orchestrator can always be stopped with `docker compose down -v`

## v3.8.0 - 2024-08-20

- Add support for loading license/entitlement file from http url.

## v3.7.0 - 2024-08-12

- Add support for ng containers.
- Renamed `lsm::VersionedServiceEntityBinding` to `lsm::ServiceBinding`

## v3.6.0 - 2024-07-24

- Add support for `lsm::VersionedServiceEntityBinding`

## v3.5.0 - 2024-07-06

- Make sure that the orchestrators started by pytest-inmanta-lsm log their output to `/var/log/inmanta/server.log` instead of stdout for rc containers.
- Allow to pick a service id when using `LsmProject.create_service` instead of getting a random one.

## v3.4.0 - 2024-05-10

- Add support to `LsmProject.compile` to have multiple instances selected
- Add `LoadGenerator` helper to generate some load on the remote orchestrator
- Add `--lsm-dump-on-failure` option, allowing to generate a support archive of the orchestrator when a test fails, and save it in the host /tmp directory. (#409)
- Make sure that the orchestrators started by pytest-inmanta-lsm log their output to `/var/log/inmanta/server.log` instead of stdout.
- Fix race condition in `RemoteServiceInstance.wait_for_state` that would make it return a `ServiceInstance` for the latest version rather than the one we asked the method to wait for.

## v3.3.0 - 2024-04-15

- Better logs when `docker-compose` in not installed
- Add async `RemoteServiceInstance` class, for async service testing.
- Add `export_service_entities` helper to `LsmProject` class.  Allowing to test the definition of a service.  (#352)
- Allow to easily reuse model used in `export_service_entities` for all later compiles.
- Validate that any service added to the `LsmProject` object using `add_service` method is part of one of the exported services. (#354)
- Add `LsmProject` helpers to facilitate partial compile testing (#380)
- Add `LsmProject` helpers to facilitate service creation and update:
    - Fill in default attribute values.
    - Determine initial state automatically.
    - Follow the first "auto" state transfers, running the corresponding compiles, and applying the corresponding attribute operations.
- Extend `LsmProject` mocking capability to allow partial compile selection testing.
- Add `--lsm-rsh` and `--lsm-rh` to support remote access to a local container without ssh.
- Add `remote_orchestrator_access` fixture, which sets up a remote orchestrator object allowing us to interact with the remote environment, but doesn't do any cleanup on its own.

## v3.2.0 - 2024-02-20

- Update default tags of ISO and postgres containers

## v3.1.0 - 2023-11-29

- Ignore `__pycache__` dirs when rsyncing the project to the remote orchestrator
- Fix issue where the output of pip is not displayed in the log when the pip command fails.
- Add information to the README on how to configure a Python package repository for V2 modules.
- Cleanup the settings overview in the README to prevent confusion regarding the name of the environment variable associated with a config option.
- Assert that all api calls toward the orchestrator which are expected to succeed actually succeeded.
- Fix project installation for container environment outside of our lab.
- Fix environment's project update.
- Use devtools to improve Diagnosis logging.
- Improve support for iso7

## v3.0.0 - 2023-05-17

- Fix bug about subprocesses started in the docker container that used the local venv of the composer venv and not the global venv.
- Update caching mechanism, don't keep project venv in between test session.
- Halt environment after the full test suite, resume it before each test run. (the environment can be left running using `--lsm-no-halt` option)
- Don't sync local project's cfcache to the remote orchestrator
- Sync all (v2) modules installed in editable mode in the local project. (#299)
- Remove deprecated options (#212)

## v1.12.0 - 2023-04-03

- Add option to specify project and environment names
- Extend LsmProject to mock ServiceEntityBindingV2

## v1.11.0 - 2023-02-20

- Make it possible to look back further into the history when reporting on failure

## v1.10.1 - 2023-01-30

- Fix lsm mocked tests support for iso4.

## v1.10.0 - 2023-01-27

- Add documentation regarding the structure of the test suite.
- Install dev version of v2 module dependencies on remote orchestrator when install mode allows for it
- Import helpers for lsm mocked tests.

## v1.9.1 - 2022-09-16

- Correctly reset pip environment variables after v2 modules installation on remote orchestrator


## v1.9.0 - 2022-09-07

- Added `--lsm-partial-compile` option to enable partial compiles on the remote orchestrator (for supported versions)
- Added support for testing v2 modules: the module being tested, as well as v2 modules in the libs dir are synced to the
    remote orchestrator and installed in editable mode. Dependencies are installed from package sources configured through
    the `INMANTA_MODULE_REPO` environment variable or the `--module-repo` option.
- Fix legacy option usage for `lsm_noclean` and `lsm_ssl` (introduced in 1.6.0).
- Sync all module sources to the remote orchestrator rather than only one

## v1.8.0 - 2022-07-14

- Only use sudo over ssh when required.
- Capture stdout and stderr of remotely executed commands by passing the `--pipe` option to systemd-run.

## v1.7.0 - 2022-06-08

- Improve logging for containerized orchestrator setup.
- Use the diagnose endpoint to generate the validation/deployment failure reports.

## v1.6.1 - 2022-05-18

- Rework orchestrator in container deployment

## v1.6.0 - 2022-05-16

- Add timeout parameter to managed service
- Add support for local container orchestrator deployment

## v1.5.0 - 2022-04-29

- Add support for iso5 container environment (#192)
- Add support for SSL and authentication (#186)
- Report skipped and deploying resources when reaching a bad lifecycle state (#199)
- Fix the iso4 jenkins job by adding a constraint on the lsm module's version
- Add the possibility to add other constraints through the INMANTA_LSM_MODULE_CONSTRAINTS environment variable

## v1.4.1 - 2022-02-10

- Run project installation with server's environment variables

## v1.4.0 - 2022-02-07

- Compatibility with `inmanta-service-orchestrator>=5`

## v1.3.0 - 2021-09-23

- Modify shell commands to be more sudo friendly.

## v1.2.1 - 2021-08-18

- Fixed `inmanta_plugins` loading issue

## v1.2.0 - 2021-06-21

- Ensuring that files removed from the project (and modules), are removed on the orchestrator as well.
- Added option to select another port for ssh. (#109)

## v1.1.0 - 2020-12-16

- Ensure that wait_for_state always fails when a passing through a bad state, even if this is very short

## v1.0.0 - 2020-11-18

- Use inmanta-dev-dependencies package

## v0.1.0 - 2020-11-10

- Added update method to the remote orchestrator.
- Added logging for deployment failure (#35) and more explanations on failures overall.
- Add support to override the environment settings that are set after a clean
- Expose the noclean boolean in the object returned by remote_orchestrator fixtures for other fixtures to hook into
- Fix issue #42 where the fixture fails if a compile is in progress
- Added support for transient state (by actually waiting for multiple states) (#57)

# V 0.0.2 - 20-09-18

- Fixed bug where `--lsm_noclean` defaults to True (#3)
- Various dependency improvements (#4, #18)

# V 0.0.1

- Initial import
