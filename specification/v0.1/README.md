# v0.1 specification

採用済みアーキテクチャは [docs/architecture.md](../../docs/architecture.md) に記載。部分的な詳細契約を以下に追加する。完全な相互運用仕様・実装適合性は未完成。

## M0 — 詳細契約
- [Domain Manifest / Registry](domain/README.md): 初期読み取りプロファイル採用済み（2026-12-28 JST）。構造Schema・fixture・信頼境界・制限を定義済み。Resource/Semantics/Intentのinline payload契約と実装試験は未完了。
- 次: Resource Contract / Semantics。
- 続いてIntent/Execution Plan、Presentation/Event/Error。

[横断レビュー](../../docs/reviews/v0.1-architecture-review.md)と[最小PoC計画](https://github.com/NexGen-org/nexgen/blob/main/docs/poc/plan.md)に従う。公開モックデータ、既知ドメイン、REST、固定のA2UI互換プロファイルのみ。
