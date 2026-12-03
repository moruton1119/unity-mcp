# 個人用 VPM リポジトリ (moruton1119/unity-mcp)

CoplayDev/unity-mcp のフォークを、VRChatワールド改変作業用の個人VPMリポジトリとして運用するためのもの。

- 本家コードには変更なし。追加しているのは `.github/workflows/vpm-release.yml`（タグpushで MCPForUnity/ をVPMパッケージzip化し GitHub Releases + index.json を公開）のみ。
- 本家の更新は `git fetch origin && git merge` で取り込み、タグを打ち直せば fork 版へ反映される。

## VCC への追加

Settings → Packages → Add Repository に以下を登録:

```
https://moruton1119.github.io/unity-mcp/index.json
```

以後、VCCのプロジェクト管理画面で "MCP for Unity" をチェック1回でインストール可能。
