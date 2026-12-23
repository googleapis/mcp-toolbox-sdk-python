# Changelog

## [1.4.2](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-langchain-v1.4.1...toolbox-langchain-v1.4.2) (2026-12-23)


### Bug Fixes

* **deps:** remove unused Pillow test dependency ([#855](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/855)) ([d74acc4](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/d74acc41f69169ac4ff490010d646d722ed3e87f))

## [1.4.1](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-langchain-v1.4.0...toolbox-langchain-v1.4.1) (2026-12-16)


### Miscellaneous Chores

* **deps-dev:** bump black in /packages/toolbox-langchain ([#831](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/831)) ([d3aa304](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/d3aa3048fdfc8b830282fd1ba1be21e18ccbe610))
* **deps:** allow numpy 2 on Python 3.12+ and disable numpy updates for older Pythons ([#816](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/816)) ([051501a](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/051501a7a1c4c6d673f9fb989a2c9c642da6b207))
* **deps:** bump aiohttp in /packages/toolbox-langchain ([#809](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/809)) ([ea5490a](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/ea5490a61d0ec3fd38250de02e474fb68aeb4f69))
* **deps:** update dependency version ([#795](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/795)) ([c87c55c](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/c87c55ce9d553d437ab5f38fa1e395d34c68fa34))
* **deps:** update mcp toolbox server version in integration tests to v1.14.0 to v1.14.0 ([#798](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/798)) ([beee057](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/beee0576d50a170f787ea49a96b9a8eae23f5ccc))
* **deps:** update mcp toolbox server version in integration tests to v1.15.0 to v1.15.0 ([#819](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/819)) ([6df684f](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/6df684ffff3e8cae558e0a794a1a5a8126239753))
* **deps:** update mcp toolbox server version in integration tests to v1.19.0 to v1.19.0 ([#822](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/822)) ([f185e22](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/f185e225a044868af9b0e118b96219c99003a16a))
* **deps:** update Pillow to v13 on Python 3.11+ and disable Pillow updates for Python 3.10 ([#828](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/828)) ([b04a33c](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/b04a33c7bf9c18572a7cd401c94fdb3f06b5b54f))
* **toolbox-llamaindex:** release 0.9.0 ([#789](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/789)) ([c576592](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/c576592a5b78b253c520f0137f33066ea5ad6377))

## [1.4.0](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-langchain-v1.3.0...toolbox-langchain-v1.4.0) (2026-09-01)


### Features

* **langchain:** pass telemetry attributes ([#740](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/740)) ([c74c7e0](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/c74c7e0ef00632cea4a82aaf6c14926900d4d4b9))
* **langchain:** support secure parameters in langchain tools and clients ([bff0b2f](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/bff0b2ff9d5fde705a821ed650d451422151b992))


> [!NOTE]
> For additional changelogs of the underlying `toolbox-core` package, visit: https://github.com/googleapis/mcp-toolbox-sdk-python/releases/tag/toolbox-core-v1.4.0

## [1.3.0](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-langchain-v1.2.0...toolbox-langchain-v1.3.0) (2026-07-28)


### Features

* **core:** preserve query parameters in connection URLs for toolset binding ([#717](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/717)) ([e439ad5](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/e439ad5243ff1ae579492ca3ae040bc1797de81b))
* **core:** promote MCP draft protocol to official 2026-07-28 version ([#731](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/731)) ([88cc795](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/88cc7959d9c7ebc1d92dedeae90e56fb10d2a943))


## [1.2.0](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-langchain-v1.0.1...toolbox-langchain-v1.2.0) (2026-07-09)


### Features

* add support for stateless MCP 2026 draft and protocol negotiation fallback ([#699](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/699)) ([68263e1](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/68263e138e37125249584ca410f1c1bcf562602a))


## [1.0.1](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-langchain-v1.0.0...toolbox-langchain-v1.0.1) (2026-05-18)


### Documentation

* Consolidate and improve `DEVELOPER.md` and `CONTRIBUTING.md` ([#636](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/636)) ([7d08938](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/7d0893801668fc122a62da4cb9979e85db4cd598))
* migrate documentation links to mcp-toolbox.dev ([#624](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/624)) ([bfb1b02](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/bfb1b02377cf98010abbaf641eca04629a796694))
* rebrand references for repo and docsite ([#635](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/635)) ([95b484b](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/95b484bef3d1390110f129fd6eb5c0f96dde838c))

## [1.0.0](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-langchain-v0.6.0...toolbox-langchain-v1.0.0) (2026-03-25)


### Features

* **core:** add observability with OpenTelemetry ([#583](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/583)) ([d479385](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/d479385cccf31a7cb1dffcc4634ddb6fe7ef932a))


### Bug Fixes

* **core:** resolve dropped default parameter values in MCP transport parsing ([#601](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/601)) ([08c4af4](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/08c4af4217feab19fdf8cb4fb328d1bb5e10a4e3))


### Documentation

* Migrate documentation to MCP Toolbox official docsite ([#581](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/581)) ([da12899](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/da1289944d8d401c0d2b958ae47da42da729848e))

## [0.6.0](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-langchain-v0.5.10...toolbox-langchain-v0.6.0) (2026-03-05)


### ⚠ BREAKING CHANGES

* remove legacy Native Toolbox HTTP transport ([#566](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/566))

### Features

* remove legacy Native Toolbox HTTP transport ([#566](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/566)) ([6a55554](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/6a55554a1c53030fd25b6a6de44ea9603b5201a3))


## [0.5.10](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-langchain-v0.5.9...toolbox-langchain-v0.5.10) (2026-02-27)

### Bug Fixes

* **core:** Recursive schema parsing for array items with MCP transport ([#561](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/561)) ([09eb555](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/09eb5554cf265a608e55b559b185b686c88c34aa))


### Documentation

* updated gemini models in docs ([#556](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/556)) ([03dc7e6](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/03dc7e6226abe935f634c720519850af9a2a019f))

## [0.5.9](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-langchain-v0.5.8...toolbox-langchain-v0.5.9) (2026-02-16)


### Features

* Deprecate Protocol.TOOLBOX (Native HTTP Protocol) ([#547](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/547)) ([b99ec50](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/b99ec503bb5d85e6bdf84f72343d90ac00ab8d88))
* Enable package-specific client identification for MCP ([#525](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/525)) ([7ac0d3f](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/7ac0d3f167af1e47c26a3f43bdb48f3fc0a92109))


## [0.5.8](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-langchain-v0.5.7...toolbox-langchain-v0.5.8) (2026-01-28)


### Features

* **mcp:** add MCP v20251125 ([#507](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/507)) ([9c2d264](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/9c2d2649066f0034c6f66f08d3edc11193c75a3d))
  * **mcp:** keep v20250618 the default mcp protocol ([#520](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/520)) ([ec791a5](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/ec791a55a9f7ac6b9954bb805a369e4b6db06766))


### Documentation

* **mcp:** add transport protocol info ([#501](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/501)) ([2b8b39b](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/2b8b39bf8ead85b33a22eb6401287b12b68d65d9))

> [!NOTE]
> For additional changelogs of the underlying `toolbox-core` package, visit: https://github.com/googleapis/mcp-toolbox-sdk-python/releases/tag/toolbox-core-v0.5.8

## [0.5.7](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-langchain-v0.5.6...toolbox-langchain-v0.5.7) (2026-01-13)


### Features

* enable Python 3.14 support ([#494](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/494)) ([0ced95b](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/0ced95bcd7694f76e9bfc5166fbe9c0c260ca54a))


### Miscellaneous Chores

* replace pip with uv for 60% faster integration tests ([#495](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/495)) ([fbc3f54](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/fbc3f54bf1bf00c1acd9cdedc0c3cf0e8a3566c3))
* **deps:** update mcp toolbox server version in integration tests to v0.25.0 ([#492](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/492)) ([2ab131e](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/2ab131e2c77637ab18028b94d53ef9da4fad6f88))

## [0.5.6](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-langchain-v0.5.4...toolbox-langchain-v0.5.6) (2026-01-08)


### Miscellaneous Chores

* **deps:** update dependency langchain-core to v1.2.5 [security] ([#476](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/476)) ([265df73](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/265df738a4340f704d659d2464d623897ac59c1a))
* drop support for python 3.9 ([#460](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/460)) ([ad43f0c](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/ad43f0c6429112cfedd288a73795b668eba837e3))


## [0.5.4](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-langchain-v0.5.3...toolbox-langchain-v0.5.4) (2025-12-10)


### Features

* **toolbox-langchain:** add protocol toggle to langchain clients ([#452](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/452)) ([1f78e49](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/1f78e49bd2f53da9697c36681f3966b184667ddd))


## [0.5.3](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-langchain-v0.5.2...toolbox-langchain-v0.5.3) (2025-11-18)


### Miscellaneous Chores

* **deps:** Updated langchain-core version constraint to support v1 ([#417](https://github.com/googleapis/mcp-toolbox-sdk-python/pull/417))
* **deps:** Updated dependencies: `aiohttp` to v3.13.0 ([#389](https.github.com/googleapis/mcp-toolbox-sdk-python/issues/389)), `isort` to v7 ([#393](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/393)), `langchain-core` to v1 ([#401](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/401)), `pytest` to v9 ([#416](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/416)), and other non-major Python dependencies ([#378](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/378)), ([#386](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/386)), ([#387](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/387)), ([#427](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/427)).
* **ci:** Updated the toolbox server version for CI and integration tests ([#388](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/388)), ([#414](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/414)), ([#421](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/421), [#397](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/397)).
* **ci:** Updated renovate config to disable updates for pillow for py3.9 ([#400](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/400)).

## [0.5.2](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-langchain-v0.5.1...toolbox-langchain-v0.5.2) (2025-09-22)


### Miscellaneous Chores

* **deps:** update python-nonmajor ([#372](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/372)) ([d915624](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/d9156246fd35b7813c49ff4b4bc01cf26b3de9f9))

## [0.5.1](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-langchain-v0.5.0...toolbox-langchain-v0.5.1) (2025-09-17)


### Miscellaneous Chores

* **deps:** update dependency langchain-core to v0.3.75 ([#346](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/346)) ([06d41d4](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/06d41d48caa01e63bade8a583514dd15b6dfa493))
* **deps:** update dependency langchain-core to v0.3.76 ([#362](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/362)) ([580f321](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/580f3217428ee07713430ab3af2b2067c1debed5))
* **deps:** update dependency pytest-cov to v7 ([#361](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/361)) ([b473a2b](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/b473a2bb4538c27e80110a53f9bd62137767d331))
* **deps:** update python-nonmajor ([#351](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/351)) ([db16cc7](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/db16cc766654c312e0065e6581d3611d2959bb1a))
* **deps:** update python-nonmajor ([#354](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/354)) ([df8d695](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/df8d695622d5ad0b6c609c78d830680ebc5fcf10))
* **deps:** update python-nonmajor ([#367](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/367)) ([d9f9c02](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/d9f9c0245c70951435bf2e0d364c8d1e439bc6fb))
* **deps:** update python-nonmajor ([#368](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/368)) ([c3e8ff6](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/c3e8ff6fa305a2b0564c3a22c6844da13e50cd06))

## [0.5.0](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-langchain-v0.4.0...toolbox-langchain-v0.5.0) (2025-08-19)


### Features

* Add support for map parameter type ([#324](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/324)) ([6455ae3](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/6455ae3b88774e7cd79f5c348e9f44bfc5424a18))


### Documentation

* Enhance DEVELOPER.md for improved contribution guidelines ([#316](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/316)) ([1d2be43](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/1d2be4396d50d1119381149c7b1c4d1a778a0349))

## [0.4.0](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-langchain-v0.3.0...toolbox-langchain-v0.4.0) (2025-07-17)


### ⚠ BREAKING CHANGES

* fix auth_methods module ([#313](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/313))

### Features

* **toolbox-langchain:** Enable sync and async context management for ToolboxClient ([#308](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/308)) ([2378598](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/23785985ef5b891bed69843d4981a6e417b5c048))


### Bug Fixes

* fix auth_methods module ([#313](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/313)) ([6cf6d6b](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/6cf6d6ba3cd67d7c4e18e919a10c37f34971dcf1))
  

## [0.3.0](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-langchain-v0.2.1...toolbox-langchain-v0.3.0) (2025-07-02)


### Features

* **toolbox-core:** Add support for optional parameters ([#290](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/290)) ([3c8360c](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/3c8360cc09a5a75412075ff3f156f854614f7a86))


### Bug Fixes

* **deps:** update dependency mypy to v1.16.1 ([#286](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/286)) ([10e59e1](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/10e59e1b12e5a0dc58f9724a55aca8ed057c0ea2))
* **deps:** update dependency pytest to v8.4.1 ([#288](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/288)) ([4237fff](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/4237fffddf18a274fda6a23f16354a0199da9506))
* **deps:** update python-nonmajor ([#289](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/289), [#295](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/295), [#284](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/284)) ([2725fd2](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/2725fd2bc82150e1f6b4bc3df16dec9e29e4f83a), [ac2bcf5](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/ac2bcf535cddd5fa116495d38a0f1af7bd81b297), [492d35f](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/492d35f61360494e60944f8f5939cc23dabca80f))


### Documentation

* Add complete e2e working quickstart link across all quickstart sections ([#296](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/296)) ([b839bc5](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/b839bc5acd10142888739c2abaff215a32eb3e62))

## [0.2.1](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-langchain-v0.2.0...toolbox-langchain-v0.2.1) (2025-06-13)


### Features

* **toolbox-langchain:** Add client headers to Toolbox ([#264](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/264)) ([887b719](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/887b7193268bc8bd2239a6cf8ac26f3dc0a2dff1))


### Bug Fixes

* **deps:** update dependency pytest-asyncio to v1 ([#261](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/261)) ([9400621](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/94006211658fa5852e2a7e17497ec30e157cdc3e))
* **deps:** update python-nonmajor ([#257](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/257)) ([79005ad](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/79005ada9960dc593eb116289a93175032a9ee1a))
* **deps:** update python-nonmajor ([#266](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/266)) ([fecbf3d](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/fecbf3d58647aec670b2cf7bad929d4605ad2cc8))
* **deps:** update python-nonmajor ([#274](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/274)) ([35ee427](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/35ee427443311a896f98b9e8f57187f6d502e3d7))
* **deps:** update python-nonmajor ([#282](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/282)) ([a58cc11](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/a58cc113d59b2e5f08460225a4d894dda0ca3e0c))
* **toolbox-core:** Prevent `ToolboxClient` from closing externally managed client sessions ([#260](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/260)) ([7520adf](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/7520adf8f75b2d8d9d254cfa43774ba876fcd222))


### Miscellaneous Chores

* **deps:** update dependency aiohttp to v3.12.12 ([#276](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/276)) ([c69e029](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/c69e0296b8f3ef792c1d56be0bd66194d0bf5710))
* **deps:** update dependency aiohttp to v3.12.9 ([#272](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/272)) ([813d60e](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/813d60e40f036faa2bf7d1c72457ceb39c1c37d1))
* **deps:** update dependency langchain-core to v0.3.65 ([#281](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/281)) ([0a04704](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/0a04704bb341aae550bc6ee90173b64e8a0b53d5))
* **toolbox-langchain:** remove add_headers feature ([#279](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/279)) ([4c59f14](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/4c59f14c932983b44fc1f48d54c2859b417d59b0))
* Update Gemini model to a stable version ([#263](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/263)) ([3661055](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/36610558b205b72de7e40c469cdaabb5a715c4a3))
* Update tools file option in integration tests ([#277](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/277)) ([cf1d0ab](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/cf1d0ab145b067a8cc817eeacd7aa05ba3a6990f))


### Documentation

* **toolbox-langchain:** fix readme ([#267](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/267)) ([23379fb](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/23379fb37d55abc7e8e62e145d1e66c1f502668e))

## [0.2.0](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-langchain-v0.1.0...toolbox-langchain-v0.2.0) (2025-05-20)


### ⚠ BREAKING CHANGES

* **toolbox-langchain:** Base toolbox-langchain over toolbox-core ([#229](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/229))

### Features

* **toolbox-langchain:** Base toolbox-langchain over toolbox-core ([#229](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/229)) ([03d1b16](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/03d1b160db602f7aeb1c25bc77014ff440ea7504))


### Bug Fixes

* **deps:** update python-nonmajor ([#148](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/148)) ([bc894e1](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/bc894e1d14823e88a3c0f24ab05b8839a3d653e0))
* **deps:** update python-nonmajor ([#175](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/175)) ([73e5a4a](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/73e5a4ac63ee39486529952351c06179ee268c7c))
* **deps:** update python-nonmajor ([#180](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/180)) ([8d909a9](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/8d909a9e19abed4a02e30a4dfc48e06afdbb01ea))
* **deps:** update python-nonmajor ([#98](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/98)) ([f03e7ec](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/f03e7ec986eddfb1e0adc81b8be8e9140dcbd530))


### Miscellaneous Chores

* Auto-update core package dependency version ([#251](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/251)) ([1c49d2c](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/1c49d2c6e717adc8ec5f08c0d0464e343f9ce4f2))
* change port number to default toolbox port ([#135](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/135)) ([6164b09](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/6164b09d60412a0e3faf95c1b2e8df13b5ab7782))
* Define precedence for deprecated 'auth_tokens' vs. 'auth_headers' ([#237](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/237)) ([e9c428b](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/e9c428bfe48cedf67ef984ed2d1769e3b8042cc6))
* **deps:** update dependency pydantic to v2.11.3 ([#163](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/163)) ([6a78495](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/6a78495ecfe8b51992f55518ab0e7dca1bd6f849))
* **deps:** update dependency pydantic to v2.11.4 ([#200](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/200)) ([758f620](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/758f620e25427396b52d257722d7f71312421ad1))
* **deps:** update python-nonmajor ([#207](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/207)) ([83ba029](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/83ba029280089d1c0d4974e5910830048586fa49))
* **deps:** update python-nonmajor ([#250](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/250)) ([8fb9762](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/8fb976258dda5549218f9f4e75257983866790f0))
* fix supported python versions ([#191](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/191)) ([f308b5f](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/f308b5f7d7019635798000d0921cf3f549075fd8))
* fix urls in pyproject.toml ([#101](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/101)) ([6e5875e](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/6e5875eb5c3dbce9c9efb00418716577f90e4d05))
* **main:** release toolbox-langchain 0.1.1 ([#54](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/54)) ([3e4edf1](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/3e4edf12841ed880073ac0e4e905a51c4cc7c9a9))
* move to correct readme ([#198](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/198)) ([99d0ad0](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/99d0ad043071b89a937ee90bffb3f24ecc03a2e7))
* move toolbox-llamaindex package ([#192](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/192)) ([293854f](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/293854ff514c015968d205ab731dcd040a143df6))
* Pin toolbox-core version ([#248](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/248)) ([ec423ea](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/ec423eaec2adae5272997a0727238ec1ea494ca2))
* rebrand as MCP Toolbox ([#156](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/156)) ([d090a3f](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/d090a3f2af35a2e3e1e5d59b3176b026af510b7b))
* refactor layout for multiple packages ([#99](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/99)) ([ac43090](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/ac43090822fbf19a8920732e2ec3aa8b9c3130c1))
* release 0.1.0 ([#24](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/24)) ([6fff8e2](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/6fff8e2ea18bd6df9f30d7790b6076cf0b32cc75))
* rename repo ([#165](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/165)) ([70a476a](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/70a476a4fed46a905fe77101c3c1077fd6d5bd21))
* Restore add_auth_token(s) as deprecated for backward compatibility ([#236](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/236)) ([fcdfdae](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/fcdfdae29dc11e623897b6e412ecd97b9e078758))
* Update auth_token(s) as auth_token_getter(s) and add_auth_token(s) as add_auth_token_getter(s) ([#182](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/182)) ([48fd28c](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/48fd28c63421429e7bf287194769dab26ede2d10))
* update toolbox version ([#188](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/188)) ([58d8f7d](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/58d8f7d4601495faf2a33a48cc26bb0a599622ed))
* update toolbox version ([#190](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/190)) ([87e21ed](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/87e21ed07035ec96fb7b6c730585061d17d727c7))
* update toolbox version ([#226](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/226)) ([2a92def](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/2a92def08825417b32faa523a3355eba34351955))


### Documentation

* Update docstring for strict flag to make it unambiguous ([#247](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/247)) ([59f0634](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/59f063446b98965c1fa8818d8ab93d5cd5d0b2ec))

## 0.1.0 (2025-02-05)


### ⚠ BREAKING CHANGES

* Improve PyPI package name
* Migrate existing state and APIs to a tools level class
* deprecate 'add_auth_headers' in favor of 'add_auth_tokens' 

### Features

* Add support for sync operations ([9885469](https://github.com/googleapis/genai-toolbox-langchain-python/commit/9885469703d88afc7c7aed10c85e97c099d7e532))
*Add features for binding parameters to ToolboxTool class. ([4fcfc35](https://github.com/googleapis/genai-toolbox-langchain-python/commit/4fcfc3549038c52c495d452f36037817a30eed2e))
*Add Toolbox SDK for LangChain ([d4a24e6](https://github.com/googleapis/genai-toolbox-langchain-python/commit/d4a24e66139cb985d7457d9162766ce564c36656))
* Correctly parse Manifest API response as JSON ([86bcf1c](https://github.com/googleapis/genai-toolbox-langchain-python/commit/86bcf1c4db65aa5214f4db280d55cfc23edac361))
* Migrate existing state and APIs to a tools level class. ([6fe2e39](https://github.com/googleapis/genai-toolbox-langchain-python/commit/6fe2e39eb16eeeeaedea0a31fc2125b105d633b4))
* Support authentication in LangChain Toolbox SDK. ([b28bdb5](https://github.com/googleapis/genai-toolbox-langchain-python/commit/b28bdb5b12cdfe3fe6768345c00a65a65d91b81b))
* Implement OAuth support for LlamaIndex. ([dc47da9](https://github.com/googleapis/genai-toolbox-langchain-python/commit/dc47da9282af876939f60d6b24e5a9cf3bf75dfd))
* Make ClientSession optional when initializing ToolboxClient ([956591d](https://github.com/googleapis/genai-toolbox-langchain-python/commit/956591d1da69495df3f602fd9e5fd967bd7ea5ca))


### Bug Fixes

* Deprecate 'add_auth_headers' in favor of 'add_auth_tokens' ([c5c699c](https://github.com/googleapis/genai-toolbox-langchain-python/commit/c5c699cc29bcc0708a31bff90e8cec489982fe2a))
