# Changelog

## [1.4.2](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-adk-v1.4.1...toolbox-adk-v1.4.2) (2026-12-31)


### Miscellaneous Chores

* **deps:** update dependency google-adk to v2.5.0 [security] ([#865](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/865)) ([36d4c71](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/36d4c71429fc72a681cfbb5aebd4cc31beffea07))

## [1.4.1](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-adk-v1.4.0...toolbox-adk-v1.4.1) (2026-12-16)


### Bug Fixes

* **adk:** bind auth token getters per invocation and stop access token fallback ([#833](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/833)) ([df15fe4](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/df15fe45d57a3b461c30b9262e88f26f9b5c0927))


### Miscellaneous Chores

* **deps:** allow numpy 2 on Python 3.12+ and disable numpy updates for older Pythons ([#816](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/816)) ([051501a](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/051501a7a1c4c6d673f9fb989a2c9c642da6b207))
* **deps:** update dependency black to v26.10.1 [security] ([#843](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/843)) ([7785981](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/7785981f3bb7629e14b6141b0d3a6215f2417c8d))
* **deps:** update google-adk to v2 and add missing ADK test dependencies ([#829](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/829)) ([04bcf7b](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/04bcf7b79d2004aef38775b2952655fec591aa4a))
* **deps:** update mcp toolbox server version in integration tests to v1.14.0 to v1.14.0 ([#798](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/798)) ([beee057](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/beee0576d50a170f787ea49a96b9a8eae23f5ccc))
* **deps:** update mcp toolbox server version in integration tests to v1.15.0 to v1.15.0 ([#819](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/819)) ([6df684f](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/6df684ffff3e8cae558e0a794a1a5a8126239753))
* **deps:** update mcp toolbox server version in integration tests to v1.19.0 to v1.19.0 ([#822](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/822)) ([f185e22](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/f185e225a044868af9b0e118b96219c99003a16a))
* **toolbox-llamaindex:** release 0.9.0 ([#789](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/789)) ([c576592](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/c576592a5b78b253c520f0137f33066ea5ad6377))

## [1.4.0](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-adk-v1.3.1...toolbox-adk-v1.4.0) (2026-09-01)


### Features

* **adk:** support secure parameters in ADK tools and toolset ([50fa8d5](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/50fa8d573589696b2831af900f17b496e50b8d4e))

> [!NOTE]
> For additional changelogs of the underlying `toolbox-core` package, visit: https://github.com/googleapis/mcp-toolbox-sdk-python/releases/tag/toolbox-core-v1.4.0


## [1.3.1](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-adk-v1.3.0...toolbox-adk-v1.3.1) (2026-07-29)


### Bug Fixes

* **adk:** update toolbox-core dependency to v1.3.0 ([#754](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/754)) ([69d30bf](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/69d30bf624809fa49bb0eb23c34125b6839fa07c))

## [1.3.0](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-adk-v1.2.0...toolbox-adk-v1.3.0) (2026-07-28)


### Features

* **adk:** pass telemetry attributes through toolbox-adk ([#720](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/720)) ([6e29ef9](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/6e29ef93ec7f54294248f953a088c5eaa421d5b6))
* **core:** preserve query parameters in connection URLs for toolset binding ([#717](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/717)) ([e439ad5](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/e439ad5243ff1ae579492ca3ae040bc1797de81b))
* **core:** promote MCP draft protocol to official 2026-07-28 version ([#731](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/731)) ([88cc795](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/88cc7959d9c7ebc1d92dedeae90e56fb10d2a943))


## [1.2.0](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-adk-v1.0.1...toolbox-adk-v1.2.0) (2026-07-09)


### Features

* add support for stateless MCP 2026 draft and protocol negotiation fallback ([#699](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/699)) ([68263e1](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/68263e138e37125249584ca410f1c1bcf562602a))


## [1.0.1](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-adk-v1.0.0...toolbox-adk-v1.0.1) (2026-05-18)


### Documentation

* migrate documentation links to mcp-toolbox.dev ([#624](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/624)) ([bfb1b02](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/bfb1b02377cf98010abbaf641eca04629a796694))
* rebrand references for repo and docsite ([#635](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/635)) ([95b484b](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/95b484bef3d1390110f129fd6eb5c0f96dde838c))
* update gemini model ([#641](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/641)) ([7cbe0d7](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/7cbe0d7508f2dc01e3a6e5940f2a1ab9eca3ec5d))

## [1.0.0](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-adk-v0.7.0...toolbox-adk-v1.0.0) (2026-03-25)


### Features

* **adk:** Enable support for ADK 2.0 ([#584](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/584)) ([7effeb5](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/7effeb518e88329b32fa32bbacc08bf9e6de5de4))
* **adk:** Support `ToolContext` for `auth_token_getters` in `toolbox-adk` ([#579](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/579)) ([05e5f2c](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/05e5f2cba0a123c14594508eeee6bd228274b138))
* **core:** add observability with OpenTelemetry ([#583](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/583)) ([d479385](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/d479385cccf31a7cb1dffcc4634ddb6fe7ef932a))


### Bug Fixes

* **adk:** Preserve complex schema types (arrays/objects) in `FunctionDeclaration` mapping ([#594](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/594)) ([c91e7d5](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/c91e7d50383c10f4c4e9ee682c6da3912b574612))
* **adk:** remove id_token monkey patch following upstream ADK fix ([#602](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/602)) ([d9cd9aa](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/d9cd9aa5a0fd80349be78e9b6a5242af469e463a))


### Documentation

* Documentation migrated to MCP Toolbox official docsite. ([#581](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/581)) ([da12899](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/da1289944d8d401c0d2b958ae47da42da729848e))

## [0.7.0](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-adk-v0.6.1...toolbox-adk-v0.7.0) (2026-03-05)


### ⚠ BREAKING CHANGES

* remove legacy Native Toolbox HTTP transport ([#566](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/566))

### Features

* remove legacy Native Toolbox HTTP transport ([#566](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/566)) ([6a55554](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/6a55554a1c53030fd25b6a6de44ea9603b5201a3))


## [0.6.1](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-adk-v0.6.0...toolbox-adk-v0.6.1) (2026-02-27)


### Bug Fixes

* **core:** Recursive schema parsing for array items with MCP transport ([#561](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/561)) ([09eb555](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/09eb5554cf265a608e55b559b185b686c88c34aa))

## [0.6.0](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-adk-v0.5.8...toolbox-adk-v0.6.0) (2026-02-16)


### ⚠ BREAKING CHANGES

* **adk:** remove pre/post processing functionality ([#539](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/539))

### Features

* **adk:** remove pre/post processing functionality ([#539](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/539)) ([36953cf](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/36953cff75ce2e11c8f69f4ad9139eec8ef2fc44))
* Deprecate Protocol.TOOLBOX (Native HTTP Protocol) ([#547](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/547)) ([b99ec50](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/b99ec503bb5d85e6bdf84f72343d90ac00ab8d88))
* Enable package-specific client identification for MCP ([#525](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/525)) ([7ac0d3f](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/7ac0d3f167af1e47c26a3f43bdb48f3fc0a92109))


### Bug Fixes

* **adk:** Add float type parsing and required field None handling ([#549](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/549)) ([4302b80](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/4302b804bc5ea9faa25c58badb0197b2b2153d43))
* **adk:** implement `_get_declaration` to natively support ADK schema builder ([#534](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/534)) ([4f11229](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/4f112293becf3dc7c0e2f44cb7754a1eb8e45def))
* **adk:** resolve OAuth persistence, ID token extraction, and auth flow crashes ([#535](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/535)) ([663a4e1](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/663a4e144b039207ef66b512d6287f9e520435de))


### Miscellaneous Chores

* decouple toolbox-core dependency versioning ([#550](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/550)) ([b8163fe](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/b8163feab0d35aa915213e640200da07c101127a))
* **deps:** update mcp toolbox server version in integration tests to v0.27.0 to v0.27.0 ([#545](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/545)) ([851c7b5](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/851c7b542a18cd634b943d47b5b5331ac19dcd5b))
* Fix issue with release PR presubmits not picking latest changes from orch packages ([#548](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/548)) ([8b0db22](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/8b0db22d55453c963ba726b639922085ef77db20))
* optimize CI dependency resolution to prevent PyPI version conflicts ([#546](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/546)) ([7c4a608](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/7c4a608734042e0d501bbe351ad0c0e295cfe909))


### Documentation

* Update README with simplified ADK import paths and modernized type hints in code examples ([#537](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/537)) ([8e7ea07](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/8e7ea0745de565729d6bfcb5708b7a8473a54f9e))

## [0.5.8](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-adk-v0.5.7...toolbox-adk-v0.5.8) (2026-01-29)

### Features

* **mcp:** add MCP v20251125 ([#507](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/507)) ([9c2d264](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/9c2d2649066f0034c6f66f08d3edc11193c75a3d))
  * **mcp:** keep v20250618 the default mcp protocol ([#520](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/520)) ([ec791a5](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/ec791a55a9f7ac6b9954bb805a369e4b6db06766))

### Documentation

* **adk:** add transport protocols section ([#521](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/521)) ([2158f0e](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/2158f0e2b504d7d5ce5e6dd043c08e4956cdd02d))

> [!NOTE]
> For additional changelogs of the underlying `toolbox-core` package, visit: https://github.com/googleapis/mcp-toolbox-sdk-python/releases/tag/toolbox-core-v0.5.8


## [0.5.7](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-adk-v0.5.6...toolbox-adk-v0.5.7) (2026-01-13)


### Features

* enable Python 3.14 support ([#494](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/494)) ([0ced95b](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/0ced95bcd7694f76e9bfc5166fbe9c0c260ca54a))


### Miscellaneous Chores

* replace pip with uv for 60% faster integration tests ([#495](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/495)) ([fbc3f54](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/fbc3f54bf1bf00c1acd9cdedc0c3cf0e8a3566c3))


## [0.5.6](https://github.com/googleapis/mcp-toolbox-sdk-python/compare/toolbox-adk-v0.0.1...toolbox-adk-v0.5.6) (2026-01-08)


### Features

* **toolbox-adk:** Implement tool wrapper & auth getters ([#457](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/457)) ([b08f511](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/b08f5117f59d77256584078ad0d6831bc1ae0bd4))
* **toolbox-adk:** Develop the internal ToolboxClient wrapper ([#456](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/456)) ([4d18953](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/4d18953f58c4497d51b67e711ad652b65c3c64cd))
* **toolbox-adk:** Implement core data classes ([#455](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/455)) ([3d02ea1](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/3d02ea182255cb7e14e5935ebd0000f34fc70e26))
* **toolbox-adk:** Package scaffolding & setup ([#454](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/454)) ([fb5dfb5](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/fb5dfb5d7b129f197bee9aa6f280ff73b3dd30fa))
* **toolbox-adk:** Add ADK credential factories & simplify Toolset init ([#473](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/473)) ([30b21ab](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/30b21ab2d4771e8fdd83755d9140bab8c25c9b75))
* **toolbox-adk:** Add ADK credential factory methods ([#463](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/463)) ([e8092c4](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/e8092c42f546696b2411c89bd19ff30a2299c16a))


### Documentation

* **toolbox-adk:** Polish `README` with comprehensive examples ([#464](https://github.com/googleapis/mcp-toolbox-sdk-python/issues/464)) ([a52591c](https://github.com/googleapis/mcp-toolbox-sdk-python/commit/a52591c9ede7dfa671473e27d5b5adef604f0db5))
