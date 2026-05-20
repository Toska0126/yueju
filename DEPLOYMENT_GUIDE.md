# 越剧主题图文生成智能体 - 部署指南

## 📋 项目概述

这是一个基于 LangGraph 和 Coze SDK 构建的越剧主题图文生成智能体。

**核心功能**：
- 🎨 越剧海报生成
- 👤 越剧角色插画生成
- 👗 越剧戏服设计生成
- 🏛️ 越剧舞台效果图生成
- 💾 作品保存（云端存储）
- 📤 作品分享
- 📮 社区投稿

## 🚀 部署到 Coze 平台

### 方式一：通过 Git 仓库部署（推荐）

#### Step 1: 创建 Git 仓库
```bash
# 在 GitHub/GitLab 创建新仓库后
git remote add origin <your-git-url>
git push -u origin main
```

#### Step 2: 在 Coze 平台创建 Bot
1. 登录 [Coze 平台](https://www.coze.cn)
2. 点击「创建 Bot」
3. 选择「通过 Git 仓库导入」
4. 关联您的 Git 仓库
5. 配置文件入口点：`src/main.py`

#### Step 3: 配置插件和技能
确保为 Bot 配置以下能力：
- **文生图插件** - 用于生成越剧主题图片
- **对象存储插件** - 用于保存作品到云端

#### Step 4: 部署发布
1. 完成配置后，点击「发布」
2. 等待平台审核（通常 1-3 个工作日）
3. 审核通过后获得 Bot ID

---

### 方式二：本地调试运行

如果需要在本地测试：
```bash
cd /workspace/projects
# 安装依赖（如需要）
pip install -r requirements.txt
# 启动服务
bash scripts/http_run.sh
```

服务将在 `http://localhost:5000` 启动。

---

## 📁 项目结构

```
/workspace/projects
├── config/
│   └── agent_llm_config.json    # LLM 配置
├── src/
│   ├── agents/
│   │   └── agent.py             # Agent 主逻辑
│   ├── tools/
│   │   ├── yueju_image_tool.py  # 图片生成工具
│   │   └── yueju_artwork_tool.py # 作品管理工具
│   ├── storage/
│   │   └── memory/              # 记忆存储
│   └── main.py                  # 服务入口
├── scripts/
│   └── *.sh                     # 启动脚本
├── .coze                        # Coze 配置文件
└── pyproject.toml               # Python 依赖
```

---

## 🔧 配置文件说明

### agent_llm_config.json
```json
{
  "config": {
    "model": "doubao-seed-2-0-lite-260215",  // LLM 模型
    "temperature": 0.7,
    "top_p": 0.9,
    "max_completion_tokens": 10000,
    "timeout": 600
  },
  "sp": "...",  // 系统提示词
  "tools": [...]  // 可用工具列表
}
```

---

## 📝 使用示例

### 生成越剧海报
```
用户：请生成一张"红楼梦"主题的越剧海报
Agent：调用 generate_yueju_poster 工具生成图片
```

### 保存作品
```
用户：请保存刚才生成的海报
Agent：调用 save_artwork 工具上传到云端存储
```

### 分享作品
```
用户：请生成分享文案
Agent：调用 share_artwork 工具生成社交媒体文案
```

### 社区投稿
```
用户：请将作品提交到社区
Agent：调用 submit_to_community 工具提交审核
```

---

## ⚠️ 注意事项

1. **API 密钥**：确保 Coze 平台已配置必要的 API 密钥
2. **存储配额**：云端存储有容量限制，请注意清理
3. **版权说明**：生成的图片仅供个人学习交流使用

---

## 📞 获取帮助

如遇部署问题，请提供：
- 完整的错误日志
- 部署环境信息
- 相关的配置截图
