# Changelog

## [0.9.2](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-llamaindex-v0.9.1...toolbox-llamaindex-v0.9.2) (2026-12-23)


### Bug Fixes

* **deps:** remove unused Pillow test dependency ([#855](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/855)) ([d74acc4](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/d74acc41f69169ac4ff490010d646d722ed3e87f))

## [0.9.1](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-llamaindex-v0.9.0...toolbox-llamaindex-v0.9.1) (2026-12-16)


### Miscellaneous Chores

* **deps:** allow numpy 2 on Python 3.12+ and disable numpy updates for older Pythons ([#816](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/816)) ([051501a](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/051501a7a1c4c6d673f9fb989a2c9c642da6b207))
* **deps:** bump aiohttp in /packages/toolbox-llamaindex ([#807](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/807)) ([f7196d5](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/f7196d5e87193c52c96ae428f1f05bd2c4dfd06f))
* **deps:** update dependency black to v26.10.1 [security] ([#843](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/843)) ([7785981](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/7785981f3bb7629e14b6141b0d3a6215f2417c8d))
* **deps:** update mcp toolbox server version in integration tests to v1.14.0 to v1.14.0 ([#798](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/798)) ([beee057](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/beee0576d50a170f787ea49a96b9a8eae23f5ccc))
* **deps:** update mcp toolbox server version in integration tests to v1.15.0 to v1.15.0 ([#819](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/819)) ([6df684f](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/6df684ffff3e8cae558e0a794a1a5a8126239753))
* **deps:** update mcp toolbox server version in integration tests to v1.19.0 to v1.19.0 ([#822](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/822)) ([f185e22](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/f185e225a044868af9b0e118b96219c99003a16a))
* **deps:** update Pillow to v13 on Python 3.11+ and disable Pillow updates for Python 3.10 ([#828](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/828)) ([b04a33c](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/b04a33c7bf9c18572a7cd401c94fdb3f06b5b54f))

## [0.9.0](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-llamaindex-v0.8.0...toolbox-llamaindex-v0.9.0) (2026-09-01)


### Features

* **llamaindex:** pass telemetry attributes ([#741](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/741)) ([2babdf2](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/2babdf2fd77fc5ce0b31ac930f1a9766170b3a1f))
* **llamaindex:** support secure parameters in llamaindex tools and clients ([a2c7079](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/a2c7079ace0179e3f88575415b9c0303efad7c6c))

> [!NOTE]
> For additional changelogs of the underlying toolbox-core package, visit: https://github.com/googleapis/mcp-toolbox-sdk-python/releases/tag/toolbox-core-v1.4.0


## [0.8.0](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-llamaindex-v0.7.0...toolbox-llamaindex-v0.8.0) (2026-07-29)


### Features

* add support for stateless MCP 2026 draft and protocol negotiation fallback ([#699](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/699)) ([68263e1](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/68263e138e37125249584ca410f1c1bcf562602a))
  * Stateless MCP Support (SEP-2575)
  * Protocol Version Auto-Negotiation & Fallback
  * Routing Headers (SEP-2243)
  * Testing Enhancements

* **core:** preserve query parameters in connection URLs for toolset binding ([#717](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/717)) ([e439ad5](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/e439ad5243ff1ae579492ca3ae040bc1797de81b))
* **core:** promote MCP draft protocol to official 2026-07-28 version ([#731](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/731)) ([88cc795](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/88cc7959d9c7ebc1d92dedeae90e56fb10d2a943))


## [0.7.0](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-llamaindex-v0.6.0...toolbox-llamaindex-v0.7.0) (2026-05-18)


### Documentation

* Consolidate and improve `DEVELOPER.md` and `CONTRIBUTING.md` ([#636](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/636)) ([7d08938](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/7d0893801668fc122a62da4cb9979e85db4cd598))
* migrate documentation links to mcp-toolbox.dev ([#624](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/624)) ([bfb1b02](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/bfb1b02377cf98010abbaf641eca04629a796694))
* rebrand references for repo and docsite ([#635](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/635)) ([95b484b](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/95b484bef3d1390110f129fd6eb5c0f96dde838c))

## [0.6.0](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-llamaindex-v0.5.10...toolbox-llamaindex-v0.6.0) (2026-03-06)


### ⚠ BREAKING CHANGES

* remove legacy Native Toolbox HTTP transport ([#566](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/566))

### Features

* remove legacy Native Toolbox HTTP transport ([#566](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/566)) ([6a55554](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/6a55554a1c53030fd25b6a6de44ea9603b5201a3))


## [0.5.10](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-llamaindex-v0.5.9...toolbox-llamaindex-v0.5.10) (2026-02-27)


### Bug Fixes

* **core:** Recursive schema parsing for array items with MCP transport ([#561](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/561)) ([09eb555](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/09eb5554cf265a608e55b559b185b686c88c34aa))

### Documentation

* updated gemini models in docs ([#556](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/556)) ([03dc7e6](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/03dc7e6226abe935f634c720519850af9a2a019f))

## [0.5.9](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-llamaindex-v0.5.8...toolbox-llamaindex-v0.5.9) (2026-02-16)


### Features

* Deprecate Protocol.TOOLBOX (Native HTTP Protocol) ([#547](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/547)) ([b99ec50](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/b99ec503bb5d85e6bdf84f72343d90ac00ab8d88))
* Enable package-specific client identification for MCP ([#525](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/525)) ([7ac0d3f](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/7ac0d3f167af1e47c26a3f43bdb48f3fc0a92109))


## [0.5.8](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-llamaindex-v0.5.7...toolbox-llamaindex-v0.5.8) (2026-01-28)


### Features

* **mcp:** add MCP v20251125 ([#507](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/507)) ([9c2d264](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/9c2d2649066f0034c6f66f08d3edc11193c75a3d))
  * **mcp:** keep v20250618 the default mcp protocol ([#520](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/520)) ([ec791a5](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/ec791a55a9f7ac6b9954bb805a369e4b6db06766))

### Documentation

* **mcp:** add transport protocol info ([#501](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/501)) ([2b8b39b](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/2b8b39bf8ead85b33a22eb6401287b12b68d65d9))

> [!NOTE]
> For additional changelogs of the underlying `toolbox-core` package, visit: https://github.com/googleapis/mcp-toolbox-sdk-python/releases/tag/toolbox-core-v0.5.8

## [0.5.7](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-llamaindex-v0.5.6...toolbox-llamaindex-v0.5.7) (2026-01-13)


### Features

* enable Python 3.14 support ([#494](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/494)) ([0ced95b](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/0ced95bcd7694f76e9bfc5166fbe9c0c260ca54a))


### Miscellaneous Chores

* replace pip with uv for 60% faster integration tests ([#495](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/495)) ([fbc3f54](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/fbc3f54bf1bf00c1acd9cdedc0c3cf0e8a3566c3))
* **deps:** update mcp toolbox server version in integration tests to v0.25.0 ([#492](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/492)) ([2ab131e](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/2ab131e2c77637ab18028b94d53ef9da4fad6f88))

## [0.5.6](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-llamaindex-v0.5.4...toolbox-llamaindex-v0.5.6) (2026-01-08)


### Miscellaneous Chores

* drop support for python 3.9 ([#460](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/460)) ([ad43f0c](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/ad43f0c6429112cfedd288a73795b668eba837e3))


## [0.5.4](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-llamaindex-v0.5.3...toolbox-llamaindex-v0.5.4) (2025-12-10)


### Features

* **toolbox-llamaindex:** add protocol toggle to llamaindex clients ([#453](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/453)) ([d5eece0](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/d5eece0d844feeb146199a2fad6c03f4fbec301b))


## [0.5.3](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-llamaindex-v0.5.2...toolbox-llamaindex-v0.5.3) (2025-11-18)


### Miscellaneous Chores

* **deps:** Pinned `llama-index-cli` to resolve a dependency conflict ([#423](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/423)).
* **deps:** Updated the toolbox server version for CI and integration tests ([#388](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/388)), ([#414](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/414)), ([#421](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/421), [#396](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/396)).
* **deps:** Updated dependencies: `aiohttp` to v3.13.0 ([#389](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/389)), `isort` to v7 ([#393](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/393)), `pytest` to v9 ([#416](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/416)), and other non-major Python dependencies ([#378](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/378)), ([#386](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/386)), ([#387](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/387)), ([#427](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/427)).
* **chore:** Updated renovate config to disable updates for pillow for py3.9 ([#400](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/400)).

## [0.5.2](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-llamaindex-v0.5.1...toolbox-llamaindex-v0.5.2) (2025-09-22)


### Miscellaneous Chores

* **deps:** update python-nonmajor ([#372](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/372)) ([d915624](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/d9156246fd35b7813c49ff4b4bc01cf26b3de9f9))

## [0.5.1](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-llamaindex-v0.5.0...toolbox-llamaindex-v0.5.1) (2025-09-17)


### Miscellaneous Chores

* **deps:** update dependency llama-index to v0.13.3 ([#342](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/342)) ([2b3f4c5](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/2b3f4c5b2e759974e905ea549e8a6209c47f3ba4))
* **deps:** update dependency llama-index to v0.14.0 ([#360](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/360)) ([e861536](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/e861536622eb431e4785aa5373e8d6e19a1ae611))
* **deps:** update dependency pytest-cov to v7 ([#361](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/361)) ([b473a2b](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/b473a2bb4538c27e80110a53f9bd62137767d331))
* **deps:** update python-nonmajor ([#351](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/351)) ([db16cc7](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/db16cc766654c312e0065e6581d3611d2959bb1a))
* **deps:** update python-nonmajor ([#354](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/354)) ([df8d695](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/df8d695622d5ad0b6c609c78d830680ebc5fcf10))
* **deps:** update python-nonmajor ([#367](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/367)) ([d9f9c02](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/d9f9c0245c70951435bf2e0d364c8d1e439bc6fb))
* **deps:** update python-nonmajor ([#368](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/368)) ([c3e8ff6](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/c3e8ff6fa305a2b0564c3a22c6844da13e50cd06))

## [0.5.0](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-llamaindex-v0.4.0...toolbox-llamaindex-v0.5.0) (2025-08-19)


### Features

* Add support for map parameter type ([#324](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/324)) ([6455ae3](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/6455ae3b88774e7cd79f5c348e9f44bfc5424a18))


### Documentation

* Enhance DEVELOPER.md for improved contribution guidelines ([#316](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/316)) ([1d2be43](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/1d2be4396d50d1119381149c7b1c4d1a778a0349))

## [0.4.0](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-llamaindex-v0.3.0...toolbox-llamaindex-v0.4.0) (2025-07-17)


### ⚠ BREAKING CHANGES

* fix auth_methods module ([#313](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/313))

### Features

* **toolbox-llamaindex:** Enable sync and async context management for ToolboxClient ([#307](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/307)) ([a5897c8](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/a5897c8dc15a091938f2cdd75df0acd633fde697))


### Bug Fixes

* fix auth_methods module ([#313](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/313)) ([6cf6d6b](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/6cf6d6ba3cd67d7c4e18e919a10c37f34971dcf1))


## [0.3.0](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-llamaindex-v0.2.1...toolbox-llamaindex-v0.3.0) (2025-07-02)


### Features

* **toolbox-core:** Add support for optional parameters ([#290](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/290)) ([3c8360c](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/3c8360cc09a5a75412075ff3f156f854614f7a86))


### Bug Fixes

* **deps:** update dependency mypy to v1.16.1 ([#286](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/286)) ([10e59e1](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/10e59e1b12e5a0dc58f9724a55aca8ed057c0ea2))
* **deps:** update dependency pytest to v8.4.1 ([#288](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/288)) ([4237fff](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/4237fffddf18a274fda6a23f16354a0199da9506))
* **deps:** update python-nonmajor ([#289](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/289), [#295](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/295), [#284](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/284)) ([2725fd2](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/2725fd2bc82150e1f6b4bc3df16dec9e29e4f83a), [ac2bcf5](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/ac2bcf535cddd5fa116495d38a0f1af7bd81b297), [492d35f](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/492d35f61360494e60944f8f5939cc23dabca80f))


### Documentation

* Add complete e2e working quickstart link across all quickstart sections ([#296](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/296)) ([b839bc5](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/b839bc5acd10142888739c2abaff215a32eb3e62))
* **toolbox-llamaindex:** Partially reverts change to restore installation section ([#297](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/297)) ([a2d4ef1](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/a2d4ef1b02e0c0be7f69059fd9c8decce6b0a92b))

## [0.2.1](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-llamaindex-v0.2.0...toolbox-llamaindex-v0.2.1) (2025-06-13)


### Features

* **toolbox-llamaindex:** Add client headers to Toolbox ([#265](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/265)) ([9853831](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/985383182c6ff319445b04a771edb3de995f9c8b))


### Bug Fixes

* **deps:** update dependency pytest-asyncio to v1 ([#261](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/261)) ([9400621](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/94006211658fa5852e2a7e17497ec30e157cdc3e))
* **deps:** update python-nonmajor ([#257](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/257)) ([79005ad](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/79005ada9960dc593eb116289a93175032a9ee1a))
* **deps:** update python-nonmajor ([#266](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/266)) ([fecbf3d](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/fecbf3d58647aec670b2cf7bad929d4605ad2cc8))
* **deps:** update python-nonmajor ([#274](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/274)) ([35ee427](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/35ee427443311a896f98b9e8f57187f6d502e3d7))
* **deps:** update python-nonmajor ([#282](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/282)) ([a58cc11](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/a58cc113d59b2e5f08460225a4d894dda0ca3e0c))


### Miscellaneous Chores

* **deps:** update dependency aiohttp to v3.12.12 ([#276](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/276)) ([c69e029](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/c69e0296b8f3ef792c1d56be0bd66194d0bf5710))
* **deps:** update dependency aiohttp to v3.12.9 ([#272](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/272)) ([813d60e](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/813d60e40f036faa2bf7d1c72457ceb39c1c37d1))
* **toolbox-llamaindex:** remove add_headers feature  ([#280](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/280)) ([701578b](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/701578b98b7a1be54e0ca366717a84c9f8a4a184))
* Update Gemini model to a stable version ([#263](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/263)) ([3661055](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/36610558b205b72de7e40c469cdaabb5a715c4a3))
* Update tools file option in integration tests ([#277](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/277)) ([cf1d0ab](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/cf1d0ab145b067a8cc817eeacd7aa05ba3a6990f))


### Documentation

* **toolbox-llamaindex:** fix readme ([#269](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/269)) ([17ba6d7](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/17ba6d7c2b47d4d2637a3d8f3d5d6e8cecd48a1a))

## [0.2.0](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-llamaindex-v0.1.1...toolbox-llamaindex-v0.2.0) (2025-05-20)


### ⚠ BREAKING CHANGES

* **toolbox-llamaindex:** Base toolbox-llamaindex over toolbox-core ([#244](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/244))

### Features

* **toolbox-llamaindex:** Base toolbox-llamaindex over toolbox-core ([#244](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/244)) ([64aa5a8](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/64aa5a89d299ff1e0be4899d90b22df8cbcecb23))


### Bug Fixes

* **deps:** update python-nonmajor ([#180](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/180)) ([8d909a9](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/8d909a9e19abed4a02e30a4dfc48e06afdbb01ea))


### Miscellaneous Chores

* Auto-update core package dependency version ([#251](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/251)) ([1c49d2c](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/1c49d2c6e717adc8ec5f08c0d0464e343f9ce4f2))
* **deps:** update dependency pydantic to v2.11.4 ([#200](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/200)) ([758f620](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/758f620e25427396b52d257722d7f71312421ad1))
* **deps:** update python-nonmajor ([#207](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/207)) ([83ba029](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/83ba029280089d1c0d4974e5910830048586fa49))
* **deps:** update python-nonmajor ([#250](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/250)) ([8fb9762](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/8fb976258dda5549218f9f4e75257983866790f0))
* move to correct readme ([#198](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/198)) ([99d0ad0](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/99d0ad043071b89a937ee90bffb3f24ecc03a2e7))
* move toolbox-llamaindex package ([#192](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/192)) ([293854f](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/293854ff514c015968d205ab731dcd040a143df6))
* release 0.1.0 ([#24](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/24)) ([6fff8e2](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/6fff8e2ea18bd6df9f30d7790b6076cf0b32cc75))
* update toolbox version ([#194](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/194)) ([1ea3179](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/1ea31794bb90eed27a121fdc902ea4a09feb2ca6))
* update toolbox version ([#226](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/226)) ([2a92def](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/2a92def08825417b32faa523a3355eba34351955))

## [0.1.1](https://github.com/googleapis/genai-toolbox-llamaindex-python/compare/v0.1.0...v0.1.1) (2025-04-04)


### Bug Fixes

* **deps:** Update dependency black to v25 ([#46](https://github.com/googleapis/genai-toolbox-llamaindex-python/issues/46)) ([ddb60af](https://github.com/googleapis/genai-toolbox-llamaindex-python/commit/ddb60afaa78c4e57b01e87a649963df449f3ac6a))
* **deps:** Update dependency google-cloud-storage to v3 ([#47](https://github.com/googleapis/genai-toolbox-llamaindex-python/issues/47)) ([d10d779](https://github.com/googleapis/genai-toolbox-llamaindex-python/commit/d10d779ea22c02f04b26825e686ad519b4eec56f))
* **deps:** Update dependency isort to v6 ([#48](https://github.com/googleapis/genai-toolbox-llamaindex-python/issues/48)) ([e27a249](https://github.com/googleapis/genai-toolbox-llamaindex-python/commit/e27a249afb52bd0a0aff8a0ddb5b6cc8e1c535ec))
* **deps:** Update dependency pillow to v11 ([#49](https://github.com/googleapis/genai-toolbox-llamaindex-python/issues/49)) ([a467b68](https://github.com/googleapis/genai-toolbox-llamaindex-python/commit/a467b680201e796d80d0699fe7b1de711a99be74))
* **deps:** Update python-nonmajor ([#44](https://github.com/googleapis/genai-toolbox-llamaindex-python/issues/44)) ([4c1b88d](https://github.com/googleapis/genai-toolbox-llamaindex-python/commit/4c1b88d23d1c0a0b78f6b29200fa32044152c550))
* **deps:** Update python-nonmajor ([#68](https://github.com/googleapis/genai-toolbox-llamaindex-python/issues/68)) ([7595657](https://github.com/googleapis/genai-toolbox-llamaindex-python/commit/7595657b2dd5cf7974d751649120a08ba3f7853d))

## 0.1.0 (2025-03-17)


### Features

* Add support for sync operations ([#20](https://github.com/googleapis/genai-toolbox-llamaindex-python/issues/20)) ([1fa45af](https://github.com/googleapis/genai-toolbox-llamaindex-python/commit/1fa45afed49db863bf17641fb5984bf8ceb5a4c6))
* Add support for Bound Params. ([#10](https://github.com/googleapis/genai-toolbox-llamaindex-python/issues/10)) ([1d484a8](https://github.com/googleapis/genai-toolbox-llamaindex-python/commit/1d484a8daee5567d5a32d20ea492dbc125daf332))

### Bug Fixes

* Add items to parameter schema ([#9](https://github.com/googleapis/genai-toolbox-llamaindex-python/issues/9)) ([769b7f1](https://github.com/googleapis/genai-toolbox-llamaindex-python/commit/769b7f1c86dd83c9cd5e19c8bd28890da6f6a6ae))
* Rename package to 'toolbox_llamaindex'  ([#8](https://github.com/googleapis/genai-toolbox-llamaindex-python/issues/8)) ([9b71c72](https://github.com/googleapis/genai-toolbox-llamaindex-python/commit/9b71c728a7887d783a027fc54367584e0ddd4489))
* Throw tool errors correctly. ([#35](https://github.com/googleapis/genai-toolbox-llamaindex-python/issues/35)) ([11159c6](https://github.com/googleapis/genai-toolbox-llamaindex-python/commit/11159c6ac9813d8da21888c70a8550518f64f3ce))

### Documentation

* Update README for new features ([#22](https://github.com/googleapis/genai-toolbox-llamaindex-python/issues/22)) ([f5060b9](https://github.com/googleapis/genai-toolbox-llamaindex-python/commit/f5060b9057329809073553c88ebd2e677db7b902))
* Update the README to recommend AgentWorkflow for using LlamaIndex. ([#34](https://github.com/googleapis/genai-toolbox-llamaindex-python/issues/34)) ([fe8e74f](https://github.com/googleapis/genai-toolbox-llamaindex-python/commit/fe8e74fb2c76af6598e6054914b03731c85a2741))
