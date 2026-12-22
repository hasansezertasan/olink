# Changelog

## [0.4.1](https://github.com/hasansezertasan/olink/compare/v0.4.0...v0.4.1) (2026-12-22)


### 🧪 Tests

* isolate TUI tests from the developer's pinned targets ([#313](https://github.com/hasansezertasan/olink/issues/313)) ([b4906ad](https://github.com/hasansezertasan/olink/commit/b4906ad28ece66163767964fb55250b09f5fd941))

## [0.4.0](https://github.com/hasansezertasan/olink/compare/v0.3.0...v0.4.0) (2026-10-18)


### 🚀 Features

* ship a yazi plugin from olink.yazi/ ([#296](https://github.com/hasansezertasan/olink/issues/296)) ([46f0247](https://github.com/hasansezertasan/olink/commit/46f0247b5784e88caf15b0b08d1e0313e5ff2f3b))


### 📝 Documentation

* add yazi wrapper plugin sketch ([#293](https://github.com/hasansezertasan/olink/issues/293)) ([d5f79d0](https://github.com/hasansezertasan/olink/commit/d5f79d0dc8b2c2248b6e7e2d6c3ff1530cf55117))

## [0.3.0](https://github.com/hasansezertasan/olink/compare/v0.2.0...v0.3.0) (2026-10-08)


### ⚠ BREAKING CHANGES

* turn CLI flags into subcommands and add --json output ([#281](https://github.com/hasansezertasan/olink/issues/281))

### 🚀 Features

* turn CLI flags into subcommands and add --json output ([#281](https://github.com/hasansezertasan/olink/issues/281)) ([f5e016c](https://github.com/hasansezertasan/olink/commit/f5e016cdea3ac8fd39016f19ffdace1d055b31f6))


### 🐛 Bug Fixes

* **ci:** unblock failing Renovate PRs ([#255](https://github.com/hasansezertasan/olink/issues/255)) ([2465140](https://github.com/hasansezertasan/olink/commit/2465140087f96397fa825a154009e12b798a3077))
* **deps:** update dependency typer to v0.27.2 ([#179](https://github.com/hasansezertasan/olink/issues/179)) ([fc75ed9](https://github.com/hasansezertasan/olink/commit/fc75ed900a36f1624b9c9682bd471b29a441db01))
* **renovate:** resolve copier template git-tags lookup failure ([#114](https://github.com/hasansezertasan/olink/issues/114)) ([6ced01e](https://github.com/hasansezertasan/olink/commit/6ced01e7ca35f595ce791af57c91dd27be55c7fb))

## [0.2.0](https://github.com/hasansezertasan/olink/compare/v0.1.0...v0.2.0) (2026-08-04)


### 🚀 Features

* **tui:** pin frequently-used targets ([#70](https://github.com/hasansezertasan/olink/issues/70)) ([ce1e616](https://github.com/hasansezertasan/olink/commit/ce1e6168306a428fc7c4a59f6b7815ae42a3f129))


### 🐛 Bug Fixes

* **deps:** update dependency typer to v0.26.8 ([#26](https://github.com/hasansezertasan/olink/issues/26)) ([fc8bafa](https://github.com/hasansezertasan/olink/commit/fc8bafa2a54ee1835582cf85b396877d6eea4f87))
* **deps:** update dependency typer to v0.27.0 ([#42](https://github.com/hasansezertasan/olink/issues/42)) ([4ae9420](https://github.com/hasansezertasan/olink/commit/4ae9420f336665f6615d78b276a09bca84f61d7c))
* **deps:** update dependency typer to v0.27.1 ([#72](https://github.com/hasansezertasan/olink/issues/72)) ([7e374ca](https://github.com/hasansezertasan/olink/commit/7e374ca7d892efe289a0c53a9de95a9fdbc94b3b))
* **taplo:** pass relocated config to poe tasks and restore lint schema catalogs ([#36](https://github.com/hasansezertasan/olink/issues/36)) ([c92863a](https://github.com/hasansezertasan/olink/commit/c92863a6c1a0d18f42e673e6e2b9c9789dfac456))


### 📝 Documentation

* **readme:** adopt copier-pyproject badges and section idioms ([#81](https://github.com/hasansezertasan/olink/issues/81)) ([6b9eb09](https://github.com/hasansezertasan/olink/commit/6b9eb094e0f7a8f4670412a68ba70cc3ce75f604))


### 🛠 Build

* **deps:** convert hook config to native prek.toml ([#39](https://github.com/hasansezertasan/olink/issues/39)) ([4c3883a](https://github.com/hasansezertasan/olink/commit/4c3883adadd92b9a8adb655b6c467d13876732ef))
* **deps:** migrate from pre-commit to prek ([#38](https://github.com/hasansezertasan/olink/issues/38)) ([043ebd2](https://github.com/hasansezertasan/olink/commit/043ebd2fbe5db9762bd565a2a3cc61bf046ae929))

## 0.1.0 (2026-06-20)

### Features

* add gitea/forgejo, insteadOf rewrites, harden extractors ([#8](https://github.com/hasansezertasan/olink/issues/8)) ([9ae107a](https://github.com/hasansezertasan/olink/commit/9ae107a26877f7eb0119b7882dbb657c5bcc8218))
* add vim J/K navigation and / search to TUI ([#4](https://github.com/hasansezertasan/olink/issues/4)) ([d2f312b](https://github.com/hasansezertasan/olink/commit/d2f312b30c4824e6af968f71d2ba4694b77b026d))
* initial implementation of olink CLI ([#1](https://github.com/hasansezertasan/olink/issues/1)) ([93e80d2](https://github.com/hasansezertasan/olink/commit/93e80d2fd36a655ff26c2a8d504ef47477a4a58d))
* pre-PyPI release hardening ([#10](https://github.com/hasansezertasan/olink/issues/10)) ([7914bab](https://github.com/hasansezertasan/olink/commit/7914baba12dd28bbfd69a991e13a5f592fef9e8c))
* **targets:** add docsrs and pkg-go targets ([#5](https://github.com/hasansezertasan/olink/issues/5)) ([33e9aba](https://github.com/hasansezertasan/olink/commit/33e9aba03c825b9aa3c581d08e73e7ae0fbf4694))
* **targets:** add expanded target set (go-docs, jsdelivr, unpkg, skypack, socket, open-vsx, maven, hackage, cpan, rubygems-stats) ([#6](https://github.com/hasansezertasan/olink/issues/6)) ([1629ae4](https://github.com/hasansezertasan/olink/commit/1629ae47c9b27bf72184cd16bf1ab81b9d9b6c9b))

### Bug Fixes

* **deps:** update dependency typer to v0.26.7 ([#16](https://github.com/hasansezertasan/olink/issues/16)) ([7fe9485](https://github.com/hasansezertasan/olink/commit/7fe94854144638be022b4c92aeabd102cc9c45da))
* handle duplicate keys in .git/config parsing ([#7](https://github.com/hasansezertasan/olink/issues/7)) ([221a10c](https://github.com/hasansezertasan/olink/commit/221a10c6e90b06f24d10497a2f1e57ecf951e803))
