Local dry run passed against 7e923d5. See Actions > AC3165 for live build status. Check AC3165-BUILD and AC3165-VERSION on ac3165. Physical Wi-Fi tests remain manual.
Run 1 correctly blocked publish on CLI version mismatch. Match the CLI assertion to the generated version and run desktop tests on nekodrop-desktop.
Run 2 exposed missing MTA worker in the single-package build. Build all release workers alongside desktop before self-tests.
