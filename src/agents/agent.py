"""
越剧主题图文生成智能体
接收用户输入的越剧关键词，生成海报、角色插画、戏服设计及舞台效果图
支持作品保存、分享和社区投稿功能
"""
import os
import json
from typing import Annotated, Any

from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langgraph.graph import MessagesState
from langgraph.graph.message import add_messages
from langchain_core.messages import AnyMessage
from coze_coding_utils.runtime_ctx.context import default_headers

from storage.memory.memory_saver import get_memory_saver
from tools.yueju_image_tool import (
    generate_yueju_poster,
    generate_yueju_character,
    generate_yueju_costume,
    generate_yueju_stage
)
from tools.yueju_artwork_tool import (
    save_artwork,
    share_artwork,
    submit_to_community
)


LLM_CONFIG = "config/agent_llm_config.json"

# 默认保留最近 20 轮对话 (40 条消息)
MAX_MESSAGES = 40


def _windowed_messages(old: list, new) -> list:
    """滑动窗口: 只保留最近 MAX_MESSAGES 条消息"""
    combined = add_messages(old, new)
    # 确保返回的是列表类型
    result = list(combined)
    if len(result) > MAX_MESSAGES:
        return result[-MAX_MESSAGES:]
    return result


class AgentState(MessagesState):
    """越剧智能体状态"""
    messages: Annotated[list[AnyMessage], _windowed_messages]


def build_agent(ctx=None):
    """
    构建越剧主题图文生成智能体
    
    Args:
        ctx: 请求上下文，用于链路追踪
    
    Returns:
        Agent实例
    """
    # 读取LLM配置
    workspace_path = os.getenv("COZE_WORKSPACE_PATH", "/workspace/projects")
    config_path = os.path.join(workspace_path, LLM_CONFIG)

    with open(config_path, 'r', encoding='utf-8') as f:
        cfg = json.load(f)

    # 初始化LLM
    api_key = os.getenv("COZE_WORKLOAD_IDENTITY_API_KEY")
    base_url = os.getenv("COZE_INTEGRATION_MODEL_BASE_URL")

    llm = ChatOpenAI(
        model=cfg['config'].get("model"),
        api_key=api_key,
        base_url=base_url,
        temperature=cfg['config'].get('temperature', 0.7),
        top_p=cfg['config'].get('top_p', 0.9),
        streaming=True,
        timeout=cfg['config'].get('timeout', 600),
        extra_body={
            "thinking": {
                "type": cfg['config'].get('thinking', 'disabled')
            }
        },
        default_headers=default_headers(ctx) if ctx else {}
    )

    # 聚合所有工具
    tools = [
        # 图片生成工具
        generate_yueju_poster,
        generate_yueju_character,
        generate_yueju_costume,
        generate_yueju_stage,
        # 作品管理工具
        save_artwork,
        share_artwork,
        submit_to_community
    ]

    # 构建Agent
    agent = create_agent(
        model=llm,
        system_prompt=cfg.get("sp"),
        tools=tools,
        checkpointer=get_memory_saver(),
        state_schema=AgentState,
    )

    return agent


# 导出工具列表，供外部使用
AVAILABLE_TOOLS = [
    {
        "name": "generate_yueju_poster",
        "description": "生成越剧主题海报图片，根据关键词创建精美的演出宣传海报",
        "category": "图片生成"
    },
    {
        "name": "generate_yueju_character",
        "description": "生成越剧角色插画，创作精美的人物立绘图",
        "category": "图片生成"
    },
    {
        "name": "generate_yueju_costume",
        "description": "生成越剧戏服设计图，展示服装刺绣纹样和配色",
        "category": "图片生成"
    },
    {
        "name": "generate_yueju_stage",
        "description": "生成越剧舞台效果图，包含布景和演员站位",
        "category": "图片生成"
    },
    {
        "name": "save_artwork",
        "description": "保存作品到云端存储，获取可访问的链接",
        "category": "作品管理"
    },
    {
        "name": "share_artwork",
        "description": "生成作品分享内容，适合发布到社交平台",
        "category": "作品管理"
    },
    {
        "name": "submit_to_community",
        "description": "将作品提交至社区展示与交流",
        "category": "作品管理"
    }
]
