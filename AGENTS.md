# rea-video：给 Agent 的说明

## English agent guidance

- For video analysis, source classification, real-material identification, audio breakdown or remaking, start with the single `skills/rea-video/SKILL.md` entry point. For English requests it routes to `skills/rea-video/references/en/workflow.md`, which links every English operational reference. Do not install a duplicate language-specific skill.
- Choose language in this order: explicit user choice, language of the request, saved `lang` preference, then Chinese. Use `--lang en` for English reports and review tasks; `REA_VIDEO_LANG=en` controls CLI help/messages. Preserve source captions, dialogue, quotations, schema keys and enum values.
- On first use, run `bash scripts/install_skill.sh` and check `rea-video --help`; Python ≥ 3.10 and ffmpeg are required. Follow the skill's setup reference for manual or Windows installation. Review low-confidence shots using visual evidence.
- Keep usage instructions under `skills/rea-video/`, CLI/analysis code under `rea_video/`, and human documentation under `docs/` (`docs/dev/` for development). Capability maps live in `rea_video/capabilities/`; Capsule Cinema integration lives in `rea_video/integrations/`.
- Install development dependencies with `pip install -e ".[ocr,dev]"`. Public, tracked regression checks live in `verification/`; run `python3 -m pytest -q verification`. Existing private `tests/` and local evaluation media/labels remain ignored. When those assets are available, also run the existing test suite and `rea-video eval eval/labels.yaml` / `eval/holdout*.yaml`, updating the tracked evaluation results. Run `python3 scripts/validate_capabilities.py --matrix` after capability-map changes.
- Maintain English skill/reference parity through `skills/rea-video/references/localization.json`. Each pair records a Chinese source, its English counterpart and the SHA-256 of the source reviewed for translation. After changing a source, review/update the English counterpart before refreshing its hash; a matching hash does not replace semantic review. Public verification checks coverage, hashes and local links.
- Do not commit credentials. Supply VLM configuration through `--env-file`.

## 中文说明

- 第一次使用：运行 `bash scripts/install_skill.sh`（安装 CLI 并把 skill 链接到常见 agent 目录；需要 ffmpeg、Python ≥ 3.10），再 `rea-video --help` 确认。
- 用户要拆解视频、判断制作方式、标真实素材、拆音乐音效、复刻时，**先读 `skills/rea-video/SKILL.md`**，按里面的流程做，并复核低置信镜头。
- 仓库分工：
  - `skills/rea-video/`：给 agent 用的 skill（流程 + references），只写怎么用，不放开发文档
  - `rea_video/`：CLI 和拆解逻辑；模型能力地图在 `rea_video/capabilities/`，capsule-cinema 对接脚本在 `rea_video/integrations/`
  - `docs/`：给人看的文档；`docs/dev/` 是开发文档（扩充评测集、加拍法维度）
  - `eval/`：本地评测集（汇总结果 `eval/RESULTS.md` 进仓库）；`tests/`：本地测试；评测素材、标签和本地测试仍按 .gitignore 忽略
  - `verification/`：公开、随仓库提交的回归校验；不依赖私有评测素材
- 开发约定：
  - 开发环境：`pip install -e ".[ocr,dev]"`（dev 带 pytest 和 jsonschema，测试和能力地图校验要用）
  - 公开校验：`python3 -m pytest -q verification`；本地有私有测试和评测素材时，再执行下面的完整评测
  - 规则改动后跑 `python3 -m pytest -q` 和 `rea-video eval eval/labels.yaml` / `eval/holdout*.yaml`，结果更新到 `eval/RESULTS.md`
  - 能力地图改完跑 `python3 scripts/validate_capabilities.py --matrix`
- 不要提交任何密钥；VLM 配置通过 `--env-file` 读取。
- 英文 skill 和全部参考文档通过 `skills/rea-video/references/localization.json` 配对维护。修改中文源文档后，先核对、更新英文版本，再更新源文件的 SHA-256；哈希检查不能代替语义核对。英文任务走同一个 skill 入口中的语言路由。
