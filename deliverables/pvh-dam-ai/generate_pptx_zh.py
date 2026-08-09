#!/usr/bin/env python3
"""生成《PVH DAM AI能力扩展方案》中文版企业汇报PPT。"""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.oxml import parse_xml
from pptx.util import Inches, Pt

A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"

NAVY = RGBColor(0x0B, 0x1F, 0x3A)
INK = RGBColor(0x11, 0x11, 0x14)
CHARCOAL = RGBColor(0x2A, 0x2E, 0x35)
SLATE = RGBColor(0x5B, 0x63, 0x70)
MUTED = RGBColor(0x8A, 0x91, 0x9C)
LINE = RGBColor(0xE6, 0xE8, 0xEC)
SOFT = RGBColor(0xF5, 0xF6, 0xF8)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
ACCENT = RGBColor(0x1F, 0x4B, 0x99)
TEAL = RGBColor(0x2F, 0x6F, 0x7E)
OK = RGBColor(0x2F, 0x6B, 0x4F)
WARN = RGBColor(0xA6, 0x7C, 0x2A)
RISK = RGBColor(0x8F, 0x3A, 0x3A)

W, H = Inches(13.333), Inches(7.5)
MARGIN_L = Inches(0.7)
CONTENT_W = Inches(11.933)
FONT = "Microsoft YaHei"


def set_run(run, size=14, bold=False, color=INK, font=FONT):
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    rPr = run._r.get_or_add_rPr()
    ea = rPr.find(qn("a:ea"))
    if ea is None:
        ea = parse_xml(f'<a:ea xmlns:a="{A_NS}" typeface="{FONT}"/>')
        rPr.append(ea)
    else:
        ea.set("typeface", FONT)
    latin = rPr.find(qn("a:latin"))
    if latin is None:
        latin = parse_xml(f'<a:latin xmlns:a="{A_NS}" typeface="{FONT}"/>')
        rPr.append(latin)
    else:
        latin.set("typeface", FONT)


def add_textbox(slide, left, top, width, height, text, *, size=14, bold=False, color=INK, align=PP_ALIGN.LEFT, font=FONT, anchor=MSO_ANCHOR.TOP):
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame
    tf.word_wrap = True
    try:
        tf.auto_size = None
    except Exception:
        pass
    try:
        tf.anchor = anchor
    except Exception:
        pass
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    set_run(run, size=size, bold=bold, color=color, font=font)
    return box


def fill_solid(shape, color: RGBColor):
    shape.fill.solid()
    shape.fill.fore_color.rgb = color


def no_line(shape):
    shape.line.fill.background()


def rect(slide, left, top, width, height, color, *, line=None):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
    fill_solid(shape, color)
    if line is None:
        no_line(shape)
    else:
        shape.line.color.rgb = line
        shape.line.width = Pt(1)
    return shape


def round_rect(slide, left, top, width, height, color, *, line=None):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    fill_solid(shape, color)
    try:
        shape.adjustments[0] = 0.08
    except Exception:
        pass
    if line is None:
        no_line(shape)
    else:
        shape.line.color.rgb = line
        shape.line.width = Pt(1)
    return shape


def thin_line(slide, left, top, width, color=LINE):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, Pt(1))
    fill_solid(shape, color)
    no_line(shape)
    return shape


def page_chrome(slide, chapter: str, page: str, *, dark=False):
    if not dark:
        rect(slide, 0, 0, W, Inches(0.08), NAVY)
        add_textbox(slide, MARGIN_L, Inches(7.12), Inches(8), Inches(0.28), chapter, size=10, color=MUTED)
        add_textbox(slide, Inches(10.2), Inches(7.12), Inches(2.4), Inches(0.28), page, size=10, color=MUTED, align=PP_ALIGN.RIGHT)
    else:
        add_textbox(slide, MARGIN_L, Inches(7.12), Inches(8), Inches(0.28), chapter, size=10, color=RGBColor(0x9A, 0xA3, 0xB0))
        add_textbox(slide, Inches(10.2), Inches(7.12), Inches(2.4), Inches(0.28), page, size=10, color=RGBColor(0x9A, 0xA3, 0xB0), align=PP_ALIGN.RIGHT)


def slide_title(slide, title, subtitle=None, top=Inches(0.32)):
    add_textbox(slide, MARGIN_L, top, CONTENT_W, Inches(0.5), title, size=26, bold=True, color=NAVY)
    if subtitle:
        add_textbox(slide, MARGIN_L, top + Inches(0.45), CONTENT_W, Inches(0.4), subtitle, size=13, color=SLATE)


def card(slide, left, top, width, height, *, fill=SOFT, line=LINE):
    return round_rect(slide, left, top, width, height, fill, line=line)


def notes(slide, text: str):
    slide.notes_slide.notes_text_frame.text = text


def bullet_block(slide, left, top, width, height, items, *, size=13, color=CHARCOAL, title=None, title_color=NAVY):
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame
    tf.word_wrap = True
    first = True
    if title:
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT
        run = p.add_run()
        run.text = title
        set_run(run, size=size + 1, bold=True, color=title_color)
        first = False
    for i, item in enumerate(items):
        if first and i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.alignment = PP_ALIGN.LEFT
        p.space_after = Pt(6)
        run = p.add_run()
        run.text = f"·  {item}"
        set_run(run, size=size, color=color)
    return box


def make_prs() -> Presentation:
    prs = Presentation()
    prs.slide_width = W
    prs.slide_height = H
    blank = prs.slide_layouts[6]

    # ========== 01 封面 ==========
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, WHITE)
    rect(s, 0, 0, Inches(0.18), H, NAVY)
    panels = [
        (Inches(8.6), Inches(0.9), Inches(1.9), Inches(2.4), NAVY),
        (Inches(10.7), Inches(0.9), Inches(1.9), Inches(1.5), CHARCOAL),
        (Inches(8.6), Inches(3.5), Inches(1.9), Inches(1.5), ACCENT),
        (Inches(10.7), Inches(2.6), Inches(1.9), Inches(2.4), TEAL),
    ]
    for l, t, w, h, c in panels:
        round_rect(s, l, t, w, h, c)
    tags = [
        (Inches(8.8), Inches(1.15), "智能标签"),
        (Inches(10.9), Inches(1.15), "智能搜索"),
        (Inches(8.8), Inches(3.7), "品牌合规"),
        (Inches(10.9), Inches(2.85), "资产洞察"),
    ]
    for l, t, txt in tags:
        round_rect(s, l, t, Inches(1.5), Inches(0.32), WHITE)
        add_textbox(s, l, t + Inches(0.02), Inches(1.5), Inches(0.28), txt, size=11, bold=True, color=NAVY, align=PP_ALIGN.CENTER)

    add_textbox(s, Inches(0.9), Inches(1.55), Inches(7.2), Inches(0.35), "PVH  ·  数字资产战略方案", size=12, bold=True, color=ACCENT)
    add_textbox(s, Inches(0.9), Inches(2.1), Inches(7.4), Inches(1.0), "PVH DAM AI能力扩展方案", size=32, bold=True, color=NAVY)
    add_textbox(s, Inches(0.9), Inches(3.25), Inches(7.2), Inches(0.4), "从数字资产管理迈向AI驱动的数字资产智能平台", size=15, color=CHARCOAL)
    add_textbox(s, Inches(0.9), Inches(3.7), Inches(7.2), Inches(0.35), "From Digital Asset Management to Digital Asset Intelligence", size=12, color=SLATE)
    thin_line(s, Inches(0.9), Inches(4.25), Inches(2.2), ACCENT)
    add_textbox(s, Inches(0.9), Inches(4.5), Inches(7.2), Inches(0.8), "在现有DAM基础上扩展AI能力，减少人工操作、提升检索与治理效率，\n并进一步释放数字资产的运营价值。", size=13, color=SLATE)
    add_textbox(s, Inches(0.9), Inches(6.5), Inches(7.2), Inches(0.3), "企业级正式汇报材料  |  内部讨论稿", size=11, color=MUTED)
    notes(s, "开场说明：本次不是重建DAM，而是在现有平台上扩展AI能力层。故事线：存储→理解→治理→发现→激活→优化。")

    # ========== 02 执行摘要 ==========
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, WHITE)
    page_chrome(s, "第一章  ·  为什么DAM需要AI", "02 / 22")
    slide_title(s, "AI正在重新定义DAM的价值边界", "过去帮助企业「管理素材」；AI让DAM「理解素材」；下一步帮助企业「运营素材价值」。")

    card(s, MARGIN_L, Inches(1.5), Inches(5.7), Inches(3.15), fill=SOFT)
    card(s, Inches(6.95), Inches(1.5), Inches(5.7), Inches(3.15), fill=NAVY)
    add_textbox(s, Inches(0.95), Inches(1.7), Inches(5.2), Inches(0.35), "传统DAM解决", size=16, bold=True, color=NAVY)
    for i, t in enumerate(["存储", "组织与分类", "搜索", "分享"]):
        add_textbox(s, Inches(0.95), Inches(2.25) + Inches(0.5) * i, Inches(5.2), Inches(0.4), f"{i+1:02d}   {t}", size=18, color=CHARCOAL)
    add_textbox(s, Inches(7.2), Inches(1.7), Inches(5.2), Inches(0.35), "AI DAM进一步解决", size=16, bold=True, color=WHITE)
    for i, t in enumerate(["理解内容", "治理风险", "智能推荐", "流程自动化", "持续优化"]):
        add_textbox(s, Inches(7.2), Inches(2.2) + Inches(0.4) * i, Inches(5.2), Inches(0.35), f"{i+1:02d}   {t}", size=15, color=WHITE)

    vals = [
        ("效率提升", "减少重复人工操作"),
        ("体验优化", "降低DAM使用门槛"),
        ("治理加强", "强化品牌、版权与资产治理"),
        ("智能运营", "提升数字资产利用价值"),
    ]
    for i, (a, b) in enumerate(vals):
        left = MARGIN_L + Inches(3.05) * i
        card(s, left, Inches(4.95), Inches(2.9), Inches(1.55))
        add_textbox(s, left + Inches(0.2), Inches(5.15), Inches(2.5), Inches(0.35), a, size=14, bold=True, color=ACCENT)
        add_textbox(s, left + Inches(0.2), Inches(5.6), Inches(2.5), Inches(0.6), b, size=13, color=CHARCOAL)
    notes(s, "先对齐认知：AI不是功能清单，而是价值边界扩展。四大价值贯穿全文。")

    # ========== 03 六大挑战 ==========
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, WHITE)
    page_chrome(s, "第一章  ·  为什么DAM需要AI", "03 / 22")
    slide_title(s, "数字资产规模持续增长，人工管理模式正在触碰效率边界", "DAM的瓶颈正在从「有没有系统」，转向「如何高效理解和运营资产」。")

    challenges = [
        ("01", "资产规模", "Campaign、产品、电商、门店、社交媒体等素材持续累积，人工处理难以同步扩容。"),
        ("02", "元数据质量", "大量信息依赖人工填写，字段完整度与标签一致性参差不齐。"),
        ("03", "检索困难", "用户往往不知道文件名、标签、SKU或具体目录，关键词搜索越来越难命中。"),
        ("04", "审批负担", "大量重复审核依赖人工，风险识别缺少统一辅助。"),
        ("05", "品牌与版权", "品牌规范与版权规则更复杂，分享前风险依赖个人经验判断。"),
        ("06", "资产利用率", "知道资产有多少，却不清楚哪些有价值、可复用、应归档或淘汰。"),
    ]
    for i, (num, title, body) in enumerate(challenges):
        col, row = i % 3, i // 3
        left = MARGIN_L + Inches(4.05) * col
        top = Inches(1.5) + Inches(2.45) * row
        card(s, left, top, Inches(3.9), Inches(2.25))
        add_textbox(s, left + Inches(0.25), top + Inches(0.25), Inches(3.4), Inches(0.3), num, size=12, bold=True, color=ACCENT)
        add_textbox(s, left + Inches(0.25), top + Inches(0.55), Inches(3.4), Inches(0.35), title, size=16, bold=True, color=NAVY)
        add_textbox(s, left + Inches(0.25), top + Inches(1.05), Inches(3.4), Inches(0.95), body, size=12, color=SLATE)
    notes(s, "重点讲检索困难与资产利用率：找到难、用起来难。")

    # ========== 04 对比 ==========
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, WHITE)
    page_chrome(s, "第一章  ·  为什么DAM需要AI", "04 / 22")
    slide_title(s, "从被动资产管理到主动资产智能", "被动管理  →  智能辅助  →  主动资产智能")

    left_items = ["人工填写元数据", "人工打标签", "关键词搜索", "人工审核", "人工版权判断", "看板式报表"]
    right_items = ["AI自动元数据", "AI自动标签", "语义与意图搜索", "AI预检", "AI版权与分享守护", "AI资产洞察"]
    card(s, MARGIN_L, Inches(1.5), Inches(5.2), Inches(4.6), fill=SOFT)
    card(s, Inches(7.5), Inches(1.5), Inches(5.2), Inches(4.6), fill=NAVY)
    add_textbox(s, Inches(0.95), Inches(1.7), Inches(4.6), Inches(0.4), "传统DAM", size=18, bold=True, color=NAVY)
    add_textbox(s, Inches(7.75), Inches(1.7), Inches(4.6), Inches(0.4), "AI驱动的DAM", size=18, bold=True, color=WHITE)
    for i, t in enumerate(left_items):
        add_textbox(s, Inches(0.95), Inches(2.35) + Inches(0.5) * i, Inches(4.6), Inches(0.4), t, size=15, color=CHARCOAL)
    for i, t in enumerate(right_items):
        add_textbox(s, Inches(7.75), Inches(2.35) + Inches(0.5) * i, Inches(4.6), Inches(0.4), t, size=15, color=WHITE)
    rect(s, Inches(6.15), Inches(3.35), Inches(1.05), Inches(0.9), ACCENT)
    add_textbox(s, Inches(6.15), Inches(3.55), Inches(1.05), Inches(0.5), "→", size=28, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    notes(s, "强调不是替代人，而是把重复劳动交给AI，人聚焦确认与决策。")

    # ========== 05 蓝图 ==========
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, WHITE)
    page_chrome(s, "第二章  ·  AI总体蓝图", "05 / 22")
    slide_title(s, "AI贯穿数字资产完整生命周期", "上方统一入口：DAM智能助手；底层为企业AI知识与治理层。")

    round_rect(s, MARGIN_L, Inches(1.4), CONTENT_W, Inches(0.55), NAVY)
    add_textbox(s, MARGIN_L, Inches(1.5), CONTENT_W, Inches(0.4), "DAM智能助手  ·  数字资产工作的统一AI入口", size=14, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

    stages = [
        ("创建/\n上传", SOFT, NAVY),
        ("AI智能\n入库", ACCENT, WHITE),
        ("AI质量与\n品牌检测", TEAL, WHITE),
        ("AI审批\n助手", NAVY, WHITE),
        ("DAM\n素材库", SOFT, NAVY),
        ("AI搜索与\n发现", ACCENT, WHITE),
        ("AI版权与\n智能分享", TEAL, WHITE),
        ("AI资产\n洞察", NAVY, WHITE),
    ]
    for i, (label, bg, fg) in enumerate(stages):
        left = MARGIN_L + Inches(1.48) * i
        round_rect(s, left, Inches(2.25), Inches(1.35), Inches(1.35), bg, line=LINE if bg == SOFT else None)
        add_textbox(s, left, Inches(2.55), Inches(1.35), Inches(0.9), label, size=11, bold=True, color=fg, align=PP_ALIGN.CENTER)
        if i < len(stages) - 1:
            add_textbox(s, left + Inches(1.2), Inches(2.7), Inches(0.35), Inches(0.4), "→", size=14, color=MUTED, align=PP_ALIGN.CENTER)

    add_textbox(s, MARGIN_L, Inches(3.9), CONTENT_W, Inches(0.35), "生命周期闭环：存储 → 理解 → 治理 → 发现 → 激活 → 优化", size=13, bold=True, color=CHARCOAL, align=PP_ALIGN.CENTER)

    round_rect(s, MARGIN_L, Inches(4.45), CONTENT_W, Inches(2.05), SOFT, line=LINE)
    add_textbox(s, Inches(0.95), Inches(4.65), Inches(11.5), Inches(0.35), "企业AI知识与治理层", size=15, bold=True, color=NAVY)
    kitems = ["品牌规范", "标签体系", "审批规则", "版权政策", "渠道规范", "产品知识", "权限模型", "审计轨迹"]
    for i, k in enumerate(kitems):
        col, row = i % 4, i // 4
        left = Inches(0.95) + Inches(2.95) * col
        top = Inches(5.2) + Inches(0.5) * row
        round_rect(s, left, top, Inches(2.75), Inches(0.4), WHITE, line=LINE)
        add_textbox(s, left, top + Inches(0.05), Inches(2.75), Inches(0.3), k, size=12, color=CHARCOAL, align=PP_ALIGN.CENTER)
    notes(s, "蓝图页讲清三点：AI嵌入生命周期；智能助手是统一入口；知识与治理层是底座。")

    # ========== 06 能力全景 ==========
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, WHITE)
    page_chrome(s, "第二章  ·  AI总体蓝图", "06 / 22")
    slide_title(s, "PVH DAM AI能力全景", "六大能力域协同，形成从理解到运营的完整闭环。")

    domains = [
        ("1  资产理解", ["AI识图 / OCR", "视频与文档理解", "元数据提取", "SKU / 内容标签"]),
        ("2  资产治理", ["重复 / 相似检测", "图片与视频质检", "品牌合规", "版权与敏感内容"]),
        ("3  智能流程", ["审批助手", "风险排序", "审批摘要与建议", "任务助手 / 提醒"]),
        ("4  搜索与发现", ["自然语言搜索", "语义 / 以图搜图", "跨模态搜索", "智能推荐"]),
        ("5  资产智能", ["使用与热度分析", "低效资产识别", "内容趋势与缺口", "生命周期建议"]),
        ("6  DAM智能助手", ["素材与业务问答", "任务创建辅助", "审批与数据查询", "批量操作助手"]),
    ]
    for i, (title, items) in enumerate(domains):
        col, row = i % 3, i // 3
        left = MARGIN_L + Inches(4.05) * col
        top = Inches(1.45) + Inches(2.55) * row
        card(s, left, top, Inches(3.9), Inches(2.35))
        add_textbox(s, left + Inches(0.22), top + Inches(0.2), Inches(3.45), Inches(0.4), title, size=14, bold=True, color=NAVY)
        bullet_block(s, left + Inches(0.22), top + Inches(0.7), Inches(3.45), Inches(1.5), items, size=12)
    notes(s, "先看全貌，再强调分阶段落地，避免听众以为一次上齐全部能力。")

    # ========== 07 智能入库 ==========
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, WHITE)
    page_chrome(s, "第三章  ·  核心AI能力", "07 / 22")
    slide_title(s, "AI智能入库", "从人工填写元数据，升级为AI理解素材后由人确认。")

    card(s, MARGIN_L, Inches(1.45), Inches(5.7), Inches(4.9))
    card(s, Inches(6.95), Inches(1.45), Inches(5.7), Inches(4.9), fill=NAVY)
    add_textbox(s, Inches(0.95), Inches(1.65), Inches(5.2), Inches(0.35), "当前流程", size=14, bold=True, color=ACCENT)
    for i, t in enumerate(["上传素材", "人工填写元数据", "人工打标签", "人工检查", "提交入库"]):
        add_textbox(s, Inches(0.95), Inches(2.2) + Inches(0.55) * i, Inches(5.2), Inches(0.4), t, size=16, color=CHARCOAL)
        if i < 4:
            add_textbox(s, Inches(0.95), Inches(2.5) + Inches(0.55) * i, Inches(5.2), Inches(0.25), "↓", size=12, color=MUTED)

    add_textbox(s, Inches(7.2), Inches(1.65), Inches(5.2), Inches(0.35), "AI增强后", size=14, bold=True, color=WHITE)
    add_textbox(s, Inches(7.2), Inches(2.1), Inches(5.2), Inches(1.1), "上传 → AI内容理解\n自动识别：品牌 / 产品 / SKU候选 /\n品类 / 颜色 / 人物 / 场景 / 季节 /\nCampaign / 横竖版 / 文字 / Logo", size=12, color=WHITE)
    add_textbox(s, Inches(7.2), Inches(3.35), Inches(5.2), Inches(0.7), "自动生成：元数据 · 标签 · 标题 · 描述\n用户确认 → 提交入库", size=13, color=WHITE)
    round_rect(s, Inches(7.2), Inches(4.3), Inches(5.1), Inches(1.6), RGBColor(0x14, 0x2F, 0x52))
    add_textbox(s, Inches(7.4), Inches(4.5), Inches(4.7), Inches(1.3), "核心原则\nAI建议 + 人工确认\nAI不直接改写企业核心数据，关键结果需用户确认。", size=13, color=WHITE)
    notes(s, "讲清体验：上传后看到建议字段，确认即可。强调人工确认，打消乱改数据顾虑。")

    # ========== 08 元数据与标签 ==========
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, WHITE)
    page_chrome(s, "第三章  ·  核心AI能力", "08 / 22")
    slide_title(s, "AI元数据与自动标签", "将非结构化内容转化为结构化资产数据，提升完整度、一致性与可搜性。")

    types = [
        ("图片", ["人物 / 产品 / 颜色", "场景 / Logo / 文字", "服装类型 / 构图", "背景与构图属性"]),
        ("视频", ["场景 / 人物 / 产品", "视频主题与镜头", "字幕 / 关键帧", "镜头内容摘要"]),
        ("文档", ["标题 / 摘要 / 关键词", "品牌 / Campaign", "产品与时间信息", "可检索正文要点"]),
    ]
    for i, (title, items) in enumerate(types):
        left = MARGIN_L + Inches(4.05) * i
        card(s, left, Inches(1.45), Inches(3.9), Inches(3.5))
        add_textbox(s, left + Inches(0.25), Inches(1.65), Inches(3.4), Inches(0.4), title, size=18, bold=True, color=NAVY)
        bullet_block(s, left + Inches(0.25), Inches(2.25), Inches(3.4), Inches(2.4), items, size=13)

    for i, t in enumerate(["提高元数据完整度", "提高标签一致性", "提高搜索能力", "减少人工维护"]):
        left = MARGIN_L + Inches(3.05) * i
        round_rect(s, left, Inches(5.25), Inches(2.9), Inches(1.15), NAVY if i % 2 == 0 else ACCENT)
        add_textbox(s, left + Inches(0.15), Inches(5.6), Inches(2.6), Inches(0.5), t, size=13, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    notes(s, "按资产类型说明差异化能力；价值落在搜索与维护成本。")

    # ========== 09 质量与去重 ==========
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, WHITE)
    page_chrome(s, "第三章  ·  核心AI能力", "09 / 22")
    slide_title(s, "AI资产质量与重复治理", "防止DAM长期运营后逐渐成为「数字资产垃圾场」。")

    card(s, MARGIN_L, Inches(1.45), Inches(5.7), Inches(3.6))
    card(s, Inches(6.95), Inches(1.45), Inches(5.7), Inches(3.6))
    add_textbox(s, Inches(0.95), Inches(1.65), Inches(5.2), Inches(0.35), "重复检测", size=16, bold=True, color=NAVY)
    bullet_block(s, Inches(0.95), Inches(2.15), Inches(5.2), Inches(2.6), [
        "完全重复 / 不同文件名重复",
        "不同压缩与尺寸版本",
        "近似重复 / 相似构图",
        "输出重复评分与建议动作",
    ], size=13)
    add_textbox(s, Inches(7.2), Inches(1.65), Inches(5.2), Inches(0.35), "质量检测", size=16, bold=True, color=NAVY)
    bullet_block(s, Inches(7.2), Inches(2.15), Inches(5.2), Inches(2.6), [
        "模糊、低分辨率、曝光异常",
        "主体截断、比例异常",
        "低质量视频与文件异常",
        "输出质量评分与建议动作",
    ], size=13)

    actions = [("保留原图", OK), ("删除重复", RISK), ("归档", SLATE), ("重新上传", WARN)]
    for i, (t, c) in enumerate(actions):
        left = MARGIN_L + Inches(3.05) * i
        round_rect(s, left, Inches(5.35), Inches(2.9), Inches(1.05), c)
        add_textbox(s, left, Inches(5.65), Inches(2.9), Inches(0.45), t, size=14, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    notes(s, "用资产膨胀痛点开场；最终清理决策仍由资产管理员确认。")

    # ========== 10 品牌合规 ==========
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, WHITE)
    page_chrome(s, "第三章  ·  核心AI能力", "10 / 22")
    slide_title(s, "AI品牌合规检测", "品牌规范从人工经验，升级为可复用的AI辅助预检。")

    checks = ["Logo", "品牌色", "字体规范", "版式布局", "构图", "产品完整性", "图片质量", "第三方Logo", "敏感内容", "渠道规格"]
    for i, t in enumerate(checks):
        col, row = i % 5, i // 5
        left = MARGIN_L + Inches(2.4) * col
        top = Inches(1.45) + Inches(0.7) * row
        round_rect(s, left, top, Inches(2.25), Inches(0.55), SOFT, line=LINE)
        add_textbox(s, left, top + Inches(0.1), Inches(2.25), Inches(0.35), t, size=12, bold=True, color=CHARCOAL, align=PP_ALIGN.CENTER)

    card(s, MARGIN_L, Inches(3.15), Inches(4.3), Inches(3.25), fill=NAVY)
    add_textbox(s, Inches(0.95), Inches(3.4), Inches(3.8), Inches(0.3), "品牌合规评分", size=13, color=WHITE)
    add_textbox(s, Inches(0.95), Inches(3.85), Inches(3.8), Inches(0.7), "92 / 100", size=36, bold=True, color=WHITE)
    add_textbox(s, Inches(0.95), Inches(4.75), Inches(3.8), Inches(1.3), "AI输出问题位置、原因与修改建议。\n\n原则：AI预检 ≠ 最终审批\n最终品牌审批仍由人完成。", size=12, color=WHITE)

    card(s, Inches(5.3), Inches(3.15), Inches(7.3), Inches(3.25))
    findings = [
        ("✓", "品牌色符合规范", OK),
        ("✓", "图片质量符合要求", OK),
        ("✓", "未发现第三方Logo", OK),
        ("⚠", "Logo安全距离不足", WARN),
        ("⚠", "社交媒体尺寸规格不符合要求", WARN),
    ]
    add_textbox(s, Inches(5.55), Inches(3.35), Inches(6.8), Inches(0.35), "AI检测结果示例", size=14, bold=True, color=NAVY)
    for i, (mark, text, c) in enumerate(findings):
        add_textbox(s, Inches(5.55), Inches(3.85) + Inches(0.4) * i, Inches(0.5), Inches(0.35), mark, size=14, bold=True, color=c)
        add_textbox(s, Inches(6.1), Inches(3.85) + Inches(0.4) * i, Inches(6.2), Inches(0.35), text, size=13, color=CHARCOAL)
    notes(s, "强调预检定位：提前提示问题，缩短驳回往返；不等于最终审批。")

    # ========== 11 审批助手 ==========
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, WHITE)
    page_chrome(s, "第三章  ·  核心AI能力", "11 / 22")
    slide_title(s, "AI审批助手", "从审批操作，升级为审批决策辅助。")

    caps = [
        ("审批摘要", "自动总结素材信息，帮助审批人快速进入上下文。"),
        ("风险评分", "高风险素材优先处理，减少漏审与积压。"),
        ("审批建议", "建议通过 / 驳回 / 人工重点检查。"),
        ("相似案例", "参考历史相似审批记录，提升一致性。"),
        ("理由生成", "辅助生成结构化驳回理由。"),
        ("智能分派", "在现有权限体系内推荐合适审批人。"),
    ]
    for i, (t, b) in enumerate(caps):
        col, row = i % 3, i // 3
        left = MARGIN_L + Inches(4.05) * col
        top = Inches(1.45) + Inches(2.0) * row
        card(s, left, top, Inches(3.9), Inches(1.8))
        add_textbox(s, left + Inches(0.22), top + Inches(0.25), Inches(3.45), Inches(0.35), t, size=14, bold=True, color=NAVY)
        add_textbox(s, left + Inches(0.22), top + Inches(0.75), Inches(3.45), Inches(0.85), b, size=12, color=SLATE)

    add_textbox(s, MARGIN_L, Inches(5.65), CONTENT_W, Inches(0.7), "AI不能绕过：用户权限 · 数据权限 · 审批权限。关键动作仍在现有审批流与权限模型内执行。", size=13, bold=True, color=CHARCOAL)
    notes(s, "对审批负责人最关键：提效不越权。")

    # ========== 12 智能搜索 ==========
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, WHITE)
    page_chrome(s, "第三章  ·  核心AI能力", "12 / 22")
    slide_title(s, "AI智能搜索", "用户无需理解DAM，DAM开始理解用户。从关键词搜索迈向意图搜索。")

    round_rect(s, MARGIN_L, Inches(1.4), CONTENT_W, Inches(1.15), SOFT, line=LINE)
    add_textbox(s, Inches(0.95), Inches(1.55), Inches(11.5), Inches(0.25), "用户意图示例", size=11, bold=True, color=ACCENT)
    add_textbox(s, Inches(0.95), Inches(1.85), Inches(11.5), Inches(0.5), "「帮我找CK最近一个季度、蓝色背景、没有模特、适合门店大屏使用的横版男装产品素材。」", size=14, color=INK)

    intents = [("品牌", "CK"), ("时间", "近一季度"), ("背景", "蓝色"), ("模特", "无"), ("用途", "门店大屏"), ("版式", "横版"), ("品类", "男装")]
    for i, (k, v) in enumerate(intents):
        left = MARGIN_L + Inches(1.7) * i
        round_rect(s, left, Inches(2.8), Inches(1.6), Inches(0.85), NAVY if i % 2 == 0 else ACCENT)
        add_textbox(s, left, Inches(2.9), Inches(1.6), Inches(0.3), k, size=10, color=WHITE, align=PP_ALIGN.CENTER)
        add_textbox(s, left, Inches(3.2), Inches(1.6), Inches(0.3), v, size=12, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

    modes = ["自然语言搜索", "语义搜索", "以图搜图", "OCR搜索", "相似素材", "视频内容搜索", "文档内容搜索", "跨模态搜索"]
    for i, m in enumerate(modes):
        col, row = i % 4, i // 4
        left = MARGIN_L + Inches(3.05) * col
        top = Inches(4.0) + Inches(0.85) * row
        card(s, left, top, Inches(2.9), Inches(0.7))
        add_textbox(s, left, top + Inches(0.18), Inches(2.9), Inches(0.35), m, size=13, bold=True, color=CHARCOAL, align=PP_ALIGN.CENTER)

    add_textbox(s, MARGIN_L, Inches(5.9), CONTENT_W, Inches(0.45), "AI结合元数据检索 · 语义检索 · 向量检索 · 视觉理解返回结果。", size=13, color=SLATE)
    notes(s, "体验高潮页：现场读查询并拆意图，强调降低分类体系学习成本。")

    # ========== 13 版权与分享 ==========
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, WHITE)
    page_chrome(s, "第三章  ·  核心AI能力", "13 / 22")
    slide_title(s, "AI版权与智能分享守护", "从用户自己判断权限，升级为分享前的AI风险辅助判断。")

    factors = ["版权信息", "到期日期", "区域限制", "渠道限制", "品牌范围", "接收方", "用户权限", "分享类型"]
    for i, f in enumerate(factors):
        col, row = i % 4, i // 4
        left = MARGIN_L + Inches(3.05) * col
        top = Inches(1.45) + Inches(0.7) * row
        round_rect(s, left, top, Inches(2.9), Inches(0.55), SOFT, line=LINE)
        add_textbox(s, left, top + Inches(0.12), Inches(2.9), Inches(0.35), f, size=13, bold=True, color=CHARCOAL, align=PP_ALIGN.CENTER)

    card(s, MARGIN_L, Inches(3.15), Inches(7.4), Inches(3.25), fill=NAVY)
    add_textbox(s, Inches(0.95), Inches(3.35), Inches(6.9), Inches(0.35), "AI分享建议示例", size=15, bold=True, color=WHITE)
    add_textbox(s, Inches(0.95), Inches(3.9), Inches(6.9), Inches(2.1), "推荐：仅查看 · 有效期14天 · 开启动态水印 · 关闭外部下载\n\n原因：该素材将在20天后版权到期。\n\n可选策略：仅查看 / 允许下载 / 水印 /\n有效期 / 密码 / 外部分享控制", size=13, color=WHITE)

    card(s, Inches(8.4), Inches(3.15), Inches(4.2), Inches(3.25))
    add_textbox(s, Inches(8.65), Inches(3.45), Inches(3.7), Inches(0.4), "核心价值", size=14, bold=True, color=ACCENT)
    add_textbox(s, Inches(8.65), Inches(4.05), Inches(3.7), Inches(1.9), "分享前预防风险\n\n在分享发生前识别版权、区域、渠道与接收方风险，降低事后追责成本。", size=14, color=CHARCOAL)
    notes(s, "强调建议可解释、需用户确认、不旁路权限。")

    # ========== 14 资产智能 ==========
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, WHITE)
    page_chrome(s, "第三章  ·  核心AI能力", "14 / 22")
    slide_title(s, "AI资产智能洞察", "从看板「发生了什么」，升级到「为什么」与「下一步做什么」。")

    steps = [("数据", SOFT, NAVY), ("洞察", ACCENT, WHITE), ("建议", TEAL, WHITE), ("行动", NAVY, WHITE)]
    for i, (t, bg, fg) in enumerate(steps):
        left = MARGIN_L + Inches(3.05) * i
        round_rect(s, left, Inches(1.45), Inches(2.9), Inches(0.7), bg, line=LINE if bg == SOFT else None)
        add_textbox(s, left, Inches(1.6), Inches(2.9), Inches(0.4), t, size=15, bold=True, color=fg, align=PP_ALIGN.CENTER)
        if i < 3:
            add_textbox(s, left + Inches(2.7), Inches(1.55), Inches(0.4), Inches(0.4), "→", size=14, color=MUTED)

    insights = [
        "过去90天共有2,300个Campaign素材，其中36%从未被下载。",
        "目前发现286组高度相似资产，建议进行资产清理。",
        "蓝色背景产品图最近30天下载增长明显。",
        "某Campaign大量素材即将到期，但当前仍被频繁使用。",
        "目前缺少适用于移动端社交媒体渠道的竖版素材。",
    ]
    for i, text in enumerate(insights):
        top = Inches(2.45) + Inches(0.7) * i
        card(s, MARGIN_L, top, CONTENT_W, Inches(0.6))
        add_textbox(s, Inches(0.95), top + Inches(0.12), Inches(11.5), Inches(0.4), text, size=13, color=CHARCOAL)
    notes(s, "示例为场景化叙述，不宣称已有真实生产KPI。目标是把资产数据变成资产决策。")

    # ========== 15 任务助手 ==========
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, WHITE)
    page_chrome(s, "第三章  ·  核心AI能力", "15 / 22")
    slide_title(s, "AI任务助手", "用自然语言完成复杂任务配置，并持续跟踪进度与风险。")

    round_rect(s, MARGIN_L, Inches(1.4), CONTENT_W, Inches(1.2), SOFT, line=LINE)
    add_textbox(s, Inches(0.95), Inches(1.55), Inches(11.5), Inches(0.25), "自然语言请求", size=11, bold=True, color=ACCENT)
    add_textbox(s, Inches(0.95), Inches(1.9), Inches(11.5), Inches(0.5), "「创建一个CK秋季Campaign素材收集任务，让华东区域门店在8月30日前，每家上传5张门店陈列图片。」", size=14, color=INK)

    fields = [("任务名称", "CK秋季Campaign门店陈列采集"), ("目标用户", "华东区域门店"), ("素材要求", "门店陈列图片"), ("数量要求", "每店5张"), ("截止日期", "8月30日"), ("任务说明", "AI自动生成任务描述")]
    for i, (k, v) in enumerate(fields):
        col, row = i % 3, i // 3
        left = MARGIN_L + Inches(4.05) * col
        top = Inches(2.9) + Inches(1.35) * row
        card(s, left, top, Inches(3.9), Inches(1.15))
        add_textbox(s, left + Inches(0.2), top + Inches(0.2), Inches(3.5), Inches(0.3), k, size=11, bold=True, color=ACCENT)
        add_textbox(s, left + Inches(0.2), top + Inches(0.55), Inches(3.5), Inches(0.4), v, size=13, color=CHARCOAL)

    extras = ["进度汇总", "缺失素材", "延期风险", "智能提醒", "任务建议"]
    for i, e in enumerate(extras):
        left = MARGIN_L + Inches(2.4) * i
        round_rect(s, left, Inches(5.85), Inches(2.25), Inches(0.5), NAVY)
        add_textbox(s, left, Inches(5.95), Inches(2.25), Inches(0.35), e, size=11, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    notes(s, "门店与区域运营场景：AI生成任务结构→用户确认→系统创建。")

    # ========== 16 DAM智能助手 ==========
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, WHITE)
    page_chrome(s, "第三章  ·  核心AI能力", "16 / 22")
    slide_title(s, "DAM智能助手", "数字资产工作的统一AI入口，连接资产、审批、任务与洞察。")

    qs = [
        "帮我找和这张图相似的素材。",
        "哪些Campaign素材最近下载最多？",
        "哪些素材下个月版权到期？",
        "帮我创建一个素材上传任务。",
        "这张素材为什么被驳回？",
        "最近一个月哪个区域素材使用最活跃？",
        "帮我找一年没有被使用过的素材。",
    ]
    left_qs, right_qs = qs[:4], qs[4:]
    for i, q in enumerate(left_qs):
        top = Inches(1.45) + Inches(0.85) * i
        card(s, MARGIN_L, top, Inches(5.9), Inches(0.7))
        add_textbox(s, Inches(0.95), top + Inches(0.18), Inches(5.4), Inches(0.4), f"「{q}」", size=12, color=CHARCOAL)
    for i, q in enumerate(right_qs):
        top = Inches(1.45) + Inches(0.85) * i
        card(s, Inches(7.0), top, Inches(5.6), Inches(0.7))
        add_textbox(s, Inches(7.25), top + Inches(0.18), Inches(5.1), Inches(0.4), f"「{q}」", size=12, color=CHARCOAL)

    for i, t in enumerate(["提问", "建议", "确认", "执行"]):
        left = MARGIN_L + Inches(3.05) * i
        round_rect(s, left, Inches(5.15), Inches(2.9), Inches(0.7), NAVY if i != 2 else ACCENT)
        add_textbox(s, left, Inches(5.3), Inches(2.9), Inches(0.4), t, size=15, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_textbox(s, MARGIN_L, Inches(6.1), CONTENT_W, Inches(0.4), "连接资产 · 搜索 · 审批 · 任务 · 分析 · 品牌知识 · 版权 · DAM功能。关键动作必须经用户确认。", size=12, color=SLATE)
    notes(s, "收束产品叙事：一个入口覆盖多模块；确认式执行建立信任。")

    # ========== 17 知识层 ==========
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, WHITE)
    page_chrome(s, "第四章  ·  AI治理与架构", "17 / 22")
    slide_title(s, "企业级AI知识底座", "AI不能脱离企业知识自由判断；所有业务建议需基于统一知识底座。")

    knowledge = [
        "品牌规范", "DAM业务规则", "标签体系", "审批规则",
        "版权政策", "渠道规格", "产品知识", "操作手册 / FAQ",
    ]
    for i, k in enumerate(knowledge):
        col, row = i % 4, i // 4
        left = MARGIN_L + Inches(3.05) * col
        top = Inches(1.5) + Inches(1.1) * row
        card(s, left, top, Inches(2.9), Inches(0.9), fill=SOFT)
        add_textbox(s, left, top + Inches(0.28), Inches(2.9), Inches(0.4), k, size=13, bold=True, color=NAVY, align=PP_ALIGN.CENTER)

    chain = ["企业知识", "AI判断", "给出建议", "人工决策", "执行动作"]
    for i, t in enumerate(chain):
        left = MARGIN_L + Inches(2.4) * i
        round_rect(s, left, Inches(4.15), Inches(2.2), Inches(0.85), NAVY if i % 2 == 0 else ACCENT)
        add_textbox(s, left, Inches(4.35), Inches(2.2), Inches(0.45), t, size=13, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
        if i < len(chain) - 1:
            add_textbox(s, left + Inches(2.05), Inches(4.35), Inches(0.4), Inches(0.4), "→", size=14, color=MUTED)

    add_textbox(s, MARGIN_L, Inches(5.35), CONTENT_W, Inches(1.0), "品牌规则、版权政策、渠道规范与标签体系升级后，AI判断同步基于新版本知识执行，避免「凭空推理」。", size=14, color=SLATE)
    notes(s, "对IT/数字化负责人：AI可控的关键是企业知识层与版本管理。")

    # ========== 18 治理 ==========
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, WHITE)
    page_chrome(s, "第四章  ·  AI治理与架构", "18 / 22")
    slide_title(s, "企业级AI治理", "落地底线：权限继承、人机协同、可审计、可追溯、可监控。")

    gov = [
        ("权限感知", "AI继承DAM现有用户、数据与功能权限，不形成旁路。"),
        ("人在回路", "关键业务动作由人确认后执行，AI提供建议而非替代决策。"),
        ("可审计", "记录AI建议、判断依据、用户确认与最终执行动作。"),
        ("可追溯", "能够解释「为什么AI这样判断」。"),
        ("知识版本管控", "品牌规则升级后，可定位AI使用的知识版本。"),
        ("模型持续监控", "持续评估准确率、误报/漏报、采纳率与人工修正率。"),
    ]
    for i, (t, b) in enumerate(gov):
        col, row = i % 3, i // 3
        left = MARGIN_L + Inches(4.05) * col
        top = Inches(1.45) + Inches(2.4) * row
        card(s, left, top, Inches(3.9), Inches(2.15))
        add_textbox(s, left + Inches(0.22), top + Inches(0.3), Inches(3.45), Inches(0.4), t, size=14, bold=True, color=NAVY)
        add_textbox(s, left + Inches(0.22), top + Inches(0.9), Inches(3.45), Inches(1.0), b, size=12, color=SLATE)
    notes(s, "治理页建立信任；可提Pilot KPI框架，不编造提升百分比。")

    # ========== 19 端到端对比 ==========
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, WHITE)
    page_chrome(s, "第五章  ·  建设路线与业务价值", "19 / 22")
    slide_title(s, "AI重构DAM业务体验", "更少人工 · 更好质量 · 更快发现 · 更低风险 · 更高利用率")

    before = ["上传", "人工元数据", "人工标签", "人工检查", "人工审批", "关键词搜索", "人工版权判断", "看板报表"]
    after = ["上传", "AI内容理解", "AI元数据与标签", "AI质量与品牌预检", "AI辅助审批", "语义与意图搜索", "AI版权守护", "AI资产智能洞察"]

    card(s, MARGIN_L, Inches(1.45), Inches(5.7), Inches(5.05), fill=SOFT)
    card(s, Inches(6.95), Inches(1.45), Inches(5.7), Inches(5.05), fill=NAVY)
    add_textbox(s, Inches(0.95), Inches(1.65), Inches(5.2), Inches(0.35), "升级前", size=16, bold=True, color=NAVY)
    add_textbox(s, Inches(7.2), Inches(1.65), Inches(5.2), Inches(0.35), "升级后", size=16, bold=True, color=WHITE)
    for i, t in enumerate(before):
        add_textbox(s, Inches(0.95), Inches(2.2) + Inches(0.48) * i, Inches(5.2), Inches(0.4), t, size=14, color=CHARCOAL)
    for i, t in enumerate(after):
        add_textbox(s, Inches(7.2), Inches(2.2) + Inches(0.48) * i, Inches(5.2), Inches(0.4), t, size=14, color=WHITE)
    notes(s, "用一条端到端旅程收束能力章；变化是流程与体验，不是推倒重来。")

    # ========== 20 路线图 ==========
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, WHITE)
    page_chrome(s, "第五章  ·  建设路线与业务价值", "20 / 22")
    slide_title(s, "AI能力建设路线图", "不一次全部上线。分三阶段：先提效，再治理，后智能运营。")

    phases = [
        ("第一阶段", "AI提效", NAVY, ["AI自动标签", "AI元数据", "AI搜索", "AI知识库"], "降低高频人工操作"),
        ("第二阶段", "AI治理", ACCENT, ["重复检测", "质量检测", "品牌合规", "审批助手", "版权预警"], "提高资产质量与品牌治理"),
        ("第三阶段", "AI智能", TEAL, ["资产智能洞察", "AI版权与分享", "任务助手", "DAM智能助手"], "升级为智能运营平台"),
    ]
    for i, (ph, title, color, items, goal) in enumerate(phases):
        left = MARGIN_L + Inches(4.05) * i
        card(s, left, Inches(1.45), Inches(3.9), Inches(5.05))
        round_rect(s, left + Inches(0.25), Inches(1.7), Inches(3.4), Inches(0.45), color)
        add_textbox(s, left + Inches(0.25), Inches(1.77), Inches(3.4), Inches(0.35), ph, size=12, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
        add_textbox(s, left + Inches(0.25), Inches(2.35), Inches(3.4), Inches(0.4), title, size=18, bold=True, color=NAVY)
        bullet_block(s, left + Inches(0.25), Inches(2.9), Inches(3.4), Inches(2.4), items, size=13)
        add_textbox(s, left + Inches(0.25), Inches(5.65), Inches(3.4), Inches(0.5), goal, size=12, bold=True, color=ACCENT)
    notes(s, "建议Pilot优先：自动标签 + 搜索；其余按反馈排序。")

    # ========== 21 业务价值 ==========
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, WHITE)
    page_chrome(s, "第五章  ·  建设路线与业务价值", "21 / 22")
    slide_title(s, "业务价值", "不虚构ROI数字；以可衡量的业务结果与试点KPI表达价值。")

    vals2 = [
        ("运营效率", ["减少元数据填写", "减少人工打标", "缩短搜索时间", "降低审批与任务配置负担"]),
        ("资产质量", ["提升元数据完整度", "提升标签一致性", "提升素材质量", "提升可搜性"]),
        ("风险与治理", ["降低品牌风险", "降低版权风险", "降低分享风险", "降低审批遗漏风险"]),
        ("资产利用率", ["提升发现与复用", "识别低效资产", "补齐渠道素材缺口", "优化资产生命周期"]),
    ]
    for i, (t, items) in enumerate(vals2):
        left = MARGIN_L + Inches(3.05) * i
        card(s, left, Inches(1.45), Inches(2.9), Inches(3.6))
        add_textbox(s, left + Inches(0.15), Inches(1.65), Inches(2.6), Inches(0.55), t, size=14, bold=True, color=NAVY)
        bullet_block(s, left + Inches(0.15), Inches(2.35), Inches(2.6), Inches(2.4), items, size=11)

    round_rect(s, MARGIN_L, Inches(5.3), CONTENT_W, Inches(1.2), SOFT, line=LINE)
    add_textbox(s, Inches(0.95), Inches(5.45), Inches(11.5), Inches(0.3), "试点测量 / 目标KPI示例", size=12, bold=True, color=ACCENT)
    add_textbox(s, Inches(0.95), Inches(5.85), Inches(11.5), Inches(0.5), "元数据平均处理时间 · AI标签采纳率 · 搜索Top5命中率 · 搜索零结果率 · 审批平均处理时间 · AI预检问题召回率 · 人工修改率 · AI建议采纳率 · 重复素材发现量 · 低效素材识别量", size=12, color=CHARCOAL)
    notes(s, "价值页克制：不报未经试点验证的百分比；引导甲方共同定义成功标准。")

    # ========== 22 结束页 ==========
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, NAVY)
    add_textbox(s, MARGIN_L, Inches(1.55), CONTENT_W, Inches(0.5), "从数字资产管理", size=28, bold=True, color=WHITE)
    add_textbox(s, MARGIN_L, Inches(2.1), CONTENT_W, Inches(0.5), "迈向数字资产智能", size=28, bold=True, color=WHITE)
    thin_line(s, MARGIN_L, Inches(2.8), Inches(2.4), ACCENT)
    add_textbox(s, MARGIN_L, Inches(3.1), CONTENT_W, Inches(0.9), "AI不是DAM中的一个独立功能。\nAI将逐步成为贯穿数字资产生命周期的智能能力层。", size=15, color=RGBColor(0xD0, 0xD6, 0xDE))

    pillars = ["更智能的资产管理", "更强的品牌治理", "更快的内容激活", "更高的资产价值"]
    for i, p in enumerate(pillars):
        left = MARGIN_L + Inches(3.05) * i
        round_rect(s, left, Inches(4.25), Inches(2.9), Inches(0.85), RGBColor(0x14, 0x2F, 0x52))
        add_textbox(s, left + Inches(0.1), Inches(4.45), Inches(2.7), Inches(0.5), p, size=13, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

    add_textbox(s, MARGIN_L, Inches(5.5), CONTENT_W, Inches(0.5), "让每一份资产可理解、可发现、可创造价值。", size=18, bold=True, color=WHITE)
    add_textbox(s, MARGIN_L, Inches(6.45), CONTENT_W, Inches(0.3), "PVH DAM AI能力扩展方案  ·  企业级正式汇报", size=11, color=RGBColor(0x9A, 0xA3, 0xB0))
    notes(s, "收尾回到主张；邀请讨论优先试点场景与治理要求。")

    return prs


def main():
    out = Path(__file__).resolve().parent / "PVH_DAM_AI能力扩展方案_中文版.pptx"
    prs = make_prs()
    prs.save(out)
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
