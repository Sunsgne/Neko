#!/usr/bin/env python3
"""合并《中文版》完整能力叙事 + 《美化优化版》场景驱动与视觉，输出统一汇报稿。"""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.oxml import parse_xml
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
NAVY = RGBColor(0x0E, 0x2A, 0x4A)
INK = RGBColor(0x1A, 0x1F, 0x2B)
CHARCOAL = RGBColor(0x2F, 0x36, 0x42)
SLATE = RGBColor(0x5A, 0x64, 0x72)
MUTED = RGBColor(0x8B, 0x94, 0xA1)
LINE = RGBColor(0xD7, 0xE0, 0xEA)
SOFT = RGBColor(0xF2, 0xF6, 0xFA)
SOFT2 = RGBColor(0xE8, 0xF0, 0xF8)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
ACCENT = RGBColor(0x2B, 0x6C, 0xB0)
TEAL = RGBColor(0x2F, 0x7A, 0x8A)
WARN = RGBColor(0xA6, 0x7C, 0x2A)
OK = RGBColor(0x2F, 0x6B, 0x4F)
RISK = RGBColor(0x8F, 0x3A, 0x3A)
BG = RGBColor(0xF7, 0xFA, 0xFC)

W, H = Inches(13.333), Inches(7.5)
ML, CW = Inches(0.65), Inches(12.0)
FONT = "Microsoft YaHei"
TOTAL = 20

IMG_DIR = Path("/tmp/pvh_beauty")


def set_run(run, size=14, bold=False, color=INK):
    run.font.name = FONT
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    rPr = run._r.get_or_add_rPr()
    for tag in ("a:ea", "a:latin"):
        node = rPr.find(qn(tag))
        if node is None:
            rPr.append(parse_xml(f'<{tag} xmlns:a="{A_NS}" typeface="{FONT}"/>'))
        else:
            node.set("typeface", FONT)


def tb(slide, l, t, w, h, text, *, size=14, bold=False, color=INK, align=PP_ALIGN.LEFT):
    box = slide.shapes.add_textbox(l, t, w, h)
    tf = box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    set_run(run, size=size, bold=bold, color=color)
    return box


def bullets(slide, l, t, w, h, items, *, size=12, color=CHARCOAL):
    box = slide.shapes.add_textbox(l, t, w, h)
    tf = box.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(5)
        run = p.add_run()
        run.text = f"·  {item}"
        set_run(run, size=size, color=color)


def fill(sh, c):
    sh.fill.solid()
    sh.fill.fore_color.rgb = c


def noline(sh):
    sh.line.fill.background()


def rect(slide, l, t, w, h, c, *, line=None):
    sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, l, t, w, h)
    fill(sh, c)
    if line is None:
        noline(sh)
    else:
        sh.line.color.rgb = line
        sh.line.width = Pt(1)
    return sh


def rrect(slide, l, t, w, h, c, *, line=None):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, l, t, w, h)
    fill(sh, c)
    try:
        sh.adjustments[0] = 0.08
    except Exception:
        pass
    if line is None:
        noline(sh)
    else:
        sh.line.color.rgb = line
        sh.line.width = Pt(1)
    return sh


def bg(slide, image: Path | None = None):
    if image and image.exists():
        slide.shapes.add_picture(str(image), 0, 0, width=W, height=H)
    else:
        rect(slide, 0, 0, W, H, BG)
        rect(slide, 0, 0, W, Inches(0.06), ACCENT)


def chrome(slide, chapter, page, *, light=True):
    c = MUTED if light else RGBColor(0xA8, 0xB4, 0xC0)
    tb(slide, ML, Inches(7.15), Inches(8), Inches(0.25), chapter, size=10, color=c)
    tb(slide, Inches(10.3), Inches(7.15), Inches(2.4), Inches(0.25), f"{page:02d} / {TOTAL:02d}", size=10, color=c, align=PP_ALIGN.RIGHT)


def title(slide, main, sub=None, *, color=NAVY, sub_color=SLATE):
    tb(slide, ML, Inches(0.28), CW, Inches(0.45), main, size=23, bold=True, color=color)
    if sub:
        tb(slide, ML, Inches(0.72), CW, Inches(0.35), sub, size=13, color=sub_color)


def card(slide, l, t, w, h, *, fill_c=WHITE, line=LINE):
    return rrect(slide, l, t, w, h, fill_c, line=line)


def section(slide, l, t, w, h, heading, items, *, head=ACCENT):
    card(slide, l, t, w, h)
    tb(slide, l + Inches(0.2), t + Inches(0.15), w - Inches(0.4), Inches(0.3), heading, size=13, bold=True, color=head)
    bullets(slide, l + Inches(0.2), t + Inches(0.5), w - Inches(0.4), h - Inches(0.65), items, size=12)


def kpi(slide, text):
    rrect(slide, ML, Inches(6.35), CW, Inches(0.55), NAVY)
    tb(slide, ML + Inches(0.2), Inches(6.45), CW - Inches(0.4), Inches(0.35), text, size=12, bold=True, color=WHITE, align=PP_ALIGN.CENTER)


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def feature(prs, blank, page, chapter, title_text, value_line, scene, pains, sol_title, sols, kpi_text, note):
    s = prs.slides.add_slide(blank)
    bg(s)
    chrome(s, chapter, page)
    title(s, title_text, value_line)
    section(s, ML, Inches(1.2), Inches(5.9), Inches(2.05), "典型场景", scene)
    section(s, Inches(6.8), Inches(1.2), Inches(5.9), Inches(2.05), "核心痛点", pains, head=WARN)
    card(s, ML, Inches(3.45), CW, Inches(2.65))
    tb(s, Inches(0.9), Inches(3.6), Inches(11.5), Inches(0.3), sol_title, size=13, bold=True, color=NAVY)
    n = len(sols)
    width = 11.5 / n
    for i, (h, items) in enumerate(sols):
        l = Inches(0.9) + Inches(width) * i
        tb(s, l, Inches(4.05), Inches(width - 0.12), Inches(0.3), h, size=12, bold=True, color=ACCENT)
        bullets(s, l, Inches(4.4), Inches(width - 0.12), Inches(1.45), items, size=11)
    kpi(s, kpi_text)
    notes(s, note)
    return s


def make_prs() -> Presentation:
    prs = Presentation()
    prs.slide_width = W
    prs.slide_height = H
    blank = prs.slide_layouts[6]

    # 01 封面（美化视觉）
    s = prs.slides.add_slide(blank)
    bg(s, IMG_DIR / "image-1-1.png")
    # left dark panel for readability
    rect(s, 0, 0, Inches(7.2), H, RGBColor(0x08, 0x18, 0x30))
    rect(s, Inches(7.05), 0, Inches(0.15), H, ACCENT)
    tb(s, Inches(0.8), Inches(1.7), Inches(6), Inches(0.35), "企业级正式汇报 · 2026", size=13, color=RGBColor(0xA8, 0xB8, 0xC8))
    tb(s, Inches(0.8), Inches(2.25), Inches(6), Inches(0.9), "PVH DAM\nAI能力扩展方案", size=34, bold=True, color=WHITE)
    tb(s, Inches(0.8), Inches(3.4), Inches(6), Inches(0.4), "以 AI Copilot 重塑数字资产管理全流程", size=16, color=RGBColor(0xD0, 0xDA, 0xE4))
    tb(s, Inches(0.8), Inches(3.9), Inches(6), Inches(0.35), "From Digital Asset Management to Digital Asset Intelligence", size=12, color=RGBColor(0x9A, 0xA8, 0xB8))
    rrect(s, Inches(0.8), Inches(4.45), Inches(1.8), Inches(0.06), ACCENT)
    tb(s, Inches(0.8), Inches(4.75), Inches(6), Inches(0.8), "融合完整能力蓝图与场景化业务表达：\n在现有DAM之上扩展AI，减少人工、提升检索与审批、加强品牌版权治理。", size=13, color=RGBColor(0xC9, 0xD3, 0xDE))
    tb(s, Inches(0.8), Inches(6.5), Inches(6), Inches(0.3), "PVH Corp.  ·  LinkIO", size=12, color=RGBColor(0x9A, 0xA8, 0xB8))
    notes(s, "合并开场：美化视觉 + 中文版价值主张。强调不是重建DAM。")

    # 02 设计原则（美化）
    s = prs.slides.add_slide(blank)
    bg(s)
    chrome(s, "开篇 · 设计原则", 2)
    title(s, "设计原则：AI增强而非替代，品牌合规优先", "先对齐原则，再谈功能——关键决策权始终在人。")
    card(s, ML, Inches(1.25), Inches(5.6), Inches(4.5))
    tb(s, Inches(0.9), Inches(1.45), Inches(5.1), Inches(0.35), "项目背景", size=15, bold=True, color=NAVY)
    bullets(s, Inches(0.9), Inches(1.95), Inches(5.1), Inches(3.5), [
        "PVH管理Calvin Klein、Tommy Hilfiger等品牌海量数字资产。",
        "现有DAM已覆盖入库、审批、分发、权限、任务与看板。",
        "痛点集中在：打标耗时、审批周期长、搜索命中低、利用率不足。",
        "品牌合规仍高度依赖人工目检，标准一致性难保障。",
        "本次目标：在现有DAM中嵌入AI，而非另建一套系统。",
    ], size=13)
    principles = [
        ("01 AI Copilot定位", "AI嵌入现有流程做智能助手，关键决策权始终在人。"),
        ("02 品牌合规优先", "一切能力围绕CK/TH品牌标准构建，合规检测优先级最高。"),
        ("03 渐进式落地", "按价值密度分阶段推进，优先高价值、低风险场景。"),
        ("04 数据安全底线", "私有环境推理，资产不出安全域，不以客户数据训练模型。"),
    ]
    for i, (h, b) in enumerate(principles):
        top = Inches(1.25) + Inches(1.1) * i
        card(s, Inches(6.55), top, Inches(6.15), Inches(0.95))
        tb(s, Inches(6.8), top + Inches(0.15), Inches(5.7), Inches(0.3), h, size=13, bold=True, color=ACCENT)
        tb(s, Inches(6.8), top + Inches(0.48), Inches(5.7), Inches(0.35), b, size=12, color=CHARCOAL)
    kpi(s, "核心理念：让AI做重复劳动，让人聚焦创意与品牌决策")
    notes(s, "来自美化版核心原则页。")

    # 03 价值边界（中文版）
    s = prs.slides.add_slide(blank)
    bg(s)
    chrome(s, "第一章 · 为什么需要AI", 3)
    title(s, "AI正在重新定义DAM的价值边界", "过去帮助企业「管理素材」；AI让DAM「理解素材」；下一步帮助企业「运营素材价值」。")
    card(s, ML, Inches(1.25), Inches(5.7), Inches(3.2), fill_c=SOFT)
    card(s, Inches(6.95), Inches(1.25), Inches(5.7), Inches(3.2), fill_c=NAVY)
    tb(s, Inches(0.95), Inches(1.45), Inches(5.2), Inches(0.35), "传统DAM解决", size=15, bold=True, color=NAVY)
    for i, t in enumerate(["存储", "组织与分类", "搜索", "分享"]):
        tb(s, Inches(0.95), Inches(2.0) + Inches(0.5) * i, Inches(5.2), Inches(0.4), f"{i+1:02d}   {t}", size=16, color=CHARCOAL)
    tb(s, Inches(7.2), Inches(1.45), Inches(5.2), Inches(0.35), "AI DAM进一步解决", size=15, bold=True, color=WHITE)
    for i, t in enumerate(["理解内容", "治理风险", "智能推荐", "流程自动化", "持续优化"]):
        tb(s, Inches(7.2), Inches(1.95) + Inches(0.42) * i, Inches(5.2), Inches(0.35), f"{i+1:02d}   {t}", size=15, color=WHITE)
    vals = [("效率提升", "减少重复人工操作"), ("体验优化", "降低DAM使用门槛"), ("治理加强", "强化品牌、版权与资产治理"), ("智能运营", "提升数字资产利用价值")]
    for i, (a, b) in enumerate(vals):
        l = ML + Inches(3.05) * i
        card(s, l, Inches(4.75), Inches(2.9), Inches(1.35))
        tb(s, l + Inches(0.2), Inches(4.95), Inches(2.5), Inches(0.3), a, size=13, bold=True, color=ACCENT)
        tb(s, l + Inches(0.2), Inches(5.35), Inches(2.5), Inches(0.45), b, size=12, color=CHARCOAL)
    notes(s, "来自中文版执行摘要，补齐美化版缺失的价值边界叙事。")

    # 04 挑战
    s = prs.slides.add_slide(blank)
    bg(s)
    chrome(s, "第一章 · 为什么需要AI", 4)
    title(s, "人工管理模式正在触碰效率边界", "瓶颈从「有没有系统」转向「如何高效理解、治理与运营资产」。")
    items = [
        ("01 入库", "每张素材需手工填写多字段，旺季批量入库成为瓶颈。"),
        ("02 标签", "多级标签体系难找、易漏，Metadata质量参差不齐。"),
        ("03 搜索", "只认文件名/关键词，自然语言与视觉意图无法理解。"),
        ("04 审批", "人工目检耗时长，旺季积压，驳回理由不统一。"),
        ("05 合规", "Logo、色彩、构图、敏感内容标准依赖个人经验。"),
        ("06 运营", "知道资产有多少，不知哪些高价值、可复用、该清理。"),
    ]
    for i, (h, b) in enumerate(items):
        col, row = i % 3, i // 3
        l = ML + Inches(4.05) * col
        t = Inches(1.25) + Inches(2.4) * row
        card(s, l, t, Inches(3.9), Inches(2.2))
        tb(s, l + Inches(0.25), t + Inches(0.3), Inches(3.4), Inches(0.35), h, size=15, bold=True, color=NAVY)
        tb(s, l + Inches(0.25), t + Inches(0.85), Inches(3.4), Inches(1.1), b, size=13, color=SLATE)
    notes(s, "两版挑战合并，作为功能页铺垫。")

    # 05 被动到主动（中文）
    s = prs.slides.add_slide(blank)
    bg(s)
    chrome(s, "第一章 · 为什么需要AI", 5)
    title(s, "从被动资产管理到主动资产智能", "被动管理 → 智能辅助 → 主动资产智能")
    left = ["人工填写元数据", "人工打标签", "关键词搜索", "人工审核", "人工版权判断", "看板式报表"]
    right = ["AI自动元数据", "AI自动标签", "语义与意图搜索", "AI预检", "AI版权与分享守护", "AI资产洞察"]
    card(s, ML, Inches(1.25), Inches(5.2), Inches(5.2), fill_c=SOFT)
    card(s, Inches(7.5), Inches(1.25), Inches(5.2), Inches(5.2), fill_c=NAVY)
    tb(s, Inches(0.95), Inches(1.45), Inches(4.6), Inches(0.4), "传统DAM", size=17, bold=True, color=NAVY)
    tb(s, Inches(7.75), Inches(1.45), Inches(4.6), Inches(0.4), "AI驱动的DAM", size=17, bold=True, color=WHITE)
    for i, t in enumerate(left):
        tb(s, Inches(0.95), Inches(2.15) + Inches(0.6) * i, Inches(4.6), Inches(0.45), t, size=15, color=CHARCOAL)
    for i, t in enumerate(right):
        tb(s, Inches(7.75), Inches(2.15) + Inches(0.6) * i, Inches(4.6), Inches(0.45), t, size=15, color=WHITE)
    rect(s, Inches(6.15), Inches(3.35), Inches(1.05), Inches(0.9), ACCENT)
    tb(s, Inches(6.15), Inches(3.55), Inches(1.05), Inches(0.5), "→", size=28, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    notes(s, "中文版对比页，强化升级映射。")

    # 06 四大层×七大功能（美化）
    s = prs.slides.add_slide(blank)
    bg(s)
    chrome(s, "第二章 · 总体蓝图", 6)
    title(s, "AI能力全景：四大智能层 × 七大核心功能", "能力分层清晰，功能嵌入现有DAM模块，而非外挂清单。")
    layers = [
        ("智能理解层", "视觉理解 · 语义理解 · 跨模态检索"),
        ("智能决策层", "品牌合规判定 · 审批路由 · 异常告警"),
        ("智能执行层", "自动标注写入 · 批量操作 · 智能归档"),
        ("智能交互层", "对话交互 · 智能推荐 · 上下文助手"),
    ]
    rrect(s, ML, Inches(1.2), CW, Inches(1.45), NAVY)
    for i, (h, b) in enumerate(layers):
        l = ML + Inches(0.2) + Inches(2.95) * i
        rrect(s, l, Inches(1.4), Inches(2.8), Inches(1.05), WHITE)
        tb(s, l + Inches(0.1), Inches(1.5), Inches(2.6), Inches(0.3), h, size=13, bold=True, color=NAVY, align=PP_ALIGN.CENTER)
        tb(s, l + Inches(0.1), Inches(1.85), Inches(2.6), Inches(0.45), b, size=11, color=SLATE, align=PP_ALIGN.CENTER)
    funcs = [
        ("1 AI智能标注", "待入库→素材库→标签"),
        ("2 AI品牌合规检测", "审批→待入库→素材库"),
        ("3 AI智能搜索", "素材库→首页搜索"),
        ("4 AI审批路由分单", "审批→成员管理"),
        ("5 AI素材洞察推荐", "数据→素材库→任务"),
        ("6 AI智能分享水印", "素材库→分享模块"),
        ("7 DAM Copilot", "全平台跨模块入口"),
    ]
    for i, (h, b) in enumerate(funcs):
        if i < 4:
            l, t = ML + Inches(3.05) * i, Inches(2.95)
        else:
            l, t = ML + Inches(1.5) + Inches(3.05) * (i - 4), Inches(4.7)
        card(s, l, t, Inches(2.9), Inches(1.45), fill_c=SOFT2)
        tb(s, l + Inches(0.15), t + Inches(0.25), Inches(2.6), Inches(0.45), h, size=13, bold=True, color=NAVY)
        tb(s, l + Inches(0.15), t + Inches(0.8), Inches(2.6), Inches(0.45), b, size=11, color=SLATE)
    notes(s, "美化版能力全景，作为功能导航。")

    # 07 生命周期（美化背景）
    s = prs.slides.add_slide(blank)
    bg(s, IMG_DIR / "image-5-1.png")
    # translucent white overlay for readability
    rect(s, Inches(0.4), Inches(0.2), Inches(12.5), Inches(6.85), RGBColor(0xF7, 0xFA, 0xFC))
    for shape in s.shapes:
        if shape.has_text_frame:
            continue
    # recreate overlay with slight opacity simulation via soft fill already solid - use soft card feel
    # clear: we drew opaque panel. Add content on top.
    chrome(s, "第二章 · 总体蓝图", 7)
    title(s, "AI贯穿数字资产完整生命周期", "统一入口 DAM Copilot + 底层知识与治理层。同时覆盖中文版六大能力域。")
    rrect(s, ML, Inches(1.2), CW, Inches(0.5), NAVY)
    tb(s, ML, Inches(1.28), CW, Inches(0.35), "DAM Copilot · 一句话完成跨模块工作", size=14, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    stages = ["上传入库", "智能标注", "合规预检", "审批分单", "素材库", "智能搜索", "分享水印", "洞察运营"]
    for i, stg in enumerate(stages):
        l = ML + Inches(1.48) * i
        rrect(s, l, Inches(1.95), Inches(1.35), Inches(0.95), ACCENT if i % 2 == 0 else TEAL)
        tb(s, l, Inches(2.2), Inches(1.35), Inches(0.45), stg, size=12, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    domains = [
        ("资产理解", "识图/OCR/视频文档/SKU"),
        ("资产治理", "重复/质量/合规/版权"),
        ("智能流程", "审批/分单/任务助手"),
        ("搜索发现", "自然语言/以图/跨模态"),
        ("资产智能", "热度/缺口/生命周期"),
        ("DAM助手", "问答/操作/确认执行"),
    ]
    for i, (h, b) in enumerate(domains):
        l = ML + Inches(2.05) * i
        card(s, l, Inches(3.25), Inches(1.95), Inches(1.5))
        tb(s, l + Inches(0.1), Inches(3.4), Inches(1.75), Inches(0.4), h, size=12, bold=True, color=NAVY, align=PP_ALIGN.CENTER)
        tb(s, l + Inches(0.1), Inches(3.9), Inches(1.75), Inches(0.65), b, size=11, color=SLATE, align=PP_ALIGN.CENTER)
    card(s, ML, Inches(5.0), CW, Inches(1.15))
    tb(s, Inches(0.9), Inches(5.15), Inches(11.5), Inches(0.3), "企业AI知识与治理层", size=13, bold=True, color=NAVY)
    tb(s, Inches(0.9), Inches(5.55), Inches(11.5), Inches(0.4), "品牌规范 · 标签体系 · 审批规则 · 版权政策 · 渠道规格 · 产品知识 · 权限模型 · 审计轨迹", size=13, color=CHARCOAL)
    notes(s, "生命周期（美化）+ 六大能力域（中文）合一。")

    # 08 智能标注
    feature(
        prs, blank, 8, "第三章 · 核心功能",
        "功能一：AI智能标注——入库从“填表”变为“确认”",
        "AI建议 + 人工确认：不直接改写企业核心数据。",
        [
            "市场同事上传200张CK春季产品图。",
            "每张需手工选择分类、来源、SKU、标签等6–8个字段。",
            "旺季完成元数据往往耗时1–2个工作日。",
        ],
        [
            "单张填写耗时，上传本身不是瓶颈。",
            "多级标签难找、易漏，质量不稳定。",
            "SKU与版权信息依赖经验补录，易遗漏。",
        ],
        "AI解决方案（融合中文版智能入库流程）",
        [
            ("内容理解", ["识别品牌/产品/场景", "颜色/人物/横竖版", "Campaign/Logo/文字"]),
            ("元数据生成", ["标题/描述/分类建议", "展示置信度", "一键采纳"]),
            ("SKU与标签", ["OCR匹配SKU候选", "企业标签Top5", "个人常用标签"]),
            ("确认入库", ["用户核对后提交", "反馈优化模型", "保留人工终审"]),
        ],
        "试点目标：入库时效缩短；标签覆盖率与一致性提升（以试点基线对比）",
        "美化场景 + 中文入库流程原则。",
    )

    # 09 元数据多类型（中文）
    s = prs.slides.add_slide(blank)
    bg(s)
    chrome(s, "第三章 · 核心功能", 9)
    title(s, "功能延伸：多类型资产的结构化理解", "将图片、视频、文档非结构化内容转化为可检索的结构化资产数据。")
    types = [
        ("图片", ["人物 / 产品 / 颜色", "场景 / Logo / 文字", "服装类型 / 构图", "背景与构图属性"]),
        ("视频", ["场景 / 人物 / 产品", "视频主题与镜头", "字幕 / 关键帧", "镜头内容摘要"]),
        ("文档", ["标题 / 摘要 / 关键词", "品牌 / Campaign", "产品与时间信息", "可检索正文要点"]),
    ]
    for i, (h, items) in enumerate(types):
        l = ML + Inches(4.05) * i
        card(s, l, Inches(1.25), Inches(3.9), Inches(3.6))
        tb(s, l + Inches(0.25), Inches(1.45), Inches(3.4), Inches(0.4), h, size=18, bold=True, color=NAVY)
        bullets(s, l + Inches(0.25), Inches(2.1), Inches(3.4), Inches(2.4), items, size=13)
    for i, t in enumerate(["提高元数据完整度", "提高标签一致性", "提高搜索能力", "减少人工维护"]):
        l = ML + Inches(3.05) * i
        rrect(s, l, Inches(5.2), Inches(2.9), Inches(1.15), NAVY if i % 2 == 0 else ACCENT)
        tb(s, l, Inches(5.55), Inches(2.9), Inches(0.45), t, size=13, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    notes(s, "中文版独有：多资产类型差异化能力。")

    # 10 质量与重复（中文）
    s = prs.slides.add_slide(blank)
    bg(s)
    chrome(s, "第三章 · 核心功能", 10)
    title(s, "功能延伸：资产质量与重复治理", "防止DAM长期运营后成为「数字资产垃圾场」。")
    card(s, ML, Inches(1.25), Inches(5.7), Inches(3.5))
    card(s, Inches(6.95), Inches(1.25), Inches(5.7), Inches(3.5))
    tb(s, Inches(0.95), Inches(1.45), Inches(5.2), Inches(0.35), "重复检测", size=16, bold=True, color=NAVY)
    bullets(s, Inches(0.95), Inches(2.0), Inches(5.2), Inches(2.4), [
        "完全重复 / 不同文件名重复",
        "不同压缩与尺寸版本",
        "近似重复 / 相似构图",
        "输出重复评分与建议动作",
    ], size=13)
    tb(s, Inches(7.2), Inches(1.45), Inches(5.2), Inches(0.35), "质量检测", size=16, bold=True, color=NAVY)
    bullets(s, Inches(7.2), Inches(2.0), Inches(5.2), Inches(2.4), [
        "模糊、低分辨率、曝光异常",
        "主体截断、比例异常",
        "低质量视频与文件异常",
        "输出质量评分与建议动作",
    ], size=13)
    for i, (t, c) in enumerate([("保留原图", OK), ("删除重复", RISK), ("归档", SLATE), ("重新上传", WARN)]):
        l = ML + Inches(3.05) * i
        rrect(s, l, Inches(5.1), Inches(2.9), Inches(1.05), c)
        tb(s, l, Inches(5.4), Inches(2.9), Inches(0.45), t, size=14, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    notes(s, "中文版独有治理能力，补齐美化版缺口。")

    # 11 品牌合规（美化）
    feature(
        prs, blank, 11, "第三章 · 核心功能",
        "功能二：AI品牌合规检测——六维度预检，辅助审批决策",
        "AI预检 ≠ 最终审批。AI过滤明确问题，审批人聚焦判断。",
        [
            "TH品牌经理每天审批30–50个素材。",
            "逐一检查Logo位置、比例、色彩、构图与画质。",
            "旺季积压严重，不同审批人标准不一致。",
        ],
        [
            "人工目检耗时长，明确不合规也需完整过一遍。",
            "驳回理由书写耗时且口径不统一。",
            "品牌标准更新后难以及时同步执行。",
        ],
        "六维度合规预检",
        [
            ("Logo合规", ["位置/比例/清晰度", "完整度与安全距离"]),
            ("色彩与构图", ["主色匹配/禁用色", "留白与安全区"]),
            ("画质与文字", ["清晰度/噪点/压缩", "字体与拼写规范"]),
            ("敏感与第三方", ["未授权第三方IP", "人像/水印风险提示"]),
        ],
        "试点目标：明确合规/不合规素材被前置过滤；驳回理由一键采用",
        "美化版六维合规 + 中文预检原则。",
    )

    # 12 审批助手+分单（合并）
    feature(
        prs, blank, 12, "第三章 · 核心功能",
        "功能三：AI审批助手与智能分单——决策辅助 + 旺季稳住节奏",
        "在现有权限体系内智能分派与辅助决策，不绕过审批权限。",
        [
            "旺季CK单日提交可达数十到上百素材。",
            "审批人需手工筛选待办，固定规则难适配内容差异。",
            "请假或负载不均时积压迅速放大。",
        ],
        [
            "手工筛选易漏、易延迟。",
            "静态路由难匹配专业能力与素材内容。",
            "高度相似素材重复审批；驳回理由不统一。",
        ],
        "审批助手能力（中文） + 分单能力（美化）",
        [
            ("审批摘要/建议", ["自动总结素材信息", "通过/驳回/重点检查建议"]),
            ("风险与案例", ["风险评分优先处理", "历史相似案例参考"]),
            ("智能分单", ["品牌/品类路由", "负载均衡与请假改派"]),
            ("批量与理由", ["相似批次一键确认", "结构化驳回理由生成"]),
        ],
        "试点目标：分单更准、积压下降；审批人决策更快且口径更一致",
        "两版审批能力合并为一页。",
    )

    # 13 智能搜索
    feature(
        prs, blank, 13, "第三章 · 核心功能",
        "功能四：AI智能搜索——从精确匹配到意图理解",
        "用户无需理解DAM分类体系，DAM开始理解用户意图。",
        [
            "经销商想找「CK春季蓝色背景产品图」，关键词搜不到。",
            "设计师要「高端男装正装场景」灵感图，难用标签描述。",
            "市场知道图存在但不知道文件名，只能翻页。",
        ],
        [
            "只支持精确关键词，听不懂自然语言。",
            "无法以图搜图，难找视觉相似素材。",
            "结果缺少相关性排序，跨类型资产难联动。",
        ],
        "四种搜索模式 + 意图拆解",
        [
            ("自然语言", ["意图拆解多字段", "品牌/季节/场景/用途"]),
            ("以图搜图", ["参考图找相似", "视觉向量匹配"]),
            ("语义搜索", ["理解抽象风格", "语义+标签融合"]),
            ("跨模态", ["以文找图/视频/文档", "统一检索体验"]),
        ],
        "试点目标：Top命中率提升、零结果率下降；非专业用户也能快速找到素材",
        "美化四模式 + 中文意图搜索主张。",
    )

    # 14 分享水印
    feature(
        prs, blank, 14, "第三章 · 核心功能",
        "功能五：AI智能分享与水印——分享前预防风险",
        "从用户凭经验配置权限，升级为AI辅助策略建议与安全预检。",
        [
            "市场需向华东经销商分享50张CK新品图。",
            "每张配置权限、有效期、密码、水印，操作繁琐。",
            "水印常挡住产品主体；版权受限素材可能误外发。",
        ],
        [
            "批量分享配置重复耗时。",
            "水印位置依赖人工，易遮挡主体。",
            "无法智能判断是否适合外部分享。",
        ],
        "三项AI智能能力",
        [
            ("智能水印", ["避开主体关键区", "角落/背景自动落点", "一键预览"]),
            ("安全预检", ["版权/敏感/权限检查", "不合规拦截并说明"]),
            ("策略推荐", ["按素材与接收方建议", "如仅查看+14天+水印"]),
            ("确认执行", ["展示风险与效果", "用户确认后分享"]),
        ],
        "试点目标：分享配置效率提升；版权误分享风险下降（以事件数/拦截数衡量）",
        "美化版分享守护。",
    )

    # 15 洞察（美化背景）
    s = prs.slides.add_slide(blank)
    bg(s, IMG_DIR / "image-10-1.png")
    rect(s, Inches(0.4), Inches(0.2), Inches(12.5), Inches(6.85), RGBColor(0xF7, 0xFA, 0xFC))
    chrome(s, "第三章 · 核心功能", 15)
    title(s, "功能六：AI素材洞察与推荐——从被动存储到主动运营", "看板回答「发生了什么」；AI进一步回答「为什么」与「下一步做什么」。")
    section(s, ML, Inches(1.2), Inches(5.9), Inches(1.85), "典型场景", [
        "运营看到TOP与趋势，但不知该推、该清。",
        "经销商选素材凭经验，优质资产沉睡。",
        "Campaign结束后缺少复盘与缺口识别。",
    ])
    section(s, Inches(6.8), Inches(1.2), Inches(5.9), Inches(1.85), "核心痛点", [
        "有报表，缺行动建议。",
        "高相似/重复资产难发现。",
        "渠道素材缺口靠人工感知，滞后。",
    ], head=WARN)
    caps = [
        ("使用热度", "高频下载/分享识别；沉睡资产预警"),
        ("重复治理", "重复/近似聚类；清理建议输出"),
        ("趋势洞察", "风格/色彩趋势，支持运营选题"),
        ("缺口识别", "渠道/版式缺口提示；任务补采建议"),
        ("生命周期", "临期版权提醒；归档/淘汰建议"),
    ]
    for i, (h, b) in enumerate(caps):
        l = ML + Inches(2.4) * i
        card(s, l, Inches(3.3), Inches(2.25), Inches(2.0))
        tb(s, l + Inches(0.12), Inches(3.5), Inches(2.0), Inches(0.4), h, size=13, bold=True, color=NAVY)
        tb(s, l + Inches(0.12), Inches(4.05), Inches(2.0), Inches(1.0), b, size=11, color=SLATE)
    kpi(s, "试点目标：素材复用率提升；管理决策从经验驱动走向数据+AI建议驱动")
    notes(s, "美化洞察页 + 中文运营智能主张。")

    # 16 任务助手（中文）
    s = prs.slides.add_slide(blank)
    bg(s)
    chrome(s, "第三章 · 核心功能", 16)
    title(s, "功能延伸：AI任务助手——自然语言配置与进度跟踪", "减少复杂系统操作，持续跟踪缺失、延期与风险。")
    rrect(s, ML, Inches(1.2), CW, Inches(1.15), SOFT, line=LINE)
    tb(s, Inches(0.9), Inches(1.35), Inches(11.5), Inches(0.25), "自然语言请求", size=11, bold=True, color=ACCENT)
    tb(s, Inches(0.9), Inches(1.7), Inches(11.5), Inches(0.45), "「创建一个CK秋季Campaign素材收集任务，让华东区域门店在8月30日前，每家上传5张门店陈列图片。」", size=14, color=INK)
    fields = [("任务名称", "CK秋季Campaign门店陈列采集"), ("目标用户", "华东区域门店"), ("素材要求", "门店陈列图片"), ("数量", "每店5张"), ("截止", "8月30日"), ("说明", "AI自动生成任务描述")]
    for i, (k, v) in enumerate(fields):
        col, row = i % 3, i // 3
        l = ML + Inches(4.05) * col
        t = Inches(2.6) + Inches(1.25) * row
        card(s, l, t, Inches(3.9), Inches(1.1))
        tb(s, l + Inches(0.2), t + Inches(0.18), Inches(3.5), Inches(0.28), k, size=11, bold=True, color=ACCENT)
        tb(s, l + Inches(0.2), t + Inches(0.55), Inches(3.5), Inches(0.4), v, size=13, color=CHARCOAL)
    for i, e in enumerate(["进度汇总", "缺失素材", "延期风险", "智能提醒", "任务建议"]):
        l = ML + Inches(2.4) * i
        rrect(s, l, Inches(5.4), Inches(2.25), Inches(0.55), NAVY)
        tb(s, l, Inches(5.5), Inches(2.25), Inches(0.35), e, size=12, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    notes(s, "中文版独有任务助手，补入合并稿。")

    # 17 Copilot
    s = prs.slides.add_slide(blank)
    bg(s)
    chrome(s, "第三章 · 核心功能", 17)
    title(s, "功能七：DAM Copilot——一句话完成过去五步操作", "统一AI入口：提问 → 建议 → 确认 → 执行。")
    section(s, ML, Inches(1.2), Inches(5.9), Inches(1.8), "典型场景", [
        "新经销商不熟悉系统路径，学习成本高。",
        "市场跨页面完成搜索、分组、任务、分享。",
        "审批人要在长列表中手工翻找可批事项。",
    ])
    section(s, Inches(6.8), Inches(1.2), Inches(5.9), Inches(1.8), "核心痛点", [
        "操作路径深，新人上手慢。",
        "跨模块批量操作点击多、易错。",
        "品牌知识分散在文档中，难即时调用。",
    ], head=WARN)
    intents = [
        ("素材检索", "帮我找CK春季蓝色背景产品图"),
        ("批量操作", "把选中图片移到2026春夏文件夹"),
        ("审批执行", "批量处理AI预检通过的5条"),
        ("任务创建", "给华北创建秋装上图任务"),
        ("数据查询", "本月素材上传量环比如何？"),
        ("知识问答", "CK Logo最小尺寸要求是什么？"),
        ("问题诊断", "为什么我看不到TH素材？"),
        ("风险查询", "下个月哪些素材版权到期？"),
    ]
    card(s, ML, Inches(3.2), CW, Inches(2.85))
    tb(s, Inches(0.9), Inches(3.35), Inches(11.5), Inches(0.3), "Copilot意图类型（融合两版提问示例）", size=13, bold=True, color=NAVY)
    for i, (h, q) in enumerate(intents):
        col, row = i % 4, i // 4
        l = Inches(0.9) + Inches(3.0) * col
        t = Inches(3.8) + Inches(0.95) * row
        rrect(s, l, t, Inches(2.85), Inches(0.8), SOFT2, line=LINE)
        tb(s, l + Inches(0.1), t + Inches(0.1), Inches(2.65), Inches(0.25), h, size=11, bold=True, color=ACCENT)
        tb(s, l + Inches(0.1), t + Inches(0.4), Inches(2.65), Inches(0.3), q, size=11, color=CHARCOAL)
    kpi(s, "试点目标：新人上手路径缩短；写操作必须确认后执行")
    notes(s, "Copilot收束两版交互入口。")

    # 18 知识+治理（美化背景）
    s = prs.slides.add_slide(blank)
    bg(s, IMG_DIR / "image-13-1.png")
    rect(s, Inches(0.4), Inches(0.2), Inches(12.5), Inches(6.85), RGBColor(0xF7, 0xFA, 0xFC))
    chrome(s, "第四章 · 治理与架构", 18)
    title(s, "企业级AI知识底座与治理", "AI不能脱离企业知识自由判断；权限继承、人在回路、可审计可监控。")
    ks = ["品牌规范", "DAM业务规则", "标签体系", "审批规则", "版权政策", "渠道规格", "产品知识", "操作手册/FAQ"]
    for i, k in enumerate(ks):
        col, row = i % 4, i // 4
        l = ML + Inches(3.05) * col
        t = Inches(1.2) + Inches(0.85) * row
        card(s, l, t, Inches(2.9), Inches(0.7), fill_c=SOFT2)
        tb(s, l, t + Inches(0.2), Inches(2.9), Inches(0.35), k, size=12, bold=True, color=NAVY, align=PP_ALIGN.CENTER)
    gov = [
        ("权限感知", "继承用户/数据/审批权限，不形成旁路"),
        ("人在回路", "关键执行必须人工确认"),
        ("可审计", "记录建议、依据、确认与动作"),
        ("可解释", "能说明为什么这样判断"),
        ("知识版本", "规则升级后可定位知识版本"),
        ("持续监控", "采纳率、误报漏报、人工修正率"),
    ]
    for i, (h, b) in enumerate(gov):
        l = ML + Inches(2.05) * i
        card(s, l, Inches(3.2), Inches(1.95), Inches(2.35))
        tb(s, l + Inches(0.12), Inches(3.4), Inches(1.7), Inches(0.45), h, size=13, bold=True, color=NAVY)
        tb(s, l + Inches(0.12), Inches(4.0), Inches(1.7), Inches(1.3), b, size=11, color=SLATE)
    kpi(s, "治理主张：AI不绕过人，也不绕过权限；所有建议都有依据，所有动作都可追溯")
    notes(s, "中文知识底座 + 美化治理页合并。")

    # 19 路线+价值
    s = prs.slides.add_slide(blank)
    bg(s)
    chrome(s, "第五章 · 路线与价值", 19)
    title(s, "建设路线与业务价值", "先提效，再治理，后智能运营；用不虚构ROI的试点指标定义成功。")
    phases = [
        ("第一阶段 · AI提效", ACCENT, ["AI智能标注", "AI智能搜索", "多类型元数据", "基础Copilot问答"], "降低高频人工操作"),
        ("第二阶段 · AI治理", TEAL, ["六维合规预检", "审批助手与分单", "质量/重复治理", "分享水印守护"], "提升质量与风险防控"),
        ("第三阶段 · AI运营", NAVY, ["素材洞察推荐", "任务助手", "全量Copilot写操作", "持续模型监控"], "升级为智能运营平台"),
    ]
    for i, (h, c, items, goal) in enumerate(phases):
        l = ML + Inches(4.05) * i
        card(s, l, Inches(1.2), Inches(3.9), Inches(3.55))
        rrect(s, l + Inches(0.2), Inches(1.4), Inches(3.5), Inches(0.45), c)
        tb(s, l + Inches(0.2), Inches(1.48), Inches(3.5), Inches(0.3), h, size=12, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
        bullets(s, l + Inches(0.3), Inches(2.1), Inches(3.3), Inches(2.0), items, size=12)
        tb(s, l + Inches(0.3), Inches(4.2), Inches(3.3), Inches(0.35), goal, size=12, bold=True, color=ACCENT)
    card(s, ML, Inches(5.0), CW, Inches(1.35), fill_c=SOFT2)
    tb(s, Inches(0.9), Inches(5.15), Inches(11.5), Inches(0.3), "试点衡量指标（合并两版）", size=12, bold=True, color=ACCENT)
    tb(s, Inches(0.9), Inches(5.55), Inches(11.5), Inches(0.55), "入库填写时间 · 标签采纳率 · 搜索Top5命中/零结果率 · 审批处理时间 · 预检召回 · 人工修正率 · 重复素材发现量 · 素材复用率 · 版权误分享事件数", size=12, color=CHARCOAL)
    notes(s, "路线吸收两版；KPI合并为可试点清单。")

    # 20 结束
    s = prs.slides.add_slide(blank)
    bg(s, IMG_DIR / "image-18-1.png")
    rect(s, 0, 0, W, H, RGBColor(0x0A, 0x1C, 0x33))
    # keep some right visual feel by not covering fully? full navy for text clarity
    tb(s, ML, Inches(1.5), CW, Inches(0.5), "从数字资产管理，迈向数字资产智能", size=28, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    tb(s, ML, Inches(2.2), CW, Inches(0.4), "AI不是独立功能，而是贯穿资产生命周期的智能能力层", size=15, color=RGBColor(0xC9, 0xD3, 0xDE), align=PP_ALIGN.CENTER)
    pillars = [
        ("更智能的管理", "理解·标注·搜索"),
        ("更强的治理", "合规·版权·质量"),
        ("更快的激活", "审批·分享·任务"),
        ("更高的价值", "洞察·复用·优化"),
    ]
    for i, (h, b) in enumerate(pillars):
        l = ML + Inches(3.05) * i
        rrect(s, l, Inches(3.1), Inches(2.9), Inches(1.5), RGBColor(0x16, 0x3A, 0x5F))
        tb(s, l + Inches(0.15), Inches(3.35), Inches(2.6), Inches(0.4), h, size=14, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
        tb(s, l + Inches(0.15), Inches(3.9), Inches(2.6), Inches(0.45), b, size=12, color=RGBColor(0xC9, 0xD3, 0xDE), align=PP_ALIGN.CENTER)
    tb(s, ML, Inches(5.1), CW, Inches(0.4), "让每一份资产可理解、可发现、可创造价值", size=18, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    tb(s, ML, Inches(5.8), CW, Inches(0.35), "建议试点优先：智能标注 + 智能搜索；验证后再扩展合规、分单与Copilot写操作", size=13, color=RGBColor(0xA8, 0xB8, 0xC8), align=PP_ALIGN.CENTER)
    tb(s, ML, Inches(6.5), CW, Inches(0.3), "PVH Corp.  ·  LinkIO  ·  DAM AI Capability Expansion", size=12, color=RGBColor(0x8A, 0x9A, 0xAA), align=PP_ALIGN.CENTER)
    notes(s, "合并收束：中文主张句 + 美化价值柱 + 试点建议。")

    return prs


def main():
    out_dir = Path(__file__).resolve().parent
    # ensure images available
    if not (IMG_DIR / "image-1-1.png").exists():
        raise SystemExit("Missing beauty images in /tmp/pvh_beauty")
    prs = make_prs()
    out = out_dir / "PVH_DAM_AI能力扩展方案_合并版.pptx"
    prs.save(out)
    alias = out_dir / "PVH_DAM_AI_Capability_Expansion_Merged.pptx"
    alias.write_bytes(out.read_bytes())
    print("Wrote", out)
    print("slides", len(prs.slides))


if __name__ == "__main__":
    main()
