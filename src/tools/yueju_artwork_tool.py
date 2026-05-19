"""
越剧作品存储、分享与社区投稿工具
提供作品保存、分享链接生成和社区投稿功能
"""
import os
import time
import logging
from typing import Optional, List
from urllib.parse import quote

from langchain.tools import tool
from coze_coding_dev_sdk.s3 import S3SyncStorage
from coze_coding_utils.runtime_ctx.context import new_context
from coze_coding_utils.log.write_log import request_context

logger = logging.getLogger(__name__)

# 初始化S3存储客户端
storage = S3SyncStorage(
    endpoint_url=os.getenv("COZE_BUCKET_ENDPOINT_URL"),
    access_key="",
    secret_key="",
    bucket_name=os.getenv("COZE_BUCKET_NAME"),
    region="cn-beijing",
)


def _get_context(method: str):
    """获取请求上下文"""
    ctx = request_context.get()
    if ctx is None:
        ctx = new_context(method=method)
    return ctx


@tool
def save_artwork(image_url: str, title: str, artwork_type: str = "越剧作品") -> str:
    """
    保存越剧作品图片到云端存储。
    
    将生成的越剧主题图片上传至对象存储，返回可访问的签名链接。
    
    Args:
        image_url: 生成的图片URL
        title: 作品标题，用于命名保存的文件
        artwork_type: 作品类型，如"海报"、"角色插画"、"戏服设计"、"舞台效果图"
    
    Returns:
        包含保存结果的字符串，包含存储路径和访问链接
    """
    logger.info(f"Saving artwork: {title}, type: {artwork_type}")
    
    try:
        ctx = _get_context("save_artwork")
        
        # 构建文件名
        timestamp = int(time.time())
        # 清理标题中的特殊字符
        safe_title = "".join(c if c.isalnum() or c in ('_', '-', ' ') else '_' for c in title)
        safe_title = safe_title.replace(' ', '_')[:50]  # 限制长度
        
        file_name = f"yueju_artwork/{artwork_type}/{safe_title}_{timestamp}.png"
        
        # 从URL下载图片并上传到存储
        file_key = storage.upload_from_url(
            url=image_url,
            bucket=None,
            timeout=60
        )
        
        # 生成签名URL，有效期7天
        signed_url = storage.generate_presigned_url(
            key=file_key,
            expire_time=7 * 24 * 3600  # 7天
        )
        
        logger.info(f"Successfully saved artwork: {file_key}")
        
        return (
            f"✅ 【作品保存成功】\n\n"
            f"📁 作品标题：{title}\n"
            f"🎭 作品类型：{artwork_type}\n"
            f"📂 存储路径：{file_key}\n"
            f"🔗 访问链接：{signed_url}\n\n"
            f"💡 提示：链接有效期为7天，请及时保存。如需永久保存，可下载到本地。"
        )
        
    except Exception as e:
        logger.error(f"Failed to save artwork: {str(e)}")
        return f"❌ 【保存失败】保存作品时发生错误：{str(e)}"


@tool
def share_artwork(image_url: str, title: str, description: str = "") -> str:
    """
    生成越剧作品的分享内容。
    
    为用户生成适合社交平台分享的作品卡片文案和图片。
    
    Args:
        image_url: 作品图片URL
        title: 作品标题
        description: 作品描述（可选），用于补充分享文案
    
    Returns:
        包含分享内容的字符串，包括文案和链接
    """
    logger.info(f"Generating share content for: {title}")
    
    try:
        # 构建分享文案
        share_title = f"🎭 {title}"
        
        if description:
            share_description = f"✨ {description}"
        else:
            share_description = "✨ 越剧之美，传承经典\n这是一幅由AI生成的精美越剧主题作品，展现了传统戏曲艺术的独特魅力。"
        
        # 生成分享链接（可以是作品页面的URL，这里用图片链接代替）
        share_link = image_url
        
        # Markdown格式的分享卡片
        share_content = f"""📤 【分享内容已生成】

🎭 作品标题：{share_title}
📝 作品描述：{share_description}

━━━━━━━━━━━━━━━━━━━━━
🖼️ 作品图片：{share_link}
━━━━━━━━━━━━━━━━━━━━━

💡 【复制以下内容发布】

{share_title}
{share_description}

🎨 越剧主题AI图文创作 | {title}

#越剧 #传统戏曲 #AI创作 #国风 #非遗"""
        
        logger.info(f"Successfully generated share content")
        
        return (
            f"✅ 【分享内容已生成】\n\n"
            f"{share_content}\n\n"
            f"💡 提示：直接复制上方文案发布到社交平台，即可分享您的越剧作品！"
        )
        
    except Exception as e:
        logger.error(f"Failed to generate share content: {str(e)}")
        return f"❌ 【分享失败】生成分享内容时发生错误：{str(e)}"


@tool
def submit_to_community(image_url: str, title: str, author: str = "匿名用户", 
                         description: str = "", tags: str = "越剧,AI创作,传统戏曲") -> str:
    """
    将越剧作品提交至社区展示。
    
    将用户的优质越剧作品信息记录并提交至社区待审核区域。
    
    Args:
        image_url: 作品图片URL
        title: 作品标题
        author: 作者昵称（可选），默认为"匿名用户"
        description: 作品描述（可选），用于介绍作品创作背景
        tags: 作品标签（可选），用逗号分隔，默认为"越剧,AI创作,传统戏曲"
    
    Returns:
        包含投稿结果的字符串
    """
    logger.info(f"Submitting artwork to community: {title} by {author}")
    
    try:
        ctx = _get_context("submit_to_community")
        
        # 生成提交ID
        submit_id = f"yueju_{int(time.time())}"
        
        # 构建作品元数据
        metadata = {
            "id": submit_id,
            "title": title,
            "author": author,
            "description": description or f"越剧主题AI创作作品：{title}",
            "image_url": image_url,
            "tags": [tag.strip() for tag in tags.split(",")],
            "submit_time": time.strftime("%Y-%m-%d %H:%M:%S"),
            "status": "pending_review"
        }
        
        # 将元数据保存到存储
        import json
        metadata_key = f"yueju_community/submissions/{submit_id}.json"
        storage.upload_file(
            file_content=json.dumps(metadata, ensure_ascii=False, indent=2).encode('utf-8'),
            file_name=metadata_key,
            content_type="application/json"
        )
        
        logger.info(f"Successfully submitted artwork: {submit_id}")
        
        return (
            f"✅ 【作品投稿成功】\n\n"
            f"📋 作品信息\n"
            f"━━━━━━━━━━━━━━━━━━\n"
            f"🎭 作品标题：{title}\n"
            f"👤 作者：{author}\n"
            f"📝 作品描述：{description or '暂无描述'}\n"
            f"🏷️ 标签：{tags}\n"
            f"━━━━━━━━━━━━━━━━━━\n"
            f"📮 投稿状态：已提交，待社区审核\n"
            f"🆔 投稿编号：{submit_id}\n\n"
            f"💡 提示：您的作品已提交至社区审核，审核通过后将展示在社区画廊中。\n"
            f"审核结果将在1-3个工作日内通知您。"
        )
        
    except Exception as e:
        logger.error(f"Failed to submit artwork: {str(e)}")
        return f"❌ 【投稿失败】提交作品时发生错误：{str(e)}"
