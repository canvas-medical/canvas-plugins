# CHANGELOG


## v1.40.0 (2026-12-31)

### Bug Fixes

- **plugin-runner**: Free the replaced plugin version after a reload or unload
  ([#2098](https://github.com/canvas-medical/canvas-plugins/pull/2098),
  [`8a2638f`](https://github.com/canvas-medical/canvas-plugins/commit/8a2638f104d78e21803081b97a0361d53b9790ed))

Co-authored-by: Claude Opus 5.6 <noreply@anthropic.com>

### Features

- **data**: Add Staff.has_permission
  ([#2105](https://github.com/canvas-medical/canvas-plugins/pull/2105),
  [`5a15124`](https://github.com/canvas-medical/canvas-plugins/commit/5a15124eef3c36ed77cf36f6a347b83beeead052))


## v1.39.0 (2026-12-30)

### Features

- Add the ShareReceiptToPortal effect and PATIENT_RECEIPT_CREATED event
  ([#2089](https://github.com/canvas-medical/canvas-plugins/pull/2089),
  [`a8efa8c`](https://github.com/canvas-medical/canvas-plugins/commit/a8efa8c0a5168508f09db81c15a581616188eeb6))


## v1.38.0 (2026-12-29)

### Features

- Add an effect to refund a card payment, and card refund events
  ([#2081](https://github.com/canvas-medical/canvas-plugins/pull/2081),
  [`43efc5a`](https://github.com/canvas-medical/canvas-plugins/commit/43efc5a57cb9cf6e8cff4d9dd3bfa495d506076f))

- **cli**: Accept a studio block and a parent lineage in CANVAS_MANIFEST.json
  ([#2085](https://github.com/canvas-medical/canvas-plugins/pull/2085),
  [`2edb135`](https://github.com/canvas-medical/canvas-plugins/commit/2edb1356e1368ec527e2ab22f59924e772c14304))

Co-authored-by: Claude Opus 5.5 <noreply@anthropic.com>

- **data**: Add card refunds and a charge's card brand and last four to the data module
  ([#2080](https://github.com/canvas-medical/canvas-plugins/pull/2080),
  [`6db761f`](https://github.com/canvas-medical/canvas-plugins/commit/6db761f63ad0999826b5aab3be5ede4de55e18a8))


## v1.37.0 (2026-12-18)

### Bug Fixes

- Let FakeGateway follow a tool loop's model into a tool's own call
  ([#2084](https://github.com/canvas-medical/canvas-plugins/pull/2084),
  [`8acde19`](https://github.com/canvas-medical/canvas-plugins/commit/8acde199520f00b76937fa0eb44858fc4f576ea9))

### Features

- Add care team member effects (KOALA-8755)
  ([#2050](https://github.com/canvas-medical/canvas-plugins/pull/2050),
  [`ef04fbd`](https://github.com/canvas-medical/canvas-plugins/commit/ef04fbde87032b8139d17f0d2ee1f683b9e104aa))

Co-authored-by: Claude Opus 5.5 <noreply@anthropic.com>

- **cli**: Deploy several plugins at one ref, and store config values without deploying (KOALA-9159)
  ([#2079](https://github.com/canvas-medical/canvas-plugins/pull/2079),
  [`5cb0c31`](https://github.com/canvas-medical/canvas-plugins/commit/5cb0c3136dea17286069b8bbc1960f27ec758ed5))

Co-authored-by: Claude Opus 5.5 <noreply@anthropic.com>

### Testing

- **cli**: Move the credentials.ini end-date test to January 2, 2027
  ([#2087](https://github.com/canvas-medical/canvas-plugins/pull/2087),
  [`c97946e`](https://github.com/canvas-medical/canvas-plugins/commit/c97946e2fb02819f865cd9046a0d315f6bfa3179))

Co-authored-by: Claude Opus 5.5 <noreply@anthropic.com>


## v1.36.1 (2026-12-14)

### Bug Fixes

- Print the full commit SHA in the canvas deploy --push-only --ref hint
  ([#2005](https://github.com/canvas-medical/canvas-plugins/pull/2005),
  [`df82257`](https://github.com/canvas-medical/canvas-plugins/commit/df82257ff3a739946fa6631fa87850fc8a12a1b9))

Co-authored-by: Claude Opus 5.5 <noreply@anthropic.com>

- **cli**: Write the snapshot alternates file with LF newlines on Windows
  ([#2083](https://github.com/canvas-medical/canvas-plugins/pull/2083),
  [`6bd69e0`](https://github.com/canvas-medical/canvas-plugins/commit/6bd69e04fcac4716b2f070bb12c46199169cec54))


## v1.36.0 (2026-12-11)

### Features

- Let Note.update() change the note type of a new, checked-in, unlocked, restored or pushed note
  ([#2078](https://github.com/canvas-medical/canvas-plugins/pull/2078),
  [`9becfd4`](https://github.com/canvas-medical/canvas-plugins/commit/9becfd49fed7645e36fca342d26b3bb3ad580333))

Co-authored-by: Claude Opus 5.5 <noreply@anthropic.com>


## v1.35.0 (2026-12-10)

### Documentation

- Deprecate DiagnoseCommand in favor of AssessCommand (KOALA-7500)
  ([#2073](https://github.com/canvas-medical/canvas-plugins/pull/2073),
  [`2d93de9`](https://github.com/canvas-medical/canvas-plugins/commit/2d93de93596a35e86979d94ac526136edcca8c9d))

### Features

- **data**: Expose source on Questionnaire (KOALA-9070)
  ([#2076](https://github.com/canvas-medical/canvas-plugins/pull/2076),
  [`9ecd7e9`](https://github.com/canvas-medical/canvas-plugins/commit/9ecd7e96fdda9d39cb8592627658c54a69e6a2b0))


## v1.34.0 (2026-12-09)

### Bug Fixes

- Let the database pool drain after a burst instead of holding its peak for psycopg_pool's 600
  seconds ([#2077](https://github.com/canvas-medical/canvas-plugins/pull/2077),
  [`e4388b6`](https://github.com/canvas-medical/canvas-plugins/commit/e4388b61eda1477e3630afe941ff9db4b7337155))

- **cli**: Choose between publishers sharing a plugin name with --instance (KOALA-8647)
  ([#2035](https://github.com/canvas-medical/canvas-plugins/pull/2035),
  [`aa59939`](https://github.com/canvas-medical/canvas-plugins/commit/aa59939e9e066e456adb5c5b58be2a348aa230d7))

Co-authored-by: Claude Opus 5.5 <noreply@anthropic.com>

### Features

- **cli**: Declare an agent's token pricing with token_based_pricing and token_markup_bps
  ([#2066](https://github.com/canvas-medical/canvas-plugins/pull/2066),
  [`735135a`](https://github.com/canvas-medical/canvas-plugins/commit/735135a6ebd6845c62562a3601a345cccbef7703))


## v1.33.0 (2026-12-07)

### Continuous Integration

- Install the built distribution with uv tool instead of pipx
  ([#2069](https://github.com/canvas-medical/canvas-plugins/pull/2069),
  [`be774e4`](https://github.com/canvas-medical/canvas-plugins/commit/be774e48cda17373bb66f8cf8dff0c8957b3f9f8))

### Features

- Let UpdateDiagnosisCommand send the Assess fields and read back what it assessed (KOALA-8903)
  ([#2063](https://github.com/canvas-medical/canvas-plugins/pull/2063),
  [`0e46ec2`](https://github.com/canvas-medical/canvas-plugins/commit/0e46ec298bca7eb09790de539f6c91bf46d999c1))


## v1.32.0 (2026-12-07)

### Features

- Confine the plugin runner's network to an egress allowlist
  ([#2028](https://github.com/canvas-medical/canvas-plugins/pull/2028),
  [`9afff42`](https://github.com/canvas-medical/canvas-plugins/commit/9afff42ba3f579e30a8be0322cfc544c774ae82b))

Co-authored-by: canvas-sisyphus[bot] <281418598+canvas-sisyphus[bot]@users.noreply.github.com>

- Report which plugins handle each event type and deliver an event to named plugins
  ([#2061](https://github.com/canvas-medical/canvas-plugins/pull/2061),
  [`13cc294`](https://github.com/canvas-medical/canvas-plugins/commit/13cc2947dfe8d13e324bd38472b476a9e5f92d9b))

- **data**: Expose plugin_name on Questionnaire (KOALA-7767)
  ([#2062](https://github.com/canvas-medical/canvas-plugins/pull/2062),
  [`242c0f1`](https://github.com/canvas-medical/canvas-plugins/commit/242c0f1f60a49e1c3f9fa4ebb642c5f619e36aa3))


## v1.31.1 (2026-12-04)

### Bug Fixes

- Refuse rescheduling a cancelled or no-show appointment (KOALA-7271)
  ([#2058](https://github.com/canvas-medical/canvas-plugins/pull/2058),
  [`9369c26`](https://github.com/canvas-medical/canvas-plugins/commit/9369c2689b42536ff5dc0283c4af38bb40af495a))


## v1.31.0 (2026-12-04)

### Features

- Add effects that text and email a patient through Canvas
  ([#2051](https://github.com/canvas-medical/canvas-plugins/pull/2051),
  [`7c10a54`](https://github.com/canvas-medical/canvas-plugins/commit/7c10a54c1b013ed5d353c74d45f0ac0f585bc8af))


## v1.30.0 (2026-12-04)

### Features

- Support Python 3.15 ([#1996](https://github.com/canvas-medical/canvas-plugins/pull/1996),
  [`fe247c9`](https://github.com/canvas-medical/canvas-plugins/commit/fe247c908b5a664852895c9fe7f13eb4c5246e61))

Co-authored-by: José Magalhães <jose.magalhaes@canvasmedical.com>


## v1.29.1 (2026-12-03)

### Bug Fixes

- Keep the patient's questions and the diagnosis each problem was given when structuring a visit
  ([#2055](https://github.com/canvas-medical/canvas-plugins/pull/2055),
  [`ffba9b3`](https://github.com/canvas-medical/canvas-plugins/commit/ffba9b33952b8875aeacf23403399fe26f0d4aaf))

### Continuous Integration

- Require a linked Jira ticket on pull requests
  ([#2059](https://github.com/canvas-medical/canvas-plugins/pull/2059),
  [`b3dae55`](https://github.com/canvas-medical/canvas-plugins/commit/b3dae55d3a1388806418d3ee291fca44b87f6cfc))

Co-authored-by: Claude Opus 5.5 <noreply@anthropic.com>


## v1.29.0 (2026-12-02)

### Features

- **data**: Remove body_site_id from LabOrderSpecimen (KOALA-8744)
  ([#2049](https://github.com/canvas-medical/canvas-plugins/pull/2049),
  [`8271714`](https://github.com/canvas-medical/canvas-plugins/commit/827171403ca53d1043e06bf9fd4d2cc402e27f3d))


## v1.28.0 (2026-12-02)

### Features

- **agents**: Search_note_text finds a patient's notes by their free text
  ([#1983](https://github.com/canvas-medical/canvas-plugins/pull/1983),
  [`aa66111`](https://github.com/canvas-medical/canvas-plugins/commit/aa661116e3f05838fc41f4e7a2b9454d59fa38d6))

Co-authored-by: canvas-sisyphus[bot] <281418598+canvas-sisyphus[bot]@users.noreply.github.com>

Co-authored-by: aaryanxshah <130312042+aaryanxshah@users.noreply.github.com>

Co-authored-by: Aaryan Shah <toaaryanshah@gmail.com>

- **data**: Remove deprecated interview template, send event, visual finding and suspect HCC models
  (KOALA-8641) ([#2038](https://github.com/canvas-medical/canvas-plugins/pull/2038),
  [`196b0f7`](https://github.com/canvas-medical/canvas-plugins/commit/196b0f703c3f1b9dc2c814492cd6491de19de15e))


## v1.27.0 (2026-12-01)

### Features

- Draft a prescription's dispense unit and quantity, and return medications' FDB codes, from the
  agent tools ([#2040](https://github.com/canvas-medical/canvas-plugins/pull/2040),
  [`f62a5c0`](https://github.com/canvas-medical/canvas-plugins/commit/f62a5c0dca7834e51d3608a56caba4c62e0e74f9))

- Name a catalog listing's video by its slug in the canvas video library
  ([#2052](https://github.com/canvas-medical/canvas-plugins/pull/2052),
  [`2ceaee5`](https://github.com/canvas-medical/canvas-plugins/commit/2ceaee5f9e63dc3bc74f35a4a8bef518652dddfc))


## v1.26.1 (2026-11-30)

### Bug Fixes

- Send the page a plugin prints in a POST body to web-to-pdf
  ([#2048](https://github.com/canvas-medical/canvas-plugins/pull/2048),
  [`b7ea9bd`](https://github.com/canvas-medical/canvas-plugins/commit/b7ea9bdbb8f242fe5a8ccb874eb495a63010c3eb))

- **data**: Keep refill requests in the queue until a sent response answers them
  ([#2033](https://github.com/canvas-medical/canvas-plugins/pull/2033),
  [`992219f`](https://github.com/canvas-medical/canvas-plugins/commit/992219f5dfbb0a4dbc035014f94d6a35c3828952))


## v1.26.0 (2026-11-27)

### Features

- Add a tool that structures a visit transcript into note sections
  ([#2045](https://github.com/canvas-medical/canvas-plugins/pull/2045),
  [`651aeec`](https://github.com/canvas-medical/canvas-plugins/commit/651aeec56b3385c1606dd4a1b39335e6ddb9a318))


## v1.25.0 (2026-11-27)

### Features

- Add a tool that identifies the role of each voice in a visit transcript
  ([#2046](https://github.com/canvas-medical/canvas-plugins/pull/2046),
  [`16d06ae`](https://github.com/canvas-medical/canvas-plugins/commit/16d06ae97e71b271561f934cf4567e55c2845821))


## v1.24.0 (2026-11-27)

### Features

- **data**: Expose protocol snooze reasons in the data module (KOALA-8708)
  ([#2044](https://github.com/canvas-medical/canvas-plugins/pull/2044),
  [`370e973`](https://github.com/canvas-medical/canvas-plugins/commit/370e973d21165ee68727a1b3bad05c58616ff869))


## v1.23.0 (2026-11-27)

### Features

- **cli**: Check the files a deploy pushes for credentials
  ([#2001](https://github.com/canvas-medical/canvas-plugins/pull/2001),
  [`6e0b36f`](https://github.com/canvas-medical/canvas-plugins/commit/6e0b36f46c77ab89b2e133af46d12625d5b9a557))

- **data**: Expose role groups and credit card charges in the data module (KOALA-8709)
  ([#2043](https://github.com/canvas-medical/canvas-plugins/pull/2043),
  [`64c800a`](https://github.com/canvas-medical/canvas-plugins/commit/64c800a1f5cca60801a04237a81df7b0f425d383))


## v1.22.1 (2026-11-25)

### Bug Fixes

- **sandbox**: Hide other plugins' custom model reverse relations from model metadata (KOALA-8650)
  ([#2039](https://github.com/canvas-medical/canvas-plugins/pull/2039),
  [`15553b1`](https://github.com/canvas-medical/canvas-plugins/commit/15553b1d3319ceb9f31da4d90d01d815688f6ffb))


## v1.22.0 (2026-11-25)

### Features

- **data**: Expose appointment reminders and reminder configuration in the data module (KOALA-8625)
  ([#2031](https://github.com/canvas-medical/canvas-plugins/pull/2031),
  [`f89dd1d`](https://github.com/canvas-medical/canvas-plugins/commit/f89dd1d69efa604b0ea2fe232a6ce1ef11b19757))


## v1.21.0 (2026-11-25)

### Features

- **data**: Expose Health Gorilla lab account numbers in the data module (KOALA-8653)
  ([#2037](https://github.com/canvas-medical/canvas-plugins/pull/2037),
  [`c0ca185`](https://github.com/canvas-medical/canvas-plugins/commit/c0ca185a3f11966cc174470e090071a4b2aef18e))


## v1.20.0 (2026-11-25)

### Bug Fixes

- Quote custom model table and column names in generated ddl
  ([#2034](https://github.com/canvas-medical/canvas-plugins/pull/2034),
  [`eba29d1`](https://github.com/canvas-medical/canvas-plugins/commit/eba29d10ecc0b94cf216adb005475e6838e14268))

- **cli**: Reconnect canvas logs after a dropped connection
  ([#2041](https://github.com/canvas-medical/canvas-plugins/pull/2041),
  [`4d83e3f`](https://github.com/canvas-medical/canvas-plugins/commit/4d83e3f5decc81afd9b8defe0d9239e9d90abf8c))

Co-authored-by: Claude Opus 5.5 <noreply@anthropic.com>

### Features

- Add questionnaire tools for agents
  ([#2042](https://github.com/canvas-medical/canvas-plugins/pull/2042),
  [`061adf3`](https://github.com/canvas-medical/canvas-plugins/commit/061adf3aec6fd831ff3091c24500a71edbd063e0))

Co-authored-by: canvas-sisyphus[bot] <281418598+canvas-sisyphus[bot]@users.noreply.github.com>

- Present a client certificate for mutual TLS from Http
  ([#2030](https://github.com/canvas-medical/canvas-plugins/pull/2030),
  [`9be42b3`](https://github.com/canvas-medical/canvas-plugins/commit/9be42b31eb591488f5f320a020d314c0c91ed234))

- **cli**: Warn when a query runs once per item of a loop
  ([#2032](https://github.com/canvas-medical/canvas-plugins/pull/2032),
  [`028ff89`](https://github.com/canvas-medical/canvas-plugins/commit/028ff89c5ed26a6af76fabc44f876c373c21c218))


## v1.19.0 (2026-11-24)

### Features

- Accept a catalog video named by its mp4's sha256
  ([#2029](https://github.com/canvas-medical/canvas-plugins/pull/2029),
  [`cc76fdb`](https://github.com/canvas-medical/canvas-plugins/commit/cc76fdb43456789d3f60aa930ef97591cecc8ab2))

- Refuse plugin routes that admit every caller, and report them at load
  ([#1993](https://github.com/canvas-medical/canvas-plugins/pull/1993),
  [`12c7180`](https://github.com/canvas-medical/canvas-plugins/commit/12c718092883695bd9a960e9eb60f930eda3bab5))

Co-authored-by: Beau Gunderson <beau@beaugunderson.com>

- **cli**: Stop validation when a shipped file holds a live-format credential
  ([#1994](https://github.com/canvas-medical/canvas-plugins/pull/1994),
  [`9862b93`](https://github.com/canvas-medical/canvas-plugins/commit/9862b93b401afb381d593eb8ad62943e19920f24))

- **data**: Add the electronic lab channel to integration tasks (KOALA-8652)
  ([#2036](https://github.com/canvas-medical/canvas-plugins/pull/2036),
  [`2e4fc5a`](https://github.com/canvas-medical/canvas-plugins/commit/2e4fc5a4c0352ebce2e7b50f40e92a78fe2d2889))


## v1.18.0 (2026-11-23)

### Features

- Add structured output and effort to sub-agents and the tool loop
  ([#2018](https://github.com/canvas-medical/canvas-plugins/pull/2018),
  [`3a2893f`](https://github.com/canvas-medical/canvas-plugins/commit/3a2893fa45e1aaf2bf7c8379b21e7fc7e5b054a1))


## v1.17.0 (2026-11-23)

### Features

- **data**: Expose questionnaire results and interview details in the data module (KOALA-8563)
  ([#2025](https://github.com/canvas-medical/canvas-plugins/pull/2025),
  [`9c2c5f3`](https://github.com/canvas-medical/canvas-plugins/commit/9c2c5f395dd498983c84e6bec6422ccd61eb85c1))


## v1.16.0 (2026-11-23)

### Features

- **data**: Expose population health tables in the data module (KOALA-8565)
  ([#2026](https://github.com/canvas-medical/canvas-plugins/pull/2026),
  [`f7b42d5`](https://github.com/canvas-medical/canvas-plugins/commit/f7b42d547bf20d9b838e36c6ffad9739f2f522b2))


## v1.15.0 (2026-11-23)

### Chores

- Move ruff to 0.17.4 and keep the selected families on top of its defaults
  ([#2017](https://github.com/canvas-medical/canvas-plugins/pull/2017),
  [`8a94b25`](https://github.com/canvas-medical/canvas-plugins/commit/8a94b25e1c2af4f6acaaea287316f614f69cde78))

Co-authored-by: canvas-sisyphus[bot] <281418598+canvas-sisyphus[bot]@users.noreply.github.com>

### Features

- **data**: Expose document annotations and attached documents in the data module (KOALA-8562)
  ([#2024](https://github.com/canvas-medical/canvas-plugins/pull/2024),
  [`5724de9`](https://github.com/canvas-medical/canvas-plugins/commit/5724de990ea1b7b7624f09e1b6fc0869b79329c4))


## v1.14.0 (2026-11-20)

### Features

- **data**: Expose the remaining codings and joins in the data module (KOALA-8561)
  ([#2023](https://github.com/canvas-medical/canvas-plugins/pull/2023),
  [`379d0df`](https://github.com/canvas-medical/canvas-plugins/commit/379d0df6901b025252a51a844a9a66d43cfbea64))


## v1.13.0 (2026-11-20)

### Bug Fixes

- Low-risk bumps for 2 dependencies (critical)
  ([#2019](https://github.com/canvas-medical/canvas-plugins/pull/2019),
  [`9ec6df3`](https://github.com/canvas-medical/canvas-plugins/commit/9ec6df3fec0d99323dec21c7d65b9937533ed2b4))

Co-authored-by: themis <security@canvasmedical.com>

### Features

- **data**: Expose claim lifecycle and remittance tables in the data module (KOALA-8485)
  ([#2022](https://github.com/canvas-medical/canvas-plugins/pull/2022),
  [`669f075`](https://github.com/canvas-medical/canvas-plugins/commit/669f0756fb67d193784a6b90fcc0f1bd5c482d98))


## v1.12.0 (2026-11-20)

### Continuous Integration

- Replace Codecov with diff-cover for coverage
  ([#1982](https://github.com/canvas-medical/canvas-plugins/pull/1982),
  [`4d847f1`](https://github.com/canvas-medical/canvas-plugins/commit/4d847f120e5c29fc0ee523a53f9e0eecdc6bd827))

### Features

- **data**: Expose the remaining clinical tables in the data module (KOALA-8484)
  ([#2021](https://github.com/canvas-medical/canvas-plugins/pull/2021),
  [`59d5f67`](https://github.com/canvas-medical/canvas-plugins/commit/59d5f67679ec82b0e1c2c71d3f38bea1b5f288dc))


## v1.11.0 (2026-11-19)

### Features

- **data**: Expose CarePlan in the data module (KOALA-8482)
  ([#2020](https://github.com/canvas-medical/canvas-plugins/pull/2020),
  [`7068f17`](https://github.com/canvas-medical/canvas-plugins/commit/7068f17ce2e682396da4a8c71959fd365b96f151))


## v1.10.0 (2026-11-19)

### Features

- **sdk**: Allow UpdateRefillRequest to ignore a refill request (KOALA-8146)
  ([#2008](https://github.com/canvas-medical/canvas-plugins/pull/2008),
  [`e0e88b7`](https://github.com/canvas-medical/canvas-plugins/commit/e0e88b754f05b30b2f16a8a9192b195eee8a64fd))

Co-authored-by: canvas-sisyphus[bot] <281418598+canvas-sisyphus[bot]@users.noreply.github.com>


## v1.9.0 (2026-11-19)

### Features

- **data**: Expose the KOALA-7282 models in the data module and wire their FKs (KOALA-7282)
  ([#2013](https://github.com/canvas-medical/canvas-plugins/pull/2013),
  [`5a1cf7a`](https://github.com/canvas-medical/canvas-plugins/commit/5a1cf7ae717e9238f268d5072ef947d1c40d514a))


## v1.8.0 (2026-11-19)

### Bug Fixes

- Low-risk bumps for 3 dependencies (critical)
  ([#2016](https://github.com/canvas-medical/canvas-plugins/pull/2016),
  [`4b9a099`](https://github.com/canvas-medical/canvas-plugins/commit/4b9a0994c89c0d2ebf756bb462565ab06c5924a0))

Co-authored-by: themis <security@canvasmedical.com>

### Features

- Add effect and events for refill requests
  ([#1801](https://github.com/canvas-medical/canvas-plugins/pull/1801),
  [`bb02736`](https://github.com/canvas-medical/canvas-plugins/commit/bb027368a4dd07c076b17a072a227911117694a2))


## v1.7.0 (2026-11-19)

### Chores

- Bump urllib3 (high, major) ([#2015](https://github.com/canvas-medical/canvas-plugins/pull/2015),
  [`5cded94`](https://github.com/canvas-medical/canvas-plugins/commit/5cded9421b98b80e561f488cd282b77a5fce2a3a))

Co-authored-by: themis <security@canvasmedical.com>

### Features

- **data**: Expose ServiceRequest in the data module (KOALA-8457)
  ([#2012](https://github.com/canvas-medical/canvas-plugins/pull/2012),
  [`a441be5`](https://github.com/canvas-medical/canvas-plugins/commit/a441be54b93be31567ed415ddf79d0e00d69b429))


## v1.6.0 (2026-11-18)

### Features

- Let approximate-date command fields take a year or a month
  ([#2010](https://github.com/canvas-medical/canvas-plugins/pull/2010),
  [`f6c7958`](https://github.com/canvas-medical/canvas-plugins/commit/f6c795877099c17207a7d3662b119b9d08f0a6c0))


## v1.5.0 (2026-11-18)

### Features

- **data**: Expose codings of exposed clinical models in the data module (KOALA-8454)
  ([#2011](https://github.com/canvas-medical/canvas-plugins/pull/2011),
  [`9a2c786`](https://github.com/canvas-medical/canvas-plugins/commit/9a2c7863d3c3d9798cd9bc5c136ea76f17beea94))


## v1.4.0 (2026-11-18)

### Features

- Let plugins start, edit and delete Approve Refill and Deny Refill cards
  ([#2006](https://github.com/canvas-medical/canvas-plugins/pull/2006),
  [`861edf0`](https://github.com/canvas-medical/canvas-plugins/commit/861edf0c1d33b120d38cd3b0fd59e36211a49816))


## v1.3.2 (2026-11-18)

### Bug Fixes

- **sdk**: Serve extension-less documents with their type and a matching filename
  ([#2007](https://github.com/canvas-medical/canvas-plugins/pull/2007),
  [`4366fe0`](https://github.com/canvas-medical/canvas-plugins/commit/4366fe0df6f474ce45b040a44975861090cd9931))


## v1.3.1 (2026-11-17)

### Bug Fixes

- Match CPT and HCPCS Level II codes in BillingLineItem.find()
  ([#2004](https://github.com/canvas-medical/canvas-plugins/pull/2004),
  [`7c0f9da`](https://github.com/canvas-medical/canvas-plugins/commit/7c0f9daa33b2d4381ce8adf16030d6e6c63d22d5))

Co-authored-by: Claude Opus 5.5 <noreply@anthropic.com>

- Support Claude Opus 5.5 in the Anthropic LLM client
  ([#1905](https://github.com/canvas-medical/canvas-plugins/pull/1905),
  [`5a76813`](https://github.com/canvas-medical/canvas-plugins/commit/5a76813703902434c20fef8d65a4a4a684e2d011))

- **plugin_runner**: Keep serving for a drain window after SIGTERM
  ([#1990](https://github.com/canvas-medical/canvas-plugins/pull/1990),
  [`d88b16e`](https://github.com/canvas-medical/canvas-plugins/commit/d88b16e4e98f1554ef07c86bd714c1c885d4fca4))

Co-authored-by: Claude Opus 5.5 <noreply@anthropic.com>


## v1.3.0 (2026-11-14)

### Chores

- Move PR workflows off pull_request_target
  ([#1972](https://github.com/canvas-medical/canvas-plugins/pull/1972),
  [`dfd14fc`](https://github.com/canvas-medical/canvas-plugins/commit/dfd14fc6c863526ff529d1d0bd1f51cac651800f))

### Features

- [koala-5544] - Agent Development Kit PoC
  ([#1713](https://github.com/canvas-medical/canvas-plugins/pull/1713),
  [`2b12b62`](https://github.com/canvas-medical/canvas-plugins/commit/2b12b62cbe1c2ad94f78add6ade5739b79c0e338))

Co-authored-by: canvas-sisyphus[bot] <281418598+canvas-sisyphus[bot]@users.noreply.github.com>

Co-authored-by: Claude Opus 5.5 (1M context) <noreply@anthropic.com>

Co-authored-by: aaryanxshah <130312042+aaryanxshah@users.noreply.github.com>

- Accept a maintainer in a plugin's catalog listing (PLATFORM-132)
  ([#1998](https://github.com/canvas-medical/canvas-plugins/pull/1998),
  [`4d37283`](https://github.com/canvas-medical/canvas-plugins/commit/4d37283fb22ef82bccdfea8f875ef287dc91acf0))

Co-authored-by: Claude Opus 5.5 <noreply@anthropic.com>


## v1.2.0 (2026-11-12)

### Features

- Declare plugin dependencies and bundles
  ([#1977](https://github.com/canvas-medical/canvas-plugins/pull/1977),
  [`633a3bb`](https://github.com/canvas-medical/canvas-plugins/commit/633a3bbd7dedf752c8ad3b8661f7ec7444616dde))

- **cli**: Canvas deploy deploys a legacy plugin name Canvas Platform holds (PLATFORM-130)
  ([#1997](https://github.com/canvas-medical/canvas-plugins/pull/1997),
  [`3d47863`](https://github.com/canvas-medical/canvas-plugins/commit/3d47863e23346c7415669e2de21cbaa940f1dfb3))

Co-authored-by: Claude Opus 5.5 <noreply@anthropic.com>

Co-authored-by: Justin Adjasu <justinadjasu3@gmail.com>

- **cli**: Warn when a secret is compared with == or a requests call has no timeout
  ([#1992](https://github.com/canvas-medical/canvas-plugins/pull/1992),
  [`d6d2188`](https://github.com/canvas-medical/canvas-plugins/commit/d6d21883a6dad0bf2398b916ecd4512b64ed21ac))


## v1.1.0 (2026-11-11)

### Features

- Accept a markup on the catalog listing's token pricing component
  ([#1987](https://github.com/canvas-medical/canvas-plugins/pull/1987),
  [`4e584af`](https://github.com/canvas-medical/canvas-plugins/commit/4e584af0f992b3f288f111eeec78210b01574a82))

- Accept an optional youtube video in a plugin's catalog listing
  ([#1991](https://github.com/canvas-medical/canvas-plugins/pull/1991),
  [`7bd05e6`](https://github.com/canvas-medical/canvas-plugins/commit/7bd05e62b083022f4da42a5b4c098239f3cecd32))

Co-authored-by: Claude Opus 5.5 <noreply@anthropic.com>

- **cli**: Canvas logs --plugin filters the live stream
  ([#1989](https://github.com/canvas-medical/canvas-plugins/pull/1989),
  [`43a8500`](https://github.com/canvas-medical/canvas-plugins/commit/43a85007cd8979d65b88a0cd4ce950917605db9f))

- **sdk**: Expose staff ID.me identity verification status in the data module
  ([#1976](https://github.com/canvas-medical/canvas-plugins/pull/1976),
  [`483eb2a`](https://github.com/canvas-medical/canvas-plugins/commit/483eb2aa927370e626c546368ddc1e7b015f8e5a))


## v1.0.1 (2026-11-10)

### Bug Fixes

- **cli**: Link deprecation notices straight to the Canvas Platform upgrade guide
  ([#1988](https://github.com/canvas-medical/canvas-plugins/pull/1988),
  [`be93759`](https://github.com/canvas-medical/canvas-plugins/commit/be9375902186a9f050b0c09034f0ebf6d4ed9c37))

Co-authored-by: Claude Opus 5.5 <noreply@anthropic.com>


## v1.0.0 (2026-11-10)

### Features

- **cli**: List, enable, disable, config list and namespace through Canvas Platform (KOALA-7579,
  KOALA-8032) ([#1966](https://github.com/canvas-medical/canvas-plugins/pull/1966),
  [`c87a21d`](https://github.com/canvas-medical/canvas-plugins/commit/c87a21d4bc8a1ff9064cf0410ba47d09dce8d3aa))

Co-authored-by: Claude Sonnet 5.5 <noreply@anthropic.com>

Co-authored-by: Sisyphus <sisyphus@canvasmedical.com>


## v0.269.1 (2026-11-09)

### Bug Fixes

- Give plugin namespaces' schema_version table a primary key
  ([#1981](https://github.com/canvas-medical/canvas-plugins/pull/1981),
  [`971ec1f`](https://github.com/canvas-medical/canvas-plugins/commit/971ec1f4ad46775fe7d63d9f5cccacd32342c3ce))

- Show the canvas install notice only for customer instances
  ([#1985](https://github.com/canvas-medical/canvas-plugins/pull/1985),
  [`5db4428`](https://github.com/canvas-medical/canvas-plugins/commit/5db44283a26c848d209bd72dd523adc7f3c685f9))

Co-authored-by: Claude Opus 5.5 <noreply@anthropic.com>

- **sandbox**: Reserve the names the sandbox uses as policy hooks, and relax exact pins
  ([#1875](https://github.com/canvas-medical/canvas-plugins/pull/1875),
  [`03dd0c0`](https://github.com/canvas-medical/canvas-plugins/commit/03dd0c0ca5cacf9c6d2a21d9d105216cf2a71a19))

Co-authored-by: Sisyphus <sisyphus@canvasmedical.com>

Co-authored-by: canvas-sisyphus[bot] <281418598+canvas-sisyphus[bot]@users.noreply.github.com>

Co-authored-by: Aaryan Shah <toaaryanshah@gmail.com>


## v0.269.0 (2026-11-09)

### Bug Fixes

- Floor certifi at 2026.10.23 to drop emSign C1 and C3
  ([#1978](https://github.com/canvas-medical/canvas-plugins/pull/1978),
  [`51f7099`](https://github.com/canvas-medical/canvas-plugins/commit/51f7099957b86840264a40e6631231c4c25bb3d7))

### Features

- Report the plugin runner ref to Sentry, and dispatch canvas's plugin mirror on release
  ([#1953](https://github.com/canvas-medical/canvas-plugins/pull/1953),
  [`a903516`](https://github.com/canvas-medical/canvas-plugins/commit/a903516b3d93d7a518cc39e3c721751d4f6daffa))

- **data**: Expose portal access grants and the login acting on a portal chart
  ([#1971](https://github.com/canvas-medical/canvas-plugins/pull/1971),
  [`e1471cc`](https://github.com/canvas-medical/canvas-plugins/commit/e1471cc287a3274c3d4b6d31dd84fdae2501ca80))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: Claude Opus 5.5 <noreply@anthropic.com>

Co-authored-by: Reba Magier <reba.magier@canvasmedical.com>


## v0.268.0 (2026-11-06)

### Features

- Link Structured Assessment to a same-note Assessment
  ([#1970](https://github.com/canvas-medical/canvas-plugins/pull/1970),
  [`a3b1bdd`](https://github.com/canvas-medical/canvas-plugins/commit/a3b1bddca195edc8bf40c21689a99af328b3a272))

- **cli**: Canvas deploy --branch pushes and deploys a non-main branch (KOALA-8037)
  ([#1963](https://github.com/canvas-medical/canvas-plugins/pull/1963),
  [`0ac224c`](https://github.com/canvas-medical/canvas-plugins/commit/0ac224ca6c3ca0ccb42f4d0db03f07ce9464e14c))

Co-authored-by: Claude Opus 5.5 <noreply@anthropic.com>

- **cli**: Canvas deploy runs canvas validate before pushing
  ([#1979](https://github.com/canvas-medical/canvas-plugins/pull/1979),
  [`519ca1e`](https://github.com/canvas-medical/canvas-plugins/commit/519ca1e2b6fa212c0b7e7f2ed6f7152ba69f0eb1))

- **cli**: Canvas logs reads with a Canvas Platform log token on managed instances (KOALA-7579)
  ([#1965](https://github.com/canvas-medical/canvas-plugins/pull/1965),
  [`9e07d5f`](https://github.com/canvas-medical/canvas-plugins/commit/9e07d5f895131502ae7f9b6e2f7ee7ad3fccfe0d))

Co-authored-by: Claude Sonnet 5.5 <noreply@anthropic.com>


## v0.267.0 (2026-11-04)

### Bug Fixes

- Resolve CQM patients from billing line item and imaging report events
  ([#1975](https://github.com/canvas-medical/canvas-plugins/pull/1975),
  [`a157001`](https://github.com/canvas-medical/canvas-plugins/commit/a15700149607844807c3c409fbcd2f45179f1ca9))

Co-authored-by: Claude Opus 5.5 <noreply@anthropic.com>

### Features

- Add portal invitation model and events
  ([#1959](https://github.com/canvas-medical/canvas-plugins/pull/1959),
  [`81b9d98`](https://github.com/canvas-medical/canvas-plugins/commit/81b9d9866f237ed2c7fa5be3338e4788d3f2af78))


## v0.266.2 (2026-11-03)

### Bug Fixes

- Resolve CQM patients from record events and interview/instruction/referral-report targets
  ([#1962](https://github.com/canvas-medical/canvas-plugins/pull/1962),
  [`4727da5`](https://github.com/canvas-medical/canvas-plugins/commit/4727da55d9403e480a92eda30c526d43d2f0b934))

Co-authored-by: Claude Opus 5.5 (1M context) <noreply@anthropic.com>


## v0.266.1 (2026-11-02)

### Bug Fixes

- Adds validation for rescheduling an appointment
  ([#1968](https://github.com/canvas-medical/canvas-plugins/pull/1968),
  [`fb671a0`](https://github.com/canvas-medical/canvas-plugins/commit/fb671a0a762274440de49812c48490a2df97f764))


## v0.266.0 (2026-11-02)

### Features

- Add login email event and effect
  ([#1950](https://github.com/canvas-medical/canvas-plugins/pull/1950),
  [`c76ae08`](https://github.com/canvas-medical/canvas-plugins/commit/c76ae08fd06db46f02fa6b7b68d2f8bda5426615))


## v0.265.0 (2026-11-02)

### Bug Fixes

- Update python version ([#1969](https://github.com/canvas-medical/canvas-plugins/pull/1969),
  [`8389107`](https://github.com/canvas-medical/canvas-plugins/commit/8389107f8156e750408054592ffc0d12c2c7442a))

### Features

- Add appointment slots search ([#1952](https://github.com/canvas-medical/canvas-plugins/pull/1952),
  [`6bf6dea`](https://github.com/canvas-medical/canvas-plugins/commit/6bf6dea90fed4c63f9e88e24d7a0e6023188b87e))


## v0.264.1 (2026-10-30)

### Bug Fixes

- **data**: Line up coverage plan types with home-app
  ([#1960](https://github.com/canvas-medical/canvas-plugins/pull/1960),
  [`eda5218`](https://github.com/canvas-medical/canvas-plugins/commit/eda521843ca85430b9a507763e0e6a728da1d7a6))


## v0.264.0 (2026-10-30)

### Features

- Add claim assignee effect and event to the sdk
  ([#1796](https://github.com/canvas-medical/canvas-plugins/pull/1796),
  [`58593a7`](https://github.com/canvas-medical/canvas-plugins/commit/58593a7315a402630d083326e5213cb8c1f56616))


## v0.263.0 (2026-10-30)

### Documentation

- Link the credentials.ini migration section to the upgrade guide
  ([#1958](https://github.com/canvas-medical/canvas-plugins/pull/1958),
  [`8a56867`](https://github.com/canvas-medical/canvas-plugins/commit/8a568670ab86830ff53f532d806b5d794972f920))

Co-authored-by: Claude Opus 5.5 <noreply@anthropic.com>

### Features

- Add DocumentHistoryEvent data model and document hand-off events
  ([#1914](https://github.com/canvas-medical/canvas-plugins/pull/1914),
  [`b5883cf`](https://github.com/canvas-medical/canvas-plugins/commit/b5883cf91ab5b34d5bd19ee03e3b9be65038e689))

Co-authored-by: Reba Magier <reba.magier@canvasmedical.com>

Co-authored-by: Claude Opus 5.5 (1M context) <noreply@anthropic.com>

- **cli**: Count a snapshot-baseline tag on main as the last snapshot (KOALA-8035)
  ([#1961](https://github.com/canvas-medical/canvas-plugins/pull/1961),
  [`d3e54ba`](https://github.com/canvas-medical/canvas-plugins/commit/d3e54ba6d0494255c702a70664268832fa8dd86a))

Co-authored-by: Claude Opus 5.5 <noreply@anthropic.com>

- **cli**: End canvas login on Canvas Platform's own page, and say what deploy --push-only did
  ([#1938](https://github.com/canvas-medical/canvas-plugins/pull/1938),
  [`0e4256f`](https://github.com/canvas-medical/canvas-plugins/commit/0e4256ffc0a9793c1bb9b5b092fedb3a46d9a22d))

Co-authored-by: Claude Opus 5.5 (1M context) <noreply@anthropic.com>


## v0.262.0 (2026-10-29)

### Features

- Add a RecordUsage effect for plugin usage billing
  ([#1949](https://github.com/canvas-medical/canvas-plugins/pull/1949),
  [`1d61789`](https://github.com/canvas-medical/canvas-plugins/commit/1d61789e552f5589e88130717d3d655b42295920))

Co-authored-by: Claude Opus 5.5 (1M context) <noreply@anthropic.com>

- **cli**: Add canvas deploy --snapshot for plugins inside a monorepo
  ([#1955](https://github.com/canvas-medical/canvas-plugins/pull/1955),
  [`3abceee`](https://github.com/canvas-medical/canvas-plugins/commit/3abceeed7d68c6c79ae2bb7d1f0a8999b55ae9d6))

Co-authored-by: Claude Opus 5.5 <noreply@anthropic.com>

Co-authored-by: Beau Gunderson <beau@beaugunderson.com>

- **simple-api**: Hold a login acting on a patient's chart to its portal access
  ([#1954](https://github.com/canvas-medical/canvas-plugins/pull/1954),
  [`ac8822e`](https://github.com/canvas-medical/canvas-plugins/commit/ac8822e9d3655bfb1e08d2a63590577ec91a1abd))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: Claude Opus 5.5 <noreply@anthropic.com>

Co-authored-by: Michela Iannaccone <mbiannaccone@gmail.com>


## v0.261.0 (2026-10-27)

### Bug Fixes

- Distrust the roots over the compromised eMudhra intermediates
  ([#1948](https://github.com/canvas-medical/canvas-plugins/pull/1948),
  [`24a4b00`](https://github.com/canvas-medical/canvas-plugins/commit/24a4b00c8576a64a78a19cbe6b55a909ae7e9d4b))

### Features

- Add portal docked panes ([#1945](https://github.com/canvas-medical/canvas-plugins/pull/1945),
  [`44c35e1`](https://github.com/canvas-medical/canvas-plugins/commit/44c35e1f896febeaa43d1b0fdf95dc739b01e4a0))


## v0.260.0 (2026-10-23)

### Chores

- Add example plugin that collects an appointment copay in the patient portal
  ([#1944](https://github.com/canvas-medical/canvas-plugins/pull/1944),
  [`d17db17`](https://github.com/canvas-medical/canvas-plugins/commit/d17db17e09c1dfff7174998f8875b3b9c520ca07))

### Features

- Add portal theme ([#1936](https://github.com/canvas-medical/canvas-plugins/pull/1936),
  [`65ec753`](https://github.com/canvas-medical/canvas-plugins/commit/65ec7537aee343a70757932069272b3f1d34d555))


## v0.259.0 (2026-10-21)

### Features

- Let plugins attach uploaded files to coverages, ID cards, messages and visual exam findings
  ([#1931](https://github.com/canvas-medical/canvas-plugins/pull/1931),
  [`52444cb`](https://github.com/canvas-medical/canvas-plugins/commit/52444cbbaaabc09e3f57539d6bebf7a389341578))

Co-authored-by: Andrew Duane <andrew.duane@canvasmedical.com>

Co-authored-by: canvas-sisyphus[bot] <281418598+canvas-sisyphus[bot]@users.noreply.github.com>


## v0.258.0 (2026-10-20)

### Features

- Link Order DME to a same-note Assessment
  ([#1941](https://github.com/canvas-medical/canvas-plugins/pull/1941),
  [`2884245`](https://github.com/canvas-medical/canvas-plugins/commit/28842459bd4ca01629413ae8820a3630ddf9c315))


## v0.257.0 (2026-10-20)

### Features

- Let AssessCommand set whether the condition shows in the problem list
  ([#1930](https://github.com/canvas-medical/canvas-plugins/pull/1930),
  [`fcfacf4`](https://github.com/canvas-medical/canvas-plugins/commit/fcfacf4b5f75ade07c546aaa6e4286941bbe629c))

- **data**: Add command type settings to the data module
  ([#1942](https://github.com/canvas-medical/canvas-plugins/pull/1942),
  [`14507ca`](https://github.com/canvas-medical/canvas-plugins/commit/14507cad3e461303c582df52ba6067f1a3c5de2f))


## v0.256.0 (2026-10-20)

### Bug Fixes

- **plugin-runner**: Time out stalled S3 plugin downloads (KOALA-7687)
  ([#1940](https://github.com/canvas-medical/canvas-plugins/pull/1940),
  [`902589c`](https://github.com/canvas-medical/canvas-plugins/commit/902589c6309855d1b8f85139d0acfc68444112db))

### Features

- Assign patient messages to a team
  ([#1935](https://github.com/canvas-medical/canvas-plugins/pull/1935),
  [`b63d7aa`](https://github.com/canvas-medical/canvas-plugins/commit/b63d7aa179543d0cfd9d601339db67f1d79b8676))

Co-authored-by: canvas-sisyphus[bot] <281418598+canvas-sisyphus[bot]@users.noreply.github.com>


## v0.255.0 (2026-10-19)

### Features

- **sdk**: Expose google calendar busy blocks and connection status in the data module
  ([#1939](https://github.com/canvas-medical/canvas-plugins/pull/1939),
  [`5e7bf29`](https://github.com/canvas-medical/canvas-plugins/commit/5e7bf2911e856bb50c681ac4a96a5d82eca76417))


## v0.254.0 (2026-10-16)

### Features

- Add effects to fax a referral, imaging order, lab order or letter
  ([#1929](https://github.com/canvas-medical/canvas-plugins/pull/1929),
  [`8532eb6`](https://github.com/canvas-medical/canvas-plugins/commit/8532eb62da3eeb02c838d531d7668afc37bb0297))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: Claude Opus 5.5 <noreply@anthropic.com>

Co-authored-by: Michela Iannaccone <mbiannaccone@gmail.com>


## v0.253.0 (2026-10-16)

### Bug Fixes

- Block refills in the example_commands refill handler on post-validation
  ([#1932](https://github.com/canvas-medical/canvas-plugins/pull/1932),
  [`b8f86f8`](https://github.com/canvas-medical/canvas-plugins/commit/b8f86f8e5e720614e77286461e5ab857d739ef25))

Co-authored-by: Claude Opus 5.5 (1M context) <noreply@anthropic.com>

### Features

- **sdk**: Expose DmeProduct and DmeOrder in the data module
  ([#1933](https://github.com/canvas-medical/canvas-plugins/pull/1933),
  [`5a02295`](https://github.com/canvas-medical/canvas-plugins/commit/5a022951107d8bc1d91a247aac0051b6aa7fe8c1))


## v0.252.0 (2026-10-15)

### Features

- Add fax action event types for notes, referrals, imaging orders, lab orders and integration tasks
  ([#1920](https://github.com/canvas-medical/canvas-plugins/pull/1920),
  [`665a6dc`](https://github.com/canvas-medical/canvas-plugins/commit/665a6dc15c2a55159f795dafda1c3d14014a5092))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: Michela Iannaccone <mbiannaccone@gmail.com>


## v0.251.0 (2026-10-15)

### Features

- Expose assigned reviewers on report and document data models
  ([#1909](https://github.com/canvas-medical/canvas-plugins/pull/1909),
  [`a518677`](https://github.com/canvas-medical/canvas-plugins/commit/a51867787b4e6a43139aabd24e56f650ad48ffaa))

### Testing

- Add detailed regression cases for plugin sandbox and SDK clients
  ([`4ebde5b`](https://github.com/canvas-medical/canvas-plugins/commit/4ebde5b796c4af2a46171a8cc9a160c238ecd081))


## v0.250.0 (2026-10-14)

### Features

- Plugin runner improvements
  ([`a4f5f08`](https://github.com/canvas-medical/canvas-plugins/commit/a4f5f08884c33bbe94136023bd3b769f6be9cd65))

Improves how the plugin runner loads plugins, and updates SDK client internals.

### Testing

- Build the expected FHIR URL from the customer identifier
  ([`aa048fb`](https://github.com/canvas-medical/canvas-plugins/commit/aa048fb7485b52539e0c78e126713a8e1ec5b6b9))


## v0.249.0 (2026-10-14)

### Features

- Add an Order DME SDK command ([#1925](https://github.com/canvas-medical/canvas-plugins/pull/1925),
  [`0e2af9b`](https://github.com/canvas-medical/canvas-plugins/commit/0e2af9b9e6c1d38ccf88d38637b7bd304a5c4e9c))

Co-authored-by: filipesousa <filipe.sousa@canvasmedical.com>


## v0.248.0 (2026-10-14)

### Features

- Add record patient consent effect
  ([#1923](https://github.com/canvas-medical/canvas-plugins/pull/1923),
  [`e523695`](https://github.com/canvas-medical/canvas-plugins/commit/e523695dd2c8295c677af21d984904ca1bffec7c))

- **cli**: Canvas whoami, and clearer canvas init and deploy failures
  ([#1921](https://github.com/canvas-medical/canvas-plugins/pull/1921),
  [`2f1b9a7`](https://github.com/canvas-medical/canvas-plugins/commit/2f1b9a7e4cc021ccd14b4a98cebc60c6ed58a0ba))

Co-authored-by: Claude Opus 5.5 (1M context) <noreply@anthropic.com>


## v0.247.0 (2026-10-13)

### Features

- Link order and medication commands to a same-note Assessment
  ([#1924](https://github.com/canvas-medical/canvas-plugins/pull/1924),
  [`ba2d245`](https://github.com/canvas-medical/canvas-plugins/commit/ba2d245397e287b5614f250e92a742ae7d13176f))

Co-authored-by: Sisyphus <sisyphus@canvasmedical.com>


## v0.246.0 (2026-10-13)

### Features

- Accept setup_guide and icon in a manifest's catalog block
  ([#1922](https://github.com/canvas-medical/canvas-plugins/pull/1922),
  [`985c551`](https://github.com/canvas-medical/canvas-plugins/commit/985c55155ba060ecde19617395f74529fcf0fefe))

Co-authored-by: Claude Opus 5.5 (1M context) <noreply@anthropic.com>

- Add example handler that blocks refill command commits
  ([#1740](https://github.com/canvas-medical/canvas-plugins/pull/1740),
  [`c1e63ab`](https://github.com/canvas-medical/canvas-plugins/commit/c1e63ab55bbe2d4161a1c21a90928261f58a1b1a))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: Nuno Silva <nuno.silva@canvasmedical.com>

- Let Assess diagnose new conditions
  ([#1910](https://github.com/canvas-medical/canvas-plugins/pull/1910),
  [`d727d79`](https://github.com/canvas-medical/canvas-plugins/commit/d727d7934489dfdda72be7aaca216f9e98b94c83))

- **sdk**: Add sanitize_html for rendering untrusted HTML in plugins
  ([#1898](https://github.com/canvas-medical/canvas-plugins/pull/1898),
  [`b8f5732`](https://github.com/canvas-medical/canvas-plugins/commit/b8f5732794aff0cb66767a9c98619aa690e0ede8))


## v0.245.0 (2026-10-08)

### Features

- **data**: Expose missing file fields on SDK data models
  ([#1916](https://github.com/canvas-medical/canvas-plugins/pull/1916),
  [`b03778e`](https://github.com/canvas-medical/canvas-plugins/commit/b03778e40d90693c3bc27dce712c3f1bd9a7a740))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: Claude Opus 5.5 <noreply@anthropic.com>

Co-authored-by: Michela Iannaccone <mbiannaccone@gmail.com>


## v0.244.0 (2026-10-08)

### Features

- Add portal default homepage application
  ([#1918](https://github.com/canvas-medical/canvas-plugins/pull/1918),
  [`e31e763`](https://github.com/canvas-medical/canvas-plugins/commit/e31e763143a07c0530a3169d4ddfc2cb8d4b870f))

- **cli**: Sign in to and deploy plugins through Canvas Platform, with catalog listings, deprecating
  credentials.ini ([#1912](https://github.com/canvas-medical/canvas-plugins/pull/1912),
  [`5f31357`](https://github.com/canvas-medical/canvas-plugins/commit/5f313579d9b04742fcadc62318b37ea8fc988c22))

Co-authored-by: Claude Opus 5.5 (1M context) <noreply@anthropic.com>

Co-authored-by: canvas-sisyphus[bot] <281418598+canvas-sisyphus[bot]@users.noreply.github.com>

Co-authored-by: Beau Gunderson <beau@beaugunderson.com>


## v0.243.0 (2026-10-07)

### Features

- Add google_calendar to the provider menu configuration items
  ([#1917](https://github.com/canvas-medical/canvas-plugins/pull/1917),
  [`125ac30`](https://github.com/canvas-medical/canvas-plugins/commit/125ac300e428db54aef34a8ab78b633fb951a07d))

- Add new scopes to embedded applications
  ([#1883](https://github.com/canvas-medical/canvas-plugins/pull/1883),
  [`87025a4`](https://github.com/canvas-medical/canvas-plugins/commit/87025a441029957318785a15807e78f5ebafbe3c))


## v0.242.0 (2026-10-06)

### Features

- Expose plugin event registry to home-app
  ([#1512](https://github.com/canvas-medical/canvas-plugins/pull/1512),
  [`af4fcee`](https://github.com/canvas-medical/canvas-plugins/commit/af4fceed04d32a3d40767f0a72d5eeaf6c604173))

### Performance Improvements

- Drop the redundant plugins.executions counter
  ([#1906](https://github.com/canvas-medical/canvas-plugins/pull/1906),
  [`8f23405`](https://github.com/canvas-medical/canvas-plugins/commit/8f23405861822aae9176c711e509f152ea56580f))


## v0.241.0 (2026-10-06)

### Features

- Add CLAIM_BALANCE_CHANGED event type
  ([#1908](https://github.com/canvas-medical/canvas-plugins/pull/1908),
  [`92af20a`](https://github.com/canvas-medical/canvas-plugins/commit/92af20a8e63956ea57d69340c50f6ac9deee8ef8))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: Michela Iannaccone <mbiannaccone@gmail.com>

- Allow secrets, bisect, re.I, urlsafe base64, Length and DatabaseError in the sandbox
  ([#1901](https://github.com/canvas-medical/canvas-plugins/pull/1901),
  [`dc3e630`](https://github.com/canvas-medical/canvas-plugins/commit/dc3e6307f823a638e2feed8bef1c17019bea5638))


## v0.240.0 (2026-10-01)

### Features

- Add note custom content ([#1894](https://github.com/canvas-medical/canvas-plugins/pull/1894),
  [`124fd69`](https://github.com/canvas-medical/canvas-plugins/commit/124fd6926c3d58682cc6170b96cd244071be1ef4))


## v0.239.0 (2026-09-30)

### Features

- Let a LaunchModalEffect be blocking with dismissible=False
  ([#1907](https://github.com/canvas-medical/canvas-plugins/pull/1907),
  [`e94e0a7`](https://github.com/canvas-medical/canvas-plugins/commit/e94e0a74fc18775cb516080fa0474aec4eeca626))


## v0.238.0 (2026-09-30)

### Features

- Add a patient portal document downloaded event
  ([#1902](https://github.com/canvas-medical/canvas-plugins/pull/1902),
  [`be9a3e4`](https://github.com/canvas-medical/canvas-plugins/commit/be9a3e4258ace6a579de1c0ed073c7202fde8c9a))


## v0.237.0 (2026-09-29)

### Features

- **data**: Expose fax delivery status for all faxable documents
  ([#1904](https://github.com/canvas-medical/canvas-plugins/pull/1904),
  [`994eb85`](https://github.com/canvas-medical/canvas-plugins/commit/994eb855eb6e15656afb538d9a53b576afd3c259))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: Claude Opus 5.5 <noreply@anthropic.com>

Co-authored-by: Michela Iannaccone <mbiannaccone@gmail.com>


## v0.236.1 (2026-09-29)

### Bug Fixes

- Add claim_line_item to line item transactions
  ([#1892](https://github.com/canvas-medical/canvas-plugins/pull/1892),
  [`23dab2c`](https://github.com/canvas-medical/canvas-plugins/commit/23dab2c07aa68675d64a868fc4f182d605f1441d))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: Claude Opus 5.5 <noreply@anthropic.com>

Co-authored-by: Michela Iannaccone <michela.iannaccone@canvasmedical.com>

Co-authored-by: canvas-sisyphus[bot] <281418598+canvas-sisyphus[bot]@users.noreply.github.com>

Co-authored-by: Michela Iannaccone <mbiannaccone@gmail.com>


## v0.236.0 (2026-09-29)

### Bug Fixes

- Execute each handler module once per plugin load
  ([#1816](https://github.com/canvas-medical/canvas-plugins/pull/1816),
  [`bfc7c9c`](https://github.com/canvas-medical/canvas-plugins/commit/bfc7c9cb7a3655e44ef2eaeee45aee0b9cef2774))

### Features

- Add a patient portal post-login event
  ([#1895](https://github.com/canvas-medical/canvas-plugins/pull/1895),
  [`5a0fd73`](https://github.com/canvas-medical/canvas-plugins/commit/5a0fd73b7a9675ba80d4932fcdb09ddf583d003f))

### Testing

- Call sandbox_plugin_handlers in the shared-module loader tests
  ([#1896](https://github.com/canvas-medical/canvas-plugins/pull/1896),
  [`1829c45`](https://github.com/canvas-medical/canvas-plugins/commit/1829c45234f1ac54fc1dbb37873ac3c69446079b))


## v0.235.0 (2026-09-25)

### Features

- **data**: Add receipt to the data module
  ([#1877](https://github.com/canvas-medical/canvas-plugins/pull/1877),
  [`7cbd4e1`](https://github.com/canvas-medical/canvas-plugins/commit/7cbd4e17393d9b99001d7fcce70cfc26312b9b70))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: canvas-sisyphus[bot] <281418598+canvas-sisyphus[bot]@users.noreply.github.com>

Co-authored-by: Michela Iannaccone <mbiannaccone@gmail.com>

Co-authored-by: Claude Opus 5.5 <noreply@anthropic.com>


## v0.234.1 (2026-09-25)

### Bug Fixes

- Make line item transaction active() usable and correct two field types
  ([#1891](https://github.com/canvas-medical/canvas-plugins/pull/1891),
  [`82c32ad`](https://github.com/canvas-medical/canvas-plugins/commit/82c32ad9d6169bea87874ef55483404ce7045ecf))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: Michela Iannaccone <mbiannaccone@gmail.com>


## v0.234.0 (2026-09-25)

### Features

- **data**: Expose created and modified on timestamped sdk data models
  ([#1888](https://github.com/canvas-medical/canvas-plugins/pull/1888),
  [`3d0dca9`](https://github.com/canvas-medical/canvas-plugins/commit/3d0dca913119615a84918b48b60b627cfb8b2738))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: canvas-sisyphus[bot] <281418598+canvas-sisyphus[bot]@users.noreply.github.com>

Co-authored-by: Michela Iannaccone <mbiannaccone@gmail.com>


## v0.233.0 (2026-09-25)

### Features

- Refuse assessed conditions in RemovePastMedicalHistoryCommand and add
  RemovePastMedicalHistoryEvent
  ([#1893](https://github.com/canvas-medical/canvas-plugins/pull/1893),
  [`a3cb915`](https://github.com/canvas-medical/canvas-plugins/commit/a3cb9159d1b4dbae805ee7febb4d44683c05659e))


## v0.232.0 (2026-09-24)

### Features

- **data**: Add clipboard command anchor to the data module
  ([#1887](https://github.com/canvas-medical/canvas-plugins/pull/1887),
  [`4500e8c`](https://github.com/canvas-medical/canvas-plugins/commit/4500e8c6afc587befc36e57103db3c6ffde57351))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: Michela Iannaccone <mbiannaccone@gmail.com>


## v0.231.0 (2026-09-24)

### Features

- **data**: Add custom command and plugin_command accessor to the data module
  ([#1870](https://github.com/canvas-medical/canvas-plugins/pull/1870),
  [`6c62435`](https://github.com/canvas-medical/canvas-plugins/commit/6c6243527121162c3fe7049744b2755f4059305e))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: canvas-sisyphus[bot] <281418598+canvas-sisyphus[bot]@users.noreply.github.com>

Co-authored-by: Claude Opus 5.5 <noreply@anthropic.com>

Co-authored-by: Michela Iannaccone <mbiannaccone@gmail.com>


## v0.230.0 (2026-09-24)

### Features

- Add a "Remove Past Medical History" SDK command
  ([#1886](https://github.com/canvas-medical/canvas-plugins/pull/1886),
  [`cade9ed`](https://github.com/canvas-medical/canvas-plugins/commit/cade9ed3db07bd5ec4b24e9cf0c895653e958487))

- Add an "Add Condition" SDK command
  ([#1871](https://github.com/canvas-medical/canvas-plugins/pull/1871),
  [`b74a1ef`](https://github.com/canvas-medical/canvas-plugins/commit/b74a1ef9fc1dd30e42508d631d0921879a6e3d0b))


## v0.229.0 (2026-09-22)

### Bug Fixes

- Reload plugins without dropping their routes mid-reload
  ([#1811](https://github.com/canvas-medical/canvas-plugins/pull/1811),
  [`3fbe496`](https://github.com/canvas-medical/canvas-plugins/commit/3fbe496a769915d7fddc91059e35733f5d9cf79f))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: canvas-sisyphus[bot] <281418598+canvas-sisyphus[bot]@users.noreply.github.com>

Co-authored-by: David Jantzen <david.jantzen@canvasmedical.com>

Co-authored-by: Claude Opus 5 (1M context) <noreply@anthropic.com>

### Documentation

- Cr-init short_help names the 'origin' remote
  ([#1889](https://github.com/canvas-medical/canvas-plugins/pull/1889),
  [`33f6483`](https://github.com/canvas-medical/canvas-plugins/commit/33f6483bdb4773213e875c16c6de5846920c0d6f))

Co-authored-by: Claude Opus 5 (1M context) <noreply@anthropic.com>

### Features

- Headless deploy CLI for Control Room (KOALA-5923)
  ([#1820](https://github.com/canvas-medical/canvas-plugins/pull/1820),
  [`070daa4`](https://github.com/canvas-medical/canvas-plugins/commit/070daa46fef5c76ce26d52def13aaf874fdc761c))

Co-authored-by: Claude Opus 4.8 (1M context) <noreply@anthropic.com>

Co-authored-by: canvas-sisyphus[bot] <281418598+canvas-sisyphus[bot]@users.noreply.github.com>


## v0.228.0 (2026-09-18)

### Features

- **utils**: Add a utility that returns a patient's portal login link
  ([#1878](https://github.com/canvas-medical/canvas-plugins/pull/1878),
  [`3757466`](https://github.com/canvas-medical/canvas-plugins/commit/37574663d078fcb35f14ecb516d19da433a0eae0))


## v0.227.0 (2026-09-18)

### Features

- Add effect to create a questionnaire
  ([#1879](https://github.com/canvas-medical/canvas-plugins/pull/1879),
  [`638a358`](https://github.com/canvas-medical/canvas-plugins/commit/638a35847c459bbca2e02b4b4264dbc0074245aa))


## v0.226.1 (2026-09-16)

### Bug Fixes

- Note body property for v2 notes
  ([#1885](https://github.com/canvas-medical/canvas-plugins/pull/1885),
  [`5447c9e`](https://github.com/canvas-medical/canvas-plugins/commit/5447c9e6d697bc45bae02deb6ea8bcb85f69393f))

### Performance Improvements

- **plugin-runner**: Stop logging a line per handler and per event
  ([#1881](https://github.com/canvas-medical/canvas-plugins/pull/1881),
  [`bb0482e`](https://github.com/canvas-medical/canvas-plugins/commit/bb0482e7eb34a35f5f3a2bc889de81b38238102a))


## v0.226.0 (2026-09-14)

### Features

- **data**: Add latest_sig computed property to medication
  ([#1872](https://github.com/canvas-medical/canvas-plugins/pull/1872),
  [`26a646d`](https://github.com/canvas-medical/canvas-plugins/commit/26a646d3cebc453ac3081f30db35dd01661fe21b))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: Claude Opus 4.8 <noreply@anthropic.com>

Co-authored-by: canvas-sisyphus[bot] <281418598+canvas-sisyphus[bot]@users.noreply.github.com>

Co-authored-by: Michela Iannaccone <mbiannaccone@gmail.com>


## v0.225.0 (2026-09-11)

### Features

- Add effect to charge a stored payment card
  ([#1779](https://github.com/canvas-medical/canvas-plugins/pull/1779),
  [`61f7c66`](https://github.com/canvas-medical/canvas-plugins/commit/61f7c66871a095d2d2d204fa308fdc54cc8ec558))


## v0.224.0 (2026-09-11)

### Features

- Link Plan/Procedures commands to a same-note Assessment
  ([#1874](https://github.com/canvas-medical/canvas-plugins/pull/1874),
  [`556b37b`](https://github.com/canvas-medical/canvas-plugins/commit/556b37bbc7dfbb6dffc8093b3320655fd2a2692d))


## v0.223.0 (2026-09-10)

### Features

- **data**: Add group to the data module
  ([#1869](https://github.com/canvas-medical/canvas-plugins/pull/1869),
  [`55d8164`](https://github.com/canvas-medical/canvas-plugins/commit/55d8164bb4003575fb7d5ea037f408bb894ad1f4))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: canvas-sisyphus[bot] <281418598+canvas-sisyphus[bot]@users.noreply.github.com>

Co-authored-by: Michela Iannaccone <mbiannaccone@gmail.com>


## v0.222.0 (2026-09-09)

### Features

- Add phone dial configuration and click events
  ([#1866](https://github.com/canvas-medical/canvas-plugins/pull/1866),
  [`4e7976c`](https://github.com/canvas-medical/canvas-plugins/commit/4e7976c6c0341f5ce95e7e3c5702d78ebcf349f7))


## v0.221.0 (2026-09-09)

### Features

- **data**: Add reference to the data module
  ([#1868](https://github.com/canvas-medical/canvas-plugins/pull/1868),
  [`4e1a47f`](https://github.com/canvas-medical/canvas-plugins/commit/4e1a47feea25fd05026fbebcc2040564074337f2))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: Michela Iannaccone <mbiannaccone@gmail.com>


## v0.220.0 (2026-09-08)

### Chores

- **tests**: Read commands from the note body content for version 2
  ([#1873](https://github.com/canvas-medical/canvas-plugins/pull/1873),
  [`0b6f6ca`](https://github.com/canvas-medical/canvas-plugins/commit/0b6f6ca1ed427b94ef1ec0394f3a2f92e1bc05db))

### Features

- **data**: Add coding gap command events to the data module
  ([#1861](https://github.com/canvas-medical/canvas-plugins/pull/1861),
  [`ea317fa`](https://github.com/canvas-medical/canvas-plugins/commit/ea317fa9ee3fbaa8774116d30c4e7910aeffd95a))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: Michela Iannaccone <mbiannaccone@gmail.com>

Co-authored-by: canvas-sisyphus[bot] <281418598+canvas-sisyphus[bot]@users.noreply.github.com>


## v0.219.1 (2026-09-07)

### Bug Fixes

- Add missing response option date to questionnaire
  ([#1864](https://github.com/canvas-medical/canvas-plugins/pull/1864),
  [`596eb3d`](https://github.com/canvas-medical/canvas-plugins/commit/596eb3d8be449d05453080baff9e56bdab7c8525))


## v0.219.0 (2026-09-02)

### Features

- Add support for note v2 ([#1865](https://github.com/canvas-medical/canvas-plugins/pull/1865),
  [`1723ae2`](https://github.com/canvas-medical/canvas-plugins/commit/1723ae227a88741bc80ab1b5f914b30d20af140c))


## v0.218.0 (2026-09-02)

### Features

- Add plugin automations ([#1845](https://github.com/canvas-medical/canvas-plugins/pull/1845),
  [`2b293df`](https://github.com/canvas-medical/canvas-plugins/commit/2b293dfa92094fb7f9438c5ccfdea04686d7bb3b))


## v0.217.1 (2026-09-01)

### Bug Fixes

- **data**: Report NOT_APPLICABLE eligibility status for self-pay coverages
  ([#1855](https://github.com/canvas-medical/canvas-plugins/pull/1855),
  [`d7908f9`](https://github.com/canvas-medical/canvas-plugins/commit/d7908f9632d718beaf75d57fc47ff01ab9547036))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: Michela Iannaccone <mbiannaccone@gmail.com>

Co-authored-by: canvas-sisyphus[bot] <281418598+canvas-sisyphus[bot]@users.noreply.github.com>


## v0.217.0 (2026-09-01)

### Features

- Add docked panes ([#1814](https://github.com/canvas-medical/canvas-plugins/pull/1814),
  [`69c4ec4`](https://github.com/canvas-medical/canvas-plugins/commit/69c4ec44a9e000db6fd792b9194228d2e5a55894))


## v0.216.1 (2026-09-01)

### Bug Fixes

- **data**: Make prescription change request identifiable
  ([#1863](https://github.com/canvas-medical/canvas-plugins/pull/1863),
  [`a702719`](https://github.com/canvas-medical/canvas-plugins/commit/a7027197ac564b0084fdaea217c85f8c0f387391))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>


## v0.216.0 (2026-09-01)

### Features

- **data**: Add prescription change response to the data module
  ([#1860](https://github.com/canvas-medical/canvas-plugins/pull/1860),
  [`dcd7605`](https://github.com/canvas-medical/canvas-plugins/commit/dcd76052789600aa28b2cdff8d64f6fc09f43218))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: Claude Opus 4.8 <noreply@anthropic.com>

Co-authored-by: canvas-sisyphus[bot] <281418598+canvas-sisyphus[bot]@users.noreply.github.com>

Co-authored-by: Michela Iannaccone <michela.iannaccone@canvasmedical.com>

Co-authored-by: Michela Iannaccone <mbiannaccone@gmail.com>


## v0.215.0 (2026-09-01)

### Features

- **data**: Add cancel prescription response to the data module
  ([#1862](https://github.com/canvas-medical/canvas-plugins/pull/1862),
  [`8a61e36`](https://github.com/canvas-medical/canvas-plugins/commit/8a61e36a21a4543358d3f473279690f242029ede))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: canvas-sisyphus[bot] <281418598+canvas-sisyphus[bot]@users.noreply.github.com>


## v0.214.0 (2026-09-01)

### Features

- **data**: Add cancel prescription to the data module
  ([#1859](https://github.com/canvas-medical/canvas-plugins/pull/1859),
  [`6d75bbb`](https://github.com/canvas-medical/canvas-plugins/commit/6d75bbbf3b84e645a41072fb218f06723dce8f3f))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: canvas-sisyphus[bot] <281418598+canvas-sisyphus[bot]@users.noreply.github.com>


## v0.213.1 (2026-08-31)

### Bug Fixes

- **data**: Resolve find() FieldError on singular coding accessor
  ([#1854](https://github.com/canvas-medical/canvas-plugins/pull/1854),
  [`e2e637e`](https://github.com/canvas-medical/canvas-plugins/commit/e2e637e98c8ed8d655f3bfee1c1571792b43a129))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: Michela Iannaccone <mbiannaccone@gmail.com>


## v0.213.0 (2026-08-31)

### Features

- Add date question type to questionnaire command
  ([#1805](https://github.com/canvas-medical/canvas-plugins/pull/1805),
  [`3e091e0`](https://github.com/canvas-medical/canvas-plugins/commit/3e091e07d51a9487a7b57afd7fa1f0a373a2f3e0))


## v0.212.1 (2026-08-31)

### Bug Fixes

- Add optional id to allergy and update goal command ids
  ([#1858](https://github.com/canvas-medical/canvas-plugins/pull/1858),
  [`80b8a94`](https://github.com/canvas-medical/canvas-plugins/commit/80b8a94a0cead34a508e9f8d6ed500171f4dac96))


## v0.212.0 (2026-08-29)

### Features

- **data**: Add follow up to the data module
  ([#1857](https://github.com/canvas-medical/canvas-plugins/pull/1857),
  [`245e524`](https://github.com/canvas-medical/canvas-plugins/commit/245e524e46657bb6a93464e625d10f952a2fc889))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: canvas-sisyphus[bot] <281418598+canvas-sisyphus[bot]@users.noreply.github.com>

Co-authored-by: Michela Iannaccone <mbiannaccone@gmail.com>


## v0.211.0 (2026-08-28)

### Features

- **data**: Add remove allergy event to the data module
  ([#1853](https://github.com/canvas-medical/canvas-plugins/pull/1853),
  [`13b0c04`](https://github.com/canvas-medical/canvas-plugins/commit/13b0c04ddbe5edb0b052f1ab97892bf7c5172beb))

Signed-off-by: Michela Iannaccone <mbiannaccone@gmail.com>

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: Michela Iannaccone <mbiannaccone@gmail.com>


## v0.210.0 (2026-08-28)

### Features

- **data**: Add resolve condition event to the data module
  ([#1852](https://github.com/canvas-medical/canvas-plugins/pull/1852),
  [`042ca44`](https://github.com/canvas-medical/canvas-plugins/commit/042ca44353ccc0f4fee3ad66d4a1ece094027bd5))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: Michela Iannaccone <mbiannaccone@gmail.com>


## v0.209.0 (2026-08-28)

### Features

- **data**: Add reason for visit anchor to the data module
  ([#1851](https://github.com/canvas-medical/canvas-plugins/pull/1851),
  [`c9bae42`](https://github.com/canvas-medical/canvas-plugins/commit/c9bae420af7eef270585b929c01f50cfa3b8be42))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: canvas-sisyphus[bot] <281418598+canvas-sisyphus[bot]@users.noreply.github.com>

Co-authored-by: Michela Iannaccone <mbiannaccone@gmail.com>


## v0.208.0 (2026-08-28)

### Features

- **data**: Add plan to the data module
  ([#1848](https://github.com/canvas-medical/canvas-plugins/pull/1848),
  [`79d22a1`](https://github.com/canvas-medical/canvas-plugins/commit/79d22a1e6f26481c01e0cecca7a2033343af1304))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: Claude Opus 4.8 <noreply@anthropic.com>

Co-authored-by: Michela Iannaccone <michela.iannaccone@canvasmedical.com>

Co-authored-by: Michela Iannaccone <mbiannaccone@gmail.com>


## v0.207.0 (2026-08-27)

### Features

- Command api base ([#1819](https://github.com/canvas-medical/canvas-plugins/pull/1819),
  [`7c002b7`](https://github.com/canvas-medical/canvas-plugins/commit/7c002b70c927f3c73c1deb70b9127ec4b79889d7))


## v0.206.2 (2026-08-27)

### Bug Fixes

- Check the condition being resolved belongs to the command's patient
  ([#1825](https://github.com/canvas-medical/canvas-plugins/pull/1825),
  [`cea15cb`](https://github.com/canvas-medical/canvas-plugins/commit/cea15cbfb8c39143057f17778d55db9587f5c3c5))


## v0.206.1 (2026-08-27)

### Bug Fixes

- Check the medication being stopped belongs to the command's patient
  ([#1832](https://github.com/canvas-medical/canvas-plugins/pull/1832),
  [`f6d67da`](https://github.com/canvas-medical/canvas-plugins/commit/f6d67da0c2736873e77fc25bcf0e3b3a394591be))


## v0.206.0 (2026-08-27)

### Features

- Add alternative way to add answers to questionnaires
  ([#1856](https://github.com/canvas-medical/canvas-plugins/pull/1856),
  [`0d3751b`](https://github.com/canvas-medical/canvas-plugins/commit/0d3751b67793ddc45b5e7fe0c752b95829e3c22b))


## v0.205.3 (2026-08-27)

### Bug Fixes

- Check the allergy being removed belongs to the command's patient
  ([#1833](https://github.com/canvas-medical/canvas-plugins/pull/1833),
  [`d31fcc6`](https://github.com/canvas-medical/canvas-plugins/commit/d31fcc629999f49fc17cf5a78511bfa27844aa20))


## v0.205.2 (2026-08-27)

### Bug Fixes

- Check the goal being updated belongs to the command's patient
  ([#1835](https://github.com/canvas-medical/canvas-plugins/pull/1835),
  [`326f50c`](https://github.com/canvas-medical/canvas-plugins/commit/326f50c83ece157fe1c228477f71c09254998371))


## v0.205.1 (2026-08-27)

### Bug Fixes

- Check reviewed reports belong to the command's patient
  ([#1842](https://github.com/canvas-medical/canvas-plugins/pull/1842),
  [`dc0bf65`](https://github.com/canvas-medical/canvas-plugins/commit/dc0bf65fe61a16280b7e061c0857e8723ab1ef99))


## v0.205.0 (2026-08-25)

### Features

- Immunize command ([#1847](https://github.com/canvas-medical/canvas-plugins/pull/1847),
  [`51b7f3e`](https://github.com/canvas-medical/canvas-plugins/commit/51b7f3e95154c25c16afd73584a04ed51c47f67f))


## v0.204.0 (2026-08-24)

### Features

- **data**: Add vital signs to the data module
  ([#1849](https://github.com/canvas-medical/canvas-plugins/pull/1849),
  [`8e3d5c4`](https://github.com/canvas-medical/canvas-plugins/commit/8e3d5c4f2677641e7666599f3e738d560460f616))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: canvas-sisyphus[bot] <281418598+canvas-sisyphus[bot]@users.noreply.github.com>

Co-authored-by: Michela Iannaccone <mbiannaccone@gmail.com>


## v0.203.1 (2026-08-24)

### Bug Fixes

- Bound the lab order comment when an effect is built
  ([#1843](https://github.com/canvas-medical/canvas-plugins/pull/1843),
  [`b1dc284`](https://github.com/canvas-medical/canvas-plugins/commit/b1dc284dde4798b2fc8d60f503b8ae6531465c13))


## v0.203.0 (2026-08-21)

### Features

- **data**: Expose HistoryOfPresentIllness in the data module
  ([#1841](https://github.com/canvas-medical/canvas-plugins/pull/1841),
  [`1aaa96b`](https://github.com/canvas-medical/canvas-plugins/commit/1aaa96b4707a9d834627b964fba057eec11d1fda))

Signed-off-by: Michela Iannaccone <mbiannaccone@gmail.com>

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: canvas-sisyphus[bot] <281418598+canvas-sisyphus[bot]@users.noreply.github.com>

Co-authored-by: Michela Iannaccone <mbiannaccone@gmail.com>

Co-authored-by: Michela Iannaccone <michela.iannaccone@canvasmedical.com>

Co-authored-by: Claude Opus 4.8 <noreply@anthropic.com>


## v0.202.0 (2026-08-21)

### Features

- **data**: Add procedure to the data module
  ([#1846](https://github.com/canvas-medical/canvas-plugins/pull/1846),
  [`7f7f77d`](https://github.com/canvas-medical/canvas-plugins/commit/7f7f77d1760d503b0282e94adcebaffd38bfc1ac))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: canvas-sisyphus[bot] <281418598+canvas-sisyphus[bot]@users.noreply.github.com>

Co-authored-by: Michela Iannaccone <mbiannaccone@gmail.com>


## v0.201.0 (2026-08-21)

### Features

- **data**: Expose eligibility response and request in the data module
  ([#1844](https://github.com/canvas-medical/canvas-plugins/pull/1844),
  [`f33e159`](https://github.com/canvas-medical/canvas-plugins/commit/f33e15937e7d257c601776e57e57ed894a0f367f))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: canvas-sisyphus[bot] <281418598+canvas-sisyphus[bot]@users.noreply.github.com>


## v0.200.2 (2026-08-19)

### Bug Fixes

- Bound the prescription text and counts when an effect is built
  ([#1822](https://github.com/canvas-medical/canvas-plugins/pull/1822),
  [`eee1011`](https://github.com/canvas-medical/canvas-plugins/commit/eee1011394524e096f03b7c869f4a24c5ce2daa5))


## v0.200.1 (2026-08-19)

### Bug Fixes

- Check the goal being closed belongs to the command's patient
  ([#1834](https://github.com/canvas-medical/canvas-plugins/pull/1834),
  [`f458efe`](https://github.com/canvas-medical/canvas-plugins/commit/f458efed87fe24548872beb5b0412ee64c5d5785))


## v0.200.0 (2026-08-19)

### Features

- **data**: Expose FamilyHistory in the data module
  ([#1840](https://github.com/canvas-medical/canvas-plugins/pull/1840),
  [`860e2ab`](https://github.com/canvas-medical/canvas-plugins/commit/860e2abb95f0e5cfc1fcfe480c809435ccf665b2))

Signed-off-by: Michela Iannaccone <mbiannaccone@gmail.com>

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: Michela Iannaccone <mbiannaccone@gmail.com>

Co-authored-by: canvas-sisyphus[bot] <281418598+canvas-sisyphus[bot]@users.noreply.github.com>


## v0.199.1 (2026-08-19)

### Bug Fixes

- Bound the update diagnosis text fields when an effect is built
  ([#1827](https://github.com/canvas-medical/canvas-plugins/pull/1827),
  [`3f6f950`](https://github.com/canvas-medical/canvas-plugins/commit/3f6f950929dec8442f07f9e3d38621960cbbbd29))


## v0.199.0 (2026-08-18)

### Features

- **data**: Expose UpdateGoal in the data module
  ([#1836](https://github.com/canvas-medical/canvas-plugins/pull/1836),
  [`ce3cb52`](https://github.com/canvas-medical/canvas-plugins/commit/ce3cb526b09ef9ff5e0b2ef8a00a8a66427d77a7))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: Michela Iannaccone <mbiannaccone@gmail.com>

Co-authored-by: Claude Opus 4.8 <noreply@anthropic.com>

Co-authored-by: Michela Iannaccone <michela.iannaccone@canvasmedical.com>


## v0.198.7 (2026-08-18)

### Bug Fixes

- Add patient validation to change medication command
  ([#1823](https://github.com/canvas-medical/canvas-plugins/pull/1823),
  [`24aa3c5`](https://github.com/canvas-medical/canvas-plugins/commit/24aa3c549cd2add2395ea5f5a528f4ea0ca39aad))


## v0.198.6 (2026-08-18)

### Bug Fixes

- Hold the allergy narrative to the length the record accepts
  ([#1826](https://github.com/canvas-medical/canvas-plugins/pull/1826),
  [`30c6bde`](https://github.com/canvas-medical/canvas-plugins/commit/30c6bdeaf2bc6904270a8e02192868c7145b913e))


## v0.198.5 (2026-08-18)

### Bug Fixes

- Hold the imaging order text fields to the length the record accepts
  ([#1828](https://github.com/canvas-medical/canvas-plugins/pull/1828),
  [`f04dabe`](https://github.com/canvas-medical/canvas-plugins/commit/f04dabe0f59477c95617c4efc8cb59728fb0d4fb))


## v0.198.4 (2026-08-18)

### Bug Fixes

- Hold the family history note to the length the record accepts
  ([#1829](https://github.com/canvas-medical/canvas-plugins/pull/1829),
  [`a993d7b`](https://github.com/canvas-medical/canvas-plugins/commit/a993d7b70d849da3e87cac6a58b03cf1e6a90181))


## v0.198.3 (2026-08-18)

### Bug Fixes

- Hold the immunization statement comments to the length the record accepts
  ([#1831](https://github.com/canvas-medical/canvas-plugins/pull/1831),
  [`2ac5586`](https://github.com/canvas-medical/canvas-plugins/commit/2ac558623e88cfc10ff845fe5957c8646956fe59))


## v0.198.2 (2026-08-18)

### Bug Fixes

- Hold the medication statement sig to the length the record accepts
  ([#1830](https://github.com/canvas-medical/canvas-plugins/pull/1830),
  [`f8fae01`](https://github.com/canvas-medical/canvas-plugins/commit/f8fae018036c2f0a3129305378a567b6c6ad94cc))

### Continuous Integration

- Add publish-only path to re-publish an existing tag
  ([#1837](https://github.com/canvas-medical/canvas-plugins/pull/1837),
  [`594bb66`](https://github.com/canvas-medical/canvas-plugins/commit/594bb662afdc03371cf8b8ce13b5a0837b57f191))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

- Create the github release when re-publishing a tag
  ([#1839](https://github.com/canvas-medical/canvas-plugins/pull/1839),
  [`22c6cf2`](https://github.com/canvas-medical/canvas-plugins/commit/22c6cf2a32ee57094ce922e02ba424f9756c660e))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

- Fix github release upload on the publish-only path
  ([#1838](https://github.com/canvas-medical/canvas-plugins/pull/1838),
  [`dfca974`](https://github.com/canvas-medical/canvas-plugins/commit/dfca974f0256da769cf28969b84130cd3bd21b2b))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>


## v0.198.1 (2026-08-17)

### Bug Fixes

- Flag all type() calls and augmented assignment to attributes
  ([#1824](https://github.com/canvas-medical/canvas-plugins/pull/1824),
  [`f724692`](https://github.com/canvas-medical/canvas-plugins/commit/f7246921d20528a47e8702cd6fc30d313274bbee))


## v0.198.0 (2026-08-17)

### Features

- **data**: Expose signed consent documents on patient consent
  ([#1818](https://github.com/canvas-medical/canvas-plugins/pull/1818),
  [`6952ba5`](https://github.com/canvas-medical/canvas-plugins/commit/6952ba5e9918d26b4b42f52416a8298c1c5cb96f))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: Claude Opus 4.8 <noreply@anthropic.com>

Co-authored-by: Michela Iannaccone <mbiannaccone@gmail.com>

Co-authored-by: canvas-sisyphus[bot] <281418598+canvas-sisyphus[bot]@users.noreply.github.com>


## v0.197.0 (2026-08-14)

### Features

- Support related-patient contacts and expose contact read models
  ([#1813](https://github.com/canvas-medical/canvas-plugins/pull/1813),
  [`e414cec`](https://github.com/canvas-medical/canvas-plugins/commit/e414cec0fba1b7c1f2ee24097a362754de7255c8))

Signed-off-by: Reba Magier <reba.magier@canvasmedical.com>

Co-authored-by: canvas-sisyphus[bot] <281418598+canvas-sisyphus[bot]@users.noreply.github.com>

Co-authored-by: Reba Magier <reba.magier@canvasmedical.com>

Co-authored-by: Claude Opus 5 (1M context) <noreply@anthropic.com>


## v0.196.1 (2026-08-13)

### Bug Fixes

- Don't reject assess condition when the target note isn't persisted yet
  ([#1821](https://github.com/canvas-medical/canvas-plugins/pull/1821),
  [`423a7b9`](https://github.com/canvas-medical/canvas-plugins/commit/423a7b9c3b2510ec7d5c7182aa5e458358d38acf))

Signed-off-by: Rui Batista <103107926+ruipbatista@users.noreply.github.com>


## v0.196.0 (2026-08-11)

### Features

- **data**: Expose DocumentReference related_object
  ([#1812](https://github.com/canvas-medical/canvas-plugins/pull/1812),
  [`0ee6004`](https://github.com/canvas-medical/canvas-plugins/commit/0ee600449b0781c3b84d024461fc4de473c16358))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: Claude Opus 4.8 <noreply@anthropic.com>

Co-authored-by: Michela Iannaccone <mbiannaccone@gmail.com>

Co-authored-by: canvas-sisyphus[bot] <281418598+canvas-sisyphus[bot]@users.noreply.github.com>


## v0.195.2 (2026-08-11)

### Bug Fixes

- Enforce max length for today_assessment field in the diagnose command
  ([#1815](https://github.com/canvas-medical/canvas-plugins/pull/1815),
  [`c949668`](https://github.com/canvas-medical/canvas-plugins/commit/c949668a28704fb0e44d4503401eed31ba8e94f1))


## v0.195.1 (2026-08-11)

### Bug Fixes

- Assess command validations ([#1817](https://github.com/canvas-medical/canvas-plugins/pull/1817),
  [`2a641c2`](https://github.com/canvas-medical/canvas-plugins/commit/2a641c26a40668860041c4c8d901851f2471be99))


## v0.195.0 (2026-08-10)

### Features

- **data**: Add patient administrative document data model
  ([#1807](https://github.com/canvas-medical/canvas-plugins/pull/1807),
  [`2b64baf`](https://github.com/canvas-medical/canvas-plugins/commit/2b64baf6253561e1c4358e2fad5e54f0e9eb538c))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: Claude Opus 4.8 <noreply@anthropic.com>

Co-authored-by: Michela Iannaccone <mbiannaccone@gmail.com>


## v0.194.0 (2026-08-10)

### Features

- Add allowed note types to patient timeline effect
  ([#1803](https://github.com/canvas-medical/canvas-plugins/pull/1803),
  [`ae1edfa`](https://github.com/canvas-medical/canvas-plugins/commit/ae1edfa8d96beed9a514b95a12fb31ffe3fda76f))


## v0.193.0 (2026-08-05)

### Features

- Expose external care team members and their service provider on careteammembership
  ([#1777](https://github.com/canvas-medical/canvas-plugins/pull/1777),
  [`497df92`](https://github.com/canvas-medical/canvas-plugins/commit/497df92a419e84f5d0814adf0b8f49fe0b35b76f))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: canvas-sisyphus[bot] <281418598+canvas-sisyphus[bot]@users.noreply.github.com>

Co-authored-by: Michela Iannaccone <mbiannaccone@gmail.com>


## v0.192.0 (2026-08-05)

### Features

- **effects**: Support writing patient contacts on the Patient effect
  ([#1785](https://github.com/canvas-medical/canvas-plugins/pull/1785),
  [`f01c920`](https://github.com/canvas-medical/canvas-plugins/commit/f01c920e98558d57c2978eab281243d0a9569721))


## v0.191.2 (2026-08-05)

### Bug Fixes

- **data**: Return a resolvable presigned url for imaging report document_url
  ([#1810](https://github.com/canvas-medical/canvas-plugins/pull/1810),
  [`b066e80`](https://github.com/canvas-medical/canvas-plugins/commit/b066e8030bbf9d945bf535e12760fa60327c9369))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: Michela Iannaccone <mbiannaccone@gmail.com>


## v0.191.1 (2026-08-05)

### Bug Fixes

- Skip hidden dirs in unreferenced-handler scan
  ([#1659](https://github.com/canvas-medical/canvas-plugins/pull/1659),
  [`c897b57`](https://github.com/canvas-medical/canvas-plugins/commit/c897b572fde2f5b0dd237bdb363a912112462cdf))

Co-authored-by: Nuno Silva <nuno.silva@canvasmedical.com>


## v0.191.0 (2026-08-05)

### Features

- Provider menu configuration effect to control which items show in the menu
  ([#1804](https://github.com/canvas-medical/canvas-plugins/pull/1804),
  [`22f8d7f`](https://github.com/canvas-medical/canvas-plugins/commit/22f8d7f962dc08de0cbd3468a37c027c45ce6ae8))


## v0.190.0 (2026-08-05)

### Features

- **data**: Add educational material data model
  ([#1806](https://github.com/canvas-medical/canvas-plugins/pull/1806),
  [`b54b6d6`](https://github.com/canvas-medical/canvas-plugins/commit/b54b6d6c5746ef9752ba430d9158cd3a5d9f6faa))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: Claude Opus 4.8 <noreply@anthropic.com>

Co-authored-by: Michela Iannaccone <michela.iannaccone@canvasmedical.com>

Co-authored-by: Michela Iannaccone <mbiannaccone@gmail.com>


## v0.189.0 (2026-08-04)

### Features

- Add supplemental oxygen field to the vitals command
  ([#1794](https://github.com/canvas-medical/canvas-plugins/pull/1794),
  [`8a4e7e4`](https://github.com/canvas-medical/canvas-plugins/commit/8a4e7e4b1a2c88b85d00a45cf8d0c2e09490e341))


## v0.188.0 (2026-08-04)

### Features

- Add customer driver provider directories to SDK
  ([#1798](https://github.com/canvas-medical/canvas-plugins/pull/1798),
  [`c6aeb5c`](https://github.com/canvas-medical/canvas-plugins/commit/c6aeb5cb9e4d25228a60f6d1b4b3aef35a1cf858))

Co-authored-by: Rui Batista <rui.batista@canvasmedical.com>


## v0.187.0 (2026-08-03)

### Features

- **data**: Expose document_url on imaging report
  ([#1802](https://github.com/canvas-medical/canvas-plugins/pull/1802),
  [`5e6c150`](https://github.com/canvas-medical/canvas-plugins/commit/5e6c150b921a51210acd84aa2c34c8d1fcd000af))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: Claude Opus 4.8 <noreply@anthropic.com>

Co-authored-by: Michela Iannaccone <mbiannaccone@gmail.com>


## v0.186.0 (2026-07-31)

### Features

- Add calendar and calendar event lifecycle events
  ([#1735](https://github.com/canvas-medical/canvas-plugins/pull/1735),
  [`e62cb06`](https://github.com/canvas-medical/canvas-plugins/commit/e62cb06eb534daae0b3a4f613780873b8a9a9f13))


## v0.185.0 (2026-07-30)

### Features

- Adds snowflake-connector-python to allowed modules
  ([#1800](https://github.com/canvas-medical/canvas-plugins/pull/1800),
  [`64c6ac0`](https://github.com/canvas-medical/canvas-plugins/commit/64c6ac029cca93ebf1296021b0d2939e8ef6a713))

Co-authored-by: Reba Magier <reba.magier@canvasmedical.com>


## v0.184.0 (2026-07-28)

### Features

- Add lab report effect ([#1769](https://github.com/canvas-medical/canvas-plugins/pull/1769),
  [`f5d669b`](https://github.com/canvas-medical/canvas-plugins/commit/f5d669b67c750707e8c75cf5a3a9b1264934c84f))


## v0.183.0 (2026-07-28)

### Features

- Add redirect effect ([#1780](https://github.com/canvas-medical/canvas-plugins/pull/1780),
  [`640dac5`](https://github.com/canvas-medical/canvas-plugins/commit/640dac5e5142dcd098787d2b0fa2be238aea9bef))


## v0.182.2 (2026-07-27)

### Bug Fixes

- Trigger new release ([#1799](https://github.com/canvas-medical/canvas-plugins/pull/1799),
  [`abfca07`](https://github.com/canvas-medical/canvas-plugins/commit/abfca07169b9cfc1c3a578aedeb4054671e8cf10))

Co-authored-by: Claude Opus 4.8 (1M context) <noreply@anthropic.com>


## v0.182.1 (2026-07-27)

### Bug Fixes

- Rank staff clinical role by privilege level
  ([#1783](https://github.com/canvas-medical/canvas-plugins/pull/1783),
  [`b0d9cc7`](https://github.com/canvas-medical/canvas-plugins/commit/b0d9cc7481e89aebd93a3e57f439b22ff872e6b1))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: Reba Magier <reba.magier@canvasmedical.com>


## v0.182.0 (2026-07-24)

### Features

- Add DocumentReviewDelegation SDK data model and DOCUMENT_DELEGATED event
  ([#1791](https://github.com/canvas-medical/canvas-plugins/pull/1791),
  [`325b832`](https://github.com/canvas-medical/canvas-plugins/commit/325b8323e8fa7e9cffe17f3f080ab4db6841ce76))


## v0.181.0 (2026-07-23)

### Features

- Add change medication model ([#1793](https://github.com/canvas-medical/canvas-plugins/pull/1793),
  [`f097812`](https://github.com/canvas-medical/canvas-plugins/commit/f0978124f7bd40c7c20c121765b460f5f9c24536))


## v0.180.0 (2026-07-23)

### Features

- **data**: Add RefillRequest data model
  ([#1795](https://github.com/canvas-medical/canvas-plugins/pull/1795),
  [`8462eb6`](https://github.com/canvas-medical/canvas-plugins/commit/8462eb65756408df176a1ad6e3381b8fc5362cae))


## v0.179.0 (2026-07-14)

### Features

- Add note state action buttons and note footer configuration
  ([#1770](https://github.com/canvas-medical/canvas-plugins/pull/1770),
  [`ed45b0f`](https://github.com/canvas-medical/canvas-plugins/commit/ed45b0f164ad257319b51522e9eb8fef157c2359))


## v0.178.0 (2026-07-14)

### Features

- Add practice_location_override to PrescribeCommand.send
  ([#1787](https://github.com/canvas-medical/canvas-plugins/pull/1787),
  [`b8fecab`](https://github.com/canvas-medical/canvas-plugins/commit/b8fecab2de6a7bf6de68f88df72033ee697fc159))


## v0.177.0 (2026-07-04)

### Bug Fixes

- Import Effect from canvas_sdk.effects in recurring_appointments handler
  ([#1767](https://github.com/canvas-medical/canvas-plugins/pull/1767),
  [`448c489`](https://github.com/canvas-medical/canvas-plugins/commit/448c489d095a445fef3b4934504a5a755261ce3c))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

### Features

- Static sandbox + Custom Data lint in `canvas validate`
  ([#1784](https://github.com/canvas-medical/canvas-plugins/pull/1784),
  [`07fd7e1`](https://github.com/canvas-medical/canvas-plugins/commit/07fd7e1de3f662ba19269598fd19231a0eebea79))

Co-authored-by: canvas-sisyphus[bot] <281418598+canvas-sisyphus[bot]@users.noreply.github.com>


## v0.176.0 (2026-06-30)

### Features

- Support committed() on all committable command models
  ([#1776](https://github.com/canvas-medical/canvas-plugins/pull/1776),
  [`affe606`](https://github.com/canvas-medical/canvas-plugins/commit/affe60660c05890860de44ac98426a147982cc73))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: Claude Opus 4.8 <noreply@anthropic.com>

Co-authored-by: Michela Iannaccone <mbiannaccone@gmail.com>


## v0.175.0 (2026-06-26)

### Features

- Add eligibility checks to the sdk
  ([#1688](https://github.com/canvas-medical/canvas-plugins/pull/1688),
  [`bd2e860`](https://github.com/canvas-medical/canvas-plugins/commit/bd2e860e5d26ddc0ef0c504556b016ad39aca796))


## v0.174.0 (2026-06-24)

### Features

- Scheduling application ([#1752](https://github.com/canvas-medical/canvas-plugins/pull/1752),
  [`51f8806`](https://github.com/canvas-medical/canvas-plugins/commit/51f8806584154428e6838dec0c681ca86856046d))


## v0.173.0 (2026-06-23)

### Features

- Accept caller-supplied namespace auth keys (KOALA-5738)
  ([#1746](https://github.com/canvas-medical/canvas-plugins/pull/1746),
  [`fd808b9`](https://github.com/canvas-medical/canvas-plugins/commit/fd808b9c7ec4bfe45b8dcdf09c47e5e245368b02))

Co-authored-by: Claude Opus 4.7 (1M context) <noreply@anthropic.com>

- **data**: Add ValueSet find() to Interview/Imaging/Referral + ProtocolOverride helpers
  [KOALA-5892] ([#1773](https://github.com/canvas-medical/canvas-plugins/pull/1773),
  [`bdb7bf1`](https://github.com/canvas-medical/canvas-plugins/commit/bdb7bf1119673afe5a83feb22711ccb91fdc7539))

Co-authored-by: Claude Opus 4.7 (1M context) <noreply@anthropic.com>


## v0.172.0 (2026-06-23)

### Features

- **patient**: Add status, race, and ethnicity fields to patient effect
  ([#1695](https://github.com/canvas-medical/canvas-plugins/pull/1695),
  [`2c72879`](https://github.com/canvas-medical/canvas-plugins/commit/2c72879eb05765e65e9544722c59546fca749497))


## v0.171.0 (2026-06-23)

### Features

- Support a caller-supplied key when creating a patient
  ([#1771](https://github.com/canvas-medical/canvas-plugins/pull/1771),
  [`4f7e03f`](https://github.com/canvas-medical/canvas-plugins/commit/4f7e03f039e3bab139703a973e11883039d54273))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: canvas-sisyphus[bot] <281418598+canvas-sisyphus[bot]@users.noreply.github.com>

Co-authored-by: Michela Iannaccone <michela.iannaccone@canvasmedical.com>

Co-authored-by: Michela Iannaccone <mbiannaccone@gmail.com>


## v0.170.0 (2026-06-23)

### Features

- Add support for supervising provider and incident_to
  ([#1757](https://github.com/canvas-medical/canvas-plugins/pull/1757),
  [`32926d3`](https://github.com/canvas-medical/canvas-plugins/commit/32926d33359ac8f676aa99e11e26eddb2508b97c))


## v0.169.1 (2026-06-17)

### Bug Fixes

- **plugin-runner**: Retry transient install failures instead of disabling [KOALA-5810]
  ([#1765](https://github.com/canvas-medical/canvas-plugins/pull/1765),
  [`bb10d40`](https://github.com/canvas-medical/canvas-plugins/commit/bb10d402422dbd08d8c3fc936413a8b4ed8ab613))

Signed-off-by: David Jantzen <david.jantzen@canvasmedical.com>

Co-authored-by: Claude Opus 4.7 (1M context) <noreply@anthropic.com>


## v0.169.0 (2026-06-16)

### Features

- Add PluginCommand and DjangoContentType SDK data models
  ([#1760](https://github.com/canvas-medical/canvas-plugins/pull/1760),
  [`1aeeb1a`](https://github.com/canvas-medical/canvas-plugins/commit/1aeeb1a02547fe86392240608b4c84b679b96e0b))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: Claude Opus 4.8 <noreply@anthropic.com>

Co-authored-by: Michela Iannaccone <michela.iannaccone@canvasmedical.com>

Co-authored-by: Michela Iannaccone <mbiannaccone@gmail.com>

Co-authored-by: canvas-sisyphus[bot] <281418598+canvas-sisyphus[bot]@users.noreply.github.com>


## v0.168.0 (2026-06-16)

### Features

- Add ChartSectionReview and VisualExamFinding SDK data models
  ([#1759](https://github.com/canvas-medical/canvas-plugins/pull/1759),
  [`95bc678`](https://github.com/canvas-medical/canvas-plugins/commit/95bc678b713b81676fc92eca35dd0937d24b81bb))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: canvas-sisyphus[bot] <281418598+canvas-sisyphus[bot]@users.noreply.github.com>

Co-authored-by: Michela Iannaccone <mbiannaccone@gmail.com>


## v0.167.1 (2026-06-16)

### Bug Fixes

- **sandbox**: Make sandbox compatible with RestrictedPython 8.2
  ([#1766](https://github.com/canvas-medical/canvas-plugins/pull/1766),
  [`ea4c375`](https://github.com/canvas-medical/canvas-plugins/commit/ea4c3754cc518bf369e9e359d896815a4b3186d5))

Co-authored-by: Claude Opus 4.7 (1M context) <noreply@anthropic.com>


## v0.167.0 (2026-06-13)

### Features

- **cli**: Pre-deploy plugin validation (manifest layout check + handler sandbox-load)
  ([#1758](https://github.com/canvas-medical/canvas-plugins/pull/1758),
  [`e02b984`](https://github.com/canvas-medical/canvas-plugins/commit/e02b98424b37a9d12daf4e4f4b474429da1b7e42))


## v0.166.0 (2026-06-12)

### Features

- [koala-1912] - Add fullscript code system
  ([#1689](https://github.com/canvas-medical/canvas-plugins/pull/1689),
  [`dda906b`](https://github.com/canvas-medical/canvas-plugins/commit/dda906bf2987884838c435b2d6d288b1a535e06a))

- **data**: Expose DiagnosticReport linkage on LabReport
  ([#1717](https://github.com/canvas-medical/canvas-plugins/pull/1717),
  [`b7b08d3`](https://github.com/canvas-medical/canvas-plugins/commit/b7b08d3a9b7b30d43c3ef9325b5894a265a75b61))

Co-authored-by: Beau Gunderson <beau.gunderson@canvasmedical.com>

- **data**: Expose LabReportRemark and ImagingReportCoding in the data module
  ([#1754](https://github.com/canvas-medical/canvas-plugins/pull/1754),
  [`e1c8c53`](https://github.com/canvas-medical/canvas-plugins/commit/e1c8c530c75502dec8e10c7d5d1df7cbb6b0631c))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: Michela Iannaccone <michela.iannaccone@canvasmedical.com>

Co-authored-by: Michela Iannaccone <mbiannaccone@gmail.com>


## v0.165.0 (2026-06-09)

### Features

- Adds group_id to the SDK Team model
  ([#1756](https://github.com/canvas-medical/canvas-plugins/pull/1756),
  [`e68cb8e`](https://github.com/canvas-medical/canvas-plugins/commit/e68cb8e329a1499dcbd5f2b9ad7cfb8da864d981))


## v0.164.0 (2026-06-08)

### Bug Fixes

- Exclude node_modules when bundling plugins
  ([#1742](https://github.com/canvas-medical/canvas-plugins/pull/1742),
  [`fe9fe65`](https://github.com/canvas-medical/canvas-plugins/commit/fe9fe65ef104a3b7e253b034146ade98a6c0e167))

### Chores

- Update codecov version ([#1751](https://github.com/canvas-medical/canvas-plugins/pull/1751),
  [`85b06c0`](https://github.com/canvas-medical/canvas-plugins/commit/85b06c01bc623ec79c7e40c3efc40a8e23b1f62a))

### Features

- Add Reference sdk command ([#1704](https://github.com/canvas-medical/canvas-plugins/pull/1704),
  [`4487abd`](https://github.com/canvas-medical/canvas-plugins/commit/4487abd6652bb2db0710e362c00b7a61ed7a4bcb))


## v0.163.1 (2026-06-04)

### Bug Fixes

- Paginate canvas list to return all plugins
  ([#1737](https://github.com/canvas-medical/canvas-plugins/pull/1737),
  [`1fb25e6`](https://github.com/canvas-medical/canvas-plugins/commit/1fb25e606e169a10d45944417d477632268908e4))


## v0.163.0 (2026-06-03)

### Features

- Add application badges ([#1720](https://github.com/canvas-medical/canvas-plugins/pull/1720),
  [`754894f`](https://github.com/canvas-medical/canvas-plugins/commit/754894f51c13f74ff2bb24763124c08ddfce9323))


## v0.162.0 (2026-06-03)

### Features

- Implement PocLabTest command ([#1716](https://github.com/canvas-medical/canvas-plugins/pull/1716),
  [`e7f744c`](https://github.com/canvas-medical/canvas-plugins/commit/e7f744cffeb08412c58af79c7d0a0d2f44f4a1e3))


## v0.161.0 (2026-06-02)

### Features

- Panda-526 add support for task priority
  ([#929](https://github.com/canvas-medical/canvas-plugins/pull/929),
  [`cb95132`](https://github.com/canvas-medical/canvas-plugins/commit/cb9513278e925377892f057f4970db39a9c54a8e))

Signed-off-by: Reba Magier <reba.magier@canvasmedical.com>

Co-authored-by: Reba Magier <reba.magier@canvasmedical.com>

Co-authored-by: Claude Opus 4.7 (1M context) <noreply@anthropic.com>


## v0.160.0 (2026-06-02)

### Features

- Upload files to s3 with simple api
  ([#1675](https://github.com/canvas-medical/canvas-plugins/pull/1675),
  [`5d41655`](https://github.com/canvas-medical/canvas-plugins/commit/5d41655f74d58260b40f9675781ebb7d046a52bb))


## v0.159.0 (2026-06-02)

### Features

- Add custom html to commands ([#1727](https://github.com/canvas-medical/canvas-plugins/pull/1727),
  [`812331a`](https://github.com/canvas-medical/canvas-plugins/commit/812331a0c557a15b4fc929ee83a1472eb5fbca47))


## v0.158.1 (2026-06-01)

### Bug Fixes

- Scope reporting default privileges to canvas_sdk_read_only (SUPPORT-2188)
  ([#1733](https://github.com/canvas-medical/canvas-plugins/pull/1733),
  [`7200e80`](https://github.com/canvas-medical/canvas-plugins/commit/7200e80576d71ee5c8656e3c593f6fffa72a8412))

Co-authored-by: Claude Opus 4.7 (1M context) <noreply@anthropic.com>


## v0.158.0 (2026-06-01)

### Bug Fixes

- Scope simple-api header splitting to list-valued headers
  ([#1709](https://github.com/canvas-medical/canvas-plugins/pull/1709),
  [`4934028`](https://github.com/canvas-medical/canvas-plugins/commit/4934028c62b43c4bd7dba320fb4f5a348b7002f3))

Co-authored-by: canvas-sisyphus[bot] <281418598+canvas-sisyphus[bot]@users.noreply.github.com>

### Features

- Enter in error observations effect
  ([#1696](https://github.com/canvas-medical/canvas-plugins/pull/1696),
  [`b94141e`](https://github.com/canvas-medical/canvas-plugins/commit/b94141ed0e2a4191ba89c567d7e9c344df4a0d01))


## v0.157.0 (2026-05-29)

### Features

- Add missing note state change effects to sdk
  ([#1729](https://github.com/canvas-medical/canvas-plugins/pull/1729),
  [`233d3f2`](https://github.com/canvas-medical/canvas-plugins/commit/233d3f2d1f74de0f71ef8aa9bafb1064616dc6f3))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: Andrew Duane <andrew.duane@canvasmedical.com>


## v0.156.0 (2026-05-27)

### Bug Fixes

- Pass document name string to presigned_url in PatientConsentCoding
  ([#1726](https://github.com/canvas-medical/canvas-plugins/pull/1726),
  [`4ab7a1e`](https://github.com/canvas-medical/canvas-plugins/commit/4ab7a1ee0dc47ee4dd77f9a4ba4e68deb6bcc3c2))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

- Suppress Sentry noise during plugin-runner cold-start redis race (KOALA-5359)
  ([#1705](https://github.com/canvas-medical/canvas-plugins/pull/1705),
  [`5c496ff`](https://github.com/canvas-medical/canvas-plugins/commit/5c496ff18952e6dcb8ffed75b8a00d65aa8d2fda))

Co-authored-by: Claude Opus 4.7 (1M context) <noreply@anthropic.com>

### Chores

- Auto-update pre-commit hooks ([#1723](https://github.com/canvas-medical/canvas-plugins/pull/1723),
  [`319d774`](https://github.com/canvas-medical/canvas-plugins/commit/319d77459a1125b7729f3e88159dbac130c3aebd))

Co-authored-by: mbiannaccone <26937791+mbiannaccone@users.noreply.github.com>

### Features

- Add Instruction and InstructionCoding to canvas_sdk.v1.data
  ([#1722](https://github.com/canvas-medical/canvas-plugins/pull/1722),
  [`50ccaee`](https://github.com/canvas-medical/canvas-plugins/commit/50ccaee805f215d8be76a030fa5379065809c607))

Co-authored-by: Claude Opus 4.7 (1M context) <noreply@anthropic.com>

- Patient chart command buttons configuration
  ([#1678](https://github.com/canvas-medical/canvas-plugins/pull/1678),
  [`2a62c44`](https://github.com/canvas-medical/canvas-plugins/commit/2a62c4441412f7eb1d4bf0aaf1a164722f4326d2))


## v0.155.0 (2026-05-21)

### Features

- Enter in error custom commands
  ([#1697](https://github.com/canvas-medical/canvas-plugins/pull/1697),
  [`a42e76a`](https://github.com/canvas-medical/canvas-plugins/commit/a42e76a076601adf7cbcc0aff8faed7c8ef39a04))


## v0.154.1 (2026-05-20)

### Bug Fixes

- Remove priority from assign document reviewer effect
  ([#1719](https://github.com/canvas-medical/canvas-plugins/pull/1719),
  [`a89c33e`](https://github.com/canvas-medical/canvas-plugins/commit/a89c33eeddf79d440130f423b9c16be8ca16b4c6))


## v0.154.0 (2026-05-19)

### Bug Fixes

- Example plugin for data integration
  ([#1712](https://github.com/canvas-medical/canvas-plugins/pull/1712),
  [`5e3df18`](https://github.com/canvas-medical/canvas-plugins/commit/5e3df18b2f52d9da86f935cd2b0b202f14443744))

### Features

- Expose document field on PatientConsentCoding SDK model
  ([#1624](https://github.com/canvas-medical/canvas-plugins/pull/1624),
  [`24f7820`](https://github.com/canvas-medical/canvas-plugins/commit/24f782021d2710cc7d54f6ae16874ef829047106))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: canvas-sisyphus[bot] <281418598+canvas-sisyphus[bot]@users.noreply.github.com>

Co-authored-by: Andrew Hines <andrew.hines@canvasmedical.com>


## v0.153.0 (2026-05-18)

### Features

- [koala-3744] - add SDK data integration effects
  ([#1517](https://github.com/canvas-medical/canvas-plugins/pull/1517),
  [`b8ddbcb`](https://github.com/canvas-medical/canvas-plugins/commit/b8ddbcb82c7d02496ac32bf3b83908367b7bc786))

Co-authored-by: irfan-vicert <irfan.cajo@vicert.com>

Co-authored-by: Rui Batista <rui.batista@canvasmedical.com>

Co-authored-by: José Magalhães <jose.magalhaes@canvasmedical.com>


## v0.152.0 (2026-05-15)

### Chores

- Auto-update pre-commit hooks ([#1701](https://github.com/canvas-medical/canvas-plugins/pull/1701),
  [`5befc5b`](https://github.com/canvas-medical/canvas-plugins/commit/5befc5bf0c2c30f17578ee59587172dddfb5e326))

### Features

- Add Staff Metadata + Staff External Identifier SDK support
  ([#1660](https://github.com/canvas-medical/canvas-plugins/pull/1660),
  [`1ecde7c`](https://github.com/canvas-medical/canvas-plugins/commit/1ecde7c555c90f48bf06abb56b449faadae8cc65))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: Andrew Duane <andrew.duane@canvasmedical.com>


## v0.151.0 (2026-05-15)

### Features

- Add approve and deny refill commands events
  ([#1698](https://github.com/canvas-medical/canvas-plugins/pull/1698),
  [`426ee34`](https://github.com/canvas-medical/canvas-plugins/commit/426ee349e691c330e01de1004dadc552115ca594))

- Allow clipboard permissions in plugin manifest
  ([#1699](https://github.com/canvas-medical/canvas-plugins/pull/1699),
  [`a72d844`](https://github.com/canvas-medical/canvas-plugins/commit/a72d844db61d2fb4b5a99b9e4ed438a7fbbf672a))

Co-authored-by: aaryanxshah <130312042+aaryanxshah@users.noreply.github.com>

- Expose patient photo model and photo_url property in the SDK
  ([#1690](https://github.com/canvas-medical/canvas-plugins/pull/1690),
  [`9f66388`](https://github.com/canvas-medical/canvas-plugins/commit/9f6638855e7cf2f37f1c10828081d9c1f6ef0348))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: David Jantzen <david.jantzen@canvasmedical.com>


## v0.150.0 (2026-05-14)

### Chores

- Fix integration test ([#1700](https://github.com/canvas-medical/canvas-plugins/pull/1700),
  [`77b7d29`](https://github.com/canvas-medical/canvas-plugins/commit/77b7d29e44e53da2db9e7de89b1297705c0115b6))

### Features

- Filter plugin logs by plugin and handler
  ([#1687](https://github.com/canvas-medical/canvas-plugins/pull/1687),
  [`bfd10ee`](https://github.com/canvas-medical/canvas-plugins/commit/bfd10ee6ad3e6815fd1bc85caf801a2b5f2fb6ab))


## v0.149.0 (2026-05-14)

### Features

- Add visual exam finding command events
  ([#1636](https://github.com/canvas-medical/canvas-plugins/pull/1636),
  [`954f020`](https://github.com/canvas-medical/canvas-plugins/commit/954f020b37151635cecec01afa245ce1e01e360d))


## v0.148.0 (2026-05-14)

### Features

- Expose notes field on condition data model
  ([#1694](https://github.com/canvas-medical/canvas-plugins/pull/1694),
  [`7534c6a`](https://github.com/canvas-medical/canvas-plugins/commit/7534c6a333aebd80b1e1fcf068308fb6f4e8a3b9))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>


## v0.147.0 (2026-05-12)

### Features

- Charting permissions ([#1645](https://github.com/canvas-medical/canvas-plugins/pull/1645),
  [`20d51cf`](https://github.com/canvas-medical/canvas-plugins/commit/20d51cf9368fc4588d2cdaea73cc979e1d832ab0))


## v0.146.1 (2026-05-12)

### Bug Fixes

- Add socket_keepalive to Redis clients
  ([#1609](https://github.com/canvas-medical/canvas-plugins/pull/1609),
  [`7ea1856`](https://github.com/canvas-medical/canvas-plugins/commit/7ea1856a06c04a987daf257a0de5eea1dbfa87a3))

- Don't disable plugins on namespace wait timeout
  ([#1685](https://github.com/canvas-medical/canvas-plugins/pull/1685),
  [`70657af`](https://github.com/canvas-medical/canvas-plugins/commit/70657af4b43be8f127af45d556e840f0833fba88))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: canvas-sisyphus[bot] <281418598+canvas-sisyphus[bot]@users.noreply.github.com>

- Stop displaying plugin secret values in canvas config list
  ([#1692](https://github.com/canvas-medical/canvas-plugins/pull/1692),
  [`a8c0d96`](https://github.com/canvas-medical/canvas-plugins/commit/a8c0d966a91324b7fc88e076aea96167010ac7af))


## v0.146.0 (2026-05-08)

### Bug Fixes

- Include sensitive in PluginSecret raw INSERT (KOALA-5442)
  ([#1683](https://github.com/canvas-medical/canvas-plugins/pull/1683),
  [`afd1bf9`](https://github.com/canvas-medical/canvas-plugins/commit/afd1bf906e3c467c592e473131914c77147ea39b))

### Features

- **cli**: Add variables support and Control Room login/logout (KOALA-4601, KOALA-4550)
  ([#1616](https://github.com/canvas-medical/canvas-plugins/pull/1616),
  [`18f5e7f`](https://github.com/canvas-medical/canvas-plugins/commit/18f5e7faab3d885c935f7bac18fae4119a262f07))


## v0.145.0 (2026-05-08)

### Chores

- Update CODEOWNERS ([#1679](https://github.com/canvas-medical/canvas-plugins/pull/1679),
  [`3b91005`](https://github.com/canvas-medical/canvas-plugins/commit/3b91005038af5b890655ea40f3e44b1261592f22))

Signed-off-by: Andrew Duane <andrew.duane@canvasmedical.com>

### Features

- Add HG overrides, payload event, and external lab ingest (KOALA-4854)
  ([#1680](https://github.com/canvas-medical/canvas-plugins/pull/1680),
  [`928ac93`](https://github.com/canvas-medical/canvas-plugins/commit/928ac936a840ce86d8366cf921b091246f811b54))


## v0.144.0 (2026-05-07)

### Bug Fixes

- Canvas init generates tests that pass out of the box
  ([#1635](https://github.com/canvas-medical/canvas-plugins/pull/1635),
  [`cd47ddb`](https://github.com/canvas-medical/canvas-plugins/commit/cd47ddb757195e753b0d8ee97eef6e0ac347ad98))

Co-authored-by: Ryan Bezman <ryan.bezman@canvasmedical.com>

Co-authored-by: Claude Opus 4.7 (1M context) <noreply@anthropic.com>

### Features

- Add variables support to CANVAS_MANIFEST.json schema
  ([#1578](https://github.com/canvas-medical/canvas-plugins/pull/1578),
  [`8028ed7`](https://github.com/canvas-medical/canvas-plugins/commit/8028ed79cd494ca88151791abf706711014e5ae7))

Co-authored-by: canvas-sisyphus[bot] <281418598+canvas-sisyphus[bot]@users.noreply.github.com>

- Adds LabTest foreign key relationship to LabValue in the data module
  ([#1638](https://github.com/canvas-medical/canvas-plugins/pull/1638),
  [`8c31bde`](https://github.com/canvas-medical/canvas-plugins/commit/8c31bded9bd56269df87399364523ac53f23ca94))

- Expose INSTALLATION_TIME_ZONE on self.environment
  ([#1677](https://github.com/canvas-medical/canvas-plugins/pull/1677),
  [`73d7186`](https://github.com/canvas-medical/canvas-plugins/commit/73d7186294d51d87d2487b05e194c25c14cae744))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: Andrew Duane <andrew.duane@canvasmedical.com>


## v0.143.0 (2026-05-05)

### Bug Fixes

- Fixes a race condition under which non-schema managers could fail to …
  ([#1674](https://github.com/canvas-medical/canvas-plugins/pull/1674),
  [`e227699`](https://github.com/canvas-medical/canvas-plugins/commit/e22769966ad03bdfc1fed9cc7e13e85f38d4a713))

- Handle plugin compute() returning None gracefully (KOALA-5365)
  ([#1672](https://github.com/canvas-medical/canvas-plugins/pull/1672),
  [`1061fff`](https://github.com/canvas-medical/canvas-plugins/commit/1061fffc1591096bc3b93eae64e4351415131405))

Co-authored-by: Claude Opus 4.7 (1M context) <noreply@anthropic.com>

### Chores

- Auto-update pre-commit hooks ([#1614](https://github.com/canvas-medical/canvas-plugins/pull/1614),
  [`c5f10a8`](https://github.com/canvas-medical/canvas-plugins/commit/c5f10a8f7ef8574aca6ddfea8b551fde9b468f2b))

Co-authored-by: mbiannaccone <26937791+mbiannaccone@users.noreply.github.com>

### Features

- Add --disable flag to sdk install command
  ([#1673](https://github.com/canvas-medical/canvas-plugins/pull/1673),
  [`f53beb5`](https://github.com/canvas-medical/canvas-plugins/commit/f53beb5773319675788849b367f8b97b1c3cc950))

- Adds staff signature on the Staff model of the SDK
  ([#1653](https://github.com/canvas-medical/canvas-plugins/pull/1653),
  [`7100821`](https://github.com/canvas-medical/canvas-plugins/commit/710082109b09ce411f3cf38dfd2deab1a280c13c))


## v0.142.0 (2026-05-01)

### Features

- Add HealthGorillaLabOrderOverride effect + LAB_ORDER_COMMAND__PRE_SEND
  ([#1667](https://github.com/canvas-medical/canvas-plugins/pull/1667),
  [`4a8a6e1`](https://github.com/canvas-medical/canvas-plugins/commit/4a8a6e1fb9529203adfacd09824f2d7d23db8f0c))

- Log a definitive success line on plugin install and load
  ([#1666](https://github.com/canvas-medical/canvas-plugins/pull/1666),
  [`1a7356d`](https://github.com/canvas-medical/canvas-plugins/commit/1a7356dc059ddc7054e2d23ba079f2ca9dc879dc))

Co-authored-by: canvas-investigator[bot]
  <266436363+canvas-investigator[bot]@users.noreply.github.com>

Co-authored-by: Beau Gunderson <beau@beaugunderson.com>


## v0.141.0 (2026-04-30)

### Features

- Create http request effect ([#1641](https://github.com/canvas-medical/canvas-plugins/pull/1641),
  [`814b1eb`](https://github.com/canvas-medical/canvas-plugins/commit/814b1eb17345bc81c9625f6a8ab8f6bfe3f50715))


## v0.140.1 (2026-04-29)

### Bug Fixes

- Add identifiable model to claimqueue
  ([#1661](https://github.com/canvas-medical/canvas-plugins/pull/1661),
  [`3d15e98`](https://github.com/canvas-medical/canvas-plugins/commit/3d15e98482d3d99a227c9cd2afea507199dab596))


## v0.140.0 (2026-04-29)

### Bug Fixes

- Trap error on event type mismatches
  ([#1637](https://github.com/canvas-medical/canvas-plugins/pull/1637),
  [`b7db08d`](https://github.com/canvas-medical/canvas-plugins/commit/b7db08d210736203d91e11eeb416ae637d23d2e3))

### Features

- Add command custom fields ([#1643](https://github.com/canvas-medical/canvas-plugins/pull/1643),
  [`3b355d0`](https://github.com/canvas-medical/canvas-plugins/commit/3b355d074e780db17f0710cf532fac574cb54741))


## v0.139.0 (2026-04-27)

### Features

- Create thin wrapper around protobuf Effect to add set_async method
  ([#1652](https://github.com/canvas-medical/canvas-plugins/pull/1652),
  [`b3597d4`](https://github.com/canvas-medical/canvas-plugins/commit/b3597d45bad42fe9c9014a6b3e0573b60dfdbb88))

Signed-off-by: Michela Iannaccone <mbiannaccone@gmail.com>

Co-authored-by: Christopher Sande <christopher.sande@canvasmedical.com>


## v0.138.0 (2026-04-27)

### Features

- Create PATIENT_PAYMENT_PROCESSED event
  ([#1651](https://github.com/canvas-medical/canvas-plugins/pull/1651),
  [`a776d03`](https://github.com/canvas-medical/canvas-plugins/commit/a776d03f8c941f6005d502f56071db602c3ac9a3))


## v0.137.0 (2026-04-27)

### Features

- Add lab test questions (aoe) to data module
  ([#1639](https://github.com/canvas-medical/canvas-plugins/pull/1639),
  [`d46cfd2`](https://github.com/canvas-medical/canvas-plugins/commit/d46cfd21cb7779761beceeb434a9f411c1ebedb8))

- Add provider companion scopes and update example plugin
  ([#1623](https://github.com/canvas-medical/canvas-plugins/pull/1623),
  [`044f9f0`](https://github.com/canvas-medical/canvas-plugins/commit/044f9f0e2a6164dc01f726b319d76382f6504328))


## v0.136.0 (2026-04-22)

### Features

- Custom chart sections ([#1626](https://github.com/canvas-medical/canvas-plugins/pull/1626),
  [`3871bfc`](https://github.com/canvas-medical/canvas-plugins/commit/3871bfc7cbeee1c9b40f60f2f07c23a1f76501dc))


## v0.135.0 (2026-04-20)

### Features

- Allow command.upsert_metadata to be chained with command.originate
  ([#1640](https://github.com/canvas-medical/canvas-plugins/pull/1640),
  [`1d0e776`](https://github.com/canvas-medical/canvas-plugins/commit/1d0e77688fd8c030c5f5e999bdb95d9925252f8f))


## v0.134.0 (2026-04-17)

### Features

- Allow originate and commit with a single effect
  ([#1632](https://github.com/canvas-medical/canvas-plugins/pull/1632),
  [`473da5d`](https://github.com/canvas-medical/canvas-plugins/commit/473da5d035364fb856f0c0c0d3e180f5ecfc9e77))


## v0.133.0 (2026-04-16)

### Features

- Add address fields to claimprovider model and effect
  ([#1629](https://github.com/canvas-medical/canvas-plugins/pull/1629),
  [`3e43b92`](https://github.com/canvas-medical/canvas-plugins/commit/3e43b92297643196278e16e9f1da2f9529cd4045))


## v0.132.0 (2026-04-16)

### Bug Fixes

- Grant usage and select on custom data objects to reporting user
  ([#1622](https://github.com/canvas-medical/canvas-plugins/pull/1622),
  [`0e20ba2`](https://github.com/canvas-medical/canvas-plugins/commit/0e20ba2fbca85c5bb1178e72fc25b8096f125f68))

force merging because integration tests seem to be failing on other PRs too.

### Features

- Create CLAIM_QUEUE_MOVED event
  ([#1625](https://github.com/canvas-medical/canvas-plugins/pull/1625),
  [`90ff2d7`](https://github.com/canvas-medical/canvas-plugins/commit/90ff2d717eb4d1ceccedac91af6e9cbf9a235e2e))


## v0.131.0 (2026-04-13)

### Features

- Add description to ClinicalQuantity to help narrow the correct type to dispense
  ([#1617](https://github.com/canvas-medical/canvas-plugins/pull/1617),
  [`da29947`](https://github.com/canvas-medical/canvas-plugins/commit/da29947f91343a1b81b129775d7ebd43547af674))


## v0.130.1 (2026-04-09)

### Bug Fixes

- Missing note header configuration item
  ([#1618](https://github.com/canvas-medical/canvas-plugins/pull/1618),
  [`5cefd61`](https://github.com/canvas-medical/canvas-plugins/commit/5cefd61082144a1e66e7acc4351c8c075a759c11))


## v0.130.0 (2026-04-09)

### Features

- Add delegate and sign actions to refer and imaging order commands
  ([#1619](https://github.com/canvas-medical/canvas-plugins/pull/1619),
  [`7f09674`](https://github.com/canvas-medical/canvas-plugins/commit/7f096743906a03ba05b770452ca72dff1ac14ea7))


## v0.129.0 (2026-04-08)

### Features

- Add note header dropdown configuration
  ([#1587](https://github.com/canvas-medical/canvas-plugins/pull/1587),
  [`e319ba8`](https://github.com/canvas-medical/canvas-plugins/commit/e319ba80b182d04b658223834014af2f93d1c684))

- Additional items for plugin runner sandbox
  ([#1615](https://github.com/canvas-medical/canvas-plugins/pull/1615),
  [`40be97c`](https://github.com/canvas-medical/canvas-plugins/commit/40be97cde708f13c95cdd5ab3073988c196c7dc7))


## v0.128.0 (2026-04-06)

### Features

- Add canvas fhir client (from #1337)
  ([#1610](https://github.com/canvas-medical/canvas-plugins/pull/1610),
  [`696574f`](https://github.com/canvas-medical/canvas-plugins/commit/696574f49b4aa77a4431cecb51e97d01fd06e59c))

Signed-off-by: Andrew Duane <andrew.m.duane@gmail.com>

Signed-off-by: Andrew Duane <andrew.duane@canvasmedical.com>

Co-authored-by: Reagan Elm <1347066+relm923@users.noreply.github.com>

- Add data integration SDK event types
  ([#1516](https://github.com/canvas-medical/canvas-plugins/pull/1516),
  [`b8a376b`](https://github.com/canvas-medical/canvas-plugins/commit/b8a376b28a167feb32ce0a9479f5293e6e4384f5))

- **cli**: Notify users when a newer version is available on PyPI
  ([#1607](https://github.com/canvas-medical/canvas-plugins/pull/1607),
  [`7ebcf72`](https://github.com/canvas-medical/canvas-plugins/commit/7ebcf72c7ef6548ed1997a28468fe90c5954346d))


## v0.127.0 (2026-03-31)

### Features

- Create ClaimLineItemModifier model and factory
  ([#1593](https://github.com/canvas-medical/canvas-plugins/pull/1593),
  [`203b7a5`](https://github.com/canvas-medical/canvas-plugins/commit/203b7a5d22270f5a5fac0a6442833f1ed8ee45c2))


## v0.126.0 (2026-03-30)

### Features

- Add note header dropdown action button
  ([#1576](https://github.com/canvas-medical/canvas-plugins/pull/1576),
  [`c95f34c`](https://github.com/canvas-medical/canvas-plugins/commit/c95f34c903690745519345ecf77f52e28e1e7632))


## v0.125.0 (2026-03-30)

### Features

- Merge patient header profile and chart action buttons
  ([#1579](https://github.com/canvas-medical/canvas-plugins/pull/1579),
  [`95ad465`](https://github.com/canvas-medical/canvas-plugins/commit/95ad46593d08f8b7aaa72a51b5bd7f6366646f95))


## v0.124.0 (2026-03-30)

### Bug Fixes

- Ensure excessive memory growth warning logs plugin name
  ([#1560](https://github.com/canvas-medical/canvas-plugins/pull/1560),
  [`24c82ee`](https://github.com/canvas-medical/canvas-plugins/commit/24c82ee1f025426aef40fbc19c18ca60ae9980d8))

### Chores

- Add custom data UAT plugin ([#1583](https://github.com/canvas-medical/canvas-plugins/pull/1583),
  [`e6cca72`](https://github.com/canvas-medical/canvas-plugins/commit/e6cca72cbe1582d1c85fe080ae14993305c36e9b))

- Add support for multi-branch releases
  ([#1601](https://github.com/canvas-medical/canvas-plugins/pull/1601),
  [`8d29987`](https://github.com/canvas-medical/canvas-plugins/commit/8d29987ea6c753879d5133b913e48e56ab8f9155))

- Protocols → handlers ([#1556](https://github.com/canvas-medical/canvas-plugins/pull/1556),
  [`6ad5840`](https://github.com/canvas-medical/canvas-plugins/commit/6ad5840e79fe155f404c310ecc6338325f9e89b5))

### Features

- Add snapshot FK to Coverage model
  ([#1564](https://github.com/canvas-medical/canvas-plugins/pull/1564),
  [`40b6305`](https://github.com/canvas-medical/canvas-plugins/commit/40b63057423fa99c7e1c9e642118fab063736daf))

- Standardize all metadata model fields
  ([#1606](https://github.com/canvas-medical/canvas-plugins/pull/1606),
  [`8e65ee1`](https://github.com/canvas-medical/canvas-plugins/commit/8e65ee197308c746ad98cbc05afe72bcc827c5bd))


## v0.123.1 (2026-03-26)

### Bug Fixes

- Revert importlib security change, suppress model registration during sandbox validation
  ([#1604](https://github.com/canvas-medical/canvas-plugins/pull/1604),
  [`1fbd003`](https://github.com/canvas-medical/canvas-plugins/commit/1fbd003873d6a9c2fe8da762bbb1943220686ef0))


## v0.123.0 (2026-03-26)

### Bug Fixes

- Allow __annotations__ in sandbox
  ([#1596](https://github.com/canvas-medical/canvas-plugins/pull/1596),
  [`6681230`](https://github.com/canvas-medical/canvas-plugins/commit/6681230507c08f3cbd2a6fec4a6c9011093c5cbe))

- Allow datetime.time in sandbox
  ([#1595](https://github.com/canvas-medical/canvas-plugins/pull/1595),
  [`943b4dd`](https://github.com/canvas-medical/canvas-plugins/commit/943b4ddb4ab3706e00230a053178b58d97567226))

- Allow requests.codes in sandbox
  ([#1597](https://github.com/canvas-medical/canvas-plugins/pull/1597),
  [`2bf7d2a`](https://github.com/canvas-medical/canvas-plugins/commit/2bf7d2a5cb1edd92cbe0c57bdedc9408e51ba05b))

- Allow time.time_ns in sandbox
  ([#1598](https://github.com/canvas-medical/canvas-plugins/pull/1598),
  [`dc3b72f`](https://github.com/canvas-medical/canvas-plugins/commit/dc3b72f7b13d77ae9543418f25611ee79bbd9982))

### Features

- Revert "feat: standardize all metadata model fields"
  ([#1603](https://github.com/canvas-medical/canvas-plugins/pull/1603),
  [`f738732`](https://github.com/canvas-medical/canvas-plugins/commit/f738732c5ef33549f9b47b15e8ae4912a11b1ba4))


## v0.122.0 (2026-03-26)

### Features

- Add appointment validate ([#1548](https://github.com/canvas-medical/canvas-plugins/pull/1548),
  [`7ed4005`](https://github.com/canvas-medical/canvas-plugins/commit/7ed400540bd5b3c8ebb61429bf11ac88f802d096))


## v0.121.4 (2026-03-26)

### Bug Fixes

- Improvements to backward compatibility for note applications
  ([#1592](https://github.com/canvas-medical/canvas-plugins/pull/1592),
  [`729376c`](https://github.com/canvas-medical/canvas-plugins/commit/729376c91b4a1dc91cc58b5cb0f9ff6a62effc7b))


## v0.121.3 (2026-03-26)

### Bug Fixes

- Temporarily allow get_cache import
  ([`9b828f6`](https://github.com/canvas-medical/canvas-plugins/commit/9b828f6eb125370f6c0bb11a739f04e27e2cefef))


## v0.121.2 (2026-03-26)

### Bug Fixes

- Return safe __class__ proxy for external module objects in sandbox
  ([#1591](https://github.com/canvas-medical/canvas-plugins/pull/1591),
  [`9b18c9b`](https://github.com/canvas-medical/canvas-plugins/commit/9b18c9b6243e419f7a987cfa6d9d2fac4a2836f4))


## v0.121.1 (2026-03-25)

### Bug Fixes

- Sandbox compatibility for deferred annotations and timeout overrides
  ([#1590](https://github.com/canvas-medical/canvas-plugins/pull/1590),
  [`434d74d`](https://github.com/canvas-medical/canvas-plugins/commit/434d74d7a0c39bd2a8fd05db04985016a71c1f10))


## v0.121.0 (2026-03-25)

### Bug Fixes

- Add new allowed imports ([#1588](https://github.com/canvas-medical/canvas-plugins/pull/1588),
  [`538ea8e`](https://github.com/canvas-medical/canvas-plugins/commit/538ea8e3fdd3d3560f496382bfed039ff6f0e564))

### Features

- Wrap all database connection openings with `with`
  ([#1586](https://github.com/canvas-medical/canvas-plugins/pull/1586),
  [`adca003`](https://github.com/canvas-medical/canvas-plugins/commit/adca003b3081eecc76dd333657be94b2f1d3ef80))


## v0.120.0 (2026-03-25)

### Features

- Standardize all metadata model fields
  ([#1565](https://github.com/canvas-medical/canvas-plugins/pull/1565),
  [`4595f0c`](https://github.com/canvas-medical/canvas-plugins/commit/4595f0c8bea004254a63383e0c51e6d061bc34ab))


## v0.119.1 (2026-03-25)

### Bug Fixes

- Add requests.session to the allowed imports
  ([#1585](https://github.com/canvas-medical/canvas-plugins/pull/1585),
  [`92ac6f4`](https://github.com/canvas-medical/canvas-plugins/commit/92ac6f41c4b3401be9c43c9a02b04dc324649b7f))


## v0.119.0 (2026-03-25)

### Features

- Add re.findall to the allowed methods
  ([#1584](https://github.com/canvas-medical/canvas-plugins/pull/1584),
  [`fb91461`](https://github.com/canvas-medical/canvas-plugins/commit/fb914613b80249654fdfc62e46046f26a7a46a97))


## v0.118.0 (2026-03-24)

### Features

- Custom attributes and custom models
  ([#1336](https://github.com/canvas-medical/canvas-plugins/pull/1336),
  [`284cb01`](https://github.com/canvas-medical/canvas-plugins/commit/284cb015ffef4626e152a24a2d751424f18fd5b9))

Signed-off-by: David Jantzen <mr.djantzen@gmail.com>

Co-authored-by: Copilot <175728472+Copilot@users.noreply.github.com>


## v0.117.0 (2026-03-23)

### Features

- Embedded applications ([#1557](https://github.com/canvas-medical/canvas-plugins/pull/1557),
  [`011b923`](https://github.com/canvas-medical/canvas-plugins/commit/011b9236f6c98e0694ec7f43b21d6b1cc52ae925))


## v0.116.0 (2026-03-20)

### Features

- Patient group data model, events, and effects
  ([#1544](https://github.com/canvas-medical/canvas-plugins/pull/1544),
  [`740e081`](https://github.com/canvas-medical/canvas-plugins/commit/740e0814cdd0c0240a1ba6c89ab8b195a5245e33))


## v0.115.0 (2026-03-20)

### Features

- Add note foreign key to review sdk models
  ([#1571](https://github.com/canvas-medical/canvas-plugins/pull/1571),
  [`8f83ce4`](https://github.com/canvas-medical/canvas-plugins/commit/8f83ce42b7e206eee27651680abc9d56e859b8c2))


## v0.114.0 (2026-03-20)

### Features

- Add new locations and colors to action buttons
  ([#1554](https://github.com/canvas-medical/canvas-plugins/pull/1554),
  [`7613767`](https://github.com/canvas-medical/canvas-plugins/commit/7613767468d994983817ec3d2192f84710936801))


## v0.113.0 (2026-03-19)

### Bug Fixes

- Prepend CUSTOMER_IDENTIFIER to presigned URL S3 keys
  ([#1569](https://github.com/canvas-medical/canvas-plugins/pull/1569),
  [`2d00763`](https://github.com/canvas-medical/canvas-plugins/commit/2d007635efe1d860d2cf6ae43ecf203162f1378e))

### Chores

- **ci**: Use python 3.13 by default
  ([#1562](https://github.com/canvas-medical/canvas-plugins/pull/1562),
  [`a1a063b`](https://github.com/canvas-medical/canvas-plugins/commit/a1a063b3436d3974cd8d77ff9cb4db06690b3dbe))

### Features

- Command metadata ([#1574](https://github.com/canvas-medical/canvas-plugins/pull/1574),
  [`7d7d539`](https://github.com/canvas-medical/canvas-plugins/commit/7d7d539d6fcd221ccf27f1e5c694e55f7cd3abec))

- Improve pharmacy search ([#1542](https://github.com/canvas-medical/canvas-plugins/pull/1542),
  [`a28526d`](https://github.com/canvas-medical/canvas-plugins/commit/a28526d50ab11c03e33143165063afbbfdefb75e))


## v0.112.0 (2026-03-11)

### Bug Fixes

- Don't let plugins define protocols from other modules
  ([#1539](https://github.com/canvas-medical/canvas-plugins/pull/1539),
  [`64d0f46`](https://github.com/canvas-medical/canvas-plugins/commit/64d0f46b4e8a7b4f5d584da7e1f8bc1ae57cbf45))

- Prevent intermittent ImportError during plugin reload
  ([#1546](https://github.com/canvas-medical/canvas-plugins/pull/1546),
  [`47c3598`](https://github.com/canvas-medical/canvas-plugins/commit/47c35981407359bca7fe1a4e00f1b481e4a667b4))

### Chores

- Add additional tests on deferred imports
  ([#1540](https://github.com/canvas-medical/canvas-plugins/pull/1540),
  [`c3e1de6`](https://github.com/canvas-medical/canvas-plugins/commit/c3e1de6fe612e397cf13685893953a4c65a253e9))

### Features

- Add DocumentReference, SnapshotImage, PatientIdentificationCard, and related models
  ([#1481](https://github.com/canvas-medical/canvas-plugins/pull/1481),
  [`44a20c7`](https://github.com/canvas-medical/canvas-plugins/commit/44a20c7a78dc7c331b1d291ee622d513b36eafff))

- Allow importing re.fullmatch and typing.TYPE_CHECKING
  ([#1422](https://github.com/canvas-medical/canvas-plugins/pull/1422),
  [`9895f8d`](https://github.com/canvas-medical/canvas-plugins/commit/9895f8d1fa01c18e0758ec82d2c064ff0567f07d))

- Implement effect for exporting ccdas
  ([#1477](https://github.com/canvas-medical/canvas-plugins/pull/1477),
  [`f7651ea`](https://github.com/canvas-medical/canvas-plugins/commit/f7651ea76e9087458a93b46910d3e5d021482c67))

- Log message when plugin-runner exits (and the reason)
  ([#1526](https://github.com/canvas-medical/canvas-plugins/pull/1526),
  [`b0a6bdb`](https://github.com/canvas-medical/canvas-plugins/commit/b0a6bdb4ae0c0e3aa98fc26ac720cd66e6d1aa02))


## v0.111.0 (2026-03-05)

### Features

- Create effect for updating claim provider values
  ([#1543](https://github.com/canvas-medical/canvas-plugins/pull/1543),
  [`a5107b5`](https://github.com/canvas-medical/canvas-plugins/commit/a5107b54893fdabb9c0e29e7544d30f81a058c59))


## v0.110.0 (2026-03-05)

### Features

- Add support for python 3.13 and 3.14
  ([#1521](https://github.com/canvas-medical/canvas-plugins/pull/1521),
  [`d4836bc`](https://github.com/canvas-medical/canvas-plugins/commit/d4836bc6c78294e54d12cf1e44af3e84a977ef28))


## v0.109.0 (2026-03-04)

### Features

- Pdf generator util ([#1529](https://github.com/canvas-medical/canvas-plugins/pull/1529),
  [`647e210`](https://github.com/canvas-medical/canvas-plugins/commit/647e210c7948ec913a3f70bb4905daa46ea87eb1))


## v0.108.0 (2026-03-03)

### Features

- Add events for prescription status
  ([#1534](https://github.com/canvas-medical/canvas-plugins/pull/1534),
  [`0f28f2e`](https://github.com/canvas-medical/canvas-plugins/commit/0f28f2e182d5a6905f61178e45d1accf72881503))

- Add Prescription to data module
  ([#1530](https://github.com/canvas-medical/canvas-plugins/pull/1530),
  [`17d0646`](https://github.com/canvas-medical/canvas-plugins/commit/17d06466daced8c64c10169269be656b4a312e08))

Signed-off-by: Michela Iannaccone <mbiannaccone@gmail.com>

Co-authored-by: José Magalhães <jose.magalhaes@canvasmedical.com>


## v0.107.0 (2026-03-02)

### Bug Fixes

- Maintain support for command and context implementation
  ([#1531](https://github.com/canvas-medical/canvas-plugins/pull/1531),
  [`155bb2a`](https://github.com/canvas-medical/canvas-plugins/commit/155bb2a79322f145c777c99289fd57c732e4be0a))

### Features

- Collect RSS metrics on plugin load, and invocation
  ([#1525](https://github.com/canvas-medical/canvas-plugins/pull/1525),
  [`4a2bfad`](https://github.com/canvas-medical/canvas-plugins/commit/4a2bfad904ec3a6e911ce87c0a4f6451433d6ac1))


## v0.106.0 (2026-02-27)

### Features

- Changes max_length of the StaffRole.name field
  ([#1504](https://github.com/canvas-medical/canvas-plugins/pull/1504),
  [`dd5f880`](https://github.com/canvas-medical/canvas-plugins/commit/dd5f880d03c880e3fc09fa5644d43d878fef340e))


## v0.105.1 (2026-02-27)

### Bug Fixes

- Ignore handling now applies correctly and ignore __pycache__-related files by default
  ([#1524](https://github.com/canvas-medical/canvas-plugins/pull/1524),
  [`4c7056f`](https://github.com/canvas-medical/canvas-plugins/commit/4c7056fabdb280e7f9aab182bbc0cea6e48bb1d2))


## v0.105.0 (2026-02-26)

### Features

- Create claim metadata model and effect
  ([#1514](https://github.com/canvas-medical/canvas-plugins/pull/1514),
  [`fcf3f62`](https://github.com/canvas-medical/canvas-plugins/commit/fcf3f622ca70adf2015af9d12eaa18565048553a))


## v0.104.0 (2026-02-24)

### Documentation

- Bulk update references to BaseProtocol to prefer BaseHandler
  ([#1519](https://github.com/canvas-medical/canvas-plugins/pull/1519),
  [`1214fa2`](https://github.com/canvas-medical/canvas-plugins/commit/1214fa2768f37d346f0f60c608f76ff3601c4d2b))

### Features

- Enable ClaimBannerAlert effects
  ([#1485](https://github.com/canvas-medical/canvas-plugins/pull/1485),
  [`cb13d4a`](https://github.com/canvas-medical/canvas-plugins/commit/cb13d4a803221d10ee8f8c43bf77fbb4b3f1d2a7))


## v0.103.1 (2026-02-23)

### Bug Fixes

- Remove FileField unsupported property
  ([#1523](https://github.com/canvas-medical/canvas-plugins/pull/1523),
  [`ab9ce10`](https://github.com/canvas-medical/canvas-plugins/commit/ab9ce10972d34e0ff3189087c673d9a0e8afd61f))

### Chores

- Fix 'canavs' typo ([#1522](https://github.com/canvas-medical/canvas-plugins/pull/1522),
  [`9b425c8`](https://github.com/canvas-medical/canvas-plugins/commit/9b425c80de3a6d50ced4246e56f4b0a743f7e2c2))


## v0.103.0 (2026-02-23)

### Features

- Add data models for IntegrationTask, and report templates
  ([#1510](https://github.com/canvas-medical/canvas-plugins/pull/1510),
  [`c215ce6`](https://github.com/canvas-medical/canvas-plugins/commit/c215ce6cba8b33e02f42a22fa67c2de30ca30cb5))


## v0.102.0 (2026-02-23)

### Features

- Note metadata effects ([#1506](https://github.com/canvas-medical/canvas-plugins/pull/1506),
  [`a3ad199`](https://github.com/canvas-medical/canvas-plugins/commit/a3ad1991dfc6d4e0f60b755dd8365e40ccacbf78))


## v0.101.0 (2026-02-23)

### Features

- Implement note metadata data model and events
  ([#1502](https://github.com/canvas-medical/canvas-plugins/pull/1502),
  [`563f789`](https://github.com/canvas-medical/canvas-plugins/commit/563f789fb4cdfca0602be521c162724f00903792))


## v0.100.0 (2026-02-23)

### Features

- Add note letter data module and event
  ([#1518](https://github.com/canvas-medical/canvas-plugins/pull/1518),
  [`1a48f49`](https://github.com/canvas-medical/canvas-plugins/commit/1a48f49589695b46d0c1062b58bc4e3bac29b4f9))


## v0.99.1 (2026-02-19)

### Bug Fixes

- Allow float values for temperature in VitalsCommand and add related tests
  ([#1499](https://github.com/canvas-medical/canvas-plugins/pull/1499),
  [`dbcff10`](https://github.com/canvas-medical/canvas-plugins/commit/dbcff10d006dd87e92ec7cb65e2543c8b3d4e137))

- Change the PatientMetadata.value attribute type
  ([#1515](https://github.com/canvas-medical/canvas-plugins/pull/1515),
  [`99b1638`](https://github.com/canvas-medical/canvas-plugins/commit/99b1638ce8b9212fe99e84de4d2ad557337eec99))


## v0.99.0 (2026-02-18)

### Bug Fixes

- Allow hyphens in websocket channel names
  ([#1483](https://github.com/canvas-medical/canvas-plugins/pull/1483),
  [`ff544b6`](https://github.com/canvas-medical/canvas-plugins/commit/ff544b68963ba1904b94fc097c9200a5e2299673))

### Features

- Add ability to set note related_data via existing note effects
  ([#1051](https://github.com/canvas-medical/canvas-plugins/pull/1051),
  [`ac10e3d`](https://github.com/canvas-medical/canvas-plugins/commit/ac10e3d2409acfc8b6759f374506f8033f020d79))


## v0.98.0 (2026-02-13)

### Features

- Allow multiple commands insertion in protocol recommendations
  ([#1438](https://github.com/canvas-medical/canvas-plugins/pull/1438),
  [`bb8e698`](https://github.com/canvas-medical/canvas-plugins/commit/bb8e698d2d213009201fc7c0bd2e6bcce454d661))

- Patient timeline configuration effect
  ([#1497](https://github.com/canvas-medical/canvas-plugins/pull/1497),
  [`28dcd2b`](https://github.com/canvas-medical/canvas-plugins/commit/28dcd2b0ec48e8e82496e8b90433c8c09ce2cae4))


## v0.97.0 (2026-02-10)

### Features

- Add homepage effect ([#1491](https://github.com/canvas-medical/canvas-plugins/pull/1491),
  [`ea08396`](https://github.com/canvas-medical/canvas-plugins/commit/ea083966103ccab87f254cd3ad4a406c0a3d1864))


## v0.96.0 (2026-02-10)

### Features

- Add note as a scope and target for applications
  ([#1452](https://github.com/canvas-medical/canvas-plugins/pull/1452),
  [`3e9f785`](https://github.com/canvas-medical/canvas-plugins/commit/3e9f785171b7fb98711216ce7b41cf10b658c497))


## v0.95.0 (2026-02-05)

### Bug Fixes

- Add the db_table for assessment field on Referral model
  ([#1476](https://github.com/canvas-medical/canvas-plugins/pull/1476),
  [`49d3a76`](https://github.com/canvas-medical/canvas-plugins/commit/49d3a76b4d96caf73eea89d8970875c2802e8245))

### Chores

- Add tests for CronTask ([#1482](https://github.com/canvas-medical/canvas-plugins/pull/1482),
  [`1e62a5c`](https://github.com/canvas-medical/canvas-plugins/commit/1e62a5c5ec2351f80867d21ed6fcedd12d95c281))

### Features

- Consolidate all claim effects into a single ClaimEffect
  ([#1480](https://github.com/canvas-medical/canvas-plugins/pull/1480),
  [`af81ce0`](https://github.com/canvas-medical/canvas-plugins/commit/af81ce0abdae632cd94e5b2bd35f322e104e0d85))

- **sdk**: Add AWS S3 support for basic operations
  ([#1342](https://github.com/canvas-medical/canvas-plugins/pull/1342),
  [`5e3d20d`](https://github.com/canvas-medical/canvas-plugins/commit/5e3d20df62f929b37c9504e0d60447c96e244a47))

Co-authored-by: Beau Gunderson <beau@beaugunderson.com>

- **sdk**: Add Extend.ai support for most processor endpoints
  ([#1353](https://github.com/canvas-medical/canvas-plugins/pull/1353),
  [`c57302d`](https://github.com/canvas-medical/canvas-plugins/commit/c57302d8a224853c7270ae38388ceb45783fb8fa))

- **sdk**: Add Sendgrid support to basic email handling
  ([#1405](https://github.com/canvas-medical/canvas-plugins/pull/1405),
  [`de80b41`](https://github.com/canvas-medical/canvas-plugins/commit/de80b41974a423831c589a0937284bf9c3579d20))

- **sdk**: Add support for files (url) and structured outputs to the LLMs
  ([#1366](https://github.com/canvas-medical/canvas-plugins/pull/1366),
  [`21f115b`](https://github.com/canvas-medical/canvas-plugins/commit/21f115b4785b874a295c56dc4184d16aa626e307))

- **sdk**: Add Twilio support to basic SMS/MMS management
  ([#1368](https://github.com/canvas-medical/canvas-plugins/pull/1368),
  [`af434d9`](https://github.com/canvas-medical/canvas-plugins/commit/af434d9eb782f64cf10eed8a5721b0eb3832bc23))


## v0.94.0 (2026-01-30)

### Features

- Add NoteTask to data module ([#1270](https://github.com/canvas-medical/canvas-plugins/pull/1270),
  [`09a831c`](https://github.com/canvas-medical/canvas-plugins/commit/09a831ce6155568417b481f0e315eda874babb06))

Co-authored-by: Reagan Elm <reagan.elm@gmail.com>

Co-authored-by: Nuno Silva <nuno.silva@canvasmedical.com>


## v0.93.0 (2026-01-28)

### Bug Fixes

- Make the plugin runner resilient to missing manifests
  ([#1473](https://github.com/canvas-medical/canvas-plugins/pull/1473),
  [`05df5d4`](https://github.com/canvas-medical/canvas-plugins/commit/05df5d41f71a519824886da6e10651a6550187cf))

### Features

- Add assessments to billinglineitem model
  ([#1402](https://github.com/canvas-medical/canvas-plugins/pull/1402),
  [`7b7df16`](https://github.com/canvas-medical/canvas-plugins/commit/7b7df168f32e160eac54942b4778636922213e60))

- Add events for patient_facility_address
  ([#1475](https://github.com/canvas-medical/canvas-plugins/pull/1475),
  [`b3c8f58`](https://github.com/canvas-medical/canvas-plugins/commit/b3c8f58def9cf2b81bb672485e1c4932d8de0a3b))

- Add NOTE_STATE_CHANGE_EVENT_PRE_CREATE event and EventValidationError effect
  ([#1339](https://github.com/canvas-medical/canvas-plugins/pull/1339),
  [`42bb5b2`](https://github.com/canvas-medical/canvas-plugins/commit/42bb5b2f17a7a435589d6111610ff84a9329532d))

Signed-off-by: Michela Iannaccone <mbiannaccone@gmail.com>

Co-authored-by: José Magalhães <jose.magalhaes@canvasmedical.com>

- Create AddClaimComment effect
  ([#1466](https://github.com/canvas-medical/canvas-plugins/pull/1466),
  [`da43fcb`](https://github.com/canvas-medical/canvas-plugins/commit/da43fcb4155eab99c96f121cac4452a202da8f54))

- Effect for updating claimlineitem diagnosis links
  ([#1434](https://github.com/canvas-medical/canvas-plugins/pull/1434),
  [`935de64`](https://github.com/canvas-medical/canvas-plugins/commit/935de64fb53ae08dd2eacd45450961541c3e800c))

Signed-off-by: Michela Iannaccone <mbiannaccone@gmail.com>

Co-authored-by: José Magalhães <jose.magalhaes@canvasmedical.com>


## v0.92.0 (2026-01-27)

### Features

- Add letter models ([#1468](https://github.com/canvas-medical/canvas-plugins/pull/1468),
  [`d7f4d43`](https://github.com/canvas-medical/canvas-plugins/commit/d7f4d431c215053c3952ce7751e2d040e5d66293))

- Add PATIENT_PREFERRED_PHARMACY_UPDATED event
  ([#1465](https://github.com/canvas-medical/canvas-plugins/pull/1465),
  [`3187b3f`](https://github.com/canvas-medical/canvas-plugins/commit/3187b3f39cca0d8b4054efc45f8d4dde9486e032))

- Update canvas init handler template
  ([#1260](https://github.com/canvas-medical/canvas-plugins/pull/1260),
  [`d96ff2c`](https://github.com/canvas-medical/canvas-plugins/commit/d96ff2c893d79737c758bb5b534bde0c8a0afcdb))

Co-authored-by: Beau Gunderson <beau@beaugunderson.com>


## v0.91.0 (2026-01-22)

### Features

- Add database metrics to the context manager
  ([#1462](https://github.com/canvas-medical/canvas-plugins/pull/1462),
  [`0aeeec5`](https://github.com/canvas-medical/canvas-plugins/commit/0aeeec50a63a7a5f693ff713eba254892acb99c9))


## v0.90.0 (2026-01-21)

### Chores

- Add preact_hello_world example plugin
  ([#1427](https://github.com/canvas-medical/canvas-plugins/pull/1427),
  [`43f7665`](https://github.com/canvas-medical/canvas-plugins/commit/43f7665ee4989b47f9cb72838ab3ccefbe4a9757))

- Note management via oauth example plugin
  ([#1418](https://github.com/canvas-medical/canvas-plugins/pull/1418),
  [`355db9e`](https://github.com/canvas-medical/canvas-plugins/commit/355db9e257d2ee4c405297aa68b74e53d548b6d2))

### Features

- Implement external event data model and effect
  ([#1439](https://github.com/canvas-medical/canvas-plugins/pull/1439),
  [`8649e7e`](https://github.com/canvas-medical/canvas-plugins/commit/8649e7ece8301120bb47c84735aaa0e02f130b3d))

- Implement patient facility address effects
  ([#1445](https://github.com/canvas-medical/canvas-plugins/pull/1445),
  [`194c411`](https://github.com/canvas-medical/canvas-plugins/commit/194c4110829a1f80ba8d26518600c4b5f5a19a2e))

- **payments**: Passing additional context to charge and add_payment_method
  ([#1453](https://github.com/canvas-medical/canvas-plugins/pull/1453),
  [`030b0d8`](https://github.com/canvas-medical/canvas-plugins/commit/030b0d82d1c0daf8e680d57bbe0df9a33bebd34d))


## v0.89.0 (2026-01-14)

### Chores

- Update codecov logic for ci/cd
  ([#1421](https://github.com/canvas-medical/canvas-plugins/pull/1421),
  [`eb68cc3`](https://github.com/canvas-medical/canvas-plugins/commit/eb68cc35cfe4efcd1ef456c76204e227110ea841))

### Features

- Custom command ([#1351](https://github.com/canvas-medical/canvas-plugins/pull/1351),
  [`168b155`](https://github.com/canvas-medical/canvas-plugins/commit/168b15590792e6e84b6d425d04ee3e92fce62164))


## v0.88.0 (2026-01-09)

### Features

- Add events and effects for command validation
  ([#1315](https://github.com/canvas-medical/canvas-plugins/pull/1315),
  [`526e52a`](https://github.com/canvas-medical/canvas-plugins/commit/526e52a4249d02a140d3ba72522f3f2ecf0d9283))

Co-authored-by: Michela Iannaccone <mbiannaccone@gmail.com>


## v0.87.0 (2026-01-07)

### Features

- Implement effect for creating and updating observations
  ([#1334](https://github.com/canvas-medical/canvas-plugins/pull/1334),
  [`8108906`](https://github.com/canvas-medical/canvas-plugins/commit/8108906844ec88b20b3e233c789e33fec5b45184))


## v0.86.0 (2026-01-06)

### Bug Fixes

- Add `.mypy_cache` to `.gitignore`
  ([#1390](https://github.com/canvas-medical/canvas-plugins/pull/1390),
  [`4ad1080`](https://github.com/canvas-medical/canvas-plugins/commit/4ad1080ce1d4a5ba399dcaa272f69cbe83201528))

### Chores

- Add test for list AugAssign ([#1387](https://github.com/canvas-medical/canvas-plugins/pull/1387),
  [`d3db01b`](https://github.com/canvas-medical/canvas-plugins/commit/d3db01bdb2a006398cd654d97de1a69e72fc3db6))

### Features

- Allow importing StripeClient from canvas_sdk.clients.third_party
  ([#1398](https://github.com/canvas-medical/canvas-plugins/pull/1398),
  [`710ef71`](https://github.com/canvas-medical/canvas-plugins/commit/710ef71fc0f3f702ca1067cb47be056fd10a6f39))


## v0.85.0 (2025-12-19)

### Features

- Add support for note lock, sign, unlock, check_in and no_show effects
  ([#1292](https://github.com/canvas-medical/canvas-plugins/pull/1292),
  [`ae59bf4`](https://github.com/canvas-medical/canvas-plugins/commit/ae59bf444687c1898cc704527bed23d008d426dc))


## v0.84.0 (2025-12-18)

### Bug Fixes

- Adapt QuerysetProtocol to be used for typing purposes only
  ([#1346](https://github.com/canvas-medical/canvas-plugins/pull/1346),
  [`8fd3eef`](https://github.com/canvas-medical/canvas-plugins/commit/8fd3eef89a8802ad9d61354db35e3250aded66ed))

### Chores

- Plugin directory not found in path at module import time
  ([#1332](https://github.com/canvas-medical/canvas-plugins/pull/1332),
  [`4976144`](https://github.com/canvas-medical/canvas-plugins/commit/49761445b8ce235eca929551c6a9960377a47a9c))

### Features

- Add a safe `sum()` implementation
  ([#1283](https://github.com/canvas-medical/canvas-plugins/pull/1283),
  [`3596f04`](https://github.com/canvas-medical/canvas-plugins/commit/3596f0463c7087b62b77cd9a356153fad2e4fe19))

- Add Prefetch, some aggregation and expression functions to the allowed imports
  ([#1340](https://github.com/canvas-medical/canvas-plugins/pull/1340),
  [`943bcda`](https://github.com/canvas-medical/canvas-plugins/commit/943bcdafd7e467916c1db687b931f5c0db07447f))

- Enable events review commands
  ([#1352](https://github.com/canvas-medical/canvas-plugins/pull/1352),
  [`51cf355`](https://github.com/canvas-medical/canvas-plugins/commit/51cf355a4568309a61271d910a636cd0e54e533a))

- **sdk**: Unified interface for basic interaction with main LLM vendors
  ([#1300](https://github.com/canvas-medical/canvas-plugins/pull/1300),
  [`f6f2a45`](https://github.com/canvas-medical/canvas-plugins/commit/f6f2a45b0628c14d4c6f25436d469e432d0523e8))


## v0.83.0 (2025-12-12)

### Bug Fixes

- Appointment validator checking for deprecated note types
  ([#1335](https://github.com/canvas-medical/canvas-plugins/pull/1335),
  [`b938020`](https://github.com/canvas-medical/canvas-plugins/commit/b93802005ade918f9e8c69582d4e7592fdf1f048))

### Features

- Uncategorized clinical documents review command
  ([#1314](https://github.com/canvas-medical/canvas-plugins/pull/1314),
  [`4e2393d`](https://github.com/canvas-medical/canvas-plugins/commit/4e2393d1af395d271b311f344175b85c58a57abf))


## v0.82.0 (2025-12-09)

### Features

- Data models for OrganizationAddress, OrganizationContactPoint, PracticeLocationContactPoint
  ([#1316](https://github.com/canvas-medical/canvas-plugins/pull/1316),
  [`690935f`](https://github.com/canvas-medical/canvas-plugins/commit/690935f15fa09f8de09994d63e3ed2b2c85a3eec))


## v0.81.0 (2025-12-04)

### Features

- Add calendar and events data modules and effects
  ([#1272](https://github.com/canvas-medical/canvas-plugins/pull/1272),
  [`d4f6882`](https://github.com/canvas-medical/canvas-plugins/commit/d4f6882f59276cf6cacadfef569c0881d74f1ea4))

- Post claim coverage payment effect
  ([#1210](https://github.com/canvas-medical/canvas-plugins/pull/1210),
  [`1772be6`](https://github.com/canvas-medical/canvas-plugins/commit/1772be69dbe66c151bfa30c0bc952362ba96c318))

Signed-off-by: Michela Iannaccone <mbiannaccone@gmail.com>

Co-authored-by: José Magalhães <jose.magalhaes@canvasmedical.com>


## v0.80.2 (2025-12-04)

### Bug Fixes

- Use the latest stable release of defusedxml
  ([#1321](https://github.com/canvas-medical/canvas-plugins/pull/1321),
  [`1ea811d`](https://github.com/canvas-medical/canvas-plugins/commit/1ea811d1180ec934dd13cf547af2a5620bc49f0b))


## v0.80.1 (2025-12-03)

### Bug Fixes

- Use git source for defusedxml to work around issue with uv pre-release handling
  ([#1318](https://github.com/canvas-medical/canvas-plugins/pull/1318),
  [`5c3b850`](https://github.com/canvas-medical/canvas-plugins/commit/5c3b85076f4bcdcff4f1a3c52e3b88f4152dc9ec))


## v0.80.0 (2025-12-03)

### Features

- Add all value sets for 2026 ([#1282](https://github.com/canvas-medical/canvas-plugins/pull/1282),
  [`6ba63e2`](https://github.com/canvas-medical/canvas-plugins/commit/6ba63e2dbddf20eba12c0f604e2feaa2f57ef7f4))

- Add lab, imaging and referral review commands
  ([#1276](https://github.com/canvas-medical/canvas-plugins/pull/1276),
  [`0f8824e`](https://github.com/canvas-medical/canvas-plugins/commit/0f8824e1c8eb9403b3a0bb8c25ef1e9dd6a2bbd3))


## v0.79.0 (2025-11-25)

### Features

- Improve logging ([#1077](https://github.com/canvas-medical/canvas-plugins/pull/1077),
  [`f57b9e2`](https://github.com/canvas-medical/canvas-plugins/commit/f57b9e23f5feaab9c3808ea0df1efe60d6369716))


## v0.78.0 (2025-11-24)

### Chores

- Fix pre-commit linting errors for example-plugins
  ([#1297](https://github.com/canvas-medical/canvas-plugins/pull/1297),
  [`67354f9`](https://github.com/canvas-medical/canvas-plugins/commit/67354f9e6a1f4f4a46d0604c21d69691d3c879ac))

- Update pyproject for tests to grab local directory
  ([#1285](https://github.com/canvas-medical/canvas-plugins/pull/1285),
  [`3029217`](https://github.com/canvas-medical/canvas-plugins/commit/302921791291c3c2143531d64cb4d6a711ab5709))

- Update structure for all example-plugins
  ([#1296](https://github.com/canvas-medical/canvas-plugins/pull/1296),
  [`caed95b`](https://github.com/canvas-medical/canvas-plugins/commit/caed95b1c369be7f7e179d1c5600bb4ef566257e))

### Features

- Adds PracticeLocationAddress and allowed imports for PDMP plugin
  ([#1190](https://github.com/canvas-medical/canvas-plugins/pull/1190),
  [`9a99933`](https://github.com/canvas-medical/canvas-plugins/commit/9a9993369b4304c58fe2c43cb44cc1c854d8f76b))

Co-authored-by: Reba Magier <reba.magier@canvasmedical.com>


## v0.77.0 (2025-11-17)

### Features

- Add event actor and source to events and effects
  ([#1197](https://github.com/canvas-medical/canvas-plugins/pull/1197),
  [`cd43a18`](https://github.com/canvas-medical/canvas-plugins/commit/cd43a188446fad980b51fec9568e889aa588caf8))


## v0.76.0 (2025-11-11)

### Chores

- Fix python version when running pytests with uv
  ([#1248](https://github.com/canvas-medical/canvas-plugins/pull/1248),
  [`e10eb3f`](https://github.com/canvas-medical/canvas-plugins/commit/e10eb3f15243cca5f1000caf1009bf8711a058f0))

### Features

- Add dataclasses to allowed list
  ([#1244](https://github.com/canvas-medical/canvas-plugins/pull/1244),
  [`5fc7e98`](https://github.com/canvas-medical/canvas-plugins/commit/5fc7e983d9c80a8d6dcb85b5839bbecadc11115b))

- Allow prescribe commands to be set in_review
  ([#1246](https://github.com/canvas-medical/canvas-plugins/pull/1246),
  [`4bf5af3`](https://github.com/canvas-medical/canvas-plugins/commit/4bf5af3e1510c5f46185d30090807ef14959aafc))

- Batch originate command effect ([#834](https://github.com/canvas-medical/canvas-plugins/pull/834),
  [`fff2c53`](https://github.com/canvas-medical/canvas-plugins/commit/fff2c53c35b41723afd7c3bdee9118dc67d8cf82))

- Set up tests for example-plugins KOALA-3505
  ([#1171](https://github.com/canvas-medical/canvas-plugins/pull/1171),
  [`403890b`](https://github.com/canvas-medical/canvas-plugins/commit/403890b83d7646cf34d24ff9f7f7d867e56d92d3))

Signed-off-by: Mary Dickson <mary.dickson@canvasmedical.com>

Co-authored-by: José Magalhães <jose.magalhaes@canvasmedical.com>

Co-authored-by: Beau Gunderson <beau@beaugunderson.com>


## v0.75.0 (2025-11-04)

### Features

- Add claim events (koala-3187)
  ([#1143](https://github.com/canvas-medical/canvas-plugins/pull/1143),
  [`d805e3c`](https://github.com/canvas-medical/canvas-plugins/commit/d805e3c47500228f51dc7396654f92b8103119c4))

Co-authored-by: Michela Iannaccone <michela.iannaccone@canvasmedical.com>

- Add ClaimLabel to data module
  ([#1166](https://github.com/canvas-medical/canvas-plugins/pull/1166),
  [`c64e6ee`](https://github.com/canvas-medical/canvas-plugins/commit/c64e6ee61ec441275e562d0669b1e4b089aee2d2))

Signed-off-by: Michela Iannaccone <mbiannaccone@gmail.com>

- Claimcomment model and factory
  ([#1192](https://github.com/canvas-medical/canvas-plugins/pull/1192),
  [`cb20770`](https://github.com/canvas-medical/canvas-plugins/commit/cb20770eb88baa6cd823e913c6bc153b66af9e26))

- Create claimprovider model and factory
  ([#1195](https://github.com/canvas-medical/canvas-plugins/pull/1195),
  [`0bc4bcf`](https://github.com/canvas-medical/canvas-plugins/commit/0bc4bcf18449a9c5126d62b300b3948f9dec6403))

- Move claim to queue effect ([#1202](https://github.com/canvas-medical/canvas-plugins/pull/1202),
  [`659298b`](https://github.com/canvas-medical/canvas-plugins/commit/659298ba4794698960777c19e3579cc3e8d04b3a))

Signed-off-by: Michela Iannaccone <mbiannaccone@gmail.com>

Co-authored-by: José Magalhães <jose.magalhaes@canvasmedical.com>


## v0.74.1 (2025-11-03)

### Bug Fixes

- Change how we validate cpt_code and cvx_code in immunization statement command
  ([#1226](https://github.com/canvas-medical/canvas-plugins/pull/1226),
  [`fedc545`](https://github.com/canvas-medical/canvas-plugins/commit/fedc54580998b5faba9001e85e35f2bb082e20fe))


## v0.74.0 (2025-10-30)

### Features

- Add UpdateClaimLineItem effect
  ([#1213](https://github.com/canvas-medical/canvas-plugins/pull/1213),
  [`8840d98`](https://github.com/canvas-medical/canvas-plugins/commit/8840d986529052ae3fdf5ebfb75d7cd59d39b47d))

Signed-off-by: Michela Iannaccone <mbiannaccone@gmail.com>

- Claim label effects ([#1179](https://github.com/canvas-medical/canvas-plugins/pull/1179),
  [`cc6e4da`](https://github.com/canvas-medical/canvas-plugins/commit/cc6e4da1a4241852a3d4f1636f7e223c07c0ee37))

Signed-off-by: Michela Iannaccone <mbiannaccone@gmail.com>

- Create push charges effect on note
  ([#1163](https://github.com/canvas-medical/canvas-plugins/pull/1163),
  [`53e76b4`](https://github.com/canvas-medical/canvas-plugins/commit/53e76b49ed0795ebb70db7160ef870656f8e4569))

Signed-off-by: Michela Iannaccone <mbiannaccone@gmail.com>


## v0.73.0 (2025-10-28)

### Bug Fixes

- Add missing prescriber field command events
  ([#1199](https://github.com/canvas-medical/canvas-plugins/pull/1199),
  [`663ef4b`](https://github.com/canvas-medical/canvas-plugins/commit/663ef4b98b0ce61adfc729dc86ff8be7e6e17f2c))

### Features

- Add fax note effect ([#1146](https://github.com/canvas-medical/canvas-plugins/pull/1146),
  [`29f300a`](https://github.com/canvas-medical/canvas-plugins/commit/29f300a0c7bdd4ae2df205542ed1ba0c76255045))

- Panda-387 Implement appointment label management
  ([#840](https://github.com/canvas-medical/canvas-plugins/pull/840),
  [`65e1791`](https://github.com/canvas-medical/canvas-plugins/commit/65e1791bcc2190ce6c6a36c438036d80592e0123))

Co-authored-by: nikola-milev-vicert <nikola.milev@vicert.com>

- Task metadata ([#1174](https://github.com/canvas-medical/canvas-plugins/pull/1174),
  [`d5a28f5`](https://github.com/canvas-medical/canvas-plugins/commit/d5a28f57bca8a3d9e9c88b1909faf84c50d96814))


## v0.72.1 (2025-10-21)

### Bug Fixes

- Clear template loader cache on plugin updates
  ([#1189](https://github.com/canvas-medical/canvas-plugins/pull/1189),
  [`98e19ff`](https://github.com/canvas-medical/canvas-plugins/commit/98e19ff8ccea2769c280d55c7074af0124fa22f8))


## v0.72.0 (2025-10-16)

### Features

- Add cpt to questionnaire schema
  ([#1178](https://github.com/canvas-medical/canvas-plugins/pull/1178),
  [`7684604`](https://github.com/canvas-medical/canvas-plugins/commit/768460478d82101d47793be991b8f3f91960ed0d))


## v0.71.1 (2025-10-16)

### Bug Fixes

- Revert "chore: update Python matrix (#1160)"
  ([#1184](https://github.com/canvas-medical/canvas-plugins/pull/1184),
  [`0e2a326`](https://github.com/canvas-medical/canvas-plugins/commit/0e2a3269f498b3395c0aff54b31d6eae94f3b108))


## v0.71.0 (2025-10-16)

### Bug Fixes

- Rename example plugin methods
  ([#1181](https://github.com/canvas-medical/canvas-plugins/pull/1181),
  [`6487996`](https://github.com/canvas-medical/canvas-plugins/commit/6487996ca25560d4bd04f002eff12e00af6458db))

- Unload plugin handlers before reloading a specific plugin
  ([#1165](https://github.com/canvas-medical/canvas-plugins/pull/1165),
  [`d389a16`](https://github.com/canvas-medical/canvas-plugins/commit/d389a1686bd8f4d4fb07c762774b229ac9c5c3da))

### Chores

- Update Python matrix ([#1160](https://github.com/canvas-medical/canvas-plugins/pull/1160),
  [`1d98693`](https://github.com/canvas-medical/canvas-plugins/commit/1d98693d36de849dd5dd802358b70698932b0273))

### Features

- Add events/effects for detected issue annotation and grouping on chart
  ([#1140](https://github.com/canvas-medical/canvas-plugins/pull/1140),
  [`61a3e9d`](https://github.com/canvas-medical/canvas-plugins/commit/61a3e9d6623cbeff9ea72dd2a3da41916c50bf52))

- Add free text option support for medication statement, perform, family, past surgical history and
  immunization statement ([#1131](https://github.com/canvas-medical/canvas-plugins/pull/1131),
  [`93455df`](https://github.com/canvas-medical/canvas-plugins/commit/93455dfa4723831d71ba4d630adfea47a3759965))

- Add message transmission events and allow message read to be set
  ([#1133](https://github.com/canvas-medical/canvas-plugins/pull/1133),
  [`e91becd`](https://github.com/canvas-medical/canvas-plugins/commit/e91becd6741f3a9ea1f48ed41e71ff88f9c25499))

- Allow template inheritance in plugins
  ([#1152](https://github.com/canvas-medical/canvas-plugins/pull/1152),
  [`1764238`](https://github.com/canvas-medical/canvas-plugins/commit/17642381b2f23cad582516a4a3ba7f5bd6eb6739))


## v0.70.0 (2025-10-14)

### Features

- [panda-607]: Modified sig field max_length for MedicationStatement
  ([#1147](https://github.com/canvas-medical/canvas-plugins/pull/1147),
  [`cd636db`](https://github.com/canvas-medical/canvas-plugins/commit/cd636db0aec054e1280f0aa2817bea9f8444e531))

Co-authored-by: Reba Magier <reba.magier@canvasmedical.com>


## v0.69.0 (2025-10-10)

### Bug Fixes

- Configure the pool to check connections before handing them out
  ([#1135](https://github.com/canvas-medical/canvas-plugins/pull/1135),
  [`ca23e98`](https://github.com/canvas-medical/canvas-plugins/commit/ca23e9851a038d2340d3eef36c981881fee6a3b0))

### Chores

- Auto-update pre-commit hooks ([#979](https://github.com/canvas-medical/canvas-plugins/pull/979),
  [`e834cea`](https://github.com/canvas-medical/canvas-plugins/commit/e834cea58cc6a4fed992b2d9f60bd2df62cf5afe))

- Fix mypy pre-commit hook ([#1157](https://github.com/canvas-medical/canvas-plugins/pull/1157),
  [`17114e2`](https://github.com/canvas-medical/canvas-plugins/commit/17114e275fbd1dba3c9064b56efb4472a41fef5d))

- **deps**: Bump ruff from 0.12.10 to 0.14.0
  ([#1155](https://github.com/canvas-medical/canvas-plugins/pull/1155),
  [`a28fdb4`](https://github.com/canvas-medical/canvas-plugins/commit/a28fdb49a7947efa924b1bd8aec14a9dc5b96da5))

### Features

- Log aptible process id and send it to influx
  ([#1136](https://github.com/canvas-medical/canvas-plugins/pull/1136),
  [`fb8855f`](https://github.com/canvas-medical/canvas-plugins/commit/fb8855f6454b0c8c0a6a294059a3a3d22c8d2dd0))

Signed-off-by: David Jantzen <mr.djantzen@gmail.com>

Co-authored-by: Beau Gunderson <beau@beaugunderson.com>


## v0.68.0 (2025-10-07)

### Bug Fixes

- Fix data model factories ([#1134](https://github.com/canvas-medical/canvas-plugins/pull/1134),
  [`26f3bb2`](https://github.com/canvas-medical/canvas-plugins/commit/26f3bb2a07f36e8819eb7d2cb4237c1f01a505c3))

- **data**: Add TimestampedModel, Coding and AuditedModel
  ([#1108](https://github.com/canvas-medical/canvas-plugins/pull/1108),
  [`e68a8c1`](https://github.com/canvas-medical/canvas-plugins/commit/e68a8c1eafde404cd64938cc811640bca06a990f))

### Chores

- Rename class to Conditions ([#1142](https://github.com/canvas-medical/canvas-plugins/pull/1142),
  [`156f3d8`](https://github.com/canvas-medical/canvas-plugins/commit/156f3d89c0db1fa44faf5e3b9a2771ddd78c2abc))

### Features

- Add a reschedule effect for appointments and reschedule events
  ([#1126](https://github.com/canvas-medical/canvas-plugins/pull/1126),
  [`57dc39f`](https://github.com/canvas-medical/canvas-plugins/commit/57dc39ff37321f8d0f2ab1cb69b58caf5ebc1013))

- Allow an application handler to return one effect OR multiple effects
  ([#1114](https://github.com/canvas-medical/canvas-plugins/pull/1114),
  [`c983589`](https://github.com/canvas-medical/canvas-plugins/commit/c983589e5d6ee37c5a86d0316199e5a05fe20856))

- Appointments slots search ([#1050](https://github.com/canvas-medical/canvas-plugins/pull/1050),
  [`707a504`](https://github.com/canvas-medical/canvas-plugins/commit/707a50447d547e5e3ae0c53cd1f71618c6ae85db))


## v0.67.0 (2025-10-02)

### Features

- Add patientmetada to patient create effect
  ([#1083](https://github.com/canvas-medical/canvas-plugins/pull/1083),
  [`bc69040`](https://github.com/canvas-medical/canvas-plugins/commit/bc690403878eb68f4018c2dfd33233f848b6f74c))

- Create eligibilitysummary model
  ([#1093](https://github.com/canvas-medical/canvas-plugins/pull/1093),
  [`933a96e`](https://github.com/canvas-medical/canvas-plugins/commit/933a96ebd003f566e135e3cb678c9f8eab78d905))

- Create send contact verification effect
  ([#1034](https://github.com/canvas-medical/canvas-plugins/pull/1034),
  [`819dcd7`](https://github.com/canvas-medical/canvas-plugins/commit/819dcd75f34129e641f73022a3decd2b728fc55f))


## v0.66.0 (2025-10-01)

### Bug Fixes

- Prevent PrescribeCommand.edit() from incorrectly unsetting type_to_dispense
  ([#1028](https://github.com/canvas-medical/canvas-plugins/pull/1028),
  [`42294bd`](https://github.com/canvas-medical/canvas-plugins/commit/42294bded179719ff194656ba8683e0ead923b12))

### Chores

- **deps**: Bump the production-patches group with 2 updates
  ([#1085](https://github.com/canvas-medical/canvas-plugins/pull/1085),
  [`b8a1627`](https://github.com/canvas-medical/canvas-plugins/commit/b8a162760e78ff5248ca2eedea3993048f90fafe))

- **deps**: Bump typer from 0.15.1 to 0.19.2
  ([#1086](https://github.com/canvas-medical/canvas-plugins/pull/1086),
  [`12912f5`](https://github.com/canvas-medical/canvas-plugins/commit/12912f5520e604b09763a1a9896f4d189f0004a3))

### Features

- Add abnormal lab task notification plugin
  ([#1072](https://github.com/canvas-medical/canvas-plugins/pull/1072),
  [`4062b9f`](https://github.com/canvas-medical/canvas-plugins/commit/4062b9f3348817d49c109f1653d0d061c7fe4eab))

Co-authored-by: copilot-swe-agent[bot] <198982749+Copilot@users.noreply.github.com>

Co-authored-by: Mary Dickson <mary.dickson@canvasmedical.com>

Co-authored-by: Michela Iannaccone <michela.iannaccone@canvasmedical.com>

- Add medication history related models
  ([#1094](https://github.com/canvas-medical/canvas-plugins/pull/1094),
  [`f6330d4`](https://github.com/canvas-medical/canvas-plugins/commit/f6330d4a08d65b8b18c079ab3a938234a513665d))

- Add Trim and Coalesce to allowed django.db.models.functions imports
  ([#1097](https://github.com/canvas-medical/canvas-plugins/pull/1097),
  [`aaa9dae`](https://github.com/canvas-medical/canvas-plugins/commit/aaa9dae1c91139d0611ebf013a4ec99df9c592a1))

Co-authored-by: copilot-swe-agent[bot] <198982749+Copilot@users.noreply.github.com>

Co-authored-by: marythought <10136229+marythought@users.noreply.github.com>

Co-authored-by: Mary Dickson <mary.dickson@canvasmedical.com>


## v0.65.0 (2025-09-25)

### Chores

- **docs**: Recurrence example plugin
  ([#1057](https://github.com/canvas-medical/canvas-plugins/pull/1057),
  [`0234ccb`](https://github.com/canvas-medical/canvas-plugins/commit/0234ccbf6cde1e09f91bcf818811f628190bc823))

### Features

- Add typing.TypeGuard to sandbox environment
  ([#962](https://github.com/canvas-medical/canvas-plugins/pull/962),
  [`96a11db`](https://github.com/canvas-medical/canvas-plugins/commit/96a11db330e11eee3edb9bd0f166697f2cfc75b9))

Co-authored-by: copilot-swe-agent[bot] <198982749+Copilot@users.noreply.github.com>

Co-authored-by: Mary Dickson <mary.dickson@canvasmedical.com>

- Questionnaire branching logic (PANDA-512)
  ([#987](https://github.com/canvas-medical/canvas-plugins/pull/987),
  [`471aec4`](https://github.com/canvas-medical/canvas-plugins/commit/471aec4e1eb6eebc4028dc2b47987a80194e84b8))

Signed-off-by: Reba Magier <reba.magier@canvasmedical.com>

Co-authored-by: Reba Magier <reba.magier@canvasmedical.com>


## v0.64.0 (2025-09-23)

### Features

- Add bare bones copilot instructions
  ([#1075](https://github.com/canvas-medical/canvas-plugins/pull/1075),
  [`4b2c269`](https://github.com/canvas-medical/canvas-plugins/commit/4b2c2693a305960c4d664fee8ee11f7b5f113512))

- Add claim diagnosis code model
  ([#1041](https://github.com/canvas-medical/canvas-plugins/pull/1041),
  [`77fa630`](https://github.com/canvas-medical/canvas-plugins/commit/77fa63072e9885e5e183e95d10c7a0a3eeeaea01))

Co-authored-by: Michela Iannaccone <mbiannaccone@gmail.com>

- Add encounter to data module ([#1024](https://github.com/canvas-medical/canvas-plugins/pull/1024),
  [`19d6d99`](https://github.com/canvas-medical/canvas-plugins/commit/19d6d9935c8ae3a5fe52a56ede482997995863d5))

- Add example plugin for a PUT Appointment updater endpoint
  ([#985](https://github.com/canvas-medical/canvas-plugins/pull/985),
  [`730dcb5`](https://github.com/canvas-medical/canvas-plugins/commit/730dcb584a8e97b6c7877c7f7e974875c46ddf89))

Co-authored-by: Mary Dickson <marydickson@Marys-MacBook-Pro.local>

- Create medication statement and stop medication event models
  ([#988](https://github.com/canvas-medical/canvas-plugins/pull/988),
  [`a9a2535`](https://github.com/canvas-medical/canvas-plugins/commit/a9a25353b712c93c4e34db5ff6f829baff55d25f))

Signed-off-by: Michela Iannaccone <mbiannaccone@gmail.com>

- Data - patient ethnicity (KOALA-3119)
  ([#1018](https://github.com/canvas-medical/canvas-plugins/pull/1018),
  [`7216242`](https://github.com/canvas-medical/canvas-plugins/commit/7216242ea15d4d7bce2905870c0c5dd41ee563c2))

Co-authored-by: Michela Iannaccone <mbiannaccone@gmail.com>

- Update pool size and add interstitial variable
  ([#1062](https://github.com/canvas-medical/canvas-plugins/pull/1062),
  [`0bc97da`](https://github.com/canvas-medical/canvas-plugins/commit/0bc97da96b845ed082d4173052a0940557cd610a))


## v0.63.0 (2025-09-15)

### Features

- Add Immunization related models
  ([#1019](https://github.com/canvas-medical/canvas-plugins/pull/1019),
  [`f6c6531`](https://github.com/canvas-medical/canvas-plugins/commit/f6c6531c91999f1ab279ed464534ed2829b23c79))

- Appointment metadata, form fields and recurrence
  ([#1004](https://github.com/canvas-medical/canvas-plugins/pull/1004),
  [`e9b794c`](https://github.com/canvas-medical/canvas-plugins/commit/e9b794cdf5d5e0cbb00dfb26a5ba5cd6d9960615))

Co-authored-by: Miguel Quintas <miguel.quintas@canvasmedical.com>

Co-authored-by: Nuno Silva <nuno.silva@canvasmedical.com>

- Generate full chart pdf effect ([#980](https://github.com/canvas-medical/canvas-plugins/pull/980),
  [`12fb52f`](https://github.com/canvas-medical/canvas-plugins/commit/12fb52ff77061c5b088de71336cddfe330c25eb6))

- Implement context change events for plugin applications
  ([#995](https://github.com/canvas-medical/canvas-plugins/pull/995),
  [`8dcd36b`](https://github.com/canvas-medical/canvas-plugins/commit/8dcd36b3258a450907c30910457971c38f904ef4))

- **example-plugins**: Ai note titles KOALA-3178
  ([#897](https://github.com/canvas-medical/canvas-plugins/pull/897),
  [`046af73`](https://github.com/canvas-medical/canvas-plugins/commit/046af73be5844de98fabfe5391ac2671f38842b8))


## v0.62.0 (2025-09-09)

### Features

- Remove restriction on setting UUID for note
  ([#881](https://github.com/canvas-medical/canvas-plugins/pull/881),
  [`a3a6aa9`](https://github.com/canvas-medical/canvas-plugins/commit/a3a6aa946debb02a80a22d7cb86a2cab598b0ea0))

Co-authored-by: Michela Iannaccone <mbiannaccone@gmail.com>


## v0.61.0 (2025-09-09)

### Features

- Include effect type in the protocol card recommendation context
  ([#891](https://github.com/canvas-medical/canvas-plugins/pull/891),
  [`4d756be`](https://github.com/canvas-medical/canvas-plugins/commit/4d756be60b526133de4c8d4476c08518e07de36e))

Co-authored-by: Mary Dickson <mary.dickson@canvasmedical.com>


## v0.60.0 (2025-09-08)

### Chores

- **deps**: Bump the production-patches group across 1 directory with 2 updates
  ([#1006](https://github.com/canvas-medical/canvas-plugins/pull/1006),
  [`ab6beeb`](https://github.com/canvas-medical/canvas-plugins/commit/ab6beebcc942913f3a27d3ecdfd47e04d03e9ee4))

### Features

- Add ProtocolCurrent, Facility, and PatientFacilityAddress to data module
  ([#890](https://github.com/canvas-medical/canvas-plugins/pull/890),
  [`d13a382`](https://github.com/canvas-medical/canvas-plugins/commit/d13a3827016c9519517a152313dc1449d57d9fa9))

Co-authored-by: Rui Batista <rui.batista@canvasmedical.com>

Co-authored-by: Nuno Silva <nuno.silva@canvasmedical.com>

- Implement CreatePatientPreferredPharmacies effect
  ([#843](https://github.com/canvas-medical/canvas-plugins/pull/843),
  [`3ad5975`](https://github.com/canvas-medical/canvas-plugins/commit/3ad597558f67d4da8a6409176d74b51969b4f0b8))

- Implement update patient effect
  ([#874](https://github.com/canvas-medical/canvas-plugins/pull/874),
  [`083339a`](https://github.com/canvas-medical/canvas-plugins/commit/083339aed76a5629edee722ad7f3dae9c1ca8ea4))

- Staff license ([#1012](https://github.com/canvas-medical/canvas-plugins/pull/1012),
  [`636a2df`](https://github.com/canvas-medical/canvas-plugins/commit/636a2df004dba0ff8fe2ac484f7e4da64000a944))


## v0.59.0 (2025-09-03)

### Bug Fixes

- Ensure CONVERTED notes are considered editable
  ([#991](https://github.com/canvas-medical/canvas-plugins/pull/991),
  [`0119518`](https://github.com/canvas-medical/canvas-plugins/commit/0119518d1d58ab67009f40a4b6d2a47c0d1a4366))

Co-authored-by: Mary Dickson <mary.dickson@canvasmedical.com>

### Chores

- Add image to example patient portal plugin
  ([#983](https://github.com/canvas-medical/canvas-plugins/pull/983),
  [`73bae45`](https://github.com/canvas-medical/canvas-plugins/commit/73bae45b07c760c123d38ea794fd37b38f2a1fb0))

Signed-off-by: Mary Dickson <mary.dickson@canvasmedical.com>

- Remove data_access from example manifests
  ([#986](https://github.com/canvas-medical/canvas-plugins/pull/986),
  [`73068c8`](https://github.com/canvas-medical/canvas-plugins/commit/73068c8275d9ec82138fda94b0df4c77686302f3))

### Features

- Add goal to data module ([#873](https://github.com/canvas-medical/canvas-plugins/pull/873),
  [`8fd0933`](https://github.com/canvas-medical/canvas-plugins/commit/8fd0933eabaed62822292cc7cd435b6480fbe2d3))

Co-authored-by: Mary Dickson <mary.dickson@canvasmedical.com>


## v0.58.1 (2025-08-26)

### Bug Fixes

- **cli**: Include plugin template test package
  ([#967](https://github.com/canvas-medical/canvas-plugins/pull/967),
  [`3e40473`](https://github.com/canvas-medical/canvas-plugins/commit/3e40473cf0f7251f3269c9aa904a87ce93f37c65))


## v0.58.0 (2025-08-26)

### Features

- **cli**: Add local database support to the run-plugin cli command
  ([#859](https://github.com/canvas-medical/canvas-plugins/pull/859),
  [`8c6417a`](https://github.com/canvas-medical/canvas-plugins/commit/8c6417acdaf6b11cdb6d2e96ce169adf6810d10d))

- **tests**: Add test utilities package
  ([#842](https://github.com/canvas-medical/canvas-plugins/pull/842),
  [`ba7f406`](https://github.com/canvas-medical/canvas-plugins/commit/ba7f406a62844432103d740ea74e02737e2b2bcf))


## v0.57.1 (2025-08-25)

### Bug Fixes

- Set size maximums for gRPC messages
  ([#914](https://github.com/canvas-medical/canvas-plugins/pull/914),
  [`82cc22d`](https://github.com/canvas-medical/canvas-plugins/commit/82cc22d834da4420986cfed87f570471c8ff4973))


## v0.57.0 (2025-08-24)

### Chores

- Enable dependabot for uv ([#948](https://github.com/canvas-medical/canvas-plugins/pull/948),
  [`a8b18f2`](https://github.com/canvas-medical/canvas-plugins/commit/a8b18f2e93575a39b3fc0945450e08622143064e))

- **deps**: Bump actions/checkout from 4 to 5
  ([#910](https://github.com/canvas-medical/canvas-plugins/pull/910),
  [`6cb2ade`](https://github.com/canvas-medical/canvas-plugins/commit/6cb2adea02bc0163864bc7ebf652f6ab552fb62e))

- **deps**: Bump amannn/action-semantic-pull-request from 5 to 6
  ([#926](https://github.com/canvas-medical/canvas-plugins/pull/926),
  [`dd53f21`](https://github.com/canvas-medical/canvas-plugins/commit/dd53f2158433fbb23858b5926c7fd2c1721a634e))

- **deps**: Bump jsonschema from 4.23.0 to 4.25.1
  ([#956](https://github.com/canvas-medical/canvas-plugins/pull/956),
  [`86ea295`](https://github.com/canvas-medical/canvas-plugins/commit/86ea295a50bb13397b75d3380bbbabda9fdd093e))

- **deps**: Bump python-dotenv from 1.0.1 to 1.1.1
  ([#951](https://github.com/canvas-medical/canvas-plugins/pull/951),
  [`8a4cca0`](https://github.com/canvas-medical/canvas-plugins/commit/8a4cca09a64820b234c86cfe0ef9c3db4c73a8ac))

- **deps**: Bump rapidfuzz from 3.11.0 to 3.13.0
  ([#955](https://github.com/canvas-medical/canvas-plugins/pull/955),
  [`2d5e2f9`](https://github.com/canvas-medical/canvas-plugins/commit/2d5e2f95685779c9886bce12f0e1834fa9c2f24a))

- **deps**: Bump sentry-sdk from 2.33.2 to 2.35.0
  ([#953](https://github.com/canvas-medical/canvas-plugins/pull/953),
  [`d28080d`](https://github.com/canvas-medical/canvas-plugins/commit/d28080d844d31a0fc3904813f898c14b956a23d5))

- **deps**: Bump the production-patches group with 2 updates
  ([#949](https://github.com/canvas-medical/canvas-plugins/pull/949),
  [`b5d6275`](https://github.com/canvas-medical/canvas-plugins/commit/b5d62752ad5cf36a9137333d22e1d5a1dae3ae35))

- **deps**: Update dev dependencies
  ([#959](https://github.com/canvas-medical/canvas-plugins/pull/959),
  [`59d0baf`](https://github.com/canvas-medical/canvas-plugins/commit/59d0baf20fd464b1fd39a293009be46c97643f45))

- **tests**: Add codecov config ([#960](https://github.com/canvas-medical/canvas-plugins/pull/960),
  [`0f713c3`](https://github.com/canvas-medical/canvas-plugins/commit/0f713c3af0160ce899f84e44b47c46eaf9254ca1))

- **tests**: Add missing ignore dirs to codecov
  ([#963](https://github.com/canvas-medical/canvas-plugins/pull/963),
  [`f5288be`](https://github.com/canvas-medical/canvas-plugins/commit/f5288be2deb03b4ad66451d9f3146825341c363e))

### Features

- **cli**: Configure plugin secrets
  ([#728](https://github.com/canvas-medical/canvas-plugins/pull/728),
  [`62b231a`](https://github.com/canvas-medical/canvas-plugins/commit/62b231a8b381ba76f8a217b89ad499faf7fb3daa))


## v0.56.0 (2025-08-21)

### Features

- Add events and effects for hooking into the SSO authentication flow
  ([#932](https://github.com/canvas-medical/canvas-plugins/pull/932),
  [`cb0c283`](https://github.com/canvas-medical/canvas-plugins/commit/cb0c283b1743ee1526907a92c84d40fec3937947))


## v0.55.0 (2025-08-19)

### Bug Fixes

- Add panel applications ([#841](https://github.com/canvas-medical/canvas-plugins/pull/841),
  [`98d4899`](https://github.com/canvas-medical/canvas-plugins/commit/98d489919a0152617aa287250c400e1a63c37df4))

### Features

- Add panel sections configuration
  ([#815](https://github.com/canvas-medical/canvas-plugins/pull/815),
  [`d080009`](https://github.com/canvas-medical/canvas-plugins/commit/d0800090607db36ae416340b9a4fa1c8d943f239))

- Add patient chart group effect ([#888](https://github.com/canvas-medical/canvas-plugins/pull/888),
  [`5f5a469`](https://github.com/canvas-medical/canvas-plugins/commit/5f5a46957d8954e8ef30d0a2cc7c87f6837522ca))


## v0.54.0 (2025-08-19)

### Bug Fixes

- Plugin_only → plugin_context ([#877](https://github.com/canvas-medical/canvas-plugins/pull/877),
  [`a221cf2`](https://github.com/canvas-medical/canvas-plugins/commit/a221cf2a24e5c67447288af99f3fe1af963cd543))

- Raise on bad status from S3 in `download_plugin`
  ([#744](https://github.com/canvas-medical/canvas-plugins/pull/744),
  [`501de93`](https://github.com/canvas-medical/canvas-plugins/commit/501de93aa6f81afc9dd78748cabcc9363fa5f667))

### Documentation

- Add better description of app launch examples
  ([#906](https://github.com/canvas-medical/canvas-plugins/pull/906),
  [`0315103`](https://github.com/canvas-medical/canvas-plugins/commit/0315103f70ed07145341a698990faa42684821d9))

### Features

- Add ConfigDict to PyDantic sandbox allowlist (koala-3196)
  ([#916](https://github.com/canvas-medical/canvas-plugins/pull/916),
  [`3d3db99`](https://github.com/canvas-medical/canvas-plugins/commit/3d3db99e7df316870298341eb760d398de74b81d))

Co-authored-by: copilot-swe-agent[bot] <198982749+Copilot@users.noreply.github.com>

Co-authored-by: marythought <10136229+marythought@users.noreply.github.com>

Co-authored-by: Beau Gunderson <beau@beaugunderson.com>

- Add warnings if many files, large files, or large total size are found
  ([#831](https://github.com/canvas-medical/canvas-plugins/pull/831),
  [`ac08059`](https://github.com/canvas-medical/canvas-plugins/commit/ac08059cb3dc31bed317fbac9fdfa684a10995c6))

- Implement custom payment processors
  ([#701](https://github.com/canvas-medical/canvas-plugins/pull/701),
  [`9974e53`](https://github.com/canvas-medical/canvas-plugins/commit/9974e53d4bc991f4958ca4ab41f18ba56ee426fc))

Co-authored-by: Miguel Quintas <miguel.quintas@canvasmedical.com>


## v0.53.2 (2025-08-12)

### Bug Fixes

- Add support for installing/uninstalling and loading/reloading a specific plugin
  ([#775](https://github.com/canvas-medical/canvas-plugins/pull/775),
  [`dcc3252`](https://github.com/canvas-medical/canvas-plugins/commit/dcc32524f5caf8d37edb45fd9f3d888dbaced066))


## v0.53.1 (2025-08-12)

### Bug Fixes

- Prevent an issue where the prescribe command effects send compound medication values where not
  desired ([#908](https://github.com/canvas-medical/canvas-plugins/pull/908),
  [`b65ece4`](https://github.com/canvas-medical/canvas-plugins/commit/b65ece4baa539516a74db1a749c14867cb12555a))


## v0.53.0 (2025-08-07)

### Features

- Add pydantic.RootModel to sandbox
  ([#898](https://github.com/canvas-medical/canvas-plugins/pull/898),
  [`780fc15`](https://github.com/canvas-medical/canvas-plugins/commit/780fc15924380cb30bc9f1a0b6920dec83aaa868))

- Add task and task comment author_id
  ([#900](https://github.com/canvas-medical/canvas-plugins/pull/900),
  [`a9fa76b`](https://github.com/canvas-medical/canvas-plugins/commit/a9fa76b2ccfadbe159ddc07535c14df47986121c))


## v0.52.0 (2025-08-06)

### Features

- Add `getattr` to sandbox ([#893](https://github.com/canvas-medical/canvas-plugins/pull/893),
  [`af653d1`](https://github.com/canvas-medical/canvas-plugins/commit/af653d1b59eb850b2fc9b6a2736c175bdd1c953a))

- Order tracking example app ([#879](https://github.com/canvas-medical/canvas-plugins/pull/879),
  [`3e99263`](https://github.com/canvas-medical/canvas-plugins/commit/3e992638558f412b55f80476061fc73a8269429e))


## v0.51.0 (2025-08-05)

### Features

- Add support for ast.Constant (ellipsis)
  ([#880](https://github.com/canvas-medical/canvas-plugins/pull/880),
  [`c089285`](https://github.com/canvas-medical/canvas-plugins/commit/c089285d2eb4d94b4051f28e2fefa410e78de774))

- Remove unused manifest data_access requirement
  ([#882](https://github.com/canvas-medical/canvas-plugins/pull/882),
  [`0282e00`](https://github.com/canvas-medical/canvas-plugins/commit/0282e004e387d8a9eecab06751a29d8f3cd7d014))


## v0.50.0 (2025-07-30)

### Documentation

- Add example plugin - Note and Commands API
  ([#833](https://github.com/canvas-medical/canvas-plugins/pull/833),
  [`f4d5567`](https://github.com/canvas-medical/canvas-plugins/commit/f4d5567ea2c7ad09f3d76867bc492bb10662fd58))

### Features

- Add compound meds model and effect
  ([#789](https://github.com/canvas-medical/canvas-plugins/pull/789),
  [`8f7e6e2`](https://github.com/canvas-medical/canvas-plugins/commit/8f7e6e25a65df7e975b71108b204d29285f602ad))

- Add events for command available actions
  ([#756](https://github.com/canvas-medical/canvas-plugins/pull/756),
  [`8c0982a`](https://github.com/canvas-medical/canvas-plugins/commit/8c0982a119c59b259b31365be252a1d99a96faa7))


## v0.49.0 (2025-07-29)

### Chores

- Add test coverage with codecov ([#864](https://github.com/canvas-medical/canvas-plugins/pull/864),
  [`b2eec06`](https://github.com/canvas-medical/canvas-plugins/commit/b2eec06d24d06cc7636a5dad95139c09dc423c95))

- Auto-update pre-commit hooks ([#865](https://github.com/canvas-medical/canvas-plugins/pull/865),
  [`49b935c`](https://github.com/canvas-medical/canvas-plugins/commit/49b935cbabb27153f4436d3e6bb182770ebe65b2))

Co-authored-by: mbiannaccone <26937791+mbiannaccone@users.noreply.github.com>

### Features

- Add additional imports from Pydantic
  ([#871](https://github.com/canvas-medical/canvas-plugins/pull/871),
  [`d34358d`](https://github.com/canvas-medical/canvas-plugins/commit/d34358d1ba8487834c5af21d7ac5f0c294a2b34c))

Co-authored-by: copilot-swe-agent[bot]

Co-authored-by: Mary Dickson <mary.dickson@canvasmedical.com>

- Add additional jwt imports for verifying tokens
  ([#863](https://github.com/canvas-medical/canvas-plugins/pull/863),
  [`5058cf5`](https://github.com/canvas-medical/canvas-plugins/commit/5058cf57aeef2c3c491b7c7e33f12e374838951c))

- Koala-3011 update plugin install text to reflect async process
  ([#738](https://github.com/canvas-medical/canvas-plugins/pull/738),
  [`b072182`](https://github.com/canvas-medical/canvas-plugins/commit/b0721825bfd5f1325f6b82219d85a52db1c77a6a))

Signed-off-by: Mary Dickson <mdickson@gmail.com>

Co-authored-by: Andrew Duane <andrew.duane@canvasmedical.com>


## v0.48.0 (2025-07-24)

### Chores

- Auto-update pre-commit hooks ([#434](https://github.com/canvas-medical/canvas-plugins/pull/434),
  [`3393db4`](https://github.com/canvas-medical/canvas-plugins/commit/3393db457f990751a9a9eb19e808b0cd1a7b67c1))

Co-authored-by: mbiannaccone <26937791+mbiannaccone@users.noreply.github.com>

### Features

- Add example patient sync plugin
  ([#724](https://github.com/canvas-medical/canvas-plugins/pull/724),
  [`339763c`](https://github.com/canvas-medical/canvas-plugins/commit/339763ca8a766ba22463b6b4e3d60f07577cb76a))

Signed-off-by: Mary Dickson <mdickson@gmail.com>

- Add Union to allowed import list
  ([#856](https://github.com/canvas-medical/canvas-plugins/pull/856),
  [`7a44a2d`](https://github.com/canvas-medical/canvas-plugins/commit/7a44a2d5ed55f9d95f8c3285e398786425728bc8))


## v0.47.0 (2025-07-23)

### Features

- Add Optional to imports ([#854](https://github.com/canvas-medical/canvas-plugins/pull/854),
  [`25e2c52`](https://github.com/canvas-medical/canvas-plugins/commit/25e2c526219905e3e4ed3a131cdc89d946783eff))


## v0.46.0 (2025-07-23)

### Bug Fixes

- Immunization statement allowed_imports
  ([#853](https://github.com/canvas-medical/canvas-plugins/pull/853),
  [`4fb2ec9`](https://github.com/canvas-medical/canvas-plugins/commit/4fb2ec92a1ea195ef1673af0eea062b3687297e2))

### Chores

- Make django models compatible with SQLite
  ([#791](https://github.com/canvas-medical/canvas-plugins/pull/791),
  [`23569ae`](https://github.com/canvas-medical/canvas-plugins/commit/23569aef5d93fd718c0f1eb0b575c24f74542299))

- Update question toggle tests to patch the correct method
  ([#852](https://github.com/canvas-medical/canvas-plugins/pull/852),
  [`851be8f`](https://github.com/canvas-medical/canvas-plugins/commit/851be8f787cf9d26046fcb2d57d651a8d6168e34))

- **ci**: Do not run pre-commit auto update action on forks
  ([#828](https://github.com/canvas-medical/canvas-plugins/pull/828),
  [`ec04c90`](https://github.com/canvas-medical/canvas-plugins/commit/ec04c9047fc15c2ac27c96dfdc8a253be0be6717))

- **tests**: Fix test settings ([#851](https://github.com/canvas-medical/canvas-plugins/pull/851),
  [`9a67afc`](https://github.com/canvas-medical/canvas-plugins/commit/9a67afc126a800131ae559145e0e133b943ab31f))

### Features

- Add cryptography dependency ([#832](https://github.com/canvas-medical/canvas-plugins/pull/832),
  [`1e4ab18`](https://github.com/canvas-medical/canvas-plugins/commit/1e4ab18b3125860995a08a4d5a68f805e612006a))

- Add support for the match operator
  ([#850](https://github.com/canvas-medical/canvas-plugins/pull/850),
  [`bf74559`](https://github.com/canvas-medical/canvas-plugins/commit/bf745592ccf97dad1262cd9c50f2c72d6afe18de))

- Create charge description master data model
  ([#778](https://github.com/canvas-medical/canvas-plugins/pull/778),
  [`50e4019`](https://github.com/canvas-medical/canvas-plugins/commit/50e40195998cb12472fe63821da0bd2c8a3ce266))

- Create new staff events ([#723](https://github.com/canvas-medical/canvas-plugins/pull/723),
  [`9e73635`](https://github.com/canvas-medical/canvas-plugins/commit/9e73635ff81de6ff9a19a322772d1a5ffff24c32))

- Grant access to patientmetadata events
  ([#830](https://github.com/canvas-medical/canvas-plugins/pull/830),
  [`2cff0b8`](https://github.com/canvas-medical/canvas-plugins/commit/2cff0b814aaafc35e17fecaf96615369442e18c5))

- Implement immunization statement command
  ([#829](https://github.com/canvas-medical/canvas-plugins/pull/829),
  [`91333d0`](https://github.com/canvas-medical/canvas-plugins/commit/91333d0c537d2d0852c2e9919bd8c171ab65439f))

- Implement question toggles for questionnaire based commands
  ([#746](https://github.com/canvas-medical/canvas-plugins/pull/746),
  [`c83b34a`](https://github.com/canvas-medical/canvas-plugins/commit/c83b34a916676262b7af7f84291baa97334cc22f))

- Save memory in plugin_runner ([#837](https://github.com/canvas-medical/canvas-plugins/pull/837),
  [`8c216b1`](https://github.com/canvas-medical/canvas-plugins/commit/8c216b16380329a04cd30c4cc4fcf29740cf1ac1))

- **events**: Add document reference events
  ([#726](https://github.com/canvas-medical/canvas-plugins/pull/726),
  [`893ee1d`](https://github.com/canvas-medical/canvas-plugins/commit/893ee1dc2692494e23415eab9acfd2b4e25ed101))

- **plugin**: Add example Footer Widget for the patient portal plugin
  ([#711](https://github.com/canvas-medical/canvas-plugins/pull/711),
  [`fb73bc2`](https://github.com/canvas-medical/canvas-plugins/commit/fb73bc2673adc52b208316080628f2f74c6f83d7))

- **plugins**: Add Patient Portal Care Team widget sample
  ([#716](https://github.com/canvas-medical/canvas-plugins/pull/716),
  [`f31dd07`](https://github.com/canvas-medical/canvas-plugins/commit/f31dd07b4402e4d8691c1ff1c38bd9792a8f2e5c))


## v0.45.0 (2025-07-17)

### Bug Fixes

- Set default pharmacy search term
  ([#777](https://github.com/canvas-medical/canvas-plugins/pull/777),
  [`134337a`](https://github.com/canvas-medical/canvas-plugins/commit/134337a08b499aa32a03111e9ac1b4054420970a))

### Features

- Add additional allowed imports for abc and typing
  ([#765](https://github.com/canvas-medical/canvas-plugins/pull/765),
  [`78caa9f`](https://github.com/canvas-medical/canvas-plugins/commit/78caa9f3a1247f18941b3de6d97b1f3848dd2ee3))

- Add note state change event models
  ([#779](https://github.com/canvas-medical/canvas-plugins/pull/779),
  [`79928a2`](https://github.com/canvas-medical/canvas-plugins/commit/79928a2125aeb3b5f8132f1aa12adbfeb1a5b31b))

- Implement vitals visualizer plugin with interactive chart and table display (koala-3030)
  ([#752](https://github.com/canvas-medical/canvas-plugins/pull/752),
  [`eacedb3`](https://github.com/canvas-medical/canvas-plugins/commit/eacedb3b62abac19b12a5b9dd61985a6f81e8f95))

Co-authored-by: copilot-swe-agent[bot] <198982749+Copilot@users.noreply.github.com>

Co-authored-by: Mary Dickson <mary.dickson@canvasmedical.com>

Co-authored-by: beaugunderson <61791+beaugunderson@users.noreply.github.com>

- **cli**: Add ability to ignore files when packaging
  ([#773](https://github.com/canvas-medical/canvas-plugins/pull/773),
  [`09d1ff4`](https://github.com/canvas-medical/canvas-plugins/commit/09d1ff4bfeaa905a16316f553914711e148ab776))


## v0.44.3 (2025-07-07)

### Bug Fixes

- Remove cert validation from pharmacy
  ([#776](https://github.com/canvas-medical/canvas-plugins/pull/776),
  [`96748e2`](https://github.com/canvas-medical/canvas-plugins/commit/96748e26138f37abdb431240a30e1a95e63bf4ce))


## v0.44.2 (2025-07-04)

### Bug Fixes

- Env var and default url for pharmacy service
  ([#770](https://github.com/canvas-medical/canvas-plugins/pull/770),
  [`bd88b05`](https://github.com/canvas-medical/canvas-plugins/commit/bd88b05f31f8d5798b2a0c2c187fb8dff3100e9c))


## v0.44.1 (2025-07-03)

### Bug Fixes

- Fix InstallmentPlan data model ([#755](https://github.com/canvas-medical/canvas-plugins/pull/755),
  [`c6b1f58`](https://github.com/canvas-medical/canvas-plugins/commit/c6b1f583c73bead98e0040b46df424ed02b23a86))


## v0.44.0 (2025-07-03)

### Chores

- Create patient portal appointment filter plugin example
  ([#718](https://github.com/canvas-medical/canvas-plugins/pull/718),
  [`0d5ec9d`](https://github.com/canvas-medical/canvas-plugins/commit/0d5ec9dd1d6a77bf6af9f3cdc962a7208b75b8ce))

Signed-off-by: Nuno Silva <nuno.silva@glazedsolutions.com>

Co-authored-by: Mary Dickson <mdickson@gmail.com>

### Features

- Add businessline, patientconsent, payorspecificcharge to data module
  ([#704](https://github.com/canvas-medical/canvas-plugins/pull/704),
  [`4409ee8`](https://github.com/canvas-medical/canvas-plugins/commit/4409ee890bf8d2ac5aa1811e3ec913997fa7af39))

Signed-off-by: Michela Iannaccone <mbiannaccone@gmail.com>

- Add Patient Portal Plugin with Header Widget
  ([#697](https://github.com/canvas-medical/canvas-plugins/pull/697),
  [`db9f33d`](https://github.com/canvas-medical/canvas-plugins/commit/db9f33df972985010197487a0be4f26772f48589))

- Add simple Canvas plugin example with note header button and hello world UI
  ([#740](https://github.com/canvas-medical/canvas-plugins/pull/740),
  [`c13fed1`](https://github.com/canvas-medical/canvas-plugins/commit/c13fed14ef0377c42c8670f965f02f1b8ea21b4b))

Co-authored-by: copilot-swe-agent[bot] <198982749+Copilot@users.noreply.github.com>

Co-authored-by: marythought <10136229+marythought@users.noreply.github.com>

- Add user last invite date time field
  ([#646](https://github.com/canvas-medical/canvas-plugins/pull/646),
  [`849be63`](https://github.com/canvas-medical/canvas-plugins/commit/849be63ff7ed3207fe10012662146fe85b3ce80b))

- Implement effects for updating and deleting/cancelling notes, appointments, and schedule events
  ([#712](https://github.com/canvas-medical/canvas-plugins/pull/712),
  [`61df2ac`](https://github.com/canvas-medical/canvas-plugins/commit/61df2acaf385f95f1506d80c684c9f2074ac5ebf))

Signed-off-by: Nuno Silva <nuno.silva@glazedsolutions.com>

Co-authored-by: José Magalhães <jose.magalhaes@canvasmedical.com>

- **cli**: Replace keyring with file-based token storage
  ([#725](https://github.com/canvas-medical/canvas-plugins/pull/725),
  [`70c0c77`](https://github.com/canvas-medical/canvas-plugins/commit/70c0c77d97e3bf9f48f2a41d3919405e9d68f82f))


## v0.43.0 (2025-07-01)

### Features

- Add can_be_snoozed to ProtocolCard
  ([#657](https://github.com/canvas-medical/canvas-plugins/pull/657),
  [`55566dc`](https://github.com/canvas-medical/canvas-plugins/commit/55566dc1596135c0cad49aacb07044be59210d82))

- Add claim and associated data modules
  ([#638](https://github.com/canvas-medical/canvas-plugins/pull/638),
  [`bbef4c5`](https://github.com/canvas-medical/canvas-plugins/commit/bbef4c51c6f4b37f12e3908e0e846ec4d0643abb))

- Add missing `surgical` field to Condition model (KOALA-3001)
  ([#714](https://github.com/canvas-medical/canvas-plugins/pull/714),
  [`12a9418`](https://github.com/canvas-medical/canvas-plugins/commit/12a94185e519d2b97065307078af76c7de5f6c44))

Co-authored-by: copilot-swe-agent[bot] <198982749+Copilot@users.noreply.github.com>

Co-authored-by: marythought <10136229+marythought@users.noreply.github.com>

- Add new external id creation effect
  ([#702](https://github.com/canvas-medical/canvas-plugins/pull/702),
  [`6ff9986`](https://github.com/canvas-medical/canvas-plugins/commit/6ff9986260b82e95aac345f27b3f4ab2a14576d4))

Signed-off-by: Mary Dickson <mary.dickson@canvasmedical.com>

- Add patient external id to patient effect
  ([#685](https://github.com/canvas-medical/canvas-plugins/pull/685),
  [`3258054`](https://github.com/canvas-medical/canvas-plugins/commit/3258054819b3a9c93ee7d892e0a3e2bea1f22ac2))

- Expose a pharmacy search view ([#727](https://github.com/canvas-medical/canvas-plugins/pull/727),
  [`27950eb`](https://github.com/canvas-medical/canvas-plugins/commit/27950ebaf95cdcbdb5092d3792e5bc44efa8fcae))

- Filter not available providers in appointments search form
  ([#719](https://github.com/canvas-medical/canvas-plugins/pull/719),
  [`3fcd348`](https://github.com/canvas-medical/canvas-plugins/commit/3fcd348c3c9ed3824e3b2e35919e0cb391d4a582))

### Refactoring

- Update HTTP utils for accessing science and ontologies to use ENV variables
  ([#717](https://github.com/canvas-medical/canvas-plugins/pull/717),
  [`c4f7f94`](https://github.com/canvas-medical/canvas-plugins/commit/c4f7f94a58f483278232b30f7a28d88c011ab889))


## v0.42.0 (2025-06-18)

### Chores

- Rename the test-plugins/ directory to example-plugins/ to clarify they are not part of any
  automated tests ([#703](https://github.com/canvas-medical/canvas-plugins/pull/703),
  [`4ea8ad6`](https://github.com/canvas-medical/canvas-plugins/commit/4ea8ad69bca763bfb323111a6ede8b8e9ae8cb5f))

### Documentation

- Add example plugin for SimpleAPI
  ([#456](https://github.com/canvas-medical/canvas-plugins/pull/456),
  [`2a115d4`](https://github.com/canvas-medical/canvas-plugins/commit/2a115d4cd8d3b4bfb996bd39459cade1486a0fe8))

### Features

- Implement patient metadata upsert effect
  ([#673](https://github.com/canvas-medical/canvas-plugins/pull/673),
  [`1f15e44`](https://github.com/canvas-medical/canvas-plugins/commit/1f15e44a4240b550178af2b32b165bfd679d76da))


## v0.41.0 (2025-06-13)

### Documentation

- Add more example plugins ([#687](https://github.com/canvas-medical/canvas-plugins/pull/687),
  [`8c9dadf`](https://github.com/canvas-medical/canvas-plugins/commit/8c9dadfc7edcbe8babd570b54ed333983867d1a7))

### Features

- Export installed SDK version ([#654](https://github.com/canvas-medical/canvas-plugins/pull/654),
  [`d9dbb49`](https://github.com/canvas-medical/canvas-plugins/commit/d9dbb4940fa75401a9eefa9d712e01eba2713e7b))


## v0.40.1 (2025-06-10)

### Bug Fixes

- Allow non-protocol imports, add tests
  ([#677](https://github.com/canvas-medical/canvas-plugins/pull/677),
  [`98a2c61`](https://github.com/canvas-medical/canvas-plugins/commit/98a2c61b95081cc792cdcba41a0266c839a98870))


## v0.40.0 (2025-06-10)

### Bug Fixes

- Correct a typo ([#663](https://github.com/canvas-medical/canvas-plugins/pull/663),
  [`964b60b`](https://github.com/canvas-medical/canvas-plugins/commit/964b60b49a7f5c3db18b45c6307be268ac391f01))

### Features

- Add `cast` to allowed imports ([#666](https://github.com/canvas-medical/canvas-plugins/pull/666),
  [`e0be57d`](https://github.com/canvas-medical/canvas-plugins/commit/e0be57dc9b0f42b41bb3bdb67c059f5621184e12))

- Add PLUGIN_POOL_DEBUG and thread_cleanup
  ([#637](https://github.com/canvas-medical/canvas-plugins/pull/637),
  [`ba3902d`](https://github.com/canvas-medical/canvas-plugins/commit/ba3902d719d1568951fda23de823795acef127fe))


## v0.39.0 (2025-06-04)

### Bug Fixes

- Generate protobufs ([#662](https://github.com/canvas-medical/canvas-plugins/pull/662),
  [`f3bb504`](https://github.com/canvas-medical/canvas-plugins/commit/f3bb504c05d5ebd5530cdfa08fed2e12756a81b8))

- Reduce ValueSet memory usage ([#655](https://github.com/canvas-medical/canvas-plugins/pull/655),
  [`34d0369`](https://github.com/canvas-medical/canvas-plugins/commit/34d0369193eee98de5f037d3ae8c87dd10ee08c7))

### Features

- Add can_be_snoozed attribute to ProtocolCard
  ([#639](https://github.com/canvas-medical/canvas-plugins/pull/639),
  [`4e04612`](https://github.com/canvas-medical/canvas-plugins/commit/4e04612ae115fadb0dc18b0af8fa71baaeea709b))

- Add create form effect and patient metadata data module
  ([#624](https://github.com/canvas-medical/canvas-plugins/pull/624),
  [`3f58aac`](https://github.com/canvas-medical/canvas-plugins/commit/3f58aac56946dcfef84eac0aead7245c2b4caba2))

- Add launch modal title property
  ([#635](https://github.com/canvas-medical/canvas-plugins/pull/635),
  [`2bf9047`](https://github.com/canvas-medical/canvas-plugins/commit/2bf90476c05de911c7459274f944cf90a9527340))

- Add message effects ([#567](https://github.com/canvas-medical/canvas-plugins/pull/567),
  [`69d8a4f`](https://github.com/canvas-medical/canvas-plugins/commit/69d8a4f243cdb05e6338fb2f5950b82b776c1d68))

- Patient external identifier events
  ([#630](https://github.com/canvas-medical/canvas-plugins/pull/630),
  [`894ad12`](https://github.com/canvas-medical/canvas-plugins/commit/894ad123c85076959cbcdf0ed20ce5f6840af50a))

Signed-off-by: Nuno Silva <nuno.silva@canvasmedical.com>

Co-authored-by: Nuno Silva <nuno.silva@canvasmedical.com>


## v0.38.0 (2025-05-30)

### Bug Fixes

- Add missing Sentry tags ([#636](https://github.com/canvas-medical/canvas-plugins/pull/636),
  [`75f19b5`](https://github.com/canvas-medical/canvas-plugins/commit/75f19b5c63a1ea1caa792247076f4d16190ed089))

### Features

- Add staff addresses and photos to data module
  ([#621](https://github.com/canvas-medical/canvas-plugins/pull/621),
  [`3038df7`](https://github.com/canvas-medical/canvas-plugins/commit/3038df733b8a7256fa093975a20fefe85acf3991))


## v0.37.0 (2025-05-21)

### Documentation

- Add example application plugins
  ([#622](https://github.com/canvas-medical/canvas-plugins/pull/622),
  [`6170320`](https://github.com/canvas-medical/canvas-plugins/commit/6170320bd0e69302bd0cf574aa4d415ddbd25a63))

### Features

- Add new events for supervising provider post/pre search and allow prescribe command to set
  supervising provider ([#527](https://github.com/canvas-medical/canvas-plugins/pull/527),
  [`f3581f0`](https://github.com/canvas-medical/canvas-plugins/commit/f3581f00d916377af459dcd562c29633f7259ea3))


## v0.36.0 (2025-05-16)

### Bug Fixes

- Don't copy locals(), prevents additional memory usage
  ([#605](https://github.com/canvas-medical/canvas-plugins/pull/605),
  [`8b7b26f`](https://github.com/canvas-medical/canvas-plugins/commit/8b7b26f0192a88ec3deb627c08dbf5fbcf2f0c0e))

- Ensure that meta props still get created for cqms where type annotations are included
  ([#566](https://github.com/canvas-medical/canvas-plugins/pull/566),
  [`0cf38d1`](https://github.com/canvas-medical/canvas-plugins/commit/0cf38d1f20fa3532addba3ca50abe6d2476f4a77))

### Features

- Add chart section review command
  ([#537](https://github.com/canvas-medical/canvas-plugins/pull/537),
  [`16f2f8b`](https://github.com/canvas-medical/canvas-plugins/commit/16f2f8b18b5be6aa6e34654a030f0e94b73c5a8d))

- Add provider companion specific scope to applications
  ([#533](https://github.com/canvas-medical/canvas-plugins/pull/533),
  [`cf86041`](https://github.com/canvas-medical/canvas-plugins/commit/cf86041bedb90947adc4fad502e1cabfed2e77f5))

- Implement Caching API ([#561](https://github.com/canvas-medical/canvas-plugins/pull/561),
  [`f39aabf`](https://github.com/canvas-medical/canvas-plugins/commit/f39aabf0ec154eb43938ea5eb4e0cec4b00f1971))

- Launch modal effect improvements
  ([#588](https://github.com/canvas-medical/canvas-plugins/pull/588),
  [`bb795f8`](https://github.com/canvas-medical/canvas-plugins/commit/bb795f87ce73b69ba435fb84ec279ed03c76970a))

- Websockets API ([#606](https://github.com/canvas-medical/canvas-plugins/pull/606),
  [`90f2686`](https://github.com/canvas-medical/canvas-plugins/commit/90f2686a40a818a6336d095a83568746d0dab293))


## v0.35.1 (2025-05-13)

### Bug Fixes

- Remove event_handler_count to keep influx from exploding
  ([#602](https://github.com/canvas-medical/canvas-plugins/pull/602),
  [`9c9cf21`](https://github.com/canvas-medical/canvas-plugins/commit/9c9cf215270f0ddc7b241af2f3e91b40e5e6d83b))

- Replace use of the gRPC AsyncIO API with the gRPC standard API
  ([#575](https://github.com/canvas-medical/canvas-plugins/pull/575),
  [`71234b3`](https://github.com/canvas-medical/canvas-plugins/commit/71234b34bc715684e14fd5317f4a4d8b966e4c55))

Signed-off-by: Christopher Sande <christopher.sande@canvasmedical.com>


## v0.35.0 (2025-05-07)

### Chores

- Add plugin metrics ([#532](https://github.com/canvas-medical/canvas-plugins/pull/532),
  [`1e7dcab`](https://github.com/canvas-medical/canvas-plugins/commit/1e7dcab6b1c7421dca439c9669d785c5a45f3dac))

- **tests**: Increase wait time for plugin installation
  ([#578](https://github.com/canvas-medical/canvas-plugins/pull/578),
  [`cc4afd0`](https://github.com/canvas-medical/canvas-plugins/commit/cc4afd0d4f1aed600cd00e13c4a8bc42e60c5827))

### Features

- Add "Change Medication" command
  ([#543](https://github.com/canvas-medical/canvas-plugins/pull/543),
  [`ef726dd`](https://github.com/canvas-medical/canvas-plugins/commit/ef726dd8a1f24ab01aa4288d7e33a5ad26af0dcc))

- Add Create Patient effect ([#535](https://github.com/canvas-medical/canvas-plugins/pull/535),
  [`930a4b1`](https://github.com/canvas-medical/canvas-plugins/commit/930a4b19d71d4cb8b65cfe713c983b3227279ed5))

- Add message to data module ([#542](https://github.com/canvas-medical/canvas-plugins/pull/542),
  [`945e0e2`](https://github.com/canvas-medical/canvas-plugins/commit/945e0e265a1e0bcd8cc7be09151e2bcddf300327))

- Allow importing ZoneInfo ([#585](https://github.com/canvas-medical/canvas-plugins/pull/585),
  [`5e7e30e`](https://github.com/canvas-medical/canvas-plugins/commit/5e7e30efb06d5f2ddbdd88fb6b4c9efd86732c42))

### Refactoring

- Canvas-plugins test suite ([#497](https://github.com/canvas-medical/canvas-plugins/pull/497),
  [`42083de`](https://github.com/canvas-medical/canvas-plugins/commit/42083deac2c41f31e5f6d3250a56ed9277af20f2))


## v0.34.1 (2025-05-01)

### Bug Fixes

- Un-break sandbox dictionary and list access
  ([#577](https://github.com/canvas-medical/canvas-plugins/pull/577),
  [`4907d22`](https://github.com/canvas-medical/canvas-plugins/commit/4907d22596ae98125c5971339e80843fbb5386c2))


## v0.34.0 (2025-04-28)

### Features

- Add JsonOnlyResponse and a test for ontologies_http
  ([#564](https://github.com/canvas-medical/canvas-plugins/pull/564),
  [`9414ef7`](https://github.com/canvas-medical/canvas-plugins/commit/9414ef71f21c73f510ce5a682cb2d4eb23640658))


## v0.33.1 (2025-04-24)

### Bug Fixes

- Remove duplicate question append
  ([#530](https://github.com/canvas-medical/canvas-plugins/pull/530),
  [`dbac2f4`](https://github.com/canvas-medical/canvas-plugins/commit/dbac2f4f18785a354ce3ef0eda0da01f7f7fb7a2))

- Sandbox security improvements ([#529](https://github.com/canvas-medical/canvas-plugins/pull/529),
  [`98ddf62`](https://github.com/canvas-medical/canvas-plugins/commit/98ddf6277f2ec5dc310bd346dc546ae2cc76282b))

Co-authored-by: Beau Gunderson <beau@beaugunderson.com>

Co-authored-by: David Jantzen <mr.djantzen@gmail.com>


## v0.33.0 (2025-04-17)

### Features

- Add portal section to patient profile configuration
  ([#417](https://github.com/canvas-medical/canvas-plugins/pull/417),
  [`d253ceb`](https://github.com/canvas-medical/canvas-plugins/commit/d253ceb94ab4217c728dc12dfb25dcf0f4b29e4f))

- Add update_user and patient_portal_send_invite effects
  ([#470](https://github.com/canvas-medical/canvas-plugins/pull/470),
  [`0584714`](https://github.com/canvas-medical/canvas-plugins/commit/0584714b93dbf5fe1c46a1769c5b42fdb4f2529a))


## v0.32.0 (2025-04-11)

### Bug Fixes

- Add missing events ([#521](https://github.com/canvas-medical/canvas-plugins/pull/521),
  [`20ced4e`](https://github.com/canvas-medical/canvas-plugins/commit/20ced4ee9c937c4f8afd4a07d7c64844eb4937d1))

### Features

- Add Sentry logging ([#410](https://github.com/canvas-medical/canvas-plugins/pull/410),
  [`e064b4c`](https://github.com/canvas-medical/canvas-plugins/commit/e064b4ca9f308d4105d634c1966968b4852a45f2))


## v0.31.0 (2025-04-08)

### Bug Fixes

- Don't block for Redis messages ([#516](https://github.com/canvas-medical/canvas-plugins/pull/516),
  [`6f87f0c`](https://github.com/canvas-medical/canvas-plugins/commit/6f87f0c76673dd1b4ad6d72fbacb3e571c3242d9))

### Features

- Add all protocol card statuses ([#468](https://github.com/canvas-medical/canvas-plugins/pull/468),
  [`26521ad`](https://github.com/canvas-medical/canvas-plugins/commit/26521ad9ee9bd9f12a2edc5a777faecf5ef98623))

- Add environment dict containing the customer identifier to plugin handler scope
  ([#513](https://github.com/canvas-medical/canvas-plugins/pull/513),
  [`d23cfd9`](https://github.com/canvas-medical/canvas-plugins/commit/d23cfd9bea7a3d86746f3d36b00669b89cbada27))

- Add session based auth to simpleapi
  ([#495](https://github.com/canvas-medical/canvas-plugins/pull/495),
  [`3b2b96a`](https://github.com/canvas-medical/canvas-plugins/commit/3b2b96a4cad62aca539c7681fbced5c93fcc7973))


## v0.30.0 (2025-04-02)

### Features

- Allow iframes to request the camera permission
  ([#510](https://github.com/canvas-medical/canvas-plugins/pull/510),
  [`6c05a6f`](https://github.com/canvas-medical/canvas-plugins/commit/6c05a6fb166b01e0c90b63ced1a4bd83165b9e78))


## v0.29.1 (2025-03-31)

### Bug Fixes

- Make path matching regex compatible with root paths ('/')
  ([#505](https://github.com/canvas-medical/canvas-plugins/pull/505),
  [`1719cca`](https://github.com/canvas-medical/canvas-plugins/commit/1719cca3ad18917267fb7692826febb3758a323c))

Co-authored-by: Christopher Sande <christopher.sande@canvasmedical.com>


## v0.29.0 (2025-03-27)

### Features

- Add events and effect to configure patient portal join and book buttons
  ([#487](https://github.com/canvas-medical/canvas-plugins/pull/487),
  [`fcf397d`](https://github.com/canvas-medical/canvas-plugins/commit/fcf397ddbd24a22f7573a7d51e1674da7f83d32d))

- Add service secrets to the plugin runner
  ([#480](https://github.com/canvas-medical/canvas-plugins/pull/480),
  [`d9483ef`](https://github.com/canvas-medical/canvas-plugins/commit/d9483ef2f6f69b08257dfbd20e23481afeb8882d))

- Match SimpleAPI URLs with path patterns
  ([#457](https://github.com/canvas-medical/canvas-plugins/pull/457),
  [`6e118eb`](https://github.com/canvas-medical/canvas-plugins/commit/6e118ebd27895b4203b77316a1705400b1990bce))


## v0.28.0 (2025-03-20)

### Bug Fixes

- Allow originating perform without data
  ([#492](https://github.com/canvas-medical/canvas-plugins/pull/492),
  [`ea72158`](https://github.com/canvas-medical/canvas-plugins/commit/ea7215812ed0913d46c3ee7161b0facf8f0c3d24))

- Improve validation rules for new url_permissions format
  ([#448](https://github.com/canvas-medical/canvas-plugins/pull/448),
  [`d0e122a`](https://github.com/canvas-medical/canvas-plugins/commit/d0e122a996cfa377e061fd1a4dc957499ca4f00d))

### Features

- Add banner alerts to data module
  ([#485](https://github.com/canvas-medical/canvas-plugins/pull/485),
  [`fba170a`](https://github.com/canvas-medical/canvas-plugins/commit/fba170a8ee397ff70ba1ac1d9a84d087728b8f32))

- Add priority to action buttons ([#478](https://github.com/canvas-medical/canvas-plugins/pull/478),
  [`01ff1d0`](https://github.com/canvas-medical/canvas-plugins/commit/01ff1d02a09f9c03b33c8a618b971fe9f682c2d1))

- Uncomment ordering_provider ([#473](https://github.com/canvas-medical/canvas-plugins/pull/473),
  [`a59456d`](https://github.com/canvas-medical/canvas-plugins/commit/a59456db685eb191751fe6009a9b40adff919a65))

Signed-off-by: Kristen ONeill <91080969+kristenoneill@users.noreply.github.com>

Co-authored-by: Beau Gunderson <beau@beaugunderson.com>


## v0.27.0 (2025-03-10)

### Features

- Added a method to the SimpleAPI request class that can parse form data request bodies
  ([#453](https://github.com/canvas-medical/canvas-plugins/pull/453),
  [`946a26a`](https://github.com/canvas-medical/canvas-plugins/commit/946a26a80fdb3e194f6bc1d50b63070cf458032e))

Signed-off-by: Christopher Sande <christopher.sande@canvasmedical.com>

- Allow importing jwt in the plugin runner sandbox
  ([#454](https://github.com/canvas-medical/canvas-plugins/pull/454),
  [`59deb88`](https://github.com/canvas-medical/canvas-plugins/commit/59deb88a769c4abded9a4b4bfd9f050a12d3ad5c))

### Refactoring

- Change SimpleAPI request headers and query parameters to be a multidict structure
  ([#455](https://github.com/canvas-medical/canvas-plugins/pull/455),
  [`43f71d9`](https://github.com/canvas-medical/canvas-plugins/commit/43f71d9f5f0b05f0c639dcdafdbbf88c719a823d))

Signed-off-by: Christopher Sande <christopher.sande@canvasmedical.com>

- Moved construction of SimpleAPI route registry to __init_subclass__
  ([#450](https://github.com/canvas-medical/canvas-plugins/pull/450),
  [`9704a44`](https://github.com/canvas-medical/canvas-plugins/commit/9704a44161505dfb209b9ea72cdfe0bb5ead22a0))

Signed-off-by: Christopher Sande <csande@gmail.com>

Co-authored-by: Nuno Silva <nuno.silva@canvasmedical.com>


## v0.26.0 (2025-03-05)

### Features

- Adds a StaffContactPoint data module model
  ([#452](https://github.com/canvas-medical/canvas-plugins/pull/452),
  [`412b0c4`](https://github.com/canvas-medical/canvas-plugins/commit/412b0c406db1a5e13cdb1581adb3f54d19e6d057))

- Adds AppointmentExternalIdentifier model to data module
  ([#451](https://github.com/canvas-medical/canvas-plugins/pull/451),
  [`17367ab`](https://github.com/canvas-medical/canvas-plugins/commit/17367aba448d99ecf17ef507fcaf74ad41318c52))

### Testing

- Ensure PLUGINS_DIR exists before being added to sys.path
  ([#446](https://github.com/canvas-medical/canvas-plugins/pull/446),
  [`4600d44`](https://github.com/canvas-medical/canvas-plugins/commit/4600d44b95cfae8d7864b2212538977cf519e8e4))


## v0.25.0 (2025-02-28)

### Features

- Plugins custom API handlers ([#382](https://github.com/canvas-medical/canvas-plugins/pull/382),
  [`e3f2bd3`](https://github.com/canvas-medical/canvas-plugins/commit/e3f2bd3fed605f1c4194dae8f189324ec9ec2d9c))

Co-authored-by: José Magalhães <jose.magalhaes@canvasmedical.com>


## v0.24.0 (2025-02-27)

### Features

- Add iframe permissions support ([#399](https://github.com/canvas-medical/canvas-plugins/pull/399),
  [`f51b349`](https://github.com/canvas-medical/canvas-plugins/commit/f51b349f98096b509028316e0a8e47c44f0ed4d9))

Co-authored-by: Andrew Duane <andrew.duane@canvasmedical.com>


## v0.23.0 (2025-02-27)

### Bug Fixes

- Refactor intake forms to be just forms
  ([#439](https://github.com/canvas-medical/canvas-plugins/pull/439),
  [`2fe3e89`](https://github.com/canvas-medical/canvas-plugins/commit/2fe3e897463096a09b0747677c67a5ece262977d))

### Features

- Add menu and widgets events and effects
  ([#424](https://github.com/canvas-medical/canvas-plugins/pull/424),
  [`33509c8`](https://github.com/canvas-medical/canvas-plugins/commit/33509c85c786cba00dbde8afbdc6fabffd1b4cbb))

Co-authored-by: Rui Batista <rui.batista@canvasmedical.com>


## v0.22.1 (2025-02-25)

### Bug Fixes

- Reconnect to database when connection is lost
  ([#436](https://github.com/canvas-medical/canvas-plugins/pull/436),
  [`50efabc`](https://github.com/canvas-medical/canvas-plugins/commit/50efabcf5ab3c7d7794f902dc9c019acdc11e8c8))


## v0.22.0 (2025-02-21)

### Bug Fixes

- Add missing commands to module init
  ([#435](https://github.com/canvas-medical/canvas-plugins/pull/435),
  [`f178471`](https://github.com/canvas-medical/canvas-plugins/commit/f178471792631aa2eb3a67aca0c00907f6d75559))

- Allow setting lab partner by name or as None
  ([#429](https://github.com/canvas-medical/canvas-plugins/pull/429),
  [`f90733c`](https://github.com/canvas-medical/canvas-plugins/commit/f90733c52c68d7fe5722c526bd780591290177c6))

### Features

- Add imaging order command ([#396](https://github.com/canvas-medical/canvas-plugins/pull/396),
  [`8b7d10d`](https://github.com/canvas-medical/canvas-plugins/commit/8b7d10d7004b5daafde48b8059598ab14e82933a))

- Add instruct command ([#425](https://github.com/canvas-medical/canvas-plugins/pull/425),
  [`93aa066`](https://github.com/canvas-medical/canvas-plugins/commit/93aa0665ccddd502934aadb39597d1f3ad1e1710))

- Add refer command ([#430](https://github.com/canvas-medical/canvas-plugins/pull/430),
  [`eb36f9c`](https://github.com/canvas-medical/canvas-plugins/commit/eb36f9c129b57462effb94d383ab30d39808badb))

- Add resolve condition command ([#428](https://github.com/canvas-medical/canvas-plugins/pull/428),
  [`ba86b9b`](https://github.com/canvas-medical/canvas-plugins/commit/ba86b9b662e892c09ac31ea0f4aecee382688b4c))

- Adjustprescription command ([#432](https://github.com/canvas-medical/canvas-plugins/pull/432),
  [`8a84c46`](https://github.com/canvas-medical/canvas-plugins/commit/8a84c4609e745d6904e7258d4f425de8c547f554))

- Implement adding questionnaire responses
  ([#431](https://github.com/canvas-medical/canvas-plugins/pull/431),
  [`a36c136`](https://github.com/canvas-medical/canvas-plugins/commit/a36c1368f197659aaa41793043b818c27f3a4f15))


## v0.21.0 (2025-02-19)

### Bug Fixes

- Lab order command validations ([#423](https://github.com/canvas-medical/canvas-plugins/pull/423),
  [`45376f1`](https://github.com/canvas-medical/canvas-plugins/commit/45376f1562b455871fd997b6a5128768110583dc))

### Features

- Create effects for billinglineitems
  ([#418](https://github.com/canvas-medical/canvas-plugins/pull/418),
  [`d8b9187`](https://github.com/canvas-medical/canvas-plugins/commit/d8b91876478f07771097f841aa015bdc8128f3df))

Signed-off-by: Michela Iannaccone <mbiannaccone@gmail.com>


## v0.20.0 (2025-02-18)

### Bug Fixes

- Refactor command values into dynamic method
  ([#415](https://github.com/canvas-medical/canvas-plugins/pull/415),
  [`09527d3`](https://github.com/canvas-medical/canvas-plugins/commit/09527d3367a57effabd40a4a0d32cf92e9837481))

### Chores

- **metrics**: Log nr event handlers
  ([#416](https://github.com/canvas-medical/canvas-plugins/pull/416),
  [`43e1f4d`](https://github.com/canvas-medical/canvas-plugins/commit/43e1f4d3cfaf597cbb33034b14ff90a5360ac438))

### Features

- Add follow-up command ([#409](https://github.com/canvas-medical/canvas-plugins/pull/409),
  [`9a3eb4e`](https://github.com/canvas-medical/canvas-plugins/commit/9a3eb4edcb6862a8399a1adfc4267ace4f6a0e92))

- Add new target option to LaunchModalEffect
  ([#414](https://github.com/canvas-medical/canvas-plugins/pull/414),
  [`82728dc`](https://github.com/canvas-medical/canvas-plugins/commit/82728dcf4be2f9d6604bdcf6f822de282119a6f1))

- Add partner lab models and update lab order command to validate results
  ([#404](https://github.com/canvas-medical/canvas-plugins/pull/404),
  [`e692077`](https://github.com/canvas-medical/canvas-plugins/commit/e692077ab1b71b0c3341b90e237e3d86f0dea3a1))

- Improve logging ([#413](https://github.com/canvas-medical/canvas-plugins/pull/413),
  [`46d99b4`](https://github.com/canvas-medical/canvas-plugins/commit/46d99b4ffe1e3564aa8911693624ccbc027c510b))


## v0.19.1 (2025-02-13)

### Bug Fixes

- Refactor database code and remove from canvas_sdk.utils.db
  ([#411](https://github.com/canvas-medical/canvas-plugins/pull/411),
  [`28b4b0b`](https://github.com/canvas-medical/canvas-plugins/commit/28b4b0bcc09d9f548f58261b1939d619ea075d7d))


## v0.19.0 (2025-02-12)

### Bug Fixes

- Accept UUID type for rfv coding field
  ([#407](https://github.com/canvas-medical/canvas-plugins/pull/407),
  [`c5bcd9e`](https://github.com/canvas-medical/canvas-plugins/commit/c5bcd9ec8e4290ddbd19343151ef72c5a27aaad2))

### Features

- Create BillingLineItemModifier data class
  ([#393](https://github.com/canvas-medical/canvas-plugins/pull/393),
  [`130e55a`](https://github.com/canvas-medical/canvas-plugins/commit/130e55ab9a4c8feb31d547b721db0f33ed96a004))

- Implement reason for visit codings with validations for rfv command
  ([#392](https://github.com/canvas-medical/canvas-plugins/pull/392),
  [`804e59f`](https://github.com/canvas-medical/canvas-plugins/commit/804e59f7281902bc563520b3248ca6dac8ab84e7))

- Install questionnaires via plugins
  ([#369](https://github.com/canvas-medical/canvas-plugins/pull/369),
  [`0433a3e`](https://github.com/canvas-medical/canvas-plugins/commit/0433a3eec48f404eabc76445198c634f55c5c6b9))


## v0.18.0 (2025-02-05)

### Bug Fixes

- Add CANCEL_PRESCRIPTION, SNOOZE_PROTOCOL, UPDATE_DIAGNOSIS command events
  ([#386](https://github.com/canvas-medical/canvas-plugins/pull/386),
  [`d804f2b`](https://github.com/canvas-medical/canvas-plugins/commit/d804f2b5033a9b043378870f6284a954453d5e24))

### Features

- Add force option when uninstalling a plugin
  ([#276](https://github.com/canvas-medical/canvas-plugins/pull/276),
  [`6a861c6`](https://github.com/canvas-medical/canvas-plugins/commit/6a861c64c7022cc6028b777741b6b1f23e35a546))

- Added team identifier to the AddTask and UpdateTask effects
  ([#362](https://github.com/canvas-medical/canvas-plugins/pull/362),
  [`aaddfe8`](https://github.com/canvas-medical/canvas-plugins/commit/aaddfe8b936cf5743259ce4770dfd1f076ac54c3))

- Added Team models to SDK data module
  ([#349](https://github.com/canvas-medical/canvas-plugins/pull/349),
  [`096ce23`](https://github.com/canvas-medical/canvas-plugins/commit/096ce2307fc2de0eb8f4db04f9708e12b2e5f24a))

- Helper method on Http to execute HTTP requests in parallel
  ([#376](https://github.com/canvas-medical/canvas-plugins/pull/376),
  [`2317dd9`](https://github.com/canvas-medical/canvas-plugins/commit/2317dd94c6a3617d3e9c0214a22e81d602e4ee1c))

Signed-off-by: Christopher Sande <csande@gmail.com>

Co-authored-by: José Magalhães <jose.magalhaes@canvasmedical.com>


## v0.17.0 (2025-02-04)

### Bug Fixes

- Embed the synchronizer process within the plugin runner
  ([#333](https://github.com/canvas-medical/canvas-plugins/pull/333),
  [`ab576f2`](https://github.com/canvas-medical/canvas-plugins/commit/ab576f2918a3a39530afa0dc8a81bbf6cc61c7cd))

### Chores

- Auto-update pre-commit hooks ([#268](https://github.com/canvas-medical/canvas-plugins/pull/268),
  [`2df702e`](https://github.com/canvas-medical/canvas-plugins/commit/2df702ec61c39437a8186564491417824d4d2e2c))

- Bump ipython from 8.31.0 to 8.32.0
  ([#385](https://github.com/canvas-medical/canvas-plugins/pull/385),
  [`c47ab8a`](https://github.com/canvas-medical/canvas-plugins/commit/c47ab8a2e0a4f27b40eb3780949fb42a65fca3fa))

- Bump pytest-asyncio from 0.25.2 to 0.25.3 in the development-patches group
  ([#384](https://github.com/canvas-medical/canvas-plugins/pull/384),
  [`78e3d12`](https://github.com/canvas-medical/canvas-plugins/commit/78e3d1272d9fec9947b8fa607e5f673bd77e8863))

- Bump rapidfuzz from 3.11.0 to 3.12.1
  ([#379](https://github.com/canvas-medical/canvas-plugins/pull/379),
  [`0bc2b0a`](https://github.com/canvas-medical/canvas-plugins/commit/0bc2b0a71c14f3a4fbc169b24deea491bb97a261))

- Bump the development-minors group across 1 directory with 2 updates
  ([#383](https://github.com/canvas-medical/canvas-plugins/pull/383),
  [`b01f109`](https://github.com/canvas-medical/canvas-plugins/commit/b01f1093cf8f9a07c57bbd99b0728a284d19cc59))

- Proper fix integration tests ([#375](https://github.com/canvas-medical/canvas-plugins/pull/375),
  [`0563dc2`](https://github.com/canvas-medical/canvas-plugins/commit/0563dc205751fe0df108d2a506ab4be38dfb8434))

### Features

- Migrate from poetry to uv ([#355](https://github.com/canvas-medical/canvas-plugins/pull/355),
  [`268decd`](https://github.com/canvas-medical/canvas-plugins/commit/268decd3d1ca001afe6016a365953fe1aeb222c7))


## v0.16.0 (2025-01-29)

### Bug Fixes

- Add missing properties to note type
  ([#374](https://github.com/canvas-medical/canvas-plugins/pull/374),
  [`5da4d69`](https://github.com/canvas-medical/canvas-plugins/commit/5da4d6911576a180d7ac88714911e493673cf649))

### Chores

- Bump jinja2 from 3.1.4 to 3.1.5
  ([#282](https://github.com/canvas-medical/canvas-plugins/pull/282),
  [`3384f95`](https://github.com/canvas-medical/canvas-plugins/commit/3384f95830f8322f3886c4966ae8acf8feab7059))

- Bump pydantic from 2.10.5 to 2.10.6 in the production-patches group
  ([#358](https://github.com/canvas-medical/canvas-plugins/pull/358),
  [`aad30df`](https://github.com/canvas-medical/canvas-plugins/commit/aad30df8f83ed0699dc5b7d78322d01411dd919d))

- Bump restrictedpython from 7.4 to 8.0
  ([#352](https://github.com/canvas-medical/canvas-plugins/pull/352),
  [`08adeba`](https://github.com/canvas-medical/canvas-plugins/commit/08adeba55643f7fc351165d5d6c1528d9d58cf10))

### Features

- Add appointment to data module ([#348](https://github.com/canvas-medical/canvas-plugins/pull/348),
  [`90613dc`](https://github.com/canvas-medical/canvas-plugins/commit/90613dcb1f1750845a76c2e9ec7ee7dfd9178425))

- Add events and effects for book appointments form and search results
  ([#322](https://github.com/canvas-medical/canvas-plugins/pull/322),
  [`1d435bd`](https://github.com/canvas-medical/canvas-plugins/commit/1d435bd89108f96262f184548b1cb28240256e06))

- Add mixins for CommittableQuerySet and PatientAssetQuerySet
  ([#211](https://github.com/canvas-medical/canvas-plugins/pull/211),
  [`4d8f609`](https://github.com/canvas-medical/canvas-plugins/commit/4d8f609074eaebbf194be180bad2f310111b1dc0))

- Additional patient-centric data module models
  ([#327](https://github.com/canvas-medical/canvas-plugins/pull/327),
  [`38ecd1b`](https://github.com/canvas-medical/canvas-plugins/commit/38ecd1be38a3667dc4215f5177184afcf9764517))

- Adds DetectedIssueEvidence events and id field
  ([#303](https://github.com/canvas-medical/canvas-plugins/pull/303),
  [`080006f`](https://github.com/canvas-medical/canvas-plugins/commit/080006feed68e88ec86b631c4f13b85ed2cc70a5))

- Allow html to be used in LaunchModalEffect
  ([#306](https://github.com/canvas-medical/canvas-plugins/pull/306),
  [`5976b59`](https://github.com/canvas-medical/canvas-plugins/commit/5976b59d39887e2f78ae9bee5e34d811d4039e69))

- Change the Command model to use a foreign key to Note
  ([#278](https://github.com/canvas-medical/canvas-plugins/pull/278),
  [`c887a8e`](https://github.com/canvas-medical/canvas-plugins/commit/c887a8e65b0605302bbdcfb57a3d54e78eaaebd2))

- Initial additions for Problem List Hygiene protocol conversion
  ([#230](https://github.com/canvas-medical/canvas-plugins/pull/230),
  [`114fd22`](https://github.com/canvas-medical/canvas-plugins/commit/114fd22393adbb747f451480176d689295394c39))


## v0.15.0 (2025-01-28)

### Bug Fixes

- Reloading relative imports on plugin updates
  ([#323](https://github.com/canvas-medical/canvas-plugins/pull/323),
  [`42f34f8`](https://github.com/canvas-medical/canvas-plugins/commit/42f34f826953f1014314d4752369e2cd0df073e8))

### Chores

- Bump the production-patches group across 1 directory with 3 updates
  ([#334](https://github.com/canvas-medical/canvas-plugins/pull/334),
  [`38149ad`](https://github.com/canvas-medical/canvas-plugins/commit/38149ada89c8d93eceea3dcf309ddf25ada00e41))

- Ensure test plugins are unloaded between tests
  ([#337](https://github.com/canvas-medical/canvas-plugins/pull/337),
  [`9fafe24`](https://github.com/canvas-medical/canvas-plugins/commit/9fafe24af98e2ad6b0f7a1abe2046729a278510a))

- Fix integration tests ([#367](https://github.com/canvas-medical/canvas-plugins/pull/367),
  [`3d15c2f`](https://github.com/canvas-medical/canvas-plugins/commit/3d15c2fd7849ee787a24a6badf8443100315eed3))

- Fix python warnings ([#335](https://github.com/canvas-medical/canvas-plugins/pull/335),
  [`22f83ff`](https://github.com/canvas-medical/canvas-plugins/commit/22f83ffd9ebe395bf6bd5372d8bf1c1ea76626e1))

### Features

- Add additional allowed imports ([#350](https://github.com/canvas-medical/canvas-plugins/pull/350),
  [`518c62c`](https://github.com/canvas-medical/canvas-plugins/commit/518c62cddd1355297507532e491916d436598917))

- Add cancel and reschedule appointment events
  ([#305](https://github.com/canvas-medical/canvas-plugins/pull/305),
  [`812e977`](https://github.com/canvas-medical/canvas-plugins/commit/812e977610e1d51464dd2dc29676ca328710bac6))

Co-authored-by: Miguel Quintas <miguelquintas@Mac.lan>

- Add events and effects for patient portal appointments actions
  ([#308](https://github.com/canvas-medical/canvas-plugins/pull/308),
  [`0f1359a`](https://github.com/canvas-medical/canvas-plugins/commit/0f1359ad58bd7b8a9519832b49818d0897ec007b))

Co-authored-by: Miguel Quintas <miguelquintas@Miguels-MacBook-Pro.local>

Co-authored-by: Nuno Silva <nuno.silva@canvasmedical.com>

### Refactoring

- Set up v1 of the data module as a Django application such that v2 can be added later
  ([#319](https://github.com/canvas-medical/canvas-plugins/pull/319),
  [`b5276d7`](https://github.com/canvas-medical/canvas-plugins/commit/b5276d74905bc4f83d6f62f8911a98173013afa2))

### Testing

- Use `raise_for_status()` when making http requests in integration tests
  ([#364](https://github.com/canvas-medical/canvas-plugins/pull/364),
  [`df947cc`](https://github.com/canvas-medical/canvas-plugins/commit/df947ccc21dcddc9c84bf8ab6854a54c68480772))


## v0.14.0 (2025-01-15)

### Bug Fixes

- Remove boto3 ([#314](https://github.com/canvas-medical/canvas-plugins/pull/314),
  [`a0abdec`](https://github.com/canvas-medical/canvas-plugins/commit/a0abdec96efbf779bf2831d53d5bdf5f0222e287))

### Features

- Added new CreateQuestionnaireResult effect type
  ([#250](https://github.com/canvas-medical/canvas-plugins/pull/250),
  [`5a1b5bb`](https://github.com/canvas-medical/canvas-plugins/commit/5a1b5bb66705d0ba0918def2578cd47ab1dcf60f))

Signed-off-by: Christopher Sande <christopher.sande@canvasmedical.com>

Co-authored-by: Reba Magier <reba.magier@canvasmedical.com>


## v0.13.3 (2025-01-14)

### Bug Fixes

- Send sighup after installing when synchronizer boots, remove load com…
  ([#324](https://github.com/canvas-medical/canvas-plugins/pull/324),
  [`bd82819`](https://github.com/canvas-medical/canvas-plugins/commit/bd82819f31d2948a85ba7ee8e6dab4d1021b02ba))

- Set null=True for all ForeignKey fields
  ([#301](https://github.com/canvas-medical/canvas-plugins/pull/301),
  [`5c4be8f`](https://github.com/canvas-medical/canvas-plugins/commit/5c4be8fea7ddf859c5bcb91d7ac709928153c7e2))


## v0.13.2 (2025-01-10)

### Bug Fixes

- Provide a default for CUSTOMER_IDENTIFIER
  ([#312](https://github.com/canvas-medical/canvas-plugins/pull/312),
  [`7d713c3`](https://github.com/canvas-medical/canvas-plugins/commit/7d713c36892c91237ba4a9fd863253b84a1980a3))


## v0.13.1 (2025-01-09)

### Bug Fixes

- Force build
  ([`8907f28`](https://github.com/canvas-medical/canvas-plugins/commit/8907f289712522f17d200f38f89390346a4cf58a))

### Refactoring

- A new implementation of the plugin installer that runs in the plugin
  ([#283](https://github.com/canvas-medical/canvas-plugins/pull/283),
  [`219f54e`](https://github.com/canvas-medical/canvas-plugins/commit/219f54e55a986627ddb92471c290facd3836dac9))

Co-authored-by: semantic-release <semantic-release>

Co-authored-by: Beau Gunderson <beau@beaugunderson.com>


## v0.13.0 (2025-01-07)

### Features

- Install applications via plugins
  ([#275](https://github.com/canvas-medical/canvas-plugins/pull/275),
  [`d0a5f59`](https://github.com/canvas-medical/canvas-plugins/commit/d0a5f59643785732f3f9dae5b2982fa1244604e5))


## v0.12.0 (2025-01-06)

### Features

- Add note action buttons events and effects
  ([#258](https://github.com/canvas-medical/canvas-plugins/pull/258),
  [`54b8008`](https://github.com/canvas-medical/canvas-plugins/commit/54b800842a495475b5f86af78fb8552d2a469ee8))

- Add ROS, SA and physical Exam commands and Practice Location and Org to data module
  ([#257](https://github.com/canvas-medical/canvas-plugins/pull/257),
  [`8e75918`](https://github.com/canvas-medical/canvas-plugins/commit/8e759187861d6860a18de17baf24c0a6caded19d))

Co-authored-by: Joe Wilson <joe.wilson@canvasmedical.com>

- Events and effects for patient portal intake forms
  ([#277](https://github.com/canvas-medical/canvas-plugins/pull/277),
  [`4f68da8`](https://github.com/canvas-medical/canvas-plugins/commit/4f68da8d6a4393ec5f9d9264a83e8e03214a4ed9))


## v0.11.1 (2025-01-02)

### Bug Fixes

- Deprecation warning message for BaseHandler event target
  ([#295](https://github.com/canvas-medical/canvas-plugins/pull/295),
  [`f20a790`](https://github.com/canvas-medical/canvas-plugins/commit/f20a7902952cd8d60ed6fdf9d75803d70b116ac4))


## v0.11.0 (2025-01-02)

### Chores

- Targeting python 3.12 in CI ([#281](https://github.com/canvas-medical/canvas-plugins/pull/281),
  [`c2ec60c`](https://github.com/canvas-medical/canvas-plugins/commit/c2ec60ce753e78ef9a5a40ede60ad4ebcce94da3))

### Features

- Adds surescripts effect types and classes
  ([#246](https://github.com/canvas-medical/canvas-plugins/pull/246),
  [`500f38f`](https://github.com/canvas-medical/canvas-plugins/commit/500f38f14e824271170c785222649cc652033a56))

- Refactor ProtocolBaseHandler and add target_type to Events
  ([#236](https://github.com/canvas-medical/canvas-plugins/pull/236),
  [`d90dcd8`](https://github.com/canvas-medical/canvas-plugins/commit/d90dcd87f5329f49018d1802e4229c6698de7555))


## v0.10.2 (2024-12-21)

### Bug Fixes

- Ignore hidden folders, hidden files and symlinks when building a plugin package
  ([#242](https://github.com/canvas-medical/canvas-plugins/pull/242),
  [`cbd96fa`](https://github.com/canvas-medical/canvas-plugins/commit/cbd96fa024f126fe99f93a528d590c8eae71c401))

- Improve error handling for canvas_cli install
  ([#267](https://github.com/canvas-medical/canvas-plugins/pull/267),
  [`7b8caf6`](https://github.com/canvas-medical/canvas-plugins/commit/7b8caf63c3308eeff1d0a7b3fdd5eba2e00e380a))

- Improve error handling for canvas_cli install command
  ([#241](https://github.com/canvas-medical/canvas-plugins/pull/241),
  [`2c3c749`](https://github.com/canvas-medical/canvas-plugins/commit/2c3c749d4d68fb7e4a01d8a9a857c28519d513ad))

- Upgrade Python to 3.12 to match GitHub's runners
  ([`9d42b25`](https://github.com/canvas-medical/canvas-plugins/commit/9d42b25d5b8e85d3bf430702b2896f866f535d2f))

### Chores

- Auto-update pre-commit hooks ([#231](https://github.com/canvas-medical/canvas-plugins/pull/231),
  [`ffc2a76`](https://github.com/canvas-medical/canvas-plugins/commit/ffc2a761d48e3d87dca9677719635cc5f36ae68a))

- Bump ipython from 8.29.0 to 8.30.0
  ([#255](https://github.com/canvas-medical/canvas-plugins/pull/255),
  [`5dbdc3d`](https://github.com/canvas-medical/canvas-plugins/commit/5dbdc3dbb05481ac53832197a78745e782de831b))

- Bump protobuf from 4.25.5 to 5.29.1
  ([#228](https://github.com/canvas-medical/canvas-plugins/pull/228),
  [`3b5c69b`](https://github.com/canvas-medical/canvas-plugins/commit/3b5c69bf4b5a6ed00b8e5733cf520eedb4be4cd7))

- Bump pydantic from 2.9.2 to 2.10.3
  ([#227](https://github.com/canvas-medical/canvas-plugins/pull/227),
  [`1ecb6e2`](https://github.com/canvas-medical/canvas-plugins/commit/1ecb6e2dcb0169d63aaafe272758bb6280f59ee3))

- Bump the development-minors group with 3 updates
  ([#254](https://github.com/canvas-medical/canvas-plugins/pull/254),
  [`55ea34b`](https://github.com/canvas-medical/canvas-plugins/commit/55ea34bb599a44f3cb237d8da4d8061750f5abff))

- Bump the development-patches group with 2 updates
  ([#253](https://github.com/canvas-medical/canvas-plugins/pull/253),
  [`7d0cc70`](https://github.com/canvas-medical/canvas-plugins/commit/7d0cc70122d182cc2f2ac63145e6a13f30b81c7e))

- Bump the production-patches group across 1 directory with 4 updates
  ([#235](https://github.com/canvas-medical/canvas-plugins/pull/235),
  [`768baf5`](https://github.com/canvas-medical/canvas-plugins/commit/768baf53567d786b86f5c8cd24fa4d46280fa70c))

- Bump typer from 0.13.1 to 0.15.1
  ([#256](https://github.com/canvas-medical/canvas-plugins/pull/256),
  [`561a226`](https://github.com/canvas-medical/canvas-plugins/commit/561a226b0e8bb7cf989ce1c23aa8245aeda09ecf))


## v0.10.1 (2024-12-12)

### Bug Fixes

- Typeddict import on patient configuration effect
  ([#249](https://github.com/canvas-medical/canvas-plugins/pull/249),
  [`d0069b8`](https://github.com/canvas-medical/canvas-plugins/commit/d0069b868894e9016644d28649dec5a1f34664be))


## v0.10.0 (2024-12-10)

### Bug Fixes

- Remove a warning that happens at install time
  ([#232](https://github.com/canvas-medical/canvas-plugins/pull/232),
  [`331eaa4`](https://github.com/canvas-medical/canvas-plugins/commit/331eaa494e67ebddb5ab61ee3f63546c4986045c))

### Features

- Add events and effects for preferred pharmacies search
  ([#220](https://github.com/canvas-medical/canvas-plugins/pull/220),
  [`f9c41b8`](https://github.com/canvas-medical/canvas-plugins/commit/f9c41b84421896afab79d08f1176abdddca305b7))

- Add patient profile section event and effect
  ([#212](https://github.com/canvas-medical/canvas-plugins/pull/212),
  [`f784d8f`](https://github.com/canvas-medical/canvas-plugins/commit/f784d8fa69244142685f2420bc3f6d0416bdd3e8))


## v0.9.0 (2024-12-05)

### Features

- Requirements for CKD CQM plugin
  ([#194](https://github.com/canvas-medical/canvas-plugins/pull/194),
  [`ed64c73`](https://github.com/canvas-medical/canvas-plugins/commit/ed64c73a6e54c4e0939cae60bf35e96212518395))

Signed-off-by: Christopher Sande <christopher.sande@canvasmedical.com>


## v0.8.2 (2024-12-05)

### Bug Fixes

- Plugin uploading was trying to use UTF-8
  ([`c4d641f`](https://github.com/canvas-medical/canvas-plugins/commit/c4d641f647801f64a8e9009e47a9842614dc4715))


## v0.8.1 (2024-12-04)

### Bug Fixes

- Update dependencies for Python 3.12 support
  ([#226](https://github.com/canvas-medical/canvas-plugins/pull/226),
  [`42b795e`](https://github.com/canvas-medical/canvas-plugins/commit/42b795e80e64e50efaf6470160d89da06cb1fb68))

### Chores

- Auto-update pre-commit hooks ([#200](https://github.com/canvas-medical/canvas-plugins/pull/200),
  [`c422a3f`](https://github.com/canvas-medical/canvas-plugins/commit/c422a3fda7f5bda5c1623c97f1afd40ef793596c))

- Consolidate linters and formatter into Ruff for improved performance and simplicity
  ([#216](https://github.com/canvas-medical/canvas-plugins/pull/216),
  [`15d2809`](https://github.com/canvas-medical/canvas-plugins/commit/15d2809339da704976213cbe448e7221120422de))

- Update dependencies for Python 3.12 support
  ([#226](https://github.com/canvas-medical/canvas-plugins/pull/226),
  [`d637bc6`](https://github.com/canvas-medical/canvas-plugins/commit/d637bc661e576ba550f57e76a9428fc8456b0522))


## v0.8.0 (2024-12-03)

### Features

- Add POST_COMMAND_INSERTED_INTO_NOTE event
  ([#222](https://github.com/canvas-medical/canvas-plugins/pull/222),
  [`da964eb`](https://github.com/canvas-medical/canvas-plugins/commit/da964eb3982d5d06f016534e0352597fa777bc02))


## v0.7.1 (2024-11-26)

### Bug Fixes

- Fixes inheritance issue ([#210](https://github.com/canvas-medical/canvas-plugins/pull/210),
  [`d5d0ac1`](https://github.com/canvas-medical/canvas-plugins/commit/d5d0ac15301e78a3004471dd47a8e409b26b7361))


## v0.7.0 (2024-11-26)

### Chores

- Update env-tools to support Python 3.12+
  ([#207](https://github.com/canvas-medical/canvas-plugins/pull/207),
  [`b3578ca`](https://github.com/canvas-medical/canvas-plugins/commit/b3578ca882a53f0ed1e94f2f15b9c20621ddcfcc))

### Features

- Add models for task, task labels, task comments and staff
  ([#202](https://github.com/canvas-medical/canvas-plugins/pull/202),
  [`0fc5590`](https://github.com/canvas-medical/canvas-plugins/commit/0fc55901111d770bad6de5d1f6bdc160c33d7b5c))

- Adds TASK_CLOSED and TASK_COMPLETED events
  ([#205](https://github.com/canvas-medical/canvas-plugins/pull/205),
  [`062786a`](https://github.com/canvas-medical/canvas-plugins/commit/062786aaa498b8cc9f5b4e4bd17c39d4d31bb039))

- Moves task effects ([#208](https://github.com/canvas-medical/canvas-plugins/pull/208),
  [`ea80d80`](https://github.com/canvas-medical/canvas-plugins/commit/ea80d804a36b0aab5249cf42670b2d773236b1aa))

- Plugins functionality for protocol conversions
  ([#183](https://github.com/canvas-medical/canvas-plugins/pull/183),
  [`69e95c8`](https://github.com/canvas-medical/canvas-plugins/commit/69e95c8894c051f06a9fd60e05704cbf24edf48a))

Signed-off-by: Kristen ONeill <91080969+kristenoneill@users.noreply.github.com>

Co-authored-by: Christopher Sande <christopher.sande@canvasmedical.com>

Co-authored-by: José Magalhães <jose.magalhaes@canvasmedical.com>

Co-authored-by: Michela Iannaccone <mbiannaccone@gmail.com>

Co-authored-by: Kristen ONeill <91080969+kristenoneill@users.noreply.github.com>


## v0.6.0 (2024-11-21)

### Bug Fixes

- Related name for ProtocolOverride
  ([#201](https://github.com/canvas-medical/canvas-plugins/pull/201),
  [`53fd89b`](https://github.com/canvas-medical/canvas-plugins/commit/53fd89b9759845a07f1af65f9dac39c0d0f917fd))

Signed-off-by: Christopher Sande <christopher.sande@canvasmedical.com>

### Features

- Add line_number option when originating command
  ([#171](https://github.com/canvas-medical/canvas-plugins/pull/171),
  [`791d446`](https://github.com/canvas-medical/canvas-plugins/commit/791d4462fe3fdfa41b8b1f6254c12f3c90f613a8))

- Add patient_filter to base effect's payload
  ([#192](https://github.com/canvas-medical/canvas-plugins/pull/192),
  [`1757447`](https://github.com/canvas-medical/canvas-plugins/commit/1757447b864e910f0567b8607546fa49c1afd858))


## v0.5.0 (2024-11-19)

### Bug Fixes

- Prevent plugin runner from exiting when loading a plugin with errors
  ([#190](https://github.com/canvas-medical/canvas-plugins/pull/190),
  [`beb6769`](https://github.com/canvas-medical/canvas-plugins/commit/beb67694a42e2a13f36452d69bda65745b3ad6d1))

### Chores

- Auto-update pre-commit hooks ([#198](https://github.com/canvas-medical/canvas-plugins/pull/198),
  [`a4046a7`](https://github.com/canvas-medical/canvas-plugins/commit/a4046a7a251061a9ead37c22ce53983530ebd8dd))

- Bump aiohttp from 3.10.5 to 3.10.11
  ([#197](https://github.com/canvas-medical/canvas-plugins/pull/197),
  [`cc2138a`](https://github.com/canvas-medical/canvas-plugins/commit/cc2138ac32b8691567d820263f5d0baa18cacd4d))

- Bump grpcio from 1.67.1 to 1.68.0
  ([#196](https://github.com/canvas-medical/canvas-plugins/pull/196),
  [`4980319`](https://github.com/canvas-medical/canvas-plugins/commit/498031977fd5a07d87ee83601b87ab35c6b79165))

- Bump pyjwt from 2.9.0 to 2.10.0
  ([#195](https://github.com/canvas-medical/canvas-plugins/pull/195),
  [`6417714`](https://github.com/canvas-medical/canvas-plugins/commit/641771461c230799e15737bc9dab7369d4e49d8c))

- Bump python-semantic-release from 9.12.1 to 9.14.0 in the development-minors group
  ([#189](https://github.com/canvas-medical/canvas-plugins/pull/189),
  [`bf236a7`](https://github.com/canvas-medical/canvas-plugins/commit/bf236a7b3fe75643dbcf9d14b0fc9d2cebf9bfdb))

- Bump typer from 0.12.5 to 0.13.0
  ([#185](https://github.com/canvas-medical/canvas-plugins/pull/185),
  [`170fdf8`](https://github.com/canvas-medical/canvas-plugins/commit/170fdf8408c03273dee802940add5a321c45cfa8))

- Bump typer from 0.13.0 to 0.13.1 in the production-patches group
  ([#199](https://github.com/canvas-medical/canvas-plugins/pull/199),
  [`93ddd99`](https://github.com/canvas-medical/canvas-plugins/commit/93ddd99ea0faa9760e0b4302ff321fded17625c6))

### Features

- Add capabilities for coding gap related plugins
  ([#191](https://github.com/canvas-medical/canvas-plugins/pull/191),
  [`45bf543`](https://github.com/canvas-medical/canvas-plugins/commit/45bf543e09bd53d4c8cb06f5cd522eae74e0dba7))

- Add coding gaps to patient chart configuration effect
  ([#186](https://github.com/canvas-medical/canvas-plugins/pull/186),
  [`a32bf18`](https://github.com/canvas-medical/canvas-plugins/commit/a32bf18f3f975621f3e2ba32834c2252e4509b46))

- Data module model for ProtocolOverride
  ([#149](https://github.com/canvas-medical/canvas-plugins/pull/149),
  [`0556717`](https://github.com/canvas-medical/canvas-plugins/commit/055671730410fc01110452346c5f6763db1d4aea))

Signed-off-by: Christopher Sande <csande@gmail.com>

- **plugins**: Add support for importing other modules within a plugin
  ([#180](https://github.com/canvas-medical/canvas-plugins/pull/180),
  [`ac077fe`](https://github.com/canvas-medical/canvas-plugins/commit/ac077fef42a7eefd985bcd93e4681ab3b019ce52))


## v0.4.0 (2024-11-12)

### Chores

- Bump django from 5.1.2 to 5.1.3 in the production-patches group
  ([#179](https://github.com/canvas-medical/canvas-plugins/pull/179),
  [`163540a`](https://github.com/canvas-medical/canvas-plugins/commit/163540a7b833e52f5fa50a17f595fda1e1adaa63))

- Bump the development-patches group across 1 directory with 2 updates
  ([#182](https://github.com/canvas-medical/canvas-plugins/pull/182),
  [`babb355`](https://github.com/canvas-medical/canvas-plugins/commit/babb3556ef487fb546319e526fca519ea6c6dbd8))

- Improve mypy configuration and fix the resulting errors
  ([#187](https://github.com/canvas-medical/canvas-plugins/pull/187),
  [`44071f1`](https://github.com/canvas-medical/canvas-plugins/commit/44071f13f069027d1d1fdadc932fe167010591ac))

### Code Style

- Use pathlib to construct a path
  ([#176](https://github.com/canvas-medical/canvas-plugins/pull/176),
  [`12e7c49`](https://github.com/canvas-medical/canvas-plugins/commit/12e7c49a04d25bf8767f856b53c1506870992349))

### Features

- Add is_predictive property to cqm class meta
  ([#181](https://github.com/canvas-medical/canvas-plugins/pull/181),
  [`9ff3117`](https://github.com/canvas-medical/canvas-plugins/commit/9ff3117a0758d17d7381e39721dcbdbc7ea12f12))

- Add plugin_created and plugin_updated events
  ([#178](https://github.com/canvas-medical/canvas-plugins/pull/178),
  [`efd45e2`](https://github.com/canvas-medical/canvas-plugins/commit/efd45e281e6d63ba0c8865e92e5521186df476b3))

- Adds imaging models ([#137](https://github.com/canvas-medical/canvas-plugins/pull/137),
  [`84c63e2`](https://github.com/canvas-medical/canvas-plugins/commit/84c63e2cb1225f1c481ea7b59d5fb2963afba08b))

- Adds more lab related models ([#130](https://github.com/canvas-medical/canvas-plugins/pull/130),
  [`6177e00`](https://github.com/canvas-medical/canvas-plugins/commit/6177e00a32f24e314c80aa6223249a341a745835))

Signed-off-by: Kristen ONeill <91080969+kristenoneill@users.noreply.github.com>

Co-authored-by: Kristen ONeill <91080969+kristenoneill@users.noreply.github.com>


## v0.3.1 (2024-10-31)

### Bug Fixes

- Valueset query ([#175](https://github.com/canvas-medical/canvas-plugins/pull/175),
  [`3b4d7b5`](https://github.com/canvas-medical/canvas-plugins/commit/3b4d7b53c6a385ebd862d15cf8a3b8b0a7af0d36))

### Chores

- Fix test distribution step on semantic release gh action
  ([#173](https://github.com/canvas-medical/canvas-plugins/pull/173),
  [`6ee6b0c`](https://github.com/canvas-medical/canvas-plugins/commit/6ee6b0c715b771072a9a81b91bc7cc7f7bcb16e7))

- Local development improvements ([#102](https://github.com/canvas-medical/canvas-plugins/pull/102),
  [`ca4458e`](https://github.com/canvas-medical/canvas-plugins/commit/ca4458e59ee51abf638facb8eb9ff231be0efa18))

Co-authored-by: José Magalhães <jose.magalhaes@canvasmedical.com>


## v0.3.0 (2024-10-29)

### Bug Fixes

- Pull out meta properties of CQM protocols without importing file
  ([#140](https://github.com/canvas-medical/canvas-plugins/pull/140),
  [`1402f8e`](https://github.com/canvas-medical/canvas-plugins/commit/1402f8ea35107dbc0900dd6aad48cb5a0ac9aebd))

### Chores

- Add dependabot config ([#150](https://github.com/canvas-medical/canvas-plugins/pull/150),
  [`f8841fd`](https://github.com/canvas-medical/canvas-plugins/commit/f8841fdcae718da368a588c9630fa9844318aa5f))

- Auto-update pre-commit hooks ([#142](https://github.com/canvas-medical/canvas-plugins/pull/142),
  [`d4aff18`](https://github.com/canvas-medical/canvas-plugins/commit/d4aff18587a8802f0bd5fcf0f431586a533fd9f9))

- Auto-update pre-commit hooks ([#146](https://github.com/canvas-medical/canvas-plugins/pull/146),
  [`b0bfb46`](https://github.com/canvas-medical/canvas-plugins/commit/b0bfb46a14d5133894310641618fa3f97b45064e))

- Bump grpcio from 1.62.0 to 1.67.0
  ([#165](https://github.com/canvas-medical/canvas-plugins/pull/165),
  [`030048d`](https://github.com/canvas-medical/canvas-plugins/commit/030048df188566822e2ce0f6de4ea0e354aec0ce))

- Bump grpcio from 1.67.0 to 1.67.1 in the production-patches group
  ([#172](https://github.com/canvas-medical/canvas-plugins/pull/172),
  [`22c5bc3`](https://github.com/canvas-medical/canvas-plugins/commit/22c5bc33ac21b77e7b0854abeb5f2cc2dcb12ace))

- Bump grpcio-tools from 1.62.0 to 1.62.3 in the development-minors group
  ([#168](https://github.com/canvas-medical/canvas-plugins/pull/168),
  [`755f741`](https://github.com/canvas-medical/canvas-plugins/commit/755f741562b2bde3e69df44f85aeee1b90bd4290))

- Bump ipython from 8.21.0 to 8.29.0
  ([#159](https://github.com/canvas-medical/canvas-plugins/pull/159),
  [`54d2651`](https://github.com/canvas-medical/canvas-plugins/commit/54d265186e2cc679fdbc240dd7405964c594673c))

- Bump jsonschema from 4.21.1 to 4.23.0
  ([#163](https://github.com/canvas-medical/canvas-plugins/pull/163),
  [`5be8644`](https://github.com/canvas-medical/canvas-plugins/commit/5be8644a9a0befbcc7806be5b424164b51f366ad))

- Bump keyring from 24.3.0 to 25.4.1
  ([#157](https://github.com/canvas-medical/canvas-plugins/pull/157),
  [`23327a5`](https://github.com/canvas-medical/canvas-plugins/commit/23327a5cab5621e9471aa1f2f0871946e8a44921))

- Bump keyring from 25.4.1 to 25.5.0
  ([#170](https://github.com/canvas-medical/canvas-plugins/pull/170),
  [`c7ca11d`](https://github.com/canvas-medical/canvas-plugins/commit/c7ca11d5d262a2a1b4b9808ef0fef834b3523fd7))

- Bump peter-evans/create-pull-request from 4 to 7
  ([#151](https://github.com/canvas-medical/canvas-plugins/pull/151),
  [`47e6c8f`](https://github.com/canvas-medical/canvas-plugins/commit/47e6c8f96cb535f0aa81fd976a108e02d7c8182b))

- Bump pre-commit from 3.6.2 to 4.0.1 in the development-majors group
  ([#155](https://github.com/canvas-medical/canvas-plugins/pull/155),
  [`6eb777b`](https://github.com/canvas-medical/canvas-plugins/commit/6eb777b695edd79f291a763d5466a7b22316cf07))

- Bump pre-commit/action from 3.0.0 to 3.0.1
  ([#152](https://github.com/canvas-medical/canvas-plugins/pull/152),
  [`3bd3919`](https://github.com/canvas-medical/canvas-plugins/commit/3bd39191efcab214634fbb5b06440d45ff63c8cb))

- Bump protobuf from 4.25.3 to 4.25.5
  ([#156](https://github.com/canvas-medical/canvas-plugins/pull/156),
  [`85e23dd`](https://github.com/canvas-medical/canvas-plugins/commit/85e23dd61247ad1db45b82f4a8db48ddbabeae87))

- Bump pydantic from 2.6.1 to 2.9.2
  ([#164](https://github.com/canvas-medical/canvas-plugins/pull/164),
  [`14d4be1`](https://github.com/canvas-medical/canvas-plugins/commit/14d4be1ee7f4051eb7f7bb19bee15d5a7402674d))

- Bump pyjwt from 2.4.0 to 2.9.0 ([#167](https://github.com/canvas-medical/canvas-plugins/pull/167),
  [`594dc74`](https://github.com/canvas-medical/canvas-plugins/commit/594dc74ca88244307a6e43230ad9a75ec57dfc43))

- Bump redis from 5.0.4 to 5.2.0 ([#161](https://github.com/canvas-medical/canvas-plugins/pull/161),
  [`fe40619`](https://github.com/canvas-medical/canvas-plugins/commit/fe4061918e49173a7aecb8a7312f7f39e064005c))

- Bump restrictedpython from 7.3 to 7.4
  ([#166](https://github.com/canvas-medical/canvas-plugins/pull/166),
  [`1acb504`](https://github.com/canvas-medical/canvas-plugins/commit/1acb504469b0c6ae99f3ae3d2f41eacefeb3a80a))

- Bump the development-minors group with 8 updates
  ([#154](https://github.com/canvas-medical/canvas-plugins/pull/154),
  [`24b4d9a`](https://github.com/canvas-medical/canvas-plugins/commit/24b4d9aaee3209e60266caf973e2ac6a28369f09))

- Bump the production-patches group with 3 updates
  ([#153](https://github.com/canvas-medical/canvas-plugins/pull/153),
  [`9f3e69a`](https://github.com/canvas-medical/canvas-plugins/commit/9f3e69a79e46672a65830af3f0adac2703dc1191))

- Bump typer from 0.9.0 to 0.12.5
  ([#162](https://github.com/canvas-medical/canvas-plugins/pull/162),
  [`cb6af5c`](https://github.com/canvas-medical/canvas-plugins/commit/cb6af5c3a76a1326388604edd62e82186a0ee888))

- Bump typing-extensions from 4.8.0 to 4.12.2
  ([#158](https://github.com/canvas-medical/canvas-plugins/pull/158),
  [`47c4add`](https://github.com/canvas-medical/canvas-plugins/commit/47c4add0920124dabbdddff43bbb253cd15281d2))

- Bump websocket-client from 1.7.0 to 1.8.0
  ([#160](https://github.com/canvas-medical/canvas-plugins/pull/160),
  [`28b4389`](https://github.com/canvas-medical/canvas-plugins/commit/28b43891394312fd92af84d86e49f1a2095708a3))

- Clean up pre-commit-update workflow
  ([#141](https://github.com/canvas-medical/canvas-plugins/pull/141),
  [`2ab0694`](https://github.com/canvas-medical/canvas-plugins/commit/2ab0694215d6463e3e556dd76ae4f2dbc50e597f))

- Enhance release process by installing and executing the distribution
  ([#143](https://github.com/canvas-medical/canvas-plugins/pull/143),
  [`2d2352d`](https://github.com/canvas-medical/canvas-plugins/commit/2d2352d7354599a6bad15a7820a8c1d217144a6a))

- Fix pre-commit errors ([#138](https://github.com/canvas-medical/canvas-plugins/pull/138),
  [`1da3f33`](https://github.com/canvas-medical/canvas-plugins/commit/1da3f33adda53f73ec114075f1c581218f8e24ea))

- Improve generate-protobufs script
  ([#135](https://github.com/canvas-medical/canvas-plugins/pull/135),
  [`61597ab`](https://github.com/canvas-medical/canvas-plugins/commit/61597abea8cf16248c422657cbfa6632a056b396))

- **ci**: Fix pre-commit on CI ([#136](https://github.com/canvas-medical/canvas-plugins/pull/136),
  [`ec6b4b3`](https://github.com/canvas-medical/canvas-plugins/commit/ec6b4b3849582bdfcfea9cb605d894b62c9d1bf7))

### Features

- Add feedback_enabled property to protocol card effect
  ([#148](https://github.com/canvas-medical/canvas-plugins/pull/148),
  [`5dd7d96`](https://github.com/canvas-medical/canvas-plugins/commit/5dd7d963fd36a627c6072c8ead83e76eaa8ad950))

- Add more event types ([#139](https://github.com/canvas-medical/canvas-plugins/pull/139),
  [`ffc9c25`](https://github.com/canvas-medical/canvas-plugins/commit/ffc9c255181da5a95a0bd4e1535c988e40e39761))

- Add protocol classname to effects and include in plugin_runner event handler
  ([#145](https://github.com/canvas-medical/canvas-plugins/pull/145),
  [`517cadb`](https://github.com/canvas-medical/canvas-plugins/commit/517cadb18fc09ded585b74975edc74283acb7040))

- Add SDK Questionnaire and Interview models
  ([#104](https://github.com/canvas-medical/canvas-plugins/pull/104),
  [`ba8b556`](https://github.com/canvas-medical/canvas-plugins/commit/ba8b556ee1b36a173ab07ddd4d705d5b131c6fc7))

- Clipboard command events ([#147](https://github.com/canvas-medical/canvas-plugins/pull/147),
  [`eaf339a`](https://github.com/canvas-medical/canvas-plugins/commit/eaf339a1656978b04c16e4453d96c77c9ca868df))


## v0.2.11 (2024-10-15)

### Bug Fixes

- Fix settings error in canvas-cli
  ([#133](https://github.com/canvas-medical/canvas-plugins/pull/133),
  [`52e4438`](https://github.com/canvas-medical/canvas-plugins/commit/52e4438d57627b2e397ab2b2085e0a5579741f55))

* Adds settings to pyproject.toml.

* Adds .py extension to settings in pyproject.toml.

### Chores

- Fix semantic release workflow ([#134](https://github.com/canvas-medical/canvas-plugins/pull/134),
  [`97a5069`](https://github.com/canvas-medical/canvas-plugins/commit/97a5069d8eeda5c8f455c531feb5c1a40e4fb487))

- Fix semantic-release publish ([#129](https://github.com/canvas-medical/canvas-plugins/pull/129),
  [`8a24339`](https://github.com/canvas-medical/canvas-plugins/commit/8a24339455bb58246c78d2670b02465207991a4f))

- **docs**: Add CONTRIBUTING.md and CODE_OF_CONDUCT.md
  ([#132](https://github.com/canvas-medical/canvas-plugins/pull/132),
  [`365751b`](https://github.com/canvas-medical/canvas-plugins/commit/365751b186d8d20454cf059b749f9ebdcd3ebd56))

chore(docs): add CONTRIBUTING and CODE_OF_CONDUCT


## v0.2.10 (2024-10-14)

### Bug Fixes

- Improvements to the TaskCommand definition
  ([`1dbc4ee`](https://github.com/canvas-medical/canvas-plugins/commit/1dbc4eec4b0a58f264035f55c296054cbb7638e8))

### Chores

- Add pull request title validator
  ([#126](https://github.com/canvas-medical/canvas-plugins/pull/126),
  [`194bf0b`](https://github.com/canvas-medical/canvas-plugins/commit/194bf0b56c5c036de853ed149a702eecf7ec3af5))

- Bump restrictedpython from 7.1 to 7.3
  ([#117](https://github.com/canvas-medical/canvas-plugins/pull/117),
  [`ad5ccea`](https://github.com/canvas-medical/canvas-plugins/commit/ad5ccead18b238d809a4d9082d4ae4a14a439956))

Bump restrictedpython from 7.1 to 7.3

Bumps [restrictedpython](https://github.com/zopefoundation/RestrictedPython) from 7.1 to 7.3. -
  [Changelog](https://github.com/zopefoundation/RestrictedPython/blob/master/CHANGES.rst) -
  [Commits](https://github.com/zopefoundation/RestrictedPython/compare/7.1...7.3)

--- updated-dependencies: - dependency-name: restrictedpython dependency-type: direct:production

...

Signed-off-by: dependabot[bot] <support@github.com>

Co-authored-by: dependabot[bot] <49699333+dependabot[bot]@users.noreply.github.com>

- Fix semantic release ([#128](https://github.com/canvas-medical/canvas-plugins/pull/128),
  [`d4bbcc7`](https://github.com/canvas-medical/canvas-plugins/commit/d4bbcc737f08cd528b09a71a23cc6deabc427d66))

- **ci**: Add automated releases using semantic release
  ([#127](https://github.com/canvas-medical/canvas-plugins/pull/127),
  [`2f830c8`](https://github.com/canvas-medical/canvas-plugins/commit/2f830c8cfb4436b34502d457456e97b487e9c122))

- **ci**: Improve build and test workflow
  ([#125](https://github.com/canvas-medical/canvas-plugins/pull/125),
  [`5c15020`](https://github.com/canvas-medical/canvas-plugins/commit/5c1502037c1448f700657091c21e92513270a6eb))


## v0.2.9 (2024-10-08)

### Bug Fixes

- Add MedicalHistoryCommand to __init__
  ([`0b91465`](https://github.com/canvas-medical/canvas-plugins/commit/0b91465ada1dbbb1d3038d2e4aec07d2b8f85362))

- Improve AllergyCommand definition
  ([`049c16d`](https://github.com/canvas-medical/canvas-plugins/commit/049c16dc00aba1c13726855c42f6de0797c2e49f))


## v0.2.8 (2024-10-02)


## v0.2.7 (2024-09-27)

### Features

- Add patient_chart_summary_configuration effect and new event to configure patient chart summary
  ([#94](https://github.com/canvas-medical/canvas-plugins/pull/94),
  [`f53f61e`](https://github.com/canvas-medical/canvas-plugins/commit/f53f61e6132276ba8a54f51005b4995b9246ff59))

* add patient_chart_summary_configuration effect and new event to configure patient chart summary

* regen protobufs after rebase


## v0.2.6 (2024-09-26)

### Chores

- Add black ad dev dependency
  ([`4799bae`](https://github.com/canvas-medical/canvas-plugins/commit/4799bae667f2e99f1c557050781d86a491797c7f))

- Update protobufs
  ([`549adaa`](https://github.com/canvas-medical/canvas-plugins/commit/549adaaef8a466e41d7be8e470ef1b9d015b0df9))

### Features

- Add Allergy command SDK definition
  ([`87f05cf`](https://github.com/canvas-medical/canvas-plugins/commit/87f05cf16813e267b9cba7c8c947cee171dd44fd))

- Add CloseGoal command SDK definition
  ([`f99b86d`](https://github.com/canvas-medical/canvas-plugins/commit/f99b86d78498dcf16d04861d6674094b943c8165))

- Add effects for Perform Command
  ([`b379a28`](https://github.com/canvas-medical/canvas-plugins/commit/b379a289ac483ed1dcc1463b20bb7671aa43ba11))

- Add FamilyHistory command SDK definition
  ([`a77fa6d`](https://github.com/canvas-medical/canvas-plugins/commit/a77fa6dcb6f742827955da8c9afa7c1a83636480))

- Add instruct and perform commands
  ([`08997ed`](https://github.com/canvas-medical/canvas-plugins/commit/08997ed5f96bb2971eeed9a179704ffacaab6494))

- Add LabOrder command SDK definition
  ([`3348685`](https://github.com/canvas-medical/canvas-plugins/commit/3348685fb28ad9ea010e26c56550e10d545cf53f))

- Add MedicationHistory command SDK definition
  ([`e64238d`](https://github.com/canvas-medical/canvas-plugins/commit/e64238d7e1b8f54ccf43ff78248620497cb329b7))

- Add PastSurgicalHistory command SDK definition
  ([`332f898`](https://github.com/canvas-medical/canvas-plugins/commit/332f898fccb7422a495cf1914e5a301ed763a946))

- Add Refill command SDK definition
  ([`36b3e1e`](https://github.com/canvas-medical/canvas-plugins/commit/36b3e1e6c259562fa66e9e3ddfdc1c138a087e75))

- Add Task command SDK definition
  ([`4944078`](https://github.com/canvas-medical/canvas-plugins/commit/49440781416d56c8769b2e83ce78bd616e6b6f1a))

- Add UpdateDiagnosis command SDK definition
  ([`f751d07`](https://github.com/canvas-medical/canvas-plugins/commit/f751d074a4758a704c3de2ee4ba69470daf18f0b))

- Add Vitals command SDK definition
  ([`ad56f11`](https://github.com/canvas-medical/canvas-plugins/commit/ad56f1193d58e73b9cf5aef81e9c5787b8879a8e))

- Feat: add RemoveAllergy command SDK definition
  ([`40fa8d3`](https://github.com/canvas-medical/canvas-plugins/commit/40fa8d3afdb5e2beecac545dfe513dfec24cb6a0))


## v0.2.5 (2024-09-09)


## v0.2.4 (2024-09-04)


## v0.2.3 (2024-09-04)


## v0.2.2 (2024-09-03)


## v0.2.0 (2024-09-03)


## v0.1.15 (2024-07-25)


## v0.1.14 (2024-07-17)


## v0.1.13 (2024-07-03)


## v0.1.12 (2024-06-17)


## v0.1.11 (2024-06-12)


## v0.1.10 (2024-05-31)


## v0.1.9 (2024-05-31)


## v0.1.7 (2024-05-17)


## v0.0.7 (2024-05-16)


## v0.0.6 (2024-05-14)


## v0.0.5 (2024-05-13)


## v0.0.4 (2024-05-13)


## v0.0.3 (2024-04-03)


## v0.0.2 (2024-02-23)


## v0.0.1 (2024-02-21)
