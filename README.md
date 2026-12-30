# AI Jewelry Skill

[中文](#中文) · [English](#english)

通过 [TheMiniTech](https://theminitech.net/) 的 SeaAI API 处理珠宝和商品图片。用中文或英文描述需求，Agent 会选择应用、查询报价，并在获得授权后生成图片、下载到本地。

Use the SeaAI API at [TheMiniTech](https://theminitech.net/) to edit jewelry and product photos. Describe the result in English or Chinese. Your agent selects an app, checks the price and, with your approval, generates and downloads the images.

**目前仅支持图片，视频生成功能将在后续版本实现。**  
**Images only for now. Video generation is planned for a future release.**

## 中文

### 功能

- 精修戒指、项链等商品图，制作白底图、透明抠图或场景图。
- 制作珠宝试戴图、搭配图和成套商品图，或将已有宫格图拆成单图。
- 查询可用应用、账户余额和预计点数，跟踪任务并恢复下载。具体能力以实时应用列表为准。

### 安装

需要 Python 3.9 或更高版本，仅使用标准库，无需安装 pip 依赖。命令行可独立使用。以下以 Codex 为例，其他 Agent 可将同一目录安装到其支持的技能目录。

**交给 AI Agent 安装** — 将本仓库链接和以下指令一起发给 Agent。

> 请安装此仓库中的 ai-jewelry-skill。若已有本地副本，直接使用，否则用我提供的仓库 URL 克隆到临时目录。找到同时包含 SKILL.md、agents/openai.yaml 和 scripts/seaai.py 的目录，按下方命令安装。若目标已存在，先比较内容，保留本地修改。检查 Python 版本并运行 --help。若环境中已有 SEAAI_API_KEY，用 apps 验证连接，否则指导我在本地配置。不要读取并展示密钥、上传图片或提交生成任务。报告安装路径、验证结果和剩余步骤。

**手动安装** — 在 GitHub 点击 **Code → Download ZIP** 并解压，或用 Git 克隆本仓库。在包含 [SKILL.md](SKILL.md) 的目录打开终端，运行下方对应系统的命令。安装后重新开启 Codex 会话。

#### Windows PowerShell

```powershell
python --version
$root = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME '.codex' }
$dest = Join-Path $root 'skills/ai-jewelry-skill'
if (Test-Path -LiteralPath $dest) { throw "Already exists: $dest" }
New-Item -ItemType Directory -Path $dest -Force | Out-Null
Copy-Item -LiteralPath 'SKILL.md','agents','scripts' -Destination $dest -Recurse
Set-Location -LiteralPath $dest
python scripts/seaai.py --help
```

#### macOS / Linux

```bash
python3 --version
dest="${CODEX_HOME:-$HOME/.codex}/skills/ai-jewelry-skill"
mkdir -p "$(dirname "$dest")" &&
  mkdir "$dest" &&
  cp -R SKILL.md agents scripts "$dest/" &&
  cd "$dest" &&
  python3 scripts/seaai.py --help
```

看到包含 `apps`、`quote`、`run` 的帮助信息即表示脚本可运行。此检查无需密钥，也不会联网。下文命令均在安装目录执行，macOS / Linux 请将 `python` 换成 `python3`。

### 获取和配置 API Key

1. 在 [TheMiniTech 官网](https://theminitech.net/) 注册或登录。
2. 进入 [个人中心](https://theminitech.net/profile/)，滚动到底部，点击 **创建 Key**。
3. 在自己的终端中选择下方一种方式输入密钥。输入时不会显示字符。不要把密钥发给 Agent、写入仓库或粘贴到 Issue。

**PowerShell**

```powershell
$secret = Read-Host 'SEAAI_API_KEY' -AsSecureString
$env:SEAAI_API_KEY = [System.Net.NetworkCredential]::new('', $secret).Password
Remove-Variable secret
```

**Bash / Zsh**

```bash
printf 'SEAAI_API_KEY: '
read -rs SEAAI_API_KEY
printf '\n'
export SEAAI_API_KEY
```

以上配置仅对当前终端及其后续启动的子进程生效。请从该终端启动 Agent，或在宿主应用的安全环境变量设置中配置同名变量并重启。运行以下命令，返回应用列表即表示连接成功。

```bash
python scripts/seaai.py --lang zh apps
```

若出现 `missing_api_key` 或 HTTP 401，暂停请求，检查运行脚本的进程是否获得有效密钥。恢复已有任务时须使用原密钥。

### 使用示例

> 用 $ai-jewelry-skill 把 ring.jpg 做成纯白底商品图，保留戒托纹理和宝石颜色。允许上传这张图查询报价，等我确认后再生成。

> 用 $ai-jewelry-skill 将已有的两行三列宫格图拆成六张，先告诉我需要多少点数。

也可以直接使用下方[命令行示例](#cli)。将示例应用编号、图片槽位、路径、点数上限和各类 ID 替换为实际值。

## English

### Features

- Retouch rings, necklaces and other products. Create white backgrounds, transparent cutouts or lifestyle scenes.
- Generate virtual try-ons, styled photos and matching image sets, or split an existing grid into individual files.
- Check available apps, balance and estimated points. Track jobs and resume downloads. The live app list determines availability.

### Installation

Requires Python 3.9+ and the standard library only. The CLI works independently. The commands below target Codex. For other agents, use the skills directory supported by your host.

**Install with an AI agent** — Send your agent the repository URL and this instruction.

> Install ai-jewelry-skill from this repository. Use an existing checkout if available, otherwise clone the supplied URL into a temporary directory. Locate the folder containing SKILL.md, agents/openai.yaml and scripts/seaai.py. Follow the platform commands linked below. If the destination exists, compare files and preserve local changes. Check Python and run --help. If SEAAI_API_KEY is already configured, verify access with apps. Otherwise guide me through local setup. Never display the key, upload images or submit generation jobs during installation. Report the installed path, verification results and remaining steps.

**Manual installation** — Select **Code → Download ZIP** on GitHub and extract it, or clone this repository. Open a terminal in the folder containing [SKILL.md](SKILL.md). Run the [Windows PowerShell](#windows-powershell) or [macOS / Linux](#macos--linux) commands above. Start a new Codex session after installation.

The offline help check should list `apps`, `quote` and `run`. It requires no key. Run subsequent commands from the installed folder. On macOS / Linux, substitute `python3` for `python`.

### Get and configure an API key

1. [Register or sign in at TheMiniTech](https://theminitech.net/).
2. Open [your profile](https://theminitech.net/profile/), scroll to the bottom and select **Create Key**.
3. Run the [PowerShell or Bash/Zsh key setup commands](#获取和配置-api-key) above in your own terminal. Enter the key at the hidden prompt. Keep it out of chat, repository files and issues.

These commands set `SEAAI_API_KEY` for the current shell and new child processes. Launch your agent from that shell or configure the variable in your host’s secure environment settings and restart it. Verify access by listing apps.

```bash
python scripts/seaai.py --lang en apps
```

For `missing_api_key` or HTTP 401, pause requests and check that the script process has a valid key. Use the original key to resume existing tasks.

### Example requests

> Use $ai-jewelry-skill to give ring.jpg a pure white background. Preserve the metal texture and gemstone color. You may upload it for a quote. Wait for my approval before generating.

> Use $ai-jewelry-skill to split my existing two-row, three-column grid into six photos. Tell me the estimated points first.

## CLI

**1. 查询应用和余额 / Discover apps and check balance**

先看应用详情中的必填图片槽位和选项。以下编号均为示例。中文输出使用 `--lang zh`，放在子命令前。  
Check required image slots and options in the app details. Replace all sample IDs, paths, slots and limits. Place `--lang en` before the subcommand for English.

```bash
python scripts/seaai.py --lang en balance
python scripts/seaai.py --lang en apps
python scripts/seaai.py --lang en app 123
```

**2. 上传并报价 / Upload for a quote**

`quote` 会上传本地图片，不会生成。仅上传已获授权的 JPEG、PNG 或 WebP，每张最多 12 MiB、2000 万像素。  
`quote` uploads local files without generating images. Only upload authorized JPEG, PNG or WebP files up to 12 MiB and 20 megapixels each.

```bash
python scripts/seaai.py --lang en quote 123 --image "img1=./ring.jpg"
```

**3. 确认后生成 / Generate after approval**

使用报价返回的 `images.img1` 替换下方 32 位图片 ID，同一密钥下最多可复用 30 分钟。示例中的 50 点仅限制提交前的报价，不保证最终费用。  
Replace the 32-character image ID with the value from `images.img1`. Reuse it with the same key for up to 30 minutes. The example limit of 50 points checks the quote before submission and does not cap the final charge.

```bash
python scripts/seaai.py --lang en run 123 --image "img1=0123456789abcdef0123456789abcdef" --max-quote 50 --out "./results"
```

**4. 查询或恢复任务 / Check or resume a job**

保存 `run` 返回的 `task_id`。中断后用原任务 ID 查询或继续下载，避免重复提交。  
Save the `task_id` returned by `run`. After an interruption, use that ID to check progress or resume downloading without resubmitting.

```bash
python scripts/seaai.py --lang en status app_0123456789abcdef0123456789abcdef
python scripts/seaai.py --lang en wait app_0123456789abcdef0123456789abcdef --out "./results"
```

更多参数与 Agent 操作规则见 [SKILL.md](SKILL.md)。See [SKILL.md](SKILL.md) for additional options and agent instructions.
