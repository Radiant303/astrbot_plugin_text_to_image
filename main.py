import base64

import httpx

import astrbot.api.message_components as Comp
from astrbot.api import logger
from astrbot.api.event import AstrMessageEvent, filter
from astrbot.api.star import Context, Star, register
from astrbot.core.config import AstrBotConfig


@register("text_to_image", "Radiant303", "长文本自动转图片发送", "2.3.0")
class T2IPlugin(Star):
    def __init__(self, context: Context, config: AstrBotConfig):
        super().__init__(context)
        # --- 配置读取与防御性校验 ---
        self.enable_words = config.get("enable_words", 150)
        self.base_url = config.get("base_url", "https://md.guoliguoli.cc/generate")

        try:
            self.timeout = max(1, int(config.get("timeout", 30)))
        except (TypeError, ValueError):
            self.timeout = 30

    @filter.on_decorating_result()
    async def on_decorating_result(self, event: AstrMessageEvent):
        try:
            # 1. 防御性校验：确保 result 和 chain 有效
            result = event.get_result()
            if not result or not hasattr(result, "chain") or result.chain is None:
                return

            chain = result.chain

            # 2. 严格提取并拼接所有 Plain 组件中的文本
            text_parts = []
            for component in chain:
                if hasattr(component, "text") and component.text:
                    if isinstance(component.text, str):
                        text_parts.append(component.text)
                    else:
                        try:
                            text_parts.append(str(component.text))
                        except Exception:
                            continue

            if not text_parts:
                return

            full_text = "".join(text_parts).strip()

            # 3. 判断有效字数是否达到触发阈值
            if len(full_text) >= self.enable_words:
                logger.info(f"[T2I] 校验通过，文本长度为 {len(full_text)}，触发转图...")

                # 4. 异步请求接口获取图片的二进制数据
                img_bytes = await self.get_png_bytes(full_text)

                if not img_bytes:
                    logger.error("[T2I] 请求图片字节失败，保持原文字发送。")
                    return

                # 5. 核心逻辑：清空原文字链
                chain.clear()

                try:
                    # 6. 直接在内存中将图片字节计算为 base64 字符串
                    base64_str = base64.b64encode(img_bytes).decode("utf-8")

                    # 7. 仿照 CloneTTS 规范，直接使用内存 Base64 构建 Image 组件
                    # 完美绕过一切文件系统路径与校验 Bug
                    chain.append(Comp.Image.fromBase64(base64_str))

                    logger.info(
                        "[T2I] 转换成功！已通过 fromBase64 实现纯内存安全发图。"
                    )
                except Exception as e:
                    logger.error(f"[T2I] 组装图片组件失败: {e}，触发降级兜底还原文本。")
                    # 如果发生意料之外的错误，还原文本，保证消息不丢失
                    chain.append(Comp.Plain(full_text))

        except Exception as e:
            logger.error(f"Error in T2I on_decorating_result: {e}")

    async def get_png_bytes(self, content: str) -> bytes:
        """异步请求接口，直接返回图片二进制数据"""
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    self.base_url,
                    content=content.encode("utf-8"),
                    headers={"Content-Type": "text/plain; charset=utf-8"},
                )
                if response.status_code == 200:
                    return response.content  # 返回内存中的字节流
                else:
                    logger.error(f"[T2I] 接口异常，状态码: {response.status_code}")
                    return b""
        except Exception as e:
            logger.error(f"[T2I] 请求发生异常: {e}")
            return b""
