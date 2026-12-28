# NexGen Specification

Intent-Driven Web Architecture — Webはページではなく、ユーザーの意図によって駆動されるべきである。

このリポジトリはNexGenの仕様の正本です。v0.1.0の27件の設計判断は採用済みですが、M0のDomain Manifest / RegistryおよびResource Contract / Semantics、Intent Contract / Intent Resolver、Execution Plan / Validation、Presentation IR / Presentation Generator、Event / Error Profile・State Synchronization初期契約を採用済みです。M0の主要契約は採用済み。横断レビューのP0改善を反映済み（M0契約設計ベースライン）。独立レビューのP0是正・再検証によりM0詳細契約設計は完了。M1実装適合性およびP1受入条件は未完了です。

- [Architecture v0.1](docs/architecture.md)
- [Philosophy](docs/philosophy.md)
- [ADR一覧](docs/adr/README.md)
- [Architecture review / 改善事項](docs/reviews/v0.1-architecture-review.md)
- [M0横断レビュー・対応](docs/reviews/v0.1-m0-contract-review-2026-12-28.md)
- [M0完了判定](docs/reviews/v0.1-m0-completion-2026-12-28.md)
- [Roadmap](docs/roadmap.md)
- [最小PoC計画](https://github.com/NexGen-org/nexgen/blob/main/docs/poc/plan.md)
- [詳細仕様](specification/v0.1/README.md)
- [リファレンス実装](https://github.com/NexGen-org/nexgen)

変更はADRで記録し、既存決定を変更する場合は後続ADRで置き換え関係を明記する。
