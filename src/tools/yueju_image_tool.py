"""
越剧主题图片生成工具
使用文生图API生成越剧相关的海报、角色插画、戏服设计和舞台效果图
"""
import logging
from typing import Optional, List

from langchain.tools import tool
from coze_coding_dev_sdk import ImageGenerationClient
from coze_coding_utils.runtime_ctx.context import new_context
from coze_coding_utils.log.write_log import request_context

logger = logging.getLogger(__name__)


def _get_context(method: str):
    """获取请求上下文"""
    ctx = request_context.get()
    if ctx is None:
        ctx = new_context(method=method)
    return ctx


def _build_yueju_prompt(keyword: str, image_type: str) -> str:
    """
    构建越剧主题的英文提示词
    
    Args:
        keyword: 用户输入的越剧关键词
        image_type: 图片类型（poster/character/costume/stage）
    
    Returns:
        英文提示词
    """
    # 越剧特色元素
    yueju_elements = [
        "traditional Chinese Yue opera costume",
        "elegant water sleeve dress",
        "delicate hair ornament with silk flowers",
        "classical Chinese fan",
        "graceful posture",
        "traditional Chinese theater stage"
    ]
    
    if image_type == "poster":
        # 海报类型：整体氛围感、剧目感
        prompt = (
            f"A grand Chinese Yue opera performance poster, {keyword}, "
            f"featuring elegant performers in traditional costumes with flowing water sleeves, "
            f"ornate hair ornaments with silk flowers, classical Chinese theater backdrop, "
            f"dramatic lighting, traditional Chinese calligraphy style title, "
            f"museum quality traditional Chinese painting style, {', '.join(yueju_elements[:4])}"
        )
    elif image_type == "character":
        # 角色插画类型：人物立绘、神态细节
        prompt = (
            f"An exquisite Chinese Yue opera character illustration, {keyword}, "
            f"a beautiful performer in traditional costume with elaborate embroidery, "
            f"graceful water sleeves, intricate hair ornament with silk flowers, "
            f"elegant facial expression, detailed traditional Chinese makeup, "
            f"museum quality traditional Chinese painting style, {', '.join(yueju_elements[:3])}"
        )
    elif image_type == "costume":
        # 戏服设计类型：服装细节、刺绣纹样
        prompt = (
            f"A detailed Chinese Yue opera costume design illustration, {keyword}, "
            f"showcasing traditional water sleeve dress with intricate embroidery patterns, "
            f"delicate silk fabric textures, traditional Chinese motifs (peony, phoenix, cloud patterns), "
            f"ornate decorative elements, side view and back view, flat lay fashion illustration style, "
            f"museum quality traditional Chinese painting style, {', '.join(yueju_elements[:2])}"
        )
    else:  # stage
        # 舞台效果图类型：完整舞台场景
        prompt = (
            f"A breathtaking Chinese Yue opera stage effect, {keyword}, "
            f"grand traditional Chinese theater set with ornate decorations, "
            f"elegant performers in traditional costumes with flowing water sleeves, "
            f"classical Chinese architectural elements, dramatic stage lighting, "
            f"traditional Chinese painting style, atmospheric fog effects, "
            f"museum quality traditional Chinese painting style, {', '.join(yueju_elements[3:])}"
        )
    
    return prompt


@tool
def generate_yueju_poster(keyword: str, size: str = "2K") -> str:
    """
    生成越剧主题海报图片。
    
    根据用户提供的越剧关键词（如剧目名称、角色、主题等），生成精美的越剧演出宣传海报。
    海报包含整体氛围感、剧目名称展示、演员造型等元素。
    
    Args:
        keyword: 越剧相关关键词，如"红楼梦"、"梁山伯与祝英台"、"牡丹亭"、"何文秀"等剧目名，
                 或"书生"、"小姐"、"丫鬟"等角色类型，或"爱情"、"离别"、"重逢"等情感主题
        size: 图片尺寸，可选"2K"或"4K"，默认为"2K"
    
    Returns:
        包含生成结果的字符串，包含图片URL或错误信息
    """
    logger.info(f"Generating Yue opera poster with keyword: {keyword}")
    
    try:
        ctx = _get_context("generate_yueju_poster")
        client = ImageGenerationClient(ctx=ctx)
        
        # 构建提示词
        prompt = _build_yueju_prompt(keyword, "poster")
        logger.info(f"Generated prompt: {prompt}")
        
        # 调用文生图API
        response = client.generate(
            prompt=prompt,
            size=size,
            watermark=True
        )
        
        if response.success and response.image_urls:
            image_url = response.image_urls[0]
            logger.info(f"Successfully generated poster: {image_url}")
            return (
                f"✅ 【越剧海报生成成功】\n\n"
                f"🎭 主题：{keyword}\n"
                f"📝 提示词：{prompt}\n"
                f"🖼️ 类型：越剧演出海报\n"
                f"📐 尺寸：{size}\n"
                f"🔗 图片链接：{image_url}\n\n"
                f"💡 提示：您可以保存此图片，或直接分享给好友欣赏。"
            )
        else:
            error_msg = response.error_messages[0] if response.error_messages else "未知错误"
            logger.error(f"Failed to generate poster: {error_msg}")
            return f"❌ 【生成失败】海报生成失败，错误信息：{error_msg}"
            
    except Exception as e:
        logger.error(f"Exception while generating poster: {str(e)}")
        return f"❌ 【生成失败】生成越剧海报时发生异常：{str(e)}"


@tool
def generate_yueju_character(keyword: str, size: str = "2K") -> str:
    """
    生成越剧角色插画图片。
    
    根据用户提供的越剧关键词，生成精美的越剧角色人物立绘图。
    插画突出角色的神态、表情、服装细节和头饰造型。
    
    Args:
        keyword: 越剧相关关键词，如"林黛玉"、"祝英台"、"崔莺莺"等具体角色，
                 或"花旦"、"小生"、"老生"等行当类型，或"哭泣"、"含情脉脉"等神态描述
        size: 图片尺寸，可选"2K"或"4K"，默认为"2K"
    
    Returns:
        包含生成结果的字符串，包含图片URL或错误信息
    """
    logger.info(f"Generating Yue opera character with keyword: {keyword}")
    
    try:
        ctx = _get_context("generate_yueju_character")
        client = ImageGenerationClient(ctx=ctx)
        
        # 构建提示词
        prompt = _build_yueju_prompt(keyword, "character")
        logger.info(f"Generated prompt: {prompt}")
        
        # 调用文生图API
        response = client.generate(
            prompt=prompt,
            size=size,
            watermark=True
        )
        
        if response.success and response.image_urls:
            image_url = response.image_urls[0]
            logger.info(f"Successfully generated character: {image_url}")
            return (
                f"✅ 【越剧角色插画生成成功】\n\n"
                f"🎭 角色：{keyword}\n"
                f"📝 提示词：{prompt}\n"
                f"🖼️ 类型：越剧角色立绘\n"
                f"📐 尺寸：{size}\n"
                f"🔗 图片链接：{image_url}\n\n"
                f"💡 提示：角色插画适合作为个人收藏或制作周边产品。"
            )
        else:
            error_msg = response.error_messages[0] if response.error_messages else "未知错误"
            logger.error(f"Failed to generate character: {error_msg}")
            return f"❌ 【生成失败】角色插画生成失败，错误信息：{error_msg}"
            
    except Exception as e:
        logger.error(f"Exception while generating character: {str(e)}")
        return f"❌ 【生成失败】生成越剧角色插画时发生异常：{str(e)}"


@tool
def generate_yueju_costume(keyword: str, size: str = "2K") -> str:
    """
    生成越剧戏服设计图片。
    
    根据用户提供的越剧关键词，生成精美的传统越剧服饰设计图。
    设计图展示服装的刺绣纹样、配色方案和细节装饰。
    
    Args:
        keyword: 越剧相关关键词，如"绣花褶子"、"百褶裙"、"云肩"、"蟒袍"等服装类型，
                 或"红色"、"蓝色"、"粉色"等配色要求，或"牡丹花纹"、"云纹"等纹样描述
        size: 图片尺寸，可选"2K"或"4K"，默认为"2K"
    
    Returns:
        包含生成结果的字符串，包含图片URL或错误信息
    """
    logger.info(f"Generating Yue opera costume design with keyword: {keyword}")
    
    try:
        ctx = _get_context("generate_yueju_costume")
        client = ImageGenerationClient(ctx=ctx)
        
        # 构建提示词
        prompt = _build_yueju_prompt(keyword, "costume")
        logger.info(f"Generated prompt: {prompt}")
        
        # 调用文生图API
        response = client.generate(
            prompt=prompt,
            size=size,
            watermark=True
        )
        
        if response.success and response.image_urls:
            image_url = response.image_urls[0]
            logger.info(f"Successfully generated costume design: {image_url}")
            return (
                f"✅ 【越剧戏服设计生成成功】\n\n"
                f"🎭 服装主题：{keyword}\n"
                f"📝 提示词：{prompt}\n"
                f"🖼️ 类型：越剧服饰设计图\n"
                f"📐 尺寸：{size}\n"
                f"🔗 图片链接：{image_url}\n\n"
                f"💡 提示：戏服设计适合学习参考或作为文创设计素材。"
            )
        else:
            error_msg = response.error_messages[0] if response.error_messages else "未知错误"
            logger.error(f"Failed to generate costume design: {error_msg}")
            return f"❌ 【生成失败】戏服设计生成失败，错误信息：{error_msg}"
            
    except Exception as e:
        logger.error(f"Exception while generating costume design: {str(e)}")
        return f"❌ 【生成失败】生成越剧戏服设计时发生异常：{str(e)}"


@tool
def generate_yueju_stage(keyword: str, size: str = "2K") -> str:
    """
    生成越剧舞台效果图。
    
    根据用户提供的越剧关键词，生成完整的越剧舞台场景效果图。
    效果图包含布景、灯光、演员站位等舞台元素。
    
    Args:
        keyword: 越剧相关关键词，如"园林场景"、"书房场景"、"战场"等舞台背景，
                 或"牡丹亭"、"梁祝"等具体剧目场景，或"夜晚"、"春天"、"花园"等氛围描述
        size: 图片尺寸，可选"2K"或"4K"，默认为"2K"
    
    Returns:
        包含生成结果的字符串，包含图片URL或错误信息
    """
    logger.info(f"Generating Yue opera stage effect with keyword: {keyword}")
    
    try:
        ctx = _get_context("generate_yueju_stage")
        client = ImageGenerationClient(ctx=ctx)
        
        # 构建提示词
        prompt = _build_yueju_prompt(keyword, "stage")
        logger.info(f"Generated prompt: {prompt}")
        
        # 调用文生图API
        response = client.generate(
            prompt=prompt,
            size=size,
            watermark=True
        )
        
        if response.success and response.image_urls:
            image_url = response.image_urls[0]
            logger.info(f"Successfully generated stage effect: {image_url}")
            return (
                f"✅ 【越剧舞台效果图生成成功】\n\n"
                f"🎭 舞台主题：{keyword}\n"
                f"📝 提示词：{prompt}\n"
                f"🖼️ 类型：越剧舞台场景\n"
                f"📐 尺寸：{size}\n"
                f"🔗 图片链接：{image_url}\n\n"
                f"💡 提示：舞台效果图适合作为演出策划或场景设计的参考。"
            )
        else:
            error_msg = response.error_messages[0] if response.error_messages else "未知错误"
            logger.error(f"Failed to generate stage effect: {error_msg}")
            return f"❌ 【生成失败】舞台效果图生成失败，错误信息：{error_msg}"
            
    except Exception as e:
        logger.error(f"Exception while generating stage effect: {str(e)}")
        return f"❌ 【生成失败】生成越剧舞台效果图时发生异常：{str(e)}"
