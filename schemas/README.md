# Schemas

正式な部分契約は仕様バージョン配下に配置する。M0の[Manifest/Registry JSON Schema](../specification/v0.1/domain/README.md)を参照。構造Schemaのみで実行・意味適合性を保証しない。他の詳細Schemaは順次定義する。Architectureの概念例は適合性要件ではない。

[Resource Contract / Semantics JSON Schema](../specification/v0.1/resource/schemas/resource.schema.json)を追加（名前付き契約の選択が必要、定義/結果の意味検証は別）。

[Intent Contract JSON Schema](../specification/v0.1/intent/schemas/intent.schema.json)を追加（名前付き契約rootを選択、意味・候補の完全性・状態/Context検証は別）。

[Execution Plan JSON Schema](../specification/v0.1/plan/schemas/plan.schema.json)を追加（名前付きrootを選択、信頼済みIntent/Resource Schemaをローカル登録。意味・認可・予算・状態検証は別）。
