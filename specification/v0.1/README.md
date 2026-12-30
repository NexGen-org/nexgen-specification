# v0.1 specification

採用済みアーキテクチャは [docs/architecture.md](../../docs/architecture.md) に記載。部分的な詳細契約を以下に追加する。完全な相互運用仕様・実装適合性は未完成。

## M0 — 詳細契約
- [Domain Manifest / Registry](domain/README.md): 初期読み取りプロファイル採用済み（2026-12-28 JST）。構造Schema・fixture・信頼境界・制限を定義済み。Intentのinline payloadも詳細化済み。実装試験は未完了。
- [Resource Contract / Semantics](resource/README.md): 初期読み取り契約採用済み（構造・意味・Query/Get・Result・Offset paginationの契約、EC/不動産fixture確認済み）。実装・相互運用・Intent制約の検証は未完了。
- [Intent Contract / Intent Resolver](intent/README.md): 初期契約採用済み（Domain Intent定義・意味制約・候補/解決結果・Revision更新・offline fixture）。実AI・実装/適合性は未検証。
- [Execution Plan / Validation](plan/README.md): 初期読み取り契約採用済み（Plan・Validator・Result・予算・M3再利用境界、offline fixture確認済み）。実行時・実AI・相互運用・Cacheは未検証。
- [Presentation IR / Presentation Generator](presentation/README.md): 初期読み取り契約採用済み（IR/Data Model、意味検証、固定A2UI 1.0 Profile、fallback、offline fixture）。実SDK・Renderer・相互運用は未検証。
- [Event / Error Profile・State Synchronization](event/README.md): 初期読み取り契約採用済み（Semantic Event、HTTP、状態予約/Revision/有効期限、RFC 9457、固定Profile、offline fixture）。実HTTP・状態ストア・認可/競合・Renderer未検証。
- [M0横断レビュー対応](../../docs/reviews/v0.1-m0-contract-review-2026-12-28.md): P0修正済み、[統合Fixture](integration/README.md)・REST mapping・Interaction Model・Error mapping採用。[独立レビューの採否・M0完了判定](../../docs/reviews/v0.1-m0-completion-2026-12-28.md): P0解決済み、M0詳細契約完了。次はM1 Local縦切り実装。P1は受入ゲートとして未検証。設計ベースラインは実装試験完了を意味しない。

[横断レビュー](../../docs/reviews/v0.1-architecture-review.md)と[最小PoC計画](https://github.com/NexGen-org/nexgen/blob/main/docs/poc/plan.md)に従う。公開モックデータ、既知ドメイン、REST、固定のA2UI互換プロファイルのみ。

## M1 — A2UI 1.0 適合性修正
[M1-A2UI-001](../../docs/reviews/v0.1-m1-a2ui-001-2026-12-30.md): Component ID / child referenceのASCII XID subsetを承認し、Event Schema・Adapter契約・Golden Fixtureを整合化。A2UI 1.0、既存ADR、他のidentity/bindingは変更しない。実ブラウザ・M1 runtime受入は別途実装側で検証する。
