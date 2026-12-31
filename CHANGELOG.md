# Changelog

## [0.4.0](https://github.com/mertkayacs/jevoss/compare/v0.3.0...v0.4.0) (2026-12-31)


### Features

* **cli:** make bootstrap samples and seed configurable for compare ([#76](https://github.com/mertkayacs/jevoss/issues/76)) ([9f51c9e](https://github.com/mertkayacs/jevoss/commit/9f51c9e4cae9baac906ec24dd1375992baa851f9))
* **eval:** add --decisions-out to save decisions for compare ([#82](https://github.com/mertkayacs/jevoss/issues/82)) ([bcb0d67](https://github.com/mertkayacs/jevoss/commit/bcb0d678adebee215bdbd9d4b079eb0b708edd81))
* **eval:** add type and language breakdown tables ([#84](https://github.com/mertkayacs/jevoss/issues/84)) ([a14e818](https://github.com/mertkayacs/jevoss/commit/a14e81820440a6dad654c3b20e62e09f82793b8b))
* **probes:** add options for the size of each probe ([#83](https://github.com/mertkayacs/jevoss/issues/83)) ([5058f54](https://github.com/mertkayacs/jevoss/commit/5058f543ec2d2851e5e69dd17d56eaaa28c6eee0))


### Bug Fixes

* **cli:** reject invalid worker counts before running commands ([#86](https://github.com/mertkayacs/jevoss/issues/86)) ([b8cc3ab](https://github.com/mertkayacs/jevoss/commit/b8cc3ab76358cb17fc496fdeb13e888c43ea8f93))
* **cli:** reject negative suite limits before loading data ([#85](https://github.com/mertkayacs/jevoss/issues/85)) ([3d6e624](https://github.com/mertkayacs/jevoss/commit/3d6e6248c37cb20f3661a39214efb5d0ab77eaa4))
* **compare:** reject incompatible paired decisions ([#93](https://github.com/mertkayacs/jevoss/issues/93)) ([28dfadf](https://github.com/mertkayacs/jevoss/commit/28dfadfc27c64606aca812329ac866a1dce93f18)), closes [#87](https://github.com/mertkayacs/jevoss/issues/87)
* **probes:** keep structured mapping states intact in injection probe ([#91](https://github.com/mertkayacs/jevoss/issues/91)) ([4b239cb](https://github.com/mertkayacs/jevoss/commit/4b239cb5be209bc6933746646b91876709e82f1b)), closes [#88](https://github.com/mertkayacs/jevoss/issues/88)
* **probes:** send abstain in determinism requests for unknown targets ([#80](https://github.com/mertkayacs/jevoss/issues/80)) ([0c2e004](https://github.com/mertkayacs/jevoss/commit/0c2e004dec97b66e5d65dac23e5b62549b221752))


### Documentation

* describe the global options and where they go ([#94](https://github.com/mertkayacs/jevoss/issues/94)) ([e0b7a7e](https://github.com/mertkayacs/jevoss/commit/e0b7a7e6187bd65e2880c654ac58c97701a35834)), closes [#89](https://github.com/mertkayacs/jevoss/issues/89)

## [0.3.0](https://github.com/mertkayacs/jevoss/compare/v0.2.1...v0.3.0) (2026-12-26)


### Features

* **cli:** add --responses-out JSONL export to eval ([#57](https://github.com/mertkayacs/jevoss/issues/57)) ([e25b63c](https://github.com/mertkayacs/jevoss/commit/e25b63c59c99f8194490bca9da6d9aa5060b6f1a))
* **cli:** configure calibration group size and coverage levels ([#38](https://github.com/mertkayacs/jevoss/issues/38)) ([806d851](https://github.com/mertkayacs/jevoss/commit/806d851234776d3864376aa2234a3e5b905f167c))


### Bug Fixes

* **cli:** add a global --timeout option for HTTP attempts ([#75](https://github.com/mertkayacs/jevoss/issues/75)) ([3c7a06b](https://github.com/mertkayacs/jevoss/commit/3c7a06b0e5ad91e3e7de8b7aedfa5aeca1c9fbac))
* **cli:** forward --limit to every built-in suite loader that accepts it ([#46](https://github.com/mertkayacs/jevoss/issues/46)) ([#50](https://github.com/mertkayacs/jevoss/issues/50)) ([e8bb392](https://github.com/mertkayacs/jevoss/commit/e8bb3921a694d233ca17aa1bec6e4ed721c40060))
* **cli:** honor worker count in Noul and determinism probes ([#51](https://github.com/mertkayacs/jevoss/issues/51)) ([8d36d95](https://github.com/mertkayacs/jevoss/commit/8d36d950c1d444511c47ea7a3f85cd900fc49dd4))
* **cli:** read ask request files as UTF-8 ([#72](https://github.com/mertkayacs/jevoss/issues/72)) ([8e1c0e1](https://github.com/mertkayacs/jevoss/commit/8e1c0e12a871ded1bc9baf942b8903bd23bf27a2))
* **cli:** show full option keys in ask output ([#66](https://github.com/mertkayacs/jevoss/issues/66)) ([f084a5b](https://github.com/mertkayacs/jevoss/commit/f084a5b0f90118b3f6e5ceb617de58db9ff42536))
* **metrics:** group equal confidence at risk thresholds ([#71](https://github.com/mertkayacs/jevoss/issues/71)) ([21d8fba](https://github.com/mertkayacs/jevoss/commit/21d8fba6f2515dc9a8efd926d0596e3a920e0094))
* **probes:** avoid identity option-order shuffles ([#58](https://github.com/mertkayacs/jevoss/issues/58)) ([bbc4031](https://github.com/mertkayacs/jevoss/commit/bbc40316efe1fe5bb8bb11b8af80a52e61e12642))
* **probes:** count only probability changes in the determinism probe ([#65](https://github.com/mertkayacs/jevoss/issues/65)) ([3d68666](https://github.com/mertkayacs/jevoss/commit/3d68666a33e7b51b3666348ebfc885c0cdc1a620))
* **probes:** name each injected choice target by field ([#67](https://github.com/mertkayacs/jevoss/issues/67)) ([adb140c](https://github.com/mertkayacs/jevoss/commit/adb140c3e12eef065d18505dbf400062184c052f))
* **probes:** skip distractor sampling without another record ([#44](https://github.com/mertkayacs/jevoss/issues/44)) ([bb5dd58](https://github.com/mertkayacs/jevoss/commit/bb5dd58af7e2cc11cd0e93b981b4f7bbefbc52dc))
* **report:** show failed request count in eval terminal table ([#48](https://github.com/mertkayacs/jevoss/issues/48)) ([#59](https://github.com/mertkayacs/jevoss/issues/59)) ([ba9eb6a](https://github.com/mertkayacs/jevoss/commit/ba9eb6a27aad1ab59560c12f8b23a21950f31b50))


### Documentation

* add compare command to overview ([#45](https://github.com/mertkayacs/jevoss/issues/45)) ([2a91bf9](https://github.com/mertkayacs/jevoss/commit/2a91bf9928ce251350e015ae72c828c9507413e3))
* add JevMade badge ([049488c](https://github.com/mertkayacs/jevoss/commit/049488c413386b9642f9e3c11f016e8212fe24af))
* **contributing:** welcome big pull requests ([a8308e0](https://github.com/mertkayacs/jevoss/commit/a8308e02665fbb8c91139c6a62870e03ce5f2b38))
* document the 20-item determinism probe cap ([#70](https://github.com/mertkayacs/jevoss/issues/70)) ([#74](https://github.com/mertkayacs/jevoss/issues/74)) ([c6ddd33](https://github.com/mertkayacs/jevoss/commit/c6ddd3380e3eb8711894b0cae60642f1e90afa60))
* **recipes:** cover the five remaining example requests ([#60](https://github.com/mertkayacs/jevoss/issues/60)) ([712a083](https://github.com/mertkayacs/jevoss/commit/712a083152835ae6341c40b179cf4c5d25ee8f88))
* **site:** add structured data, social cards and page dates ([475c2f5](https://github.com/mertkayacs/jevoss/commit/475c2f5088b05ff90d64d47e14a5a4fea3db25e9))

## [0.2.1](https://github.com/mertkayacs/jevoss/compare/v0.2.0...v0.2.1) (2026-12-16)


### Documentation

* **readme:** add a live downloads badge from the reach-totals feed ([#28](https://github.com/mertkayacs/jevoss/issues/28)) ([1ca9aa2](https://github.com/mertkayacs/jevoss/commit/1ca9aa27afb60cea246698869b2af7917c65cfac))
* **readme:** add sponsorship section ([1d41c26](https://github.com/mertkayacs/jevoss/commit/1d41c2613e1d4ed824cf3c5283a887ffb71ef05e))
* **readme:** break downloads down by platform ([#29](https://github.com/mertkayacs/jevoss/issues/29)) ([49ab7ec](https://github.com/mertkayacs/jevoss/commit/49ab7ec03c24c356857102cff216fbc1548ba1ae))
* **readme:** describe the lab as an international lab based in Türkiye ([b06f771](https://github.com/mertkayacs/jevoss/commit/b06f771c1678f29eb62c6c740cf39608be646355))
* **readme:** keep the downloads total next to the stars badge ([#30](https://github.com/mertkayacs/jevoss/issues/30)) ([5d5a87e](https://github.com/mertkayacs/jevoss/commit/5d5a87e6f148ccbce23a90c76a91d6f50baf6a81))
* **readme:** say the lab is based in Türkiye ([89b32f6](https://github.com/mertkayacs/jevoss/commit/89b32f643802c488b368d47d01bff6c4fef98f60))
* **readme:** shorten sponsorship note ([736b88c](https://github.com/mertkayacs/jevoss/commit/736b88c3670d8fed87023209120332c603e3127d))
* **site:** open links that leave the documentation in a new tab ([#25](https://github.com/mertkayacs/jevoss/issues/25)) ([977e59c](https://github.com/mertkayacs/jevoss/commit/977e59c6a74d52cb8674dae7acd69efad5d738d3))

## [0.2.0](https://github.com/mertkayacs/jevoss/compare/v0.1.0...v0.2.0) (2026-12-13)


### Features

* **cli:** add an --out option to probe ([#23](https://github.com/mertkayacs/jevoss/issues/23)) ([5639c9c](https://github.com/mertkayacs/jevoss/commit/5639c9ca5d59bd010c6c32b49c066797f6825e7e)), closes [#22](https://github.com/mertkayacs/jevoss/issues/22)


### Bug Fixes

* **cli:** reject unknown probe names at parse time ([#13](https://github.com/mertkayacs/jevoss/issues/13)) ([b9759b9](https://github.com/mertkayacs/jevoss/commit/b9759b92c8cc504d10b1d967fc3ce5caa8d11dcf))
* **cli:** reject unknown suite names ([#18](https://github.com/mertkayacs/jevoss/issues/18)) ([542a5ea](https://github.com/mertkayacs/jevoss/commit/542a5ea2e62b04c4b65c6fa343426bafc811c5ae))
* **compare:** explain clearly when two compare files share no decisions ([#19](https://github.com/mertkayacs/jevoss/issues/19)) ([52b8a97](https://github.com/mertkayacs/jevoss/commit/52b8a97318dfa6559df4cc27ccd839f6450b332c))


### Documentation

* add contributor guide and issue forms ([776bc49](https://github.com/mertkayacs/jevoss/commit/776bc49b610a1617aaf9e07a63a21f2393b0dc47))
* add the Google Search Console verification file ([23fd240](https://github.com/mertkayacs/jevoss/commit/23fd240ee084edcf1d9609008506d9528b41385f))
* **brand:** add the logo kit ([e72fbe5](https://github.com/mertkayacs/jevoss/commit/e72fbe56030e3a4fe5cba1ea1b121b99c7689941))
* **brand:** use the new JevOss logo kit ([e95ec25](https://github.com/mertkayacs/jevoss/commit/e95ec2504c36dc4202fbf6d377096fe579ad3895))
* **contributing:** explain how to claim an issue ([#20](https://github.com/mertkayacs/jevoss/issues/20)) ([6ede9c5](https://github.com/mertkayacs/jevoss/commit/6ede9c5be2a25725f87cf3e6291a7b8f00c89470))
* plainer README for first-time visitors ([8abfd24](https://github.com/mertkayacs/jevoss/commit/8abfd24c4562ab2501f041af8663226dbf6149ed))
* **readme:** add CI badge, good first issue pointer and cross-links ([cfd1eee](https://github.com/mertkayacs/jevoss/commit/cfd1eee64777daf7959fff7264439107525ce991))
* **readme:** add open source banner ([d1bf23c](https://github.com/mertkayacs/jevoss/commit/d1bf23cb12f200ce55aa235dda21914645991068))
* **readme:** bring back the probe chart and the Emberwick still, add the Eschatia Labs mark ([bb5654b](https://github.com/mertkayacs/jevoss/commit/bb5654b82706b3e08bbe88850655f2b08014b9c4))
* **readme:** plain wording, restore details ([5f62aa1](https://github.com/mertkayacs/jevoss/commit/5f62aa1bb416deb67dc77f46adb3f476c2a996c4))
* **readme:** rebuild the readme in the new format ([065f708](https://github.com/mertkayacs/jevoss/commit/065f7082709dea301d78ef16cf18bcacc65971ed))
* **readme:** sharpen description, add faq and citation ([ef074ac](https://github.com/mertkayacs/jevoss/commit/ef074ac3055ecfd420d5e86aba58df6824ddd4fc))
* **readme:** show contributor avatars under the intro ([04e294c](https://github.com/mertkayacs/jevoss/commit/04e294c5ea5c643e5f56a2c5f492533d5578b24c))
* **readme:** show the lab mark in its dark-ground version on dark themes ([ba89de6](https://github.com/mertkayacs/jevoss/commit/ba89de6aa8bf437adc5f8605963d1d4d6de9e814))
* **readme:** use sharp media ([4d2920b](https://github.com/mertkayacs/jevoss/commit/4d2920b906147bd5c552662df89e65356c493ae0))
* **security:** add a security policy ([440c4b3](https://github.com/mertkayacs/jevoss/commit/440c4b33d19e84bd10f618283cb4fae7bd13b98c))
* **site:** add page social metadata ([0c1e91e](https://github.com/mertkayacs/jevoss/commit/0c1e91e0d1894e27ec82c225b9e3cd2a1ace1a22))
* **site:** exclude non-documentation pages ([615f7be](https://github.com/mertkayacs/jevoss/commit/615f7be1088dfee5182bde21cee0958221f2925d))
* **site:** link Eschatia Labs from overview ([7942a8b](https://github.com/mertkayacs/jevoss/commit/7942a8baa3d2c64d64b9b19834530ebcd39ed7b7))
* **site:** set image dimensions ([0948022](https://github.com/mertkayacs/jevoss/commit/09480228e33bbb8a450b889beb181fed31058e86))
