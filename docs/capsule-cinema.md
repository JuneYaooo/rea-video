# capsule-cinema 对接

**默认拼接无需 Capsule Cinema。** `assemble --retime smooth` 在本地拼接并生成左右对比片 `compare.mp4`。原片有音轨时成片为 `remake.mp4`，无音轨且未叠字时为 `remake_silent.mp4`。只有当 `<capsule-root>/scripts/remake_reference.py` 和成片都存在时，才会额外调用该脚本的 `compare`。

`assemble --retime warp`、`remake` 和 `remake-run` 都需要 Capsule Cinema 的 `scripts/remake_reference.py`。`capsule-draft` 用 Capsule Cinema 的 Python 环境运行本仓库的 `rea_video/integrations/to_capsule.py`，读取下游的 `.env`。调用下游时按以下顺序选择解释器：`--python`（仅 `remake-run` 和 `capsule-draft`）> `$CAPSULE_CINEMA_PYTHON` > `<capsule-root>/.venv/bin/python` > 当前解释器。

```bash
CC=~/code/github/capsule-cinema          # capsule-cinema 仓库

# 1) 拆解（建议开 VLM，复用 capsule-cinema 的 Gemini 配置）
rea-video --env-file $CC/.env decompose ref.mp4 -o out/ref --vlm

# 2a) 生成胶囊草稿（不改 capsule-cinema 代码；通过 tool_factory 注入 rea-video 的拆解结果）
rea-video capsule-draft out/ref/breakdown.json \
    --capsule-root $CC --capsule-name my_ref_remake            # 加 --write-capsule 才落盘到 capsules/

# 2b) 复刻：按意图和模型出方案 → 生成任务 → 调 capsule-cinema 生成 → 按原时间线拼回并出对比片
rea-video plan out/ref --model seedance-2.5               # 读 out/ref/remake/intent.yaml；最终提示词放 remake/prompts.json
rea-video remake-plan out/ref/breakdown.json --capsule-root $CC
rea-video remake-run out/ref/remake/jobs.json --dry-run   # 先看任务
rea-video remake-run out/ref/remake/jobs.json             # 真正调用（会产生费用）
rea-video assemble out/ref/breakdown.json out/ref/remake/results.json
```

- 生成的镜头：一个生成单元的每次调用一个任务，输入方式照方案（参考原片视频 / 每镜一张原片关键帧 / 首尾帧 / 纯文字），提示词用 `remake/prompts.json` 里的最终版；方案检查有错误时不出任务。
- 静态图推拉、静帧：不调模型，`assemble` 用测得的缩放/平移参数在本地重建。
- 代码渲染、录屏镜头：默认保留原片（`keep_original`），重建请按报告中的文字轨/版式用 Remotion 实现。
- 只跑一部分：`remake-run ... --only G2`（生成单元），或 `--only 2,5` / `--only shot_002`（包含这些镜头的单元）。有镜头没生成出视频时，命令以非 0 退出，失败详情在 results.json。
- capsule-cinema 不在默认路径（`~/code/github/capsule-cinema`）时，用 `rea-video prefs capsule_root <路径>` 设一次；或者每次都带 `--capsule-root`，`remake-run` 要和 `remake-plan` 一致；jobs.json 里记录的路径对不上会拒绝执行。
