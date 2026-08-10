#!/usr/bin/env python3
"""优化《PVH_DAM_AI能力扩展方案_0809》：统一风格、去重、理顺叙事，输出和谐18页。"""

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

# 统一视觉系统（克制企业蓝）
NAVY = RGBColor(0x0E, 0x2A, 0x4A)
INK = RGBColor(0x1A, 0x1F, 0x2B)
CHARCOAL = RGBColor(0x2F, 0x36, 0x42)
SLATE = RGBColor(0x5A, 0x64, 0x72)
MUTED = RGBColor(0x8B, 0x94, 0xA1)
LINE = RGBColor(0xD7, 0xE0, 0xEA)
SOFT = RGBColor(0xF3, 0xF6, 0xFA)
SOFT2 = RGBColor(0xE7, 0xEF, 0xF7)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
ACCENT = RGBColor(0x2B, 0x6C, 0xB0)
TEAL = RGBColor(0x2F, 0x7A, 0x8A)
WARN = RGBColor(0x9A, 0x72, 0x28)
BG = RGBColor(0xF7, 0xFA, 0xFC)

W, H = Inches(13.333), Inches(7.5)
ML, CW = Inches(0.7), Inches(11.9)
FONT = "Microsoft YaHei"
TOTAL = 18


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


def bg(slide):
    rect(slide, 0, 0, W, H, BG)
    rect(slide, 0, 0, W, Inches(0.055), ACCENT)


def chrome(slide, chapter: str, page: int):
    tb(slide, ML, Inches(7.15), Inches(8.2), Inches(0.25), chapter, size=10, color=MUTED)
    tb(slide, Inches(10.2), Inches(7.15), Inches(2.5), Inches(0.25), f"{page:02d} / {TOTAL:02d}", size=10, color=MUTED, align=PP_ALIGN.RIGHT)


def title(slide, main: str, sub: str | None = None):
    tb(slide, ML, Inches(0.28), CW, Inches(0.42), main, size=22, bold=True, color=NAVY)
    if sub:
        tb(slide, ML, Inches(0.7), CW, Inches(0.34), sub, size=13, color=SLATE)


def card(slide, l, t, w, h, *, fill_c=WHITE, line=LINE):
    return rrect(slide, l, t, w, h, fill_c, line=line)


def section(slide, l, t, w, h, heading, items, *, head=ACCENT):
    card(slide, l, t, w, h)
    tb(slide, l + Inches(0.18), t + Inches(0.14), w - Inches(0.36), Inches(0.28), heading, size=13, bold=True, color=head)
    bullets(slide, l + Inches(0.18), t + Inches(0.48), w - Inches(0.36), h - Inches(0.6), items, size=12)


def kpi(slide, text: str):
    rrect(slide, ML, Inches(6.35), CW, Inches(0.52), NAVY)
    tb(slide, ML + Inches(0.2), Inches(6.45), CW - Inches(0.4), Inches(0.32), text, size=12, bold=True, color=WHITE, align=PP_ALIGN.CENTER)


def notes(slide, text: str):
    slide.notes_slide.notes_text_frame.text = text


def feature_page(prs, blank, page, title_text, value_line, scene, pains, sol_title, sols, kpi_text, note):
    s = prs.slides.add_slide(blank)
    bg(s)
    chrome(s, "第三章  ·  核心功能", page)
    title(s, title_text, value_line)
    section(s, ML, Inches(1.15), Inches(5.8), Inches(1.95), "典型场景", scene)
    section(s, Inches(6.85), Inches(1.15), Inches(5.8), Inches(1.95), "核心痛点", pains, head=WARN)
    card(s, ML, Inches(3.3), CW, Inches(2.8))
    tb(s, Inches(0.9), Inches(3.45), Inches(11.5), Inches(0.28), sol_title, size=13, bold=True, color=NAVY)
    n = max(len(sols), 1)
    width = 11.5 / n
    for i, (h, items) in enumerate(sols):
        l = Inches(0.9) + Inches(width) * i
        tb(s, l, Inches(3.9), Inches(width - 0.12), Inches(0.28), h, size=12, bold=True, color=ACCENT)
        bullets(s, l, Inches(4.25), Inches(width - 0.12), Inches(1.6), items, size=11)
    kpi(s, kpi_text)
    notes(s, note)
    return s


def make_prs() -> Presentation:
    prs = Presentation()
    prs.slide_width = W
    prs.slide_height = H
    blank = prs.slide_layouts[6]

    # ===== 01 封面 =====
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, WHITE)
    rect(s, 0, 0, Inches(0.16), H, NAVY)
    # soft decorative blocks (fashion wall, restrained)
    for l, t, w, h, c in [
        (Inches(9.0), Inches(1.0), Inches(1.8), Inches(2.2), NAVY),
        (Inches(11.0), Inches(1.0), Inches(1.6), Inches(1.4), ACCENT),
        (Inches(9.0), Inches(3.4), Inches(1.8), Inches(1.4), TEAL),
        (Inches(11.0), Inches(2.6), Inches(1.6), Inches(2.2), RGBColor(0x1A, 0x3F, 0x66)),
    ]:
        rrect(s, l, t, w, h, c)
    for l, t, txt in [
        (Inches(9.15), Inches(1.2), "智能标注"),
        (Inches(11.15), Inches(1.2), "智能搜索"),
        (Inches(9.15), Inches(3.6), "品牌合规"),
        (Inches(11.15), Inches(2.8), "资产洞察"),
    ]:
        rrect(s, l, t, Inches(1.4), Inches(0.32), WHITE)
        tb(s, l, t + Inches(0.02), Inches(1.4), Inches(0.28), txt, size=11, bold=True, color=NAVY, align=PP_ALIGN.CENTER)

    tb(s, Inches(0.9), Inches(1.85), Inches(7.5), Inches(0.35), "PVH  ·  DIGITAL ASSET STRATEGY", size=12, bold=True, color=ACCENT)
    tb(s, Inches(0.9), Inches(2.35), Inches(7.6), Inches(0.9), "PVH DAM AI能力扩展方案", size=32, bold=True, color=NAVY)
    tb(s, Inches(0.9), Inches(3.35), Inches(7.5), Inches(0.35), "以AI Copilot重塑数字资产管理全流程", size=16, color=CHARCOAL)
    tb(s, Inches(0.9), Inches(3.8), Inches(7.5), Inches(0.3), "From Digital Asset Management to Digital Asset Intelligence", size=12, color=SLATE)
    rrect(s, Inches(0.9), Inches(4.3), Inches(1.8), Inches(0.06), ACCENT)
    tb(s, Inches(0.9), Inches(4.55), Inches(7.5), Inches(0.7), "在现有DAM之上扩展AI能力：减少人工操作、提升检索与审批效率、\n加强品牌与版权治理，释放数字资产运营价值。", size=13, color=SLATE)
    tb(s, Inches(0.9), Inches(6.5), Inches(7.5), Inches(0.3), "PVH Corp.  ·  LinkIO  ·  2026", size=12, color=MUTED)
    notes(s, "开场：不重建DAM，嵌入AI Copilot能力层。")

    # ===== 02 设计原则 =====
    s = prs.slides.add_slide(blank)
    bg(s)
    chrome(s, "开篇  ·  设计原则", 2)
    title(s, "设计原则：AI增强而非替代，品牌合规优先", "先对齐原则，再谈功能——关键决策权始终在人。")
    card(s, ML, Inches(1.2), Inches(5.55), Inches(4.5))
    tb(s, Inches(0.95), Inches(1.4), Inches(5.1), Inches(0.32), "项目背景", size=14, bold=True, color=NAVY)
    bullets(s, Inches(0.95), Inches(1.9), Inches(5.1), Inches(3.5), [
        "PVH管理Calvin Klein、Tommy Hilfiger等品牌海量数字资产。",
        "现有DAM已覆盖入库、审批、分发、权限、任务与看板。",
        "痛点集中在：打标耗时、审批周期长、搜索命中低、利用率不足。",
        "品牌合规仍高度依赖人工目检，标准一致性难保障。",
        "规划：在现有DAM中嵌入AI，而非另建一套系统。",
    ], size=13)
    principles = [
        ("AI Copilot定位", "AI嵌入现有流程做智能助手，关键决策权始终在人。"),
        ("品牌合规优先", "一切能力围绕CK/TH品牌标准构建，合规检测优先级最高。"),
        ("渐进式落地", "按价值密度分阶段推进，优先高价值、低风险场景。"),
        ("数据安全底线", "私有环境推理，资产不出安全域，不以客户数据训练模型。"),
    ]
    for i, (h, b) in enumerate(principles):
        top = Inches(1.2) + Inches(1.1) * i
        card(s, Inches(6.55), top, Inches(6.1), Inches(0.95))
        tb(s, Inches(6.8), top + Inches(0.15), Inches(5.6), Inches(0.28), f"{i+1:02d}  {h}", size=13, bold=True, color=ACCENT)
        tb(s, Inches(6.8), top + Inches(0.5), Inches(5.6), Inches(0.35), b, size=12, color=CHARCOAL)
    kpi(s, "核心理念：让AI做重复劳动，让人聚焦创意与品牌决策")
    notes(s, "原则页建立信任，贯穿后文。")

    # ===== 03 挑战 =====
    s = prs.slides.add_slide(blank)
    bg(s)
    chrome(s, "第一章  ·  为什么需要AI", 3)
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
        l = ML + Inches(4.0) * col
        t = Inches(1.2) + Inches(2.4) * row
        card(s, l, t, Inches(3.85), Inches(2.2))
        tb(s, l + Inches(0.22), t + Inches(0.28), Inches(3.4), Inches(0.35), h, size=15, bold=True, color=NAVY)
        tb(s, l + Inches(0.22), t + Inches(0.85), Inches(3.4), Inches(1.1), b, size=13, color=SLATE)
    notes(s, "六类挑战为七大功能埋伏笔。")

    # ===== 04 能力全景 =====
    s = prs.slides.add_slide(blank)
    bg(s)
    chrome(s, "第二章  ·  总体蓝图", 4)
    title(s, "AI能力全景：四大智能层 × 七大核心功能", "能力分层清晰，功能嵌入现有DAM模块；覆盖理解、治理、流程、搜索、洞察与助手。")
    layers = [
        ("智能理解层", "视觉理解 · 语义理解 · 跨模态检索"),
        ("智能决策层", "品牌合规判定 · 审批路由 · 异常告警"),
        ("智能执行层", "自动标注写入 · 批量操作 · 智能归档"),
        ("智能交互层", "对话交互 · 智能推荐 · 上下文助手"),
    ]
    rrect(s, ML, Inches(1.15), CW, Inches(1.4), NAVY)
    for i, (h, b) in enumerate(layers):
        l = ML + Inches(0.18) + Inches(2.95) * i
        rrect(s, l, Inches(1.35), Inches(2.8), Inches(1.0), WHITE)
        tb(s, l + Inches(0.08), Inches(1.45), Inches(2.65), Inches(0.28), h, size=13, bold=True, color=NAVY, align=PP_ALIGN.CENTER)
        tb(s, l + Inches(0.08), Inches(1.8), Inches(2.65), Inches(0.4), b, size=11, color=SLATE, align=PP_ALIGN.CENTER)

    funcs = [
        ("1 AI智能标注", "待入库 → 素材库 → 标签"),
        ("2 AI品牌合规检测", "审批 → 待入库 → 素材库"),
        ("3 AI智能搜索", "素材库 → 首页搜索"),
        ("4 AI审批路由分单", "审批 → 成员管理"),
        ("5 AI素材洞察推荐", "数据 → 素材库 → 任务"),
        ("6 AI智能分享水印", "素材库 → 分享模块"),
        ("7 DAM Copilot", "全平台跨模块入口"),
    ]
    for i, (h, b) in enumerate(funcs):
        if i < 4:
            l, t = ML + Inches(3.0) * i, Inches(2.85)
        else:
            l, t = ML + Inches(1.5) + Inches(3.0) * (i - 4), Inches(4.55)
        card(s, l, t, Inches(2.85), Inches(1.4), fill_c=SOFT2)
        tb(s, l + Inches(0.15), t + Inches(0.25), Inches(2.55), Inches(0.4), h, size=13, bold=True, color=NAVY)
        tb(s, l + Inches(0.15), t + Inches(0.75), Inches(2.55), Inches(0.45), b, size=11, color=SLATE)
    notes(s, "去掉与六大能力域重复页，统一用本全景导航。")

    # ===== 05 生命周期 =====
    s = prs.slides.add_slide(blank)
    bg(s)
    chrome(s, "第二章  ·  总体蓝图", 5)
    title(s, "AI贯穿数字资产完整生命周期", "统一入口 DAM Copilot；底层为企业知识与治理层。")
    rrect(s, ML, Inches(1.15), CW, Inches(0.5), NAVY)
    tb(s, ML, Inches(1.23), CW, Inches(0.35), "DAM Copilot  ·  一句话完成跨模块工作", size=14, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    stages = ["上传入库", "智能标注", "合规预检", "审批分单", "素材库", "智能搜索", "分享水印", "洞察运营"]
    for i, stg in enumerate(stages):
        l = ML + Inches(1.48) * i
        rrect(s, l, Inches(1.9), Inches(1.35), Inches(1.0), ACCENT if i % 2 == 0 else TEAL)
        tb(s, l, Inches(2.15), Inches(1.35), Inches(0.5), stg, size=12, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
        if i < 7:
            tb(s, l + Inches(1.2), Inches(2.15), Inches(0.35), Inches(0.4), "→", size=12, color=MUTED)
    tb(s, ML, Inches(3.15), CW, Inches(0.35), "闭环：存储 → 理解 → 治理 → 发现 → 激活 → 优化", size=14, bold=True, color=CHARCOAL, align=PP_ALIGN.CENTER)

    card(s, ML, Inches(3.7), CW, Inches(2.35))
    tb(s, Inches(0.95), Inches(3.9), Inches(11.5), Inches(0.3), "企业AI知识与治理层", size=14, bold=True, color=NAVY)
    ks = ["品牌规范", "标签体系", "审批规则", "版权政策", "渠道规格", "产品知识", "权限模型", "审计轨迹"]
    for i, k in enumerate(ks):
        col, row = i % 4, i // 4
        l = Inches(0.95) + Inches(2.95) * col
        t = Inches(4.4) + Inches(0.7) * row
        rrect(s, l, t, Inches(2.8), Inches(0.55), SOFT2, line=LINE)
        tb(s, l, t + Inches(0.12), Inches(2.8), Inches(0.32), k, size=12, bold=True, color=CHARCOAL, align=PP_ALIGN.CENTER)
    notes(s, "生命周期地图页，后文按功能展开。")

    # ===== 06-12 七大功能 =====
    feature_page(
        prs, blank, 6,
        "功能一：AI智能标注——入库从“填表”变为“确认”",
        "用户上传后，AI建议字段与标签；一键采纳，关键结果仍由人确认。",
        [
            "市场同事小王需上传200张CK春季产品图。",
            "每张需手工选择分类、来源、SKU、标签等6–8个字段。",
            "标签体系多层，旺季完成200张元数据往往耗时1–2个工作日。",
        ],
        [
            "单张素材人工填写平均耗时数分钟，上传本身反而不是瓶颈。",
            "多级标签难找、易漏，导致Metadata质量不稳定。",
            "SKU匹配依赖经验记忆，版权信息事后补录易遗漏。",
        ],
        "AI解决方案",
        [
            ("视觉识别建议", ["自动建议品类/季节/来源", "展示置信度供确认", "支持一键采纳"]),
            ("SKU智能匹配", ["OCR识别产品信息", "候选SKU自动关联", "用户核对后入库"]),
            ("标签Top推荐", ["企业标签Top5推荐", "个人常用标签记忆", "反馈持续优化"]),
            ("版权信息预判", ["结合来源与元信息", "提示版权字段补全", "降低事后遗漏"]),
        ],
        "试点目标：入库处理时效明显缩短；标签覆盖率与一致性显著提升（以试点基线对比）",
        "AI建议+人工确认。",
    )

    feature_page(
        prs, blank, 7,
        "功能二：AI品牌合规检测——六维度预检，辅助审批决策",
        "AI预检 ≠ 最终审批。AI过滤明确问题，审批人聚焦判断。",
        [
            "TH品牌李经理每天需审批30–50个素材。",
            "逐一检查Logo位置、比例、色彩、构图与画质。",
            "旺季积压严重，不同审批人标准也不一致。",
        ],
        [
            "人工目检耗时长，明确不合规素材也要完整过一遍。",
            "驳回理由书写耗时且口径不统一。",
            "品牌标准更新后，审批人难以及时同步执行。",
        ],
        "六维度合规预检",
        [
            ("Logo合规", ["位置/比例/清晰度", "完整度与安全距离"]),
            ("色彩与构图", ["主色匹配/禁用色", "留白与安全区"]),
            ("画质与文字", ["清晰度/噪点/压缩", "字体与拼写规范"]),
            ("敏感与第三方", ["未授权第三方IP", "人像/水印风险提示"]),
        ],
        "试点目标：明确合规/不合规素材被前置过滤；审批人可参考报告快速决策，驳回理由一键采用",
        "预检不等于终审。",
    )

    # 08 搜索：合并意图示例
    s = prs.slides.add_slide(blank)
    bg(s)
    chrome(s, "第三章  ·  核心功能", 8)
    title(s, "功能三：AI智能搜索——从精确匹配到意图理解", "用户无需理解DAM分类体系，DAM开始理解用户意图。")
    section(s, ML, Inches(1.15), Inches(5.8), Inches(1.7), "典型场景", [
        "经销商想找「CK春季蓝色背景产品图」，关键词搜不到。",
        "设计师要「高端男装正装场景」灵感图，难以用标签描述。",
        "市场知道某张图存在，但不知道文件名，只能翻页。",
    ])
    section(s, Inches(6.85), Inches(1.15), Inches(5.8), Inches(1.7), "核心痛点", [
        "只支持精确关键词，听不懂自然语言。",
        "无法以图搜图，难找视觉相似素材。",
        "结果缺少相关性排序，跨类型资产难联动。",
    ], head=WARN)
    rrect(s, ML, Inches(3.05), CW, Inches(0.95), SOFT, line=LINE)
    tb(s, Inches(0.95), Inches(3.15), Inches(11.5), Inches(0.22), "意图理解示例", size=11, bold=True, color=ACCENT)
    tb(s, Inches(0.95), Inches(3.45), Inches(11.5), Inches(0.4), "「帮我找CK最近一个季度、蓝色背景、没有模特、适合门店大屏使用的横版男装产品素材。」", size=13, color=INK)
    intents = [("品牌", "CK"), ("时间", "近一季度"), ("背景", "蓝色"), ("模特", "无"), ("用途", "门店大屏"), ("版式", "横版"), ("品类", "男装")]
    for i, (k, v) in enumerate(intents):
        l = ML + Inches(1.7) * i
        rrect(s, l, Inches(4.2), Inches(1.6), Inches(0.7), NAVY if i % 2 == 0 else ACCENT)
        tb(s, l, Inches(4.28), Inches(1.6), Inches(0.25), k, size=10, color=WHITE, align=PP_ALIGN.CENTER)
        tb(s, l, Inches(4.52), Inches(1.6), Inches(0.28), v, size=12, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    modes = [("自然语言", "意图拆解多字段"), ("以图搜图", "视觉向量匹配"), ("语义搜索", "风格描述理解"), ("跨模态", "文找图/视频/文档")]
    for i, (h, b) in enumerate(modes):
        l = ML + Inches(3.0) * i
        card(s, l, Inches(5.15), Inches(2.85), Inches(0.95))
        tb(s, l + Inches(0.15), Inches(5.3), Inches(2.55), Inches(0.28), h, size=12, bold=True, color=NAVY)
        tb(s, l + Inches(0.15), Inches(5.65), Inches(2.55), Inches(0.3), b, size=11, color=SLATE)
    kpi(s, "试点目标：搜索Top命中率提升、零结果率下降；非专业用户也能快速找到素材")
    notes(s, "合并原搜索功能页与意图拆解页，消除重复。")

    feature_page(
        prs, blank, 9,
        "功能四：AI审批路由与智能分单——旺季也能稳住节奏",
        "在现有权限体系内智能分派，不绕过审批权限。",
        [
            "旺季CK单日提交可达数十甚至上百素材。",
            "审批人需手工筛选待办，固定规则难适配内容差异。",
            "审批人请假或负载不均时，积压迅速放大。",
        ],
        [
            "手工筛选易漏、易延迟。",
            "静态路由难匹配专业能力与素材内容。",
            "高峰冲击营销节奏；高度相似素材重复审批。",
        ],
        "四大AI分单能力",
        [
            ("智能分单", ["按品牌/品类/类型路由", "负载均衡与请假改派"]),
            ("优先级排序", ["时效/紧急度排序", "当季素材优先处理"]),
            ("审批预测", ["参考历史相似案例", "辅助快速判断"]),
            ("批量建议", ["识别高度相似批次", "一键确认同类结论"]),
        ],
        "试点目标：分单匹配准确、旺季积压下降；审批人工作负载更均衡",
        "批量建议不可自动放行。",
    )

    # 10 洞察：合并示例
    s = prs.slides.add_slide(blank)
    bg(s)
    chrome(s, "第三章  ·  核心功能", 10)
    title(s, "功能五：AI素材洞察与推荐——从被动存储到主动运营", "看板回答「发生了什么」；AI进一步回答「为什么」与「下一步做什么」。")
    section(s, ML, Inches(1.15), Inches(5.8), Inches(1.55), "典型场景", [
        "运营看到下载TOP与上传趋势，但不知哪些素材该推、该清。",
        "经销商选素材仍凭经验，优质资产沉睡、低效资产堆积。",
        "Campaign结束后缺少复盘：缺口、复用、生命周期不清。",
    ])
    section(s, Inches(6.85), Inches(1.15), Inches(5.8), Inches(1.55), "核心痛点", [
        "有报表，缺行动建议。",
        "高相似/重复资产难发现。",
        "渠道素材缺口靠人工感知，滞后。",
    ], head=WARN)
    caps = [
        ("使用热度", "高频下载/分享识别；沉睡资产预警"),
        ("重复治理", "重复/近似素材聚类；清理建议"),
        ("趋势洞察", "风格/色彩趋势变化，选题参考"),
        ("缺口识别", "渠道/版式缺口提示；任务补采"),
        ("生命周期", "临期版权提醒；归档/淘汰建议"),
    ]
    for i, (h, b) in enumerate(caps):
        l = ML + Inches(2.4) * i
        card(s, l, Inches(2.95), Inches(2.25), Inches(1.55))
        tb(s, l + Inches(0.12), Inches(3.1), Inches(2.0), Inches(0.35), h, size=12, bold=True, color=NAVY)
        tb(s, l + Inches(0.12), Inches(3.55), Inches(2.0), Inches(0.75), b, size=11, color=SLATE)
    examples = [
        "过去90天Campaign素材中，部分资产长期未被下载——提示复用或清理。",
        "发现多组高度相似资产，建议纳入资产清理清单。",
        "某渠道竖版素材缺口明显，可转化为任务补采建议。",
    ]
    for i, e in enumerate(examples):
        t = Inches(4.7) + Inches(0.42) * i
        tb(s, ML, t, CW, Inches(0.38), f"示意：{e}", size=12, color=CHARCOAL)
    kpi(s, "试点目标：素材复用率提升；管理决策从经验驱动走向数据+AI建议驱动")
    notes(s, "合并洞察功能与示例页；示例标注为示意，非已验证生产KPI。")

    feature_page(
        prs, blank, 11,
        "功能六：AI智能分享与水印——分享前预防风险",
        "从用户凭经验配置权限，升级为AI辅助策略建议与安全预检。",
        [
            "市场需向华东经销商分享50张CK新品图。",
            "每张要配权限、有效期、密码、水印，操作繁琐。",
            "水印常挡住产品主体；版权受限素材也可能被误外发。",
        ],
        [
            "批量分享配置重复耗时。",
            "水印位置依赖人工，易遮挡主体。",
            "无法智能判断是否适合外部分享。",
        ],
        "三项AI智能能力",
        [
            ("智能水印放置", ["识别主体避开关键区", "角落/背景自动落点", "一键预览效果"]),
            ("分享安全预检", ["版权/敏感/权限检查", "不合规拦截并说明原因"]),
            ("分享策略推荐", ["按素材与接收方建议", "如：仅查看+14天+水印"]),
        ],
        "试点目标：分享配置效率提升；版权误分享风险显著下降（以事件数/拦截数衡量）",
        "分享前预防风险。",
    )

    # 12 Copilot：合并问答示例
    s = prs.slides.add_slide(blank)
    bg(s)
    chrome(s, "第三章  ·  核心功能", 12)
    title(s, "功能七：DAM Copilot——一句话完成过去五步操作", "统一AI入口：提问 → 建议 → 确认 → 执行。")
    section(s, ML, Inches(1.15), Inches(5.8), Inches(1.55), "典型场景", [
        "新经销商不熟悉系统路径，学习成本高。",
        "市场完成「搜索→分组→任务→分享」需跨多页面。",
        "审批人要在长列表中手工翻找可批事项。",
    ])
    section(s, Inches(6.85), Inches(1.15), Inches(5.8), Inches(1.55), "核心痛点", [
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
    card(s, ML, Inches(2.95), CW, Inches(3.1))
    tb(s, Inches(0.95), Inches(3.1), Inches(11.5), Inches(0.28), "Copilot意图类型示例", size=13, bold=True, color=NAVY)
    for i, (h, q) in enumerate(intents):
        col, row = i % 4, i // 4
        l = Inches(0.95) + Inches(3.0) * col
        t = Inches(3.55) + Inches(1.05) * row
        rrect(s, l, t, Inches(2.85), Inches(0.9), SOFT2, line=LINE)
        tb(s, l + Inches(0.12), t + Inches(0.12), Inches(2.6), Inches(0.25), h, size=11, bold=True, color=ACCENT)
        tb(s, l + Inches(0.12), t + Inches(0.42), Inches(2.6), Inches(0.35), q, size=11, color=CHARCOAL)
    kpi(s, "试点目标：新人上手路径缩短；写操作必须确认后执行")
    notes(s, "合并两版Copilot页，统一入口叙事。")

    # ===== 13 任务助手 =====
    s = prs.slides.add_slide(blank)
    bg(s)
    chrome(s, "第三章  ·  核心功能", 13)
    title(s, "能力延伸：AI任务助手——自然语言配置与进度跟踪", "作为Copilot落地场景之一，减少复杂系统操作。")
    rrect(s, ML, Inches(1.15), CW, Inches(1.05), SOFT, line=LINE)
    tb(s, Inches(0.95), Inches(1.28), Inches(11.5), Inches(0.22), "自然语言请求", size=11, bold=True, color=ACCENT)
    tb(s, Inches(0.95), Inches(1.58), Inches(11.5), Inches(0.4), "「创建一个CK秋季Campaign素材收集任务，让华东区域门店在8月30日前，每家上传5张门店陈列图片。」", size=13, color=INK)
    fields = [
        ("任务名称", "CK秋季Campaign门店陈列采集"),
        ("目标用户", "华东区域门店"),
        ("素材要求", "门店陈列图片"),
        ("数量要求", "每店5张"),
        ("截止日期", "8月30日"),
        ("任务说明", "AI自动生成任务描述"),
    ]
    for i, (k, v) in enumerate(fields):
        col, row = i % 3, i // 3
        l = ML + Inches(4.0) * col
        t = Inches(2.45) + Inches(1.25) * row
        card(s, l, t, Inches(3.85), Inches(1.1))
        tb(s, l + Inches(0.18), t + Inches(0.18), Inches(3.5), Inches(0.28), k, size=11, bold=True, color=ACCENT)
        tb(s, l + Inches(0.18), t + Inches(0.55), Inches(3.5), Inches(0.35), v, size=13, color=CHARCOAL)
    for i, e in enumerate(["进度汇总", "缺失素材", "延期风险", "智能提醒", "任务建议"]):
        l = ML + Inches(2.4) * i
        rrect(s, l, Inches(5.2), Inches(2.25), Inches(0.55), NAVY)
        tb(s, l, Inches(5.3), Inches(2.25), Inches(0.35), e, size=12, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    kpi(s, "与Copilot协同：生成任务结构 → 用户确认 → 系统创建 → 持续跟踪")
    notes(s, "保留任务助手作为Copilot深化场景，避免与功能七重复堆叠。")

    # ===== 14 知识与治理 =====
    s = prs.slides.add_slide(blank)
    bg(s)
    chrome(s, "第四章  ·  治理与架构", 14)
    title(s, "企业级AI知识底座与治理", "AI不能脱离企业知识自由判断；权限继承、人在回路、可审计可监控。")
    ks = ["品牌规范", "DAM业务规则", "标签体系", "审批规则", "版权政策", "渠道规格", "产品知识", "操作手册 / FAQ"]
    for i, k in enumerate(ks):
        col, row = i % 4, i // 4
        l = ML + Inches(3.0) * col
        t = Inches(1.15) + Inches(0.85) * row
        card(s, l, t, Inches(2.85), Inches(0.7), fill_c=SOFT2)
        tb(s, l, t + Inches(0.2), Inches(2.85), Inches(0.35), k, size=12, bold=True, color=NAVY, align=PP_ALIGN.CENTER)
    gov = [
        ("权限感知", "继承用户/数据/审批权限，不形成旁路"),
        ("人在回路", "关键执行必须人工确认"),
        ("可审计", "记录建议、依据、确认与动作"),
        ("可解释", "能说明为什么这样判断"),
        ("知识版本", "规则升级后可定位知识版本"),
        ("持续监控", "采纳率、误报漏报、人工修正率"),
    ]
    for i, (h, b) in enumerate(gov):
        l = ML + Inches(2.0) * i
        card(s, l, Inches(3.15), Inches(1.9), Inches(2.4))
        tb(s, l + Inches(0.12), Inches(3.35), Inches(1.65), Inches(0.4), h, size=13, bold=True, color=NAVY)
        tb(s, l + Inches(0.12), Inches(3.9), Inches(1.65), Inches(1.35), b, size=11, color=SLATE)
    kpi(s, "治理主张：AI不绕过人，也不绕过权限；所有建议都有依据，所有动作都可追溯")
    notes(s, "知识底座与治理合并，补齐原0809缺失的治理闭环。")

    # ===== 15 体验对比 =====
    s = prs.slides.add_slide(blank)
    bg(s)
    chrome(s, "第五章  ·  路线与价值", 15)
    title(s, "AI重构DAM业务体验", "更少重复劳动 · 更快发现 · 更稳合规 · 更高利用率")
    before = ["上传", "人工元数据", "人工标签", "人工合规检查", "人工审批分单", "关键词搜索", "经验式分享", "看板报表"]
    after = ["上传", "AI内容理解", "AI标注建议", "六维合规预检", "智能路由分单", "意图/语义搜索", "策略+水印守护", "洞察与推荐"]
    card(s, ML, Inches(1.2), Inches(5.6), Inches(4.85), fill_c=SOFT)
    card(s, Inches(7.05), Inches(1.2), Inches(5.6), Inches(4.85), fill_c=NAVY)
    tb(s, Inches(0.95), Inches(1.4), Inches(5.1), Inches(0.35), "升级前", size=16, bold=True, color=NAVY)
    tb(s, Inches(7.3), Inches(1.4), Inches(5.1), Inches(0.35), "升级后", size=16, bold=True, color=WHITE)
    for i, t in enumerate(before):
        tb(s, Inches(0.95), Inches(2.0) + Inches(0.45) * i, Inches(5.1), Inches(0.4), t, size=14, color=CHARCOAL)
    for i, t in enumerate(after):
        tb(s, Inches(7.3), Inches(2.0) + Inches(0.45) * i, Inches(5.1), Inches(0.4), t, size=14, color=WHITE)
    notes(s, "一条旅程收束七大功能。")

    # ===== 16 路线图（原0809缺失） =====
    s = prs.slides.add_slide(blank)
    bg(s)
    chrome(s, "第五章  ·  路线与价值", 16)
    title(s, "建设路线：先提效，再治理，后智能运营", "按价值密度渐进落地，不一锤子上齐全部能力。")
    phases = [
        ("第一阶段 · AI提效", ACCENT, ["AI智能标注", "AI智能搜索", "企业知识库接入", "基础Copilot问答"], "快速降低高频人工操作"),
        ("第二阶段 · AI治理", TEAL, ["品牌合规六维预检", "审批路由分单", "版权/分享守护", "智能水印"], "提升质量与风险防控"),
        ("第三阶段 · AI运营", NAVY, ["素材洞察推荐", "任务助手", "全量Copilot写操作", "持续模型监控"], "从管理平台到智能运营"),
    ]
    for i, (h, c, items, goal) in enumerate(phases):
        l = ML + Inches(4.0) * i
        card(s, l, Inches(1.2), Inches(3.85), Inches(4.85))
        rrect(s, l + Inches(0.2), Inches(1.45), Inches(3.45), Inches(0.45), c)
        tb(s, l + Inches(0.2), Inches(1.52), Inches(3.45), Inches(0.32), h, size=12, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
        bullets(s, l + Inches(0.3), Inches(2.2), Inches(3.3), Inches(2.8), items, size=13)
        tb(s, l + Inches(0.3), Inches(5.35), Inches(3.3), Inches(0.4), goal, size=12, bold=True, color=ACCENT)
    kpi(s, "建议试点优先：智能标注 + 智能搜索；验证后再扩展合规与Copilot写操作")
    notes(s, "补齐原0809缺失的三阶段路线。")

    # ===== 17 价值+角色 =====
    s = prs.slides.add_slide(blank)
    bg(s)
    chrome(s, "第五章  ·  路线与价值", 17)
    title(s, "业务价值、试点指标与角色获得感", "不虚构已实现ROI；用试点基线对比定义成功。")
    vals = [
        ("运营效率", ["入库填写时间", "搜索时长", "审批等待", "分享配置耗时"]),
        ("资产质量", ["标签覆盖率", "标签采纳率", "Metadata完整度", "重复资产发现量"]),
        ("风险治理", ["预检拦截有效率", "版权误分享事件", "合规标准一致性", "人工修正率"]),
        ("资产运营", ["搜索Top命中", "零结果率", "素材复用率", "沉睡资产激活"]),
    ]
    for i, (h, items) in enumerate(vals):
        l = ML + Inches(3.0) * i
        card(s, l, Inches(1.15), Inches(2.85), Inches(2.55))
        tb(s, l + Inches(0.15), Inches(1.3), Inches(2.55), Inches(0.3), h, size=13, bold=True, color=NAVY)
        bullets(s, l + Inches(0.15), Inches(1.75), Inches(2.55), Inches(1.8), items, size=11)
    roles = [
        ("市场 / 内容运营", "入库更快、找图更准"),
        ("品牌 / 审批负责人", "预检辅助、标准更一致"),
        ("经销商 / 区域团队", "零门槛搜索与问答"),
        ("IT / 数字化负责人", "权限继承、可审计可控"),
        ("项目管理层", "分阶段可见、可复盘"),
        ("DAM产品负责人", "能力嵌入现有模块"),
    ]
    for i, (h, b) in enumerate(roles):
        col, row = i % 3, i // 3
        l = ML + Inches(4.0) * col
        t = Inches(3.95) + Inches(1.0) * row
        card(s, l, t, Inches(3.85), Inches(0.85))
        tb(s, l + Inches(0.15), t + Inches(0.12), Inches(3.55), Inches(0.28), h, size=12, bold=True, color=ACCENT)
        tb(s, l + Inches(0.15), t + Inches(0.45), Inches(3.55), Inches(0.28), b, size=12, color=CHARCOAL)
    notes(s, "价值页与角色页合并，减少收尾碎片感。")

    # ===== 18 结束 =====
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, NAVY)
    tb(s, ML, Inches(1.7), CW, Inches(0.5), "让品牌资产流动更高效", size=30, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    tb(s, ML, Inches(2.4), CW, Inches(0.4), "AI不是独立功能，而是贯穿资产生命周期的智能能力层", size=15, color=RGBColor(0xC9, 0xD3, 0xDE), align=PP_ALIGN.CENTER)
    pillars = [
        ("入库更高效", "标注建议 + 确认入库"),
        ("审批更稳健", "六维预检 + 智能分单"),
        ("搜索更精准", "意图理解 + 以图搜图"),
        ("分享更安全", "策略建议 + 水印守护"),
    ]
    for i, (h, b) in enumerate(pillars):
        l = ML + Inches(3.0) * i
        rrect(s, l, Inches(3.3), Inches(2.85), Inches(1.45), RGBColor(0x16, 0x3A, 0x5F))
        tb(s, l + Inches(0.12), Inches(3.55), Inches(2.6), Inches(0.35), h, size=14, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
        tb(s, l + Inches(0.12), Inches(4.1), Inches(2.6), Inches(0.4), b, size=12, color=RGBColor(0xC9, 0xD3, 0xDE), align=PP_ALIGN.CENTER)
    tb(s, ML, Inches(5.2), CW, Inches(0.4), "让每一份资产可理解、可发现、可创造价值", size=18, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    tb(s, ML, Inches(5.9), CW, Inches(0.35), "建议试点优先：智能标注 + 智能搜索", size=13, color=RGBColor(0xA8, 0xB8, 0xC8), align=PP_ALIGN.CENTER)
    tb(s, ML, Inches(6.5), CW, Inches(0.3), "PVH Corp.  ·  LinkIO  ·  DAM AI Capability Expansion", size=12, color=RGBColor(0x8A, 0x9A, 0xAA), align=PP_ALIGN.CENTER)
    notes(s, "收束并邀请确认试点范围。")

    return prs


def main():
    out_dir = Path(__file__).resolve().parent
    prs = make_prs()
    assert len(prs.slides) == TOTAL
    out = out_dir / "PVH_DAM_AI能力扩展方案_0809优化版.pptx"
    prs.save(out)
    alias = out_dir / "PVH_DAM_AI_Capability_Expansion_0809_Optimized.pptx"
    alias.write_bytes(out.read_bytes())
    print("Wrote", out)
    print("slides", len(prs.slides))


if __name__ == "__main__":
    main()
