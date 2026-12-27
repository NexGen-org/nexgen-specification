# v0.1 specification

採用済みアーキテクチャは [docs/architecture.md](../../docs/architecture.md) に記載。Domain、Resource、Intent、Execution Plan、Presentation、Action、Securityの詳細ワイヤ仕様は今後ここに追加する。現時点では正式な相互運用仕様を提供しない。

## 詳細設計の順序
[横断レビュー](../../docs/reviews/v0.1-architecture-review.md)と[最小PoC計画](https://github.com/NexGen-org/nexgen/blob/main/docs/poc/plan.md)に従い、Domain Manifest/RegistryとResource契約、Intent/Execution Plan、Presentation/Event/Errorの順で最小契約を設計する。読み取りPoCでは公開モックデータのみ、既知ドメイン、REST、固定されたA2UI互換プロファイルを対象とする。正式なスキーマと適合性試験は未定義。
