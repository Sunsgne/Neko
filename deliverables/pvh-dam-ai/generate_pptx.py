#!/usr/bin/env python3
"""Generate PVH DAM AI Capability Expansion enterprise presentation."""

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

# ---------------------------------------------------------------------------
# Visual system — fashion / enterprise consulting
# ---------------------------------------------------------------------------
NAVY = RGBColor(0x0B, 0x1F, 0x3A)
INK = RGBColor(0x11, 0x11, 0x14)
CHARCOAL = RGBColor(0x2A, 0x2E, 0x35)
SLATE = RGBColor(0x5B, 0x63, 0x70)
MUTED = RGBColor(0x8A, 0x91, 0x9C)
LINE = RGBColor(0xE6, 0xE8, 0xEC)
SOFT = RGBColor(0xF5, 0xF6, 0xF8)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
ACCENT = RGBColor(0x1F, 0x4B, 0x99)  # deep blue accent, not purple
TEAL = RGBColor(0x2F, 0x6F, 0x7E)  # restrained secondary
OK = RGBColor(0x2F, 0x6B, 0x4F)
WARN = RGBColor(0xA6, 0x7C, 0x2A)
RISK = RGBColor(0x8F, 0x3A, 0x3A)

W, H = Inches(13.333), Inches(7.5)
MARGIN_L = Inches(0.7)
MARGIN_R = Inches(0.7)
CONTENT_W = Inches(11.933)


def set_run(run, size=14, bold=False, color=INK, font="Calibri"):
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    # East Asian fallback
    rPr = run._r.get_or_add_rPr()
    ea = rPr.find(qn("a:ea"))
    if ea is None:
        ea = parse_xml(f'<a:ea xmlns:a="{A_NS}" typeface="Microsoft YaHei"/>')
        rPr.append(ea)
    else:
        ea.set("typeface", "Microsoft YaHei")


def add_textbox(slide, left, top, width, height, text, *, size=14, bold=False, color=INK, align=PP_ALIGN.LEFT, font="Calibri", anchor=MSO_ANCHOR.TOP):
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame
    tf.word_wrap = True
    try:
        tf.auto_size = None
    except Exception:
        pass
    # Prefer high-level API for vertical anchor (more compatible with PowerPoint/WPS).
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


def add_para(tf, text, *, size=14, bold=False, color=INK, align=PP_ALIGN.LEFT, space_before=0, space_after=4, font="Calibri"):
    p = tf.add_paragraph()
    p.alignment = align
    p.space_before = Pt(space_before)
    p.space_after = Pt(space_after)
    run = p.add_run()
    run.text = text
    set_run(run, size=size, bold=bold, color=color, font=font)
    return p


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
    # Less pill-like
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
    """Top subtle brand bar + page footer."""
    if not dark:
        rect(slide, 0, 0, W, Inches(0.08), NAVY)
        add_textbox(slide, MARGIN_L, Inches(7.12), Inches(8), Inches(0.28), chapter, size=10, color=MUTED)
        add_textbox(slide, Inches(10.2), Inches(7.12), Inches(2.4), Inches(0.28), page, size=10, color=MUTED, align=PP_ALIGN.RIGHT)
    else:
        add_textbox(slide, MARGIN_L, Inches(7.12), Inches(8), Inches(0.28), chapter, size=10, color=RGBColor(0x9A, 0xA3, 0xB0))
        add_textbox(slide, Inches(10.2), Inches(7.12), Inches(2.4), Inches(0.28), page, size=10, color=RGBColor(0x9A, 0xA3, 0xB0), align=PP_ALIGN.RIGHT)


def section_label(slide, left, top, text):
    add_textbox(slide, left, top, Inches(4), Inches(0.28), text.upper(), size=11, bold=True, color=ACCENT)


def slide_title(slide, title, subtitle=None, top=Inches(0.35)):
    add_textbox(slide, MARGIN_L, top, CONTENT_W, Inches(0.55), title, size=28, bold=True, color=NAVY)
    if subtitle:
        add_textbox(slide, MARGIN_L, top + Inches(0.48), CONTENT_W, Inches(0.35), subtitle, size=14, color=SLATE)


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


# ---------------------------------------------------------------------------
# Slides
# ---------------------------------------------------------------------------

def make_prs() -> Presentation:
    prs = Presentation()
    prs.slide_width = W
    prs.slide_height = H
    blank = prs.slide_layouts[6]

    # ========== 01 Cover ==========
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, WHITE)
    rect(s, 0, 0, Inches(0.18), H, NAVY)
    # Campaign wall suggestion as abstract panels
    panels = [
        (Inches(8.6), Inches(0.9), Inches(1.9), Inches(2.4), NAVY),
        (Inches(10.7), Inches(0.9), Inches(1.9), Inches(1.5), CHARCOAL),
        (Inches(8.6), Inches(3.5), Inches(1.9), Inches(1.5), ACCENT),
        (Inches(10.7), Inches(2.6), Inches(1.9), Inches(2.4), TEAL),
    ]
    for l, t, w, h, c in panels:
        round_rect(s, l, t, w, h, c)
    # floating tags on panels
    tags = [
        (Inches(8.8), Inches(1.15), "AI Tag"),
        (Inches(10.9), Inches(1.15), "Search"),
        (Inches(8.8), Inches(3.7), "Compliance"),
        (Inches(10.9), Inches(2.85), "Insight"),
    ]
    for l, t, txt in tags:
        chip = round_rect(s, l, t, Inches(1.5), Inches(0.32), WHITE)
        add_textbox(s, l, t + Inches(0.02), Inches(1.5), Inches(0.28), txt, size=11, bold=True, color=NAVY, align=PP_ALIGN.CENTER)

    add_textbox(s, Inches(0.9), Inches(1.6), Inches(7.2), Inches(0.35), "PVH  ·  DIGITAL ASSET STRATEGY", size=12, bold=True, color=ACCENT)
    add_textbox(s, Inches(0.9), Inches(2.15), Inches(7.4), Inches(1.2), "PVH DAM AI Capability Expansion", size=34, bold=True, color=NAVY)
    add_textbox(s, Inches(0.9), Inches(3.4), Inches(7.2), Inches(0.4), "From Digital Asset Management to Digital Asset Intelligence", size=16, color=CHARCOAL)
    add_textbox(s, Inches(0.9), Inches(3.9), Inches(7.2), Inches(0.35), "从数字资产管理迈向 AI 驱动的数字资产智能平台", size=14, color=SLATE)
    thin_line(s, Inches(0.9), Inches(4.5), Inches(2.2), ACCENT)
    add_textbox(s, Inches(0.9), Inches(4.75), Inches(7.2), Inches(0.7), "在现有 DAM 能力之上扩展 AI，减少人工操作、提升检索与治理效率，\n并释放数字资产的运营价值。", size=13, color=SLATE)
    add_textbox(s, Inches(0.9), Inches(6.5), Inches(7.2), Inches(0.3), "Enterprise Proposal  |  Confidential", size=11, color=MUTED)
    notes(s, "开场：说明本次不是重建 DAM，而是在现有平台上扩展 AI 能力层。强调故事线：Store → Understand → Govern → Discover → Activate → Optimize。面向业务、品牌、Digital、IT 与项目管理层，少讲模型，多讲流程变化与价值。")

    # ========== 02 Executive Summary ==========
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, WHITE)
    page_chrome(s, "Chapter 01  ·  Why AI for DAM", "02 / 22")
    slide_title(s, "AI 正在重新定义 DAM 的价值边界", "DAM 过去帮助企业「管理素材」；AI 让 DAM「理解素材」；下一阶段帮助企业「运营素材价值」。")

    # left / right cards
    card(s, MARGIN_L, Inches(1.55), Inches(5.7), Inches(3.2), fill=SOFT)
    card(s, Inches(6.95), Inches(1.55), Inches(5.7), Inches(3.2), fill=NAVY)
    add_textbox(s, Inches(0.95), Inches(1.75), Inches(5.2), Inches(0.35), "Traditional DAM", size=16, bold=True, color=NAVY)
    for i, t in enumerate(["Store", "Organize", "Search", "Share"]):
        add_textbox(s, Inches(0.95), Inches(2.3) + Inches(0.45) * i, Inches(5.2), Inches(0.4), f"{i+1:02d}   {t}", size=18, color=CHARCOAL)
    add_textbox(s, Inches(7.2), Inches(1.75), Inches(5.2), Inches(0.35), "AI-Powered DAM", size=16, bold=True, color=WHITE)
    for i, t in enumerate(["Understand", "Govern", "Recommend", "Automate", "Optimize"]):
        add_textbox(s, Inches(7.2), Inches(2.25) + Inches(0.38) * i, Inches(5.2), Inches(0.35), f"{i+1:02d}   {t}", size=16, color=WHITE)

    # four values
    vals = [
        ("Efficiency", "减少重复人工操作"),
        ("Experience", "降低 DAM 使用门槛"),
        ("Governance", "加强品牌、版权与资产治理"),
        ("Intelligence", "提升数字资产利用价值"),
    ]
    for i, (a, b) in enumerate(vals):
        left = MARGIN_L + Inches(3.05) * i
        card(s, left, Inches(5.05), Inches(2.9), Inches(1.55))
        add_textbox(s, left + Inches(0.2), Inches(5.25), Inches(2.5), Inches(0.35), a, size=14, bold=True, color=ACCENT)
        add_textbox(s, left + Inches(0.2), Inches(5.7), Inches(2.5), Inches(0.6), b, size=13, color=CHARCOAL)
    notes(s, "先对齐认知：AI 不是功能清单，而是价值边界扩展。四字价值 Efficiency / Experience / Governance / Intelligence 贯穿全文。提醒听众：现有 DAM 能力保留，AI 叠加。")

    # ========== 03 Why AI ==========
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, WHITE)
    page_chrome(s, "Chapter 01  ·  Why AI for DAM", "03 / 22")
    slide_title(s, "数字资产规模持续增长，人工管理模式正在触碰效率边界", "DAM 的瓶颈正从「有没有系统」，转向「如何高效理解和运营资产」。")

    challenges = [
        ("01", "Asset Volume", "Campaign、产品、电商、门店、社交媒体素材持续累积，人工处理难以同步扩容。"),
        ("02", "Metadata", "大量信息依赖人工填写，字段完整度与标签一致性参差不齐。"),
        ("03", "Search", "用户常不知道文件名、标签、SKU 或目录，关键词搜索越来越难命中。"),
        ("04", "Approval", "重复性审核占用品牌与市场团队时间，风险识别缺少统一辅助。"),
        ("05", "Brand & Copyright", "品牌规范与版权规则更复杂，分享前风险依赖个人经验判断。"),
        ("06", "Asset Utilization", "知道资产有多少，却不清楚哪些有价值、可复用、应归档或淘汰。"),
    ]
    for i, (num, title, body) in enumerate(challenges):
        col, row = i % 3, i // 3
        left = MARGIN_L + Inches(4.05) * col
        top = Inches(1.55) + Inches(2.45) * row
        card(s, left, top, Inches(3.9), Inches(2.25))
        add_textbox(s, left + Inches(0.25), top + Inches(0.25), Inches(3.4), Inches(0.3), num, size=12, bold=True, color=ACCENT)
        add_textbox(s, left + Inches(0.25), top + Inches(0.55), Inches(3.4), Inches(0.35), title, size=16, bold=True, color=NAVY)
        add_textbox(s, left + Inches(0.25), top + Inches(1.05), Inches(3.4), Inches(0.95), body, size=12, color=SLATE)
    notes(s, "用六类挑战建立共鸣。重点讲 Search 与 Utilization：找到难、用起来难。最后落在瓶颈转移：从建设系统到运营资产。")

    # ========== 04 Before After ==========
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, WHITE)
    page_chrome(s, "Chapter 01  ·  Why AI for DAM", "04 / 22")
    slide_title(s, "从被动资产管理到主动资产智能", "Passive Management  →  Intelligent Assistance  →  Proactive Asset Intelligence")

    left_items = ["Manual Metadata", "Manual Tagging", "Keyword Search", "Manual Review", "Manual Rights Check", "Dashboard Reporting"]
    right_items = ["AI Metadata", "AI Tagging", "Semantic Search", "AI Pre-check", "AI Rights Guard", "AI Insights"]
    card(s, MARGIN_L, Inches(1.55), Inches(5.2), Inches(4.6), fill=SOFT)
    card(s, Inches(7.5), Inches(1.55), Inches(5.2), Inches(4.6), fill=NAVY)
    add_textbox(s, Inches(0.95), Inches(1.75), Inches(4.6), Inches(0.4), "Traditional DAM", size=18, bold=True, color=NAVY)
    add_textbox(s, Inches(7.75), Inches(1.75), Inches(4.6), Inches(0.4), "AI-Powered DAM", size=18, bold=True, color=WHITE)
    for i, t in enumerate(left_items):
        add_textbox(s, Inches(0.95), Inches(2.4) + Inches(0.5) * i, Inches(4.6), Inches(0.4), t, size=15, color=CHARCOAL)
    for i, t in enumerate(right_items):
        add_textbox(s, Inches(7.75), Inches(2.4) + Inches(0.5) * i, Inches(4.6), Inches(0.4), t, size=15, color=WHITE)
    # center arrow column
    rect(s, Inches(6.15), Inches(3.4), Inches(1.05), Inches(0.9), ACCENT)
    add_textbox(s, Inches(6.15), Inches(3.6), Inches(1.05), Inches(0.5), "→", size=28, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    notes(s, "对比页要快：左边是今天大家熟悉的工作方式，右边是 AI 介入后的变化。强调不是替换人，而是把重复劳动交给 AI，人聚焦确认与决策。")

    # ========== 05 Blueprint ==========
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, WHITE)
    page_chrome(s, "Chapter 02  ·  AI-Powered DAM Blueprint", "05 / 22")
    slide_title(s, "AI 贯穿数字资产完整生命周期", "上方统一入口 DAM Copilot；底层为企业 AI Knowledge & Governance Layer。")

    # Copilot bar
    round_rect(s, MARGIN_L, Inches(1.45), CONTENT_W, Inches(0.55), NAVY)
    add_textbox(s, MARGIN_L, Inches(1.55), CONTENT_W, Inches(0.4), "DAM Copilot  ·  One AI Entry for Asset Work", size=14, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

    stages = [
        ("CREATE /\nUPLOAD", SOFT, NAVY),
        ("AI Smart\nIngestion", ACCENT, WHITE),
        ("AI Quality &\nBrand Check", TEAL, WHITE),
        ("AI Approval\nAssistant", NAVY, WHITE),
        ("DAM\nLIBRARY", SOFT, NAVY),
        ("AI Search &\nDiscovery", ACCENT, WHITE),
        ("AI Rights &\nSharing", TEAL, WHITE),
        ("AI Asset\nIntelligence", NAVY, WHITE),
    ]
    for i, (label, bg, fg) in enumerate(stages):
        left = MARGIN_L + Inches(1.48) * i
        round_rect(s, left, Inches(2.35), Inches(1.35), Inches(1.35), bg, line=LINE if bg == SOFT else None)
        add_textbox(s, left, Inches(2.65), Inches(1.35), Inches(0.9), label, size=11, bold=True, color=fg, align=PP_ALIGN.CENTER)
        if i < len(stages) - 1:
            add_textbox(s, left + Inches(1.2), Inches(2.8), Inches(0.35), Inches(0.4), "→", size=14, color=MUTED, align=PP_ALIGN.CENTER)

    add_textbox(s, MARGIN_L, Inches(4.0), CONTENT_W, Inches(0.35), "Lifecycle Outcome:  Store  →  Understand  →  Govern  →  Discover  →  Activate  →  Optimize", size=13, bold=True, color=CHARCOAL, align=PP_ALIGN.CENTER)

    # bottom knowledge layer
    round_rect(s, MARGIN_L, Inches(4.55), CONTENT_W, Inches(1.95), SOFT, line=LINE)
    add_textbox(s, Inches(0.95), Inches(4.75), Inches(11.5), Inches(0.35), "AI Knowledge & Governance Layer", size=15, bold=True, color=NAVY)
    kitems = ["Brand Guideline", "Tag Taxonomy", "Approval Rules", "Copyright Policy", "Channel Spec", "Product Knowledge", "Permission Model", "Audit Trail"]
    for i, k in enumerate(kitems):
        col, row = i % 4, i // 4
        left = Inches(0.95) + Inches(2.95) * col
        top = Inches(5.3) + Inches(0.5) * row
        chip = round_rect(s, left, top, Inches(2.75), Inches(0.4), WHITE, line=LINE)
        add_textbox(s, left, top + Inches(0.05), Inches(2.75), Inches(0.3), k, size=12, color=CHARCOAL, align=PP_ALIGN.CENTER)
    notes(s, "蓝图页是整场的地图。讲清三点：1) AI 嵌入生命周期而非外挂；2) Copilot 是统一入口；3) 知识与治理层是底座，AI 不能脱离企业规则。后续章节逐能力展开。")

    # ========== 06 Capability Landscape ==========
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, WHITE)
    page_chrome(s, "Chapter 02  ·  AI-Powered DAM Blueprint", "06 / 22")
    slide_title(s, "PVH DAM AI 能力全景", "六大能力域协同，形成从理解到运营的完整闭环。")

    domains = [
        ("1  Asset Understanding", ["AI 识图 / OCR", "视频与文档理解", "Metadata 提取", "SKU / 内容标签"]),
        ("2  Asset Governance", ["重复 / 相似检测", "图片与视频质检", "品牌合规", "版权与敏感内容"]),
        ("3  Intelligent Workflow", ["审批助手", "风险排序", "审批摘要与建议", "任务助手 / 提醒"]),
        ("4  Search & Discovery", ["自然语言搜索", "语义 / 以图搜图", "跨模态搜索", "智能推荐"]),
        ("5  Asset Intelligence", ["使用与热度分析", "低效资产识别", "内容趋势与缺口", "生命周期建议"]),
        ("6  DAM Copilot", ["素材与业务问答", "任务创建辅助", "审批与数据查询", "批量操作助手"]),
    ]
    for i, (title, items) in enumerate(domains):
        col, row = i % 3, i // 3
        left = MARGIN_L + Inches(4.05) * col
        top = Inches(1.5) + Inches(2.55) * row
        card(s, left, top, Inches(3.9), Inches(2.35))
        add_textbox(s, left + Inches(0.22), top + Inches(0.2), Inches(3.45), Inches(0.4), title, size=14, bold=True, color=NAVY)
        bullet_block(s, left + Inches(0.22), top + Inches(0.7), Inches(3.45), Inches(1.5), items, size=12)
    notes(s, "能力全景用于对齐范围边界：先展示全貌，再强调分阶段落地。避免听众误以为一次性上全部能力。")

    # ========== 07 Smart Ingestion ==========
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, WHITE)
    page_chrome(s, "Chapter 03  ·  Key AI Capabilities", "07 / 22")
    slide_title(s, "AI Smart Ingestion", "从人工填写 Metadata，升级为 AI 理解素材后由人确认。")

    # Current vs AI
    card(s, MARGIN_L, Inches(1.5), Inches(5.7), Inches(4.85))
    card(s, Inches(6.95), Inches(1.5), Inches(5.7), Inches(4.85), fill=NAVY)
    add_textbox(s, Inches(0.95), Inches(1.7), Inches(5.2), Inches(0.35), "Current", size=14, bold=True, color=ACCENT)
    flow_l = ["Upload", "Manual Metadata", "Manual Tagging", "Check", "Submit"]
    for i, t in enumerate(flow_l):
        add_textbox(s, Inches(0.95), Inches(2.2) + Inches(0.55) * i, Inches(5.2), Inches(0.4), f"{t}", size=16, color=CHARCOAL)
        if i < len(flow_l) - 1:
            add_textbox(s, Inches(0.95), Inches(2.5) + Inches(0.55) * i, Inches(5.2), Inches(0.25), "↓", size=12, color=MUTED)

    add_textbox(s, Inches(7.2), Inches(1.7), Inches(5.2), Inches(0.35), "AI Enhancement", size=14, bold=True, color=WHITE)
    add_textbox(s, Inches(7.2), Inches(2.15), Inches(5.2), Inches(0.9), "Upload → AI Content Understanding\n自动识别 Brand / Product / SKU Candidate /\nCategory / Color / Person / Scene / Season /\nCampaign / Orientation / Text / Logo", size=12, color=WHITE)
    add_textbox(s, Inches(7.2), Inches(3.3), Inches(5.2), Inches(0.7), "自动生成 Metadata · Tag · Title · Description\n用户确认 → Submit", size=13, color=WHITE)
    round_rect(s, Inches(7.2), Inches(4.3), Inches(5.1), Inches(1.55), RGBColor(0x14, 0x2F, 0x52))
    add_textbox(s, Inches(7.4), Inches(4.5), Inches(4.7), Inches(1.2), "核心原则\nAI Suggestion + Human Confirmation\nAI 不直接改写企业核心数据，关键结果需用户确认。", size=13, color=WHITE)
    notes(s, "讲清体验：用户上传后看到建议字段，勾选确认即可，无需逐项填写。强调 Human Confirmation，打消「AI 乱改数据」顾虑。")

    # ========== 08 Metadata & Tagging ==========
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, WHITE)
    page_chrome(s, "Chapter 03  ·  Key AI Capabilities", "08 / 22")
    slide_title(s, "AI Metadata & Auto Tagging", "将非结构化内容转化为 Structured Asset Data，提升完整度、一致性与可搜性。")

    types = [
        ("Image", ["人物 / 产品 / 颜色", "场景 / Logo / 文字", "服装类型 / 构图", "背景与构图属性"]),
        ("Video", ["场景 / 人物 / 产品", "视频主题与镜头", "字幕 / 关键帧", "镜头内容摘要"]),
        ("Document", ["标题 / 摘要 / 关键词", "品牌 / Campaign", "产品与时间信息", "可检索正文要点"]),
    ]
    for i, (title, items) in enumerate(types):
        left = MARGIN_L + Inches(4.05) * i
        card(s, left, Inches(1.5), Inches(3.9), Inches(3.5))
        add_textbox(s, left + Inches(0.25), Inches(1.7), Inches(3.4), Inches(0.4), title, size=18, bold=True, color=NAVY)
        bullet_block(s, left + Inches(0.25), Inches(2.3), Inches(3.4), Inches(2.4), items, size=13)

    # value strip
    for i, t in enumerate(["提高 Metadata 完整度", "提高标签一致性", "提高搜索能力", "减少人工维护"]):
        left = MARGIN_L + Inches(3.05) * i
        round_rect(s, left, Inches(5.3), Inches(2.9), Inches(1.15), NAVY if i % 2 == 0 else ACCENT)
        add_textbox(s, left + Inches(0.15), Inches(5.65), Inches(2.6), Inches(0.5), t, size=13, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    notes(s, "按资产类型说明差异化能力，避免「一套标签打天下」。价值落在搜索与维护成本，而不是模型能力炫耀。")

    # ========== 09 Quality & Duplicate ==========
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, WHITE)
    page_chrome(s, "Chapter 03  ·  Key AI Capabilities", "09 / 22")
    slide_title(s, "AI Asset Quality & Duplicate Governance", "防止 DAM 长期运营后逐渐成为「数字资产垃圾场」。")

    card(s, MARGIN_L, Inches(1.5), Inches(5.7), Inches(3.6))
    card(s, Inches(6.95), Inches(1.5), Inches(5.7), Inches(3.6))
    add_textbox(s, Inches(0.95), Inches(1.7), Inches(5.2), Inches(0.35), "Duplicate Detection", size=16, bold=True, color=NAVY)
    bullet_block(s, Inches(0.95), Inches(2.2), Inches(5.2), Inches(2.6), [
        "完全重复 / 不同文件名重复",
        "不同压缩与尺寸版本",
        "Near-Duplicate / 相似构图",
        "输出 Duplicate Score 与建议动作",
    ], size=13)
    add_textbox(s, Inches(7.2), Inches(1.7), Inches(5.2), Inches(0.35), "Quality Check", size=16, bold=True, color=NAVY)
    bullet_block(s, Inches(7.2), Inches(2.2), Inches(5.2), Inches(2.6), [
        "模糊、低分辨率、曝光异常",
        "主体截断、比例异常",
        "低质量视频与文件异常",
        "输出 Quality Score 与建议动作",
    ], size=13)

    actions = [("Keep Original", OK), ("Delete Duplicate", RISK), ("Archive", SLATE), ("Re-upload", WARN)]
    for i, (t, c) in enumerate(actions):
        left = MARGIN_L + Inches(3.05) * i
        round_rect(s, left, Inches(5.4), Inches(2.9), Inches(1.05), c)
        add_textbox(s, left, Inches(5.7), Inches(2.9), Inches(0.45), t, size=14, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    notes(s, "用运营痛点开场：资产膨胀。AI 输出分数与推荐动作，最终清理决策仍由资产管理员确认。可举例「同图多尺寸多压缩」场景。")

    # ========== 10 Brand Compliance ==========
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, WHITE)
    page_chrome(s, "Chapter 03  ·  Key AI Capabilities", "10 / 22")
    slide_title(s, "AI Brand Compliance", "品牌规范从人工经验，升级为可复用的 AI 辅助预检。")

    checks = ["Logo", "Brand Color", "Typography", "Layout", "Composition", "Product Integrity", "Image Quality", "Third-party Logo", "Sensitive Content", "Channel Spec"]
    for i, t in enumerate(checks):
        col, row = i % 5, i // 5
        left = MARGIN_L + Inches(2.4) * col
        top = Inches(1.5) + Inches(0.7) * row
        round_rect(s, left, top, Inches(2.25), Inches(0.55), SOFT, line=LINE)
        add_textbox(s, left, top + Inches(0.1), Inches(2.25), Inches(0.35), t, size=12, bold=True, color=CHARCOAL, align=PP_ALIGN.CENTER)

    # score card
    card(s, MARGIN_L, Inches(3.2), Inches(4.3), Inches(3.2), fill=NAVY)
    add_textbox(s, Inches(0.95), Inches(3.45), Inches(3.8), Inches(0.3), "Brand Compliance Score", size=13, color=WHITE)
    add_textbox(s, Inches(0.95), Inches(3.9), Inches(3.8), Inches(0.7), "92 / 100", size=36, bold=True, color=WHITE)
    add_textbox(s, Inches(0.95), Inches(4.8), Inches(3.8), Inches(1.3), "AI 输出问题位置、原因与修改建议。\n\n原则：AI Pre-check ≠ Final Approval\n最终品牌审批仍由人完成。", size=12, color=WHITE)

    card(s, Inches(5.3), Inches(3.2), Inches(7.3), Inches(3.2))
    findings = [
        ("✓", "Brand Color 符合规范", OK),
        ("✓", "图片质量符合要求", OK),
        ("✓", "未发现第三方 Logo", OK),
        ("⚠", "Logo 安全距离不足", WARN),
        ("⚠", "Social 尺寸规格不符合要求", WARN),
    ]
    add_textbox(s, Inches(5.55), Inches(3.4), Inches(6.8), Inches(0.35), "AI Detection Result Example", size=14, bold=True, color=NAVY)
    for i, (mark, text, c) in enumerate(findings):
        add_textbox(s, Inches(5.55), Inches(3.9) + Inches(0.4) * i, Inches(0.5), Inches(0.35), mark, size=14, bold=True, color=c)
        add_textbox(s, Inches(6.1), Inches(3.9) + Inches(0.4) * i, Inches(6.2), Inches(0.35), text, size=13, color=CHARCOAL)
    notes(s, "强调预检定位：提前提示问题，缩短驳回往返。明确不等于最终审批。示例用 92 分与两条警告，展示可行动反馈。")

    # ========== 11 Approval Assistant ==========
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, WHITE)
    page_chrome(s, "Chapter 03  ·  Key AI Capabilities", "11 / 22")
    slide_title(s, "AI Approval Assistant", "从审批操作，升级为审批决策辅助。")

    caps = [
        ("Approval Summary", "自动总结素材信息，帮助审批人快速进入上下文。"),
        ("Risk Score", "高风险素材优先处理，减少漏审与积压。"),
        ("Recommendation", "建议通过 / 驳回 / 人工重点检查。"),
        ("Similar Case", "参考历史相似审批记录，提升一致性。"),
        ("Reason Generation", "辅助生成结构化驳回理由。"),
        ("Intelligent Routing", "在现有权限体系内推荐合适审批人。"),
    ]
    for i, (t, b) in enumerate(caps):
        col, row = i % 3, i // 3
        left = MARGIN_L + Inches(4.05) * col
        top = Inches(1.5) + Inches(2.0) * row
        card(s, left, top, Inches(3.9), Inches(1.8))
        add_textbox(s, left + Inches(0.22), top + Inches(0.25), Inches(3.45), Inches(0.35), t, size=14, bold=True, color=NAVY)
        add_textbox(s, left + Inches(0.22), top + Inches(0.75), Inches(3.45), Inches(0.85), b, size=12, color=SLATE)

    add_textbox(s, MARGIN_L, Inches(5.7), CONTENT_W, Inches(0.7), "AI 不能绕过 User Permission · Data Permission · Approval Permission。关键动作仍在现有审批流与权限模型内执行。", size=13, bold=True, color=CHARCOAL)
    notes(s, "对审批负责人最关键：提效不越权。讲 Risk Score 与 Similar Case 如何缩短决策时间，并强调权限继承。")

    # ========== 12 AI Search ==========
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, WHITE)
    page_chrome(s, "Chapter 03  ·  Key AI Capabilities", "12 / 22")
    slide_title(s, "AI Search", "用户无需理解 DAM，DAM 开始理解用户。From Keyword Search to Intent Search.")

    # query card
    round_rect(s, MARGIN_L, Inches(1.45), CONTENT_W, Inches(1.15), SOFT, line=LINE)
    add_textbox(s, Inches(0.95), Inches(1.6), Inches(11.5), Inches(0.25), "User Intent", size=11, bold=True, color=ACCENT)
    add_textbox(s, Inches(0.95), Inches(1.9), Inches(11.5), Inches(0.5), "“帮我找 CK 最近一个季度、蓝色背景、没有模特、适合门店大屏使用的横版男装产品素材。”", size=14, color=INK)

    # understanding chips
    intents = [("Brand", "CK"), ("Period", "Last Quarter"), ("Background", "Blue"), ("Model", "No"), ("Usage", "Store Display"), ("Orientation", "Landscape"), ("Category", "Menswear")]
    for i, (k, v) in enumerate(intents):
        left = MARGIN_L + Inches(1.7) * i
        round_rect(s, left, Inches(2.85), Inches(1.6), Inches(0.85), NAVY if i % 2 == 0 else ACCENT)
        add_textbox(s, left, Inches(2.95), Inches(1.6), Inches(0.3), k, size=10, color=WHITE, align=PP_ALIGN.CENTER)
        add_textbox(s, left, Inches(3.25), Inches(1.6), Inches(0.3), v, size=12, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

    modes = ["自然语言搜索", "语义搜索", "以图搜图", "OCR 搜索", "相似素材", "视频内容搜索", "文档内容搜索", "跨模态搜索"]
    for i, m in enumerate(modes):
        col, row = i % 4, i // 4
        left = MARGIN_L + Inches(3.05) * col
        top = Inches(4.05) + Inches(0.85) * row
        card(s, left, top, Inches(2.9), Inches(0.7))
        add_textbox(s, left, top + Inches(0.18), Inches(2.9), Inches(0.35), m, size=13, bold=True, color=CHARCOAL, align=PP_ALIGN.CENTER)

    add_textbox(s, MARGIN_L, Inches(5.95), CONTENT_W, Inches(0.45), "AI 结合 Metadata Search · Semantic Search · Vector Search · Visual Understanding 返回结果。", size=13, color=SLATE)
    notes(s, "这是体验页高潮。现场读出自然语言查询，再展示意图拆解。点明：降低「必须懂分类体系」的门槛。")

    # ========== 13 Rights Guard ==========
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, WHITE)
    page_chrome(s, "Chapter 03  ·  Key AI Capabilities", "13 / 22")
    slide_title(s, "AI Rights & Sharing Guard", "从用户自己判断权限，升级为分享前的 AI 风险辅助判断。")

    factors = ["Copyright", "Expiry Date", "Region", "Channel", "Brand", "Receiver", "User Permission", "Share Type"]
    for i, f in enumerate(factors):
        col, row = i % 4, i // 4
        left = MARGIN_L + Inches(3.05) * col
        top = Inches(1.5) + Inches(0.7) * row
        round_rect(s, left, top, Inches(2.9), Inches(0.55), SOFT, line=LINE)
        add_textbox(s, left, top + Inches(0.12), Inches(2.9), Inches(0.35), f, size=13, bold=True, color=CHARCOAL, align=PP_ALIGN.CENTER)

    card(s, MARGIN_L, Inches(3.2), Inches(7.4), Inches(3.2), fill=NAVY)
    add_textbox(s, Inches(0.95), Inches(3.4), Inches(6.9), Inches(0.35), "AI Sharing Recommendation", size=15, bold=True, color=WHITE)
    add_textbox(s, Inches(0.95), Inches(3.95), Inches(6.9), Inches(1.8), "推荐：仅查看 · 有效期 14 天 · 开启动态水印 · 关闭外部下载\n\n原因：该素材将在 20 天后版权到期。\n\n可选策略：View Only / Download Allowed / Watermark /\nExpiration / Password / External Sharing", size=13, color=WHITE)

    card(s, Inches(8.4), Inches(3.2), Inches(4.2), Inches(3.2))
    add_textbox(s, Inches(8.65), Inches(3.5), Inches(3.7), Inches(0.4), "Core Value", size=14, bold=True, color=ACCENT)
    add_textbox(s, Inches(8.65), Inches(4.1), Inches(3.7), Inches(1.8), "Prevent Risk Before Sharing\n\n在分享发生前识别版权、区域、渠道与接收方风险，降低事后追责成本。", size=14, color=CHARCOAL)
    notes(s, "对法务/品牌治理敏感。强调 AI 给分享策略建议，用户确认后执行；不绕过权限。用「20天后到期」场景说明可解释性。")

    # ========== 14 Asset Intelligence ==========
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, WHITE)
    page_chrome(s, "Chapter 03  ·  Key AI Capabilities", "14 / 22")
    slide_title(s, "AI Asset Intelligence", "从 Dashboard「发生了什么」，升级到「为什么」与「下一步做什么」。")

    # funnel
    steps = [("Data", SOFT, NAVY), ("Insight", ACCENT, WHITE), ("Recommendation", TEAL, WHITE), ("Action", NAVY, WHITE)]
    for i, (t, bg, fg) in enumerate(steps):
        left = MARGIN_L + Inches(3.05) * i
        round_rect(s, left, Inches(1.5), Inches(2.9), Inches(0.7), bg, line=LINE if bg == SOFT else None)
        add_textbox(s, left, Inches(1.65), Inches(2.9), Inches(0.4), t, size=15, bold=True, color=fg, align=PP_ALIGN.CENTER)
        if i < 3:
            add_textbox(s, left + Inches(2.7), Inches(1.6), Inches(0.4), Inches(0.4), "→", size=14, color=MUTED)

    insights = [
        "过去 90 天共有 2,300 个 Campaign 素材，其中 36% 从未被下载。",
        "发现 286 组高度相似资产，建议进行资产清理。",
        "蓝色背景产品图最近 30 天下载增长明显。",
        "某 Campaign 大量素材即将到期，但仍被频繁使用。",
        "目前缺少适用于 Mobile Social 渠道的 Vertical 素材。",
    ]
    for i, text in enumerate(insights):
        top = Inches(2.5) + Inches(0.7) * i
        card(s, MARGIN_L, top, CONTENT_W, Inches(0.6))
        add_textbox(s, Inches(0.95), top + Inches(0.12), Inches(11.5), Inches(0.4), text, size=13, color=CHARCOAL)
    notes(s, "把 Dashboard 与 Intelligence 区分开。示例是场景化叙述，不宣称已有真实生产数据。目标是 Turn Asset Data into Asset Decisions。")

    # ========== 15 Task Assistant ==========
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, WHITE)
    page_chrome(s, "Chapter 03  ·  Key AI Capabilities", "15 / 22")
    slide_title(s, "AI Task Assistant", "用自然语言完成复杂任务配置，并持续跟踪进度与风险。")

    round_rect(s, MARGIN_L, Inches(1.45), CONTENT_W, Inches(1.2), SOFT, line=LINE)
    add_textbox(s, Inches(0.95), Inches(1.6), Inches(11.5), Inches(0.25), "Natural Language Request", size=11, bold=True, color=ACCENT)
    add_textbox(s, Inches(0.95), Inches(1.95), Inches(11.5), Inches(0.5), "“创建一个 CK Fall Campaign 素材收集任务，让华东区域门店在 8 月 30 日前，每家上传 5 张门店陈列图片。”", size=14, color=INK)

    fields = [("Task Name", "CK Fall Campaign 门店陈列采集"), ("Target User", "华东区域门店"), ("Asset Requirement", "门店陈列图片"), ("Quantity", "每店 5 张"), ("Deadline", "8 月 30 日"), ("Description", "AI 自动生成任务说明")]
    for i, (k, v) in enumerate(fields):
        col, row = i % 3, i // 3
        left = MARGIN_L + Inches(4.05) * col
        top = Inches(2.95) + Inches(1.35) * row
        card(s, left, top, Inches(3.9), Inches(1.15))
        add_textbox(s, left + Inches(0.2), top + Inches(0.2), Inches(3.5), Inches(0.3), k, size=11, bold=True, color=ACCENT)
        add_textbox(s, left + Inches(0.2), top + Inches(0.55), Inches(3.5), Inches(0.4), v, size=13, color=CHARCOAL)

    extras = ["Progress Summary", "Missing Asset", "Delay Risk", "Smart Reminder", "Task Recommendation"]
    for i, e in enumerate(extras):
        left = MARGIN_L + Inches(2.4) * i
        round_rect(s, left, Inches(5.9), Inches(2.25), Inches(0.5), NAVY)
        add_textbox(s, left, Inches(6.0), Inches(2.25), Inches(0.35), e, size=11, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    notes(s, "对门店与区域运营场景特别有说服力。强调：AI 生成任务结构 → 用户确认 → 系统创建；后续还有缺交与延期提醒。")

    # ========== 16 DAM Copilot ==========
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, WHITE)
    page_chrome(s, "Chapter 03  ·  Key AI Capabilities", "16 / 22")
    slide_title(s, "DAM Copilot", "One AI Entry for DAM — 统一 AI 交互入口，连接资产、审批、任务与洞察。")

    qs = [
        "帮我找和这张图相似的素材。",
        "哪些 Campaign 素材最近下载最多？",
        "哪些素材下个月版权到期？",
        "帮我创建一个素材上传任务。",
        "这张素材为什么被驳回？",
        "最近一个月哪个区域素材使用最活跃？",
        "帮我找一年没有被使用过的素材。",
    ]
    left_qs, right_qs = qs[:4], qs[4:]
    for i, q in enumerate(left_qs):
        top = Inches(1.5) + Inches(0.85) * i
        card(s, MARGIN_L, top, Inches(5.9), Inches(0.7))
        add_textbox(s, Inches(0.95), top + Inches(0.18), Inches(5.4), Inches(0.4), f"“{q}”", size=12, color=CHARCOAL)
    for i, q in enumerate(right_qs):
        top = Inches(1.5) + Inches(0.85) * i
        card(s, Inches(7.0), top, Inches(5.6), Inches(0.7))
        add_textbox(s, Inches(7.25), top + Inches(0.18), Inches(5.1), Inches(0.4), f"“{q}”", size=12, color=CHARCOAL)

    # principle bar
    for i, t in enumerate(["Ask", "Recommend", "Confirm", "Execute"]):
        left = MARGIN_L + Inches(3.05) * i
        round_rect(s, left, Inches(5.2), Inches(2.9), Inches(0.7), NAVY if i != 2 else ACCENT)
        add_textbox(s, left, Inches(5.35), Inches(2.9), Inches(0.4), t, size=15, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_textbox(s, MARGIN_L, Inches(6.15), CONTENT_W, Inches(0.4), "连接 Asset · Search · Approval · Task · Analytics · Brand Knowledge · Rights · DAM Functions。关键动作必须经用户确认。", size=12, color=SLATE)
    notes(s, "Copilot 是产品叙事收束点：用户不必学习每个模块入口。重申 Ask→Recommend→Confirm→Execute。")

    # ========== 17 Knowledge Layer ==========
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, WHITE)
    page_chrome(s, "Chapter 04  ·  AI Governance & Architecture", "17 / 22")
    slide_title(s, "Enterprise AI Knowledge Layer", "AI 不能脱离企业知识自由判断；所有业务建议需基于统一知识底座。")

    knowledge = [
        "Brand Guideline", "DAM Rules", "Tag Taxonomy", "Approval Rules",
        "Copyright Policy", "Channel Specification", "Product Knowledge", "Operating Manual / FAQ",
    ]
    for i, k in enumerate(knowledge):
        col, row = i % 4, i // 4
        left = MARGIN_L + Inches(3.05) * col
        top = Inches(1.55) + Inches(1.1) * row
        card(s, left, top, Inches(2.9), Inches(0.9), fill=SOFT)
        add_textbox(s, left, top + Inches(0.28), Inches(2.9), Inches(0.4), k, size=13, bold=True, color=NAVY, align=PP_ALIGN.CENTER)

    chain = ["Knowledge", "AI", "Recommendation", "Human Decision", "Action"]
    for i, t in enumerate(chain):
        left = MARGIN_L + Inches(2.4) * i
        round_rect(s, left, Inches(4.2), Inches(2.2), Inches(0.85), NAVY if i % 2 == 0 else ACCENT)
        add_textbox(s, left, Inches(4.4), Inches(2.2), Inches(0.45), t, size=13, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
        if i < len(chain) - 1:
            add_textbox(s, left + Inches(2.05), Inches(4.4), Inches(0.4), Inches(0.4), "→", size=14, color=MUTED)

    add_textbox(s, MARGIN_L, Inches(5.4), CONTENT_W, Inches(1.0), "品牌规则、版权政策、渠道规范与标签体系升级后，AI 判断同步基于新版本知识执行，避免「凭空推理」。", size=14, color=SLATE)
    notes(s, "对 IT/数字化负责人：AI 可控的关键是企业知识层。说明知识版本升级后 AI 行为可对齐。")

    # ========== 18 Governance ==========
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, WHITE)
    page_chrome(s, "Chapter 04  ·  AI Governance & Architecture", "18 / 22")
    slide_title(s, "Enterprise AI Governance", "企业级落地的底线：权限继承、人机协同、可审计、可追溯、可监控。")

    gov = [
        ("Permission-Aware", "AI 继承 DAM 现有用户、数据与功能权限，不形成旁路。"),
        ("Human-in-the-loop", "关键业务动作由人确认后执行，AI 提供建议而非替代决策。"),
        ("Auditable", "记录 AI 建议、依据、用户确认与最终执行动作。"),
        ("Traceable", "能够解释「为什么 AI 这样判断」。"),
        ("Knowledge Version Control", "品牌规则升级后，可定位 AI 使用的知识版本。"),
        ("Model Monitoring", "持续评估 Accuracy、误报/漏报、采纳率与人工修正率。"),
    ]
    for i, (t, b) in enumerate(gov):
        col, row = i % 3, i // 3
        left = MARGIN_L + Inches(4.05) * col
        top = Inches(1.5) + Inches(2.4) * row
        card(s, left, top, Inches(3.9), Inches(2.15))
        add_textbox(s, left + Inches(0.22), top + Inches(0.3), Inches(3.45), Inches(0.4), t, size=14, bold=True, color=NAVY)
        add_textbox(s, left + Inches(0.22), top + Inches(0.9), Inches(3.45), Inches(1.0), b, size=12, color=SLATE)
    notes(s, "治理页用于建立信任。可补充 Pilot KPI：标签采纳率、预检召回、人工修正率、搜索 Top5 命中率等，但不编造提升百分比。")

    # ========== 19 Before vs After Journey ==========
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, WHITE)
    page_chrome(s, "Chapter 05  ·  Roadmap & Business Value", "19 / 22")
    slide_title(s, "AI 重构 DAM 业务体验", "Less Manual Work · Better Asset Quality · Faster Discovery · Lower Risk · Higher Utilization")

    before = ["Upload", "Manual Metadata", "Manual Tag", "Manual Check", "Manual Approval", "Keyword Search", "Manual Rights", "Dashboard"]
    after = ["Upload", "AI Understanding", "AI Metadata & Tag", "AI Quality & Brand Pre-check", "AI-assisted Approval", "Semantic Search", "AI Rights Guard", "AI Asset Intelligence"]

    card(s, MARGIN_L, Inches(1.5), Inches(5.7), Inches(5.0), fill=SOFT)
    card(s, Inches(6.95), Inches(1.5), Inches(5.7), Inches(5.0), fill=NAVY)
    add_textbox(s, Inches(0.95), Inches(1.7), Inches(5.2), Inches(0.35), "Before", size=16, bold=True, color=NAVY)
    add_textbox(s, Inches(7.2), Inches(1.7), Inches(5.2), Inches(0.35), "After", size=16, bold=True, color=WHITE)
    for i, t in enumerate(before):
        add_textbox(s, Inches(0.95), Inches(2.25) + Inches(0.48) * i, Inches(5.2), Inches(0.4), t, size=14, color=CHARCOAL)
    for i, t in enumerate(after):
        add_textbox(s, Inches(7.2), Inches(2.25) + Inches(0.48) * i, Inches(5.2), Inches(0.4), t, size=14, color=WHITE)
    notes(s, "用一条端到端旅程收束能力章，进入路线图。提醒：变化是流程与体验，不是推倒重来。")

    # ========== 20 Roadmap ==========
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, WHITE)
    page_chrome(s, "Chapter 05  ·  Roadmap & Business Value", "20 / 22")
    slide_title(s, "AI Capability Roadmap", "不一次全部上线。分三阶段：先提效，再治理，后智能运营。")

    phases = [
        ("Phase 1", "AI Productivity", NAVY, ["AI Auto Tagging", "AI Metadata", "AI Search", "AI Knowledge Base"], "降低高频人工操作"),
        ("Phase 2", "AI Governance", ACCENT, ["Duplicate Detection", "Quality Check", "Brand Compliance", "Approval Assistant", "Copyright Alert"], "提高资产质量与品牌治理"),
        ("Phase 3", "AI Intelligence", TEAL, ["Asset Intelligence", "AI Rights & Sharing", "Task Assistant", "DAM Copilot"], "升级为智能运营平台"),
    ]
    for i, (ph, title, color, items, goal) in enumerate(phases):
        left = MARGIN_L + Inches(4.05) * i
        card(s, left, Inches(1.5), Inches(3.9), Inches(5.0))
        round_rect(s, left + Inches(0.25), Inches(1.75), Inches(3.4), Inches(0.45), color)
        add_textbox(s, left + Inches(0.25), Inches(1.82), Inches(3.4), Inches(0.35), ph, size=12, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
        add_textbox(s, left + Inches(0.25), Inches(2.4), Inches(3.4), Inches(0.4), title, size=18, bold=True, color=NAVY)
        bullet_block(s, left + Inches(0.25), Inches(2.95), Inches(3.4), Inches(2.4), items, size=13)
        add_textbox(s, left + Inches(0.25), Inches(5.7), Inches(3.4), Inches(0.5), goal, size=12, bold=True, color=ACCENT)
    notes(s, "路线图强调节奏与优先级：先做高频刚需（标签/搜索），再治理，再 Copilot 与智能运营。可根据 Pilot 反馈调整顺序。")

    # ========== 21 Business Value ==========
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, WHITE)
    page_chrome(s, "Chapter 05  ·  Roadmap & Business Value", "21 / 22")
    slide_title(s, "Business Value", "不虚构 ROI 数字；以可衡量的业务结果与 Pilot KPI 表达价值。")

    vals = [
        ("Operational Efficiency", ["减少 Metadata 填写", "减少人工 Tagging", "缩短搜索时间", "降低审批与任务配置负担"]),
        ("Asset Quality", ["提升 Metadata 完整度", "提升 Tag 一致性", "提升素材质量", "提升可搜性"]),
        ("Risk & Governance", ["降低品牌风险", "降低版权风险", "降低分享风险", "降低审批遗漏风险"]),
        ("Asset Utilization", ["提升发现与复用", "识别低效资产", "补齐渠道素材缺口", "优化资产生命周期"]),
    ]
    for i, (t, items) in enumerate(vals):
        left = MARGIN_L + Inches(3.05) * i
        card(s, left, Inches(1.5), Inches(2.9), Inches(3.6))
        add_textbox(s, left + Inches(0.15), Inches(1.7), Inches(2.6), Inches(0.7), t, size=14, bold=True, color=NAVY)
        bullet_block(s, left + Inches(0.15), Inches(2.5), Inches(2.6), Inches(2.4), items, size=11)

    # KPI strip
    round_rect(s, MARGIN_L, Inches(5.35), CONTENT_W, Inches(1.2), SOFT, line=LINE)
    add_textbox(s, Inches(0.95), Inches(5.5), Inches(11.5), Inches(0.3), "Pilot Measurement / Target KPI Examples", size=12, bold=True, color=ACCENT)
    add_textbox(s, Inches(0.95), Inches(5.9), Inches(11.5), Inches(0.5), "Metadata 平均处理时间 · AI 标签采纳率 · 搜索 Top5 命中率 · 搜索零结果率 · 审批平均处理时间 · AI 预检问题召回率 · 人工修改率 · AI 建议采纳率 · 重复素材发现量 · 低效素材识别量", size=12, color=CHARCOAL)
    notes(s, "价值页克制：不报未经 Pilot 验证的百分比。引导甲方用 KPI 框架共同定义成功标准。")

    # ========== 22 Closing ==========
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, NAVY)
    add_textbox(s, MARGIN_L, Inches(1.6), CONTENT_W, Inches(0.5), "From Digital Asset Management", size=28, bold=True, color=WHITE)
    add_textbox(s, MARGIN_L, Inches(2.15), CONTENT_W, Inches(0.5), "to Digital Asset Intelligence", size=28, bold=True, color=WHITE)
    thin_line(s, MARGIN_L, Inches(2.85), Inches(2.4), ACCENT)
    add_textbox(s, MARGIN_L, Inches(3.15), CONTENT_W, Inches(0.9), "AI 不是 DAM 中的一个独立功能。\nAI 将逐步成为贯穿数字资产生命周期的智能能力层。", size=15, color=RGBColor(0xD0, 0xD6, 0xDE))

    pillars = ["Smarter Asset Management", "Stronger Brand Governance", "Faster Content Activation", "Higher Asset Value"]
    for i, p in enumerate(pillars):
        left = MARGIN_L + Inches(3.05) * i
        round_rect(s, left, Inches(4.3), Inches(2.9), Inches(0.85), RGBColor(0x14, 0x2F, 0x52))
        add_textbox(s, left + Inches(0.1), Inches(4.5), Inches(2.7), Inches(0.5), p, size=12, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

    add_textbox(s, MARGIN_L, Inches(5.6), CONTENT_W, Inches(0.5), "Make Every Asset Understandable, Discoverable and Valuable.", size=18, bold=True, color=WHITE)
    add_textbox(s, MARGIN_L, Inches(6.5), CONTENT_W, Inches(0.3), "PVH DAM AI Capability Expansion  ·  Enterprise Proposal", size=11, color=RGBColor(0x9A, 0xA3, 0xB0))
    notes(s, "收尾回到主张：Understandable / Discoverable / Valuable。邀请讨论：优先 Pilot 场景（建议 Auto Tagging + Search）与治理要求。")

    return prs


def main():
    out = Path(__file__).resolve().parent / "PVH_DAM_AI_Capability_Expansion.pptx"
    prs = make_prs()
    prs.save(out)
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
