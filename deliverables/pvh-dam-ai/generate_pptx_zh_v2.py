#!/usr/bin/env python3
"""《PVH DAM AI能力扩展方案》优化中文版
结合甲方上传稿的场景驱动表达 + 企业级完整故事线。
"""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml import parse_xml
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"

# 视觉：贴近上传稿的浅蓝网格咨询风 + 时尚品牌克制感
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
OK = RGBColor(0x2F, 0x6B, 0x4F)
WARN = RGBColor(0xA6, 0x7C, 0x2A)
BG = RGBColor(0xF7, 0xFA, 0xFC)

W, H = Inches(13.333), Inches(7.5)
ML = Inches(0.65)
CW = Inches(12.0)
FONT = "Microsoft YaHei"


def set_run(run, size=14, bold=False, color=INK, font=FONT):
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    rPr = run._r.get_or_add_rPr()
    for tag, face in (("a:ea", FONT), ("a:latin", FONT)):
        node = rPr.find(qn(tag))
        if node is None:
            rPr.append(parse_xml(f'<{tag} xmlns:a="{A_NS}" typeface="{face}"/>'))
        else:
            node.set("typeface", face)


def tb(slide, left, top, width, height, text, *, size=14, bold=False, color=INK, align=PP_ALIGN.LEFT):
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    set_run(run, size=size, bold=bold, color=color)
    return box


def bullets(slide, left, top, width, height, items, *, size=12, color=CHARCOAL):
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.LEFT
        p.space_after = Pt(5)
        run = p.add_run()
        run.text = f"·  {item}"
        set_run(run, size=size, color=color)
    return box


def fill(shape, color):
    shape.fill.solid()
    shape.fill.fore_color.rgb = color


def noline(shape):
    shape.line.fill.background()


def rect(slide, l, t, w, h, color, *, line=None):
    sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, l, t, w, h)
    fill(sh, color)
    if line is None:
        noline(sh)
    else:
        sh.line.color.rgb = line
        sh.line.width = Pt(1)
    return sh


def rrect(slide, l, t, w, h, color, *, line=None):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, l, t, w, h)
    fill(sh, color)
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
    # subtle top accent
    rect(slide, 0, 0, W, Inches(0.06), ACCENT)


def chrome(slide, chapter, page):
    tb(slide, ML, Inches(7.15), Inches(8), Inches(0.25), chapter, size=10, color=MUTED)
    tb(slide, Inches(10.3), Inches(7.15), Inches(2.4), Inches(0.25), page, size=10, color=MUTED, align=PP_ALIGN.RIGHT)


def title(slide, main, sub=None):
    tb(slide, ML, Inches(0.28), CW, Inches(0.45), main, size=24, bold=True, color=NAVY)
    if sub:
        tb(slide, ML, Inches(0.72), CW, Inches(0.35), sub, size=13, color=SLATE)


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def card(slide, l, t, w, h, *, fill_c=WHITE, line=LINE):
    return rrect(slide, l, t, w, h, fill_c, line=line)


def section_box(slide, l, t, w, h, heading, items, *, head_color=ACCENT):
    card(slide, l, t, w, h)
    tb(slide, l + Inches(0.2), t + Inches(0.15), w - Inches(0.4), Inches(0.3), heading, size=13, bold=True, color=head_color)
    bullets(slide, l + Inches(0.2), t + Inches(0.5), w - Inches(0.4), h - Inches(0.65), items, size=12)


def kpi_bar(slide, text):
    rrect(slide, ML, Inches(6.35), CW, Inches(0.55), NAVY)
    tb(slide, ML + Inches(0.2), Inches(6.45), CW - Inches(0.4), Inches(0.35), text, size=12, bold=True, color=WHITE, align=PP_ALIGN.CENTER)


def make_prs() -> Presentation:
    prs = Presentation()
    prs.slide_width = W
    prs.slide_height = H
    blank = prs.slide_layouts[6]

    # ===== 01 封面 =====
    s = prs.slides.add_slide(blank)
    bg(s)
    # corner blueprint accents
    for x, y in [(Inches(0.4), Inches(0.4)), (Inches(11.8), Inches(0.4)), (Inches(0.4), Inches(6.3)), (Inches(11.8), Inches(6.3))]:
        rrect(s, x, y, Inches(1.1), Inches(0.08), SOFT2)
        rrect(s, x, y, Inches(0.08), Inches(1.1), SOFT2)
    tb(s, ML, Inches(2.35), CW, Inches(0.7), "PVH DAM AI能力扩展方案", size=36, bold=True, color=NAVY, align=PP_ALIGN.CENTER)
    tb(s, ML, Inches(3.15), CW, Inches(0.4), "以AI Copilot重塑数字资产管理全流程", size=18, color=SLATE, align=PP_ALIGN.CENTER)
    tb(s, ML, Inches(3.7), CW, Inches(0.35), "From Digital Asset Management to Digital Asset Intelligence", size=13, color=MUTED, align=PP_ALIGN.CENTER)
    rrect(s, Inches(5.7), Inches(4.25), Inches(1.9), Inches(0.06), ACCENT)
    tb(s, ML, Inches(4.55), CW, Inches(0.6), "在现有DAM之上扩展AI能力：减少人工操作、提升检索与审批效率、\n加强品牌与版权治理，释放数字资产运营价值。", size=13, color=CHARCOAL, align=PP_ALIGN.CENTER)
    tb(s, ML, Inches(6.5), CW, Inches(0.3), "PVH Corp.  ·  企业级正式汇报  ·  2026", size=12, color=MUTED, align=PP_ALIGN.CENTER)
    notes(s, "开场：不是重建DAM，而是在现有平台嵌入AI Copilot能力层。")

    # ===== 02 设计原则 =====
    s = prs.slides.add_slide(blank)
    bg(s)
    chrome(s, "开篇  ·  设计原则", "02 / 18")
    title(s, "设计原则：AI增强而非替代，品牌合规优先", "先对齐原则，再谈功能——关键决策权始终在人。")

    card(s, ML, Inches(1.25), Inches(5.7), Inches(4.5))
    tb(s, Inches(0.9), Inches(1.45), Inches(5.2), Inches(0.35), "项目背景", size=15, bold=True, color=NAVY)
    bullets(s, Inches(0.9), Inches(1.95), Inches(5.2), Inches(3.5), [
        "PVH管理Calvin Klein、Tommy Hilfiger等品牌海量数字资产。",
        "现有DAM已覆盖入库、审批、分发、权限、任务与看板。",
        "痛点集中在：打标耗时、审批周期长、搜索命中低、利用率不足。",
        "品牌合规仍高度依赖人工目检，标准一致性难保障。",
        "本次目标：在现有DAM中嵌入AI，而非另建一套系统。",
    ], size=13)

    principles = [
        ("AI Copilot定位", "AI嵌入现有流程做智能助手，关键决策权始终在人。"),
        ("品牌合规优先", "一切能力围绕CK/TH品牌标准构建，合规检测优先级最高。"),
        ("渐进式落地", "按价值密度分阶段推进，优先高价值、低风险场景。"),
        ("数据安全底线", "私有环境推理，资产不出安全域，不以客户数据训练模型。"),
    ]
    for i, (h, b) in enumerate(principles):
        top = Inches(1.25) + Inches(1.1) * i
        card(s, Inches(6.7), top, Inches(6.0), Inches(0.95))
        tb(s, Inches(6.95), top + Inches(0.15), Inches(5.5), Inches(0.3), h, size=13, bold=True, color=ACCENT)
        tb(s, Inches(6.95), top + Inches(0.48), Inches(5.5), Inches(0.35), b, size=12, color=CHARCOAL)

    kpi_bar(s, "核心理念：让AI做重复劳动，让人聚焦创意与品牌决策")
    notes(s, "用四原则建立信任，尤其强调合规优先与数据安全。")

    # ===== 03 为什么需要 =====
    s = prs.slides.add_slide(blank)
    bg(s)
    chrome(s, "第一章  ·  为什么需要AI", "03 / 18")
    title(s, "人工管理模式正在触碰效率边界", "瓶颈从「有没有系统」转向「如何高效理解、治理与运营资产」。")

    items = [
        ("01 入库", "每张素材需手工填写多字段，旺季批量入库成为瓶颈。"),
        ("02 标签", "多级标签体系难找、易漏，Metadata质量参差不齐。"),
        ("03 搜索", "只认文件名/关键词，自然语言与视觉意图无法理解。"),
        ("04 审批", "人工目检3–5分钟/张，旺季积压，驳回理由不统一。"),
        ("05 合规", "Logo、色彩、构图、敏感内容标准依赖个人经验。"),
        ("06 运营", "知道资产有多少，不知哪些高价值、可复用、该清理。"),
    ]
    for i, (h, b) in enumerate(items):
        col, row = i % 3, i // 3
        l = ML + Inches(4.05) * col
        t = Inches(1.25) + Inches(2.55) * row
        card(s, l, t, Inches(3.9), Inches(2.3))
        tb(s, l + Inches(0.25), t + Inches(0.3), Inches(3.4), Inches(0.35), h, size=15, bold=True, color=NAVY)
        tb(s, l + Inches(0.25), t + Inches(0.85), Inches(3.4), Inches(1.2), b, size=13, color=SLATE)
    notes(s, "快速共鸣六类痛点，为后续七大功能埋伏笔。")

    # ===== 04 能力全景 =====
    s = prs.slides.add_slide(blank)
    bg(s)
    chrome(s, "第二章  ·  总体蓝图", "04 / 18")
    title(s, "AI能力全景：四大智能层 × 七大核心功能", "能力分层清晰，功能嵌入现有DAM模块，而非外挂清单。")

    layers = [
        ("智能理解层", "视觉理解 · 语义理解 · 跨模态检索"),
        ("智能决策层", "品牌合规判定 · 审批路由 · 异常告警"),
        ("智能执行层", "自动标注写入 · 批量操作 · 智能归档"),
        ("智能交互层", "对话交互 · 智能推荐 · 上下文助手"),
    ]
    rrect(s, ML, Inches(1.2), CW, Inches(1.55), NAVY)
    for i, (h, b) in enumerate(layers):
        l = ML + Inches(0.2) + Inches(2.95) * i
        rrect(s, l, Inches(1.4), Inches(2.8), Inches(1.15), WHITE)
        tb(s, l + Inches(0.1), Inches(1.55), Inches(2.6), Inches(0.3), h, size=13, bold=True, color=NAVY, align=PP_ALIGN.CENTER)
        tb(s, l + Inches(0.1), Inches(1.95), Inches(2.6), Inches(0.45), b, size=11, color=SLATE, align=PP_ALIGN.CENTER)

    funcs = [
        ("1 AI智能标注", "待入库 → 素材库 → 标签管理"),
        ("2 AI品牌合规检测", "审批管理 → 待入库 → 素材库"),
        ("3 AI智能搜索", "素材库 → 首页搜索"),
        ("4 AI审批路由分单", "审批管理 → 成员管理"),
        ("5 AI素材洞察推荐", "数据统计 → 素材库 → 任务"),
        ("6 AI智能分享水印", "素材库 → 分享模块"),
        ("7 DAM Copilot", "全平台跨模块统一入口"),
    ]
    for i, (h, b) in enumerate(funcs):
        # 4 + 3 layout
        if i < 4:
            l = ML + Inches(3.05) * i
            t = Inches(3.05)
        else:
            l = ML + Inches(1.5) + Inches(3.05) * (i - 4)
            t = Inches(4.85)
        card(s, l, t, Inches(2.9), Inches(1.5), fill_c=SOFT2)
        tb(s, l + Inches(0.15), t + Inches(0.25), Inches(2.6), Inches(0.45), h, size=13, bold=True, color=NAVY)
        tb(s, l + Inches(0.15), t + Inches(0.8), Inches(2.6), Inches(0.5), b, size=11, color=SLATE)
    notes(s, "全景页对齐范围：上层能力逻辑，下层嵌入现有模块。")

    # ===== 05 生命周期 =====
    s = prs.slides.add_slide(blank)
    bg(s)
    chrome(s, "第二章  ·  总体蓝图", "05 / 18")
    title(s, "AI贯穿数字资产完整生命周期", "统一入口DAM Copilot + 底层知识与治理层。")

    rrect(s, ML, Inches(1.2), CW, Inches(0.55), NAVY)
    tb(s, ML, Inches(1.3), CW, Inches(0.4), "DAM Copilot  ·  一句话完成跨模块工作", size=14, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

    stages = ["上传入库", "智能标注", "合规预检", "审批分单", "素材库", "智能搜索", "分享水印", "洞察运营"]
    for i, stg in enumerate(stages):
        l = ML + Inches(1.48) * i
        rrect(s, l, Inches(2.1), Inches(1.35), Inches(1.1), ACCENT if i % 2 else TEAL)
        tb(s, l, Inches(2.4), Inches(1.35), Inches(0.5), stg, size=12, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
        if i < 7:
            tb(s, l + Inches(1.2), Inches(2.4), Inches(0.35), Inches(0.4), "→", size=12, color=MUTED)

    tb(s, ML, Inches(3.5), CW, Inches(0.35), "闭环：存储 → 理解 → 治理 → 发现 → 激活 → 优化", size=14, bold=True, color=CHARCOAL, align=PP_ALIGN.CENTER)

    card(s, ML, Inches(4.1), CW, Inches(2.0))
    tb(s, Inches(0.9), Inches(4.3), Inches(11.5), Inches(0.35), "企业AI知识与治理层", size=14, bold=True, color=NAVY)
    ks = ["品牌规范", "标签体系", "审批规则", "版权政策", "渠道规格", "产品知识", "权限模型", "审计轨迹"]
    for i, k in enumerate(ks):
        l = Inches(0.9) + Inches(1.5) * i
        rrect(s, l, Inches(4.9), Inches(1.4), Inches(0.7), SOFT2, line=LINE)
        tb(s, l, Inches(5.05), Inches(1.4), Inches(0.4), k, size=11, bold=True, color=CHARCOAL, align=PP_ALIGN.CENTER)
    notes(s, "地图页：后续按七大功能展开，始终回扣生命周期。")

    # helper for feature pages
    def feature_page(num, title_text, value_line, scenario_items, pain_items, solution_title, solution_cols, kpi_text, note):
        sl = prs.slides.add_slide(blank)
        bg(sl)
        chrome(sl, "第三章  ·  核心功能", f"{num} / 18")
        title(sl, title_text, value_line)
        section_box(sl, ML, Inches(1.2), Inches(5.9), Inches(2.15), "典型场景", scenario_items)
        section_box(sl, Inches(6.8), Inches(1.2), Inches(5.9), Inches(2.15), "核心痛点", pain_items, head_color=WARN)
        # solution area
        card(sl, ML, Inches(3.55), CW, Inches(2.55))
        tb(sl, Inches(0.9), Inches(3.7), Inches(11.5), Inches(0.3), solution_title, size=13, bold=True, color=NAVY)
        n = len(solution_cols)
        width = 11.5 / n
        for i, (h, items) in enumerate(solution_cols):
            l = Inches(0.9) + Inches(width) * i
            tb(sl, l, Inches(4.1), Inches(width - 0.15), Inches(0.3), h, size=12, bold=True, color=ACCENT)
            bullets(sl, l, Inches(4.45), Inches(width - 0.15), Inches(1.4), items, size=11)
        kpi_bar(sl, kpi_text)
        notes(sl, note)
        return sl

    # ===== 06 智能标注 =====
    feature_page(
        "06",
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
        "强调AI建议+人工确认；避免承诺未经试点验证的固定百分比。",
    )

    # ===== 07 品牌合规 =====
    feature_page(
        "07",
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
        "务必强调预检定位与人最终拍板。",
    )

    # ===== 08 智能搜索 =====
    feature_page(
        "08",
        "功能三：AI智能搜索——从精确匹配到意图理解",
        "用户无需理解DAM分类体系，DAM开始理解用户意图。",
        [
            "经销商想找「CK春季蓝色背景产品图」，关键词搜不到。",
            "设计师要「高端男装正装场景」灵感图，难以用标签描述。",
            "市场知道某张图存在，但不知道文件名，只能翻页。",
        ],
        [
            "只支持精确关键词，听不懂自然语言。",
            "无法以图搜图，难找视觉相似素材。",
            "结果缺少相关性排序，跨类型资产难联动。",
        ],
        "四种AI搜索模式",
        [
            ("自然语言", ["意图拆解多字段查询", "品牌/季节/场景组合"]),
            ("以图搜图", ["上传参考图找相似", "视觉向量匹配"]),
            ("语义搜索", ["理解抽象风格描述", "语义+标签融合检索"]),
            ("跨模态", ["以文找图/视频/文档", "统一检索体验"]),
        ],
        "试点目标：搜索Top结果命中率提升、零结果率下降；非专业用户也能快速找到素材",
        "现场读一句自然语言示例，拆Brand/场景/用途意图。",
    )

    # ===== 09 审批路由 =====
    feature_page(
        "09",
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
        "强调权限继承与人工确认，尤其批量建议不可自动放行。",
    )

    # ===== 10 洞察推荐 =====
    feature_page(
        "10",
        "功能五：AI素材洞察与推荐——从被动存储到主动运营",
        "看板回答「发生了什么」；AI进一步回答「为什么」与「下一步做什么」。",
        [
            "运营看到下载TOP与上传趋势，但不知哪些素材该推、该清。",
            "经销商选素材仍凭经验，优质资产沉睡、低效资产堆积。",
            "Campaign结束后缺少复盘：缺口、复用、生命周期不清。",
        ],
        [
            "有报表，缺行动建议。",
            "高相似/重复资产难发现。",
            "渠道素材缺口靠人工感知，滞后。",
        ],
        "五类AI洞察能力",
        [
            ("使用热度", ["高频下载/分享识别", "沉睡资产预警"]),
            ("重复治理", ["重复/近似素材聚类", "清理建议输出"]),
            ("趋势洞察", ["风格/色彩趋势变化", "运营选题参考"]),
            ("缺口识别", ["渠道/版式缺口提示", "任务补采建议"]),
            ("生命周期", ["临期版权提醒", "归档/淘汰建议"]),
        ],
        "试点目标：素材复用率提升；管理决策从经验驱动走向数据+AI建议驱动",
        "示例洞察用叙述性场景，标明为能力示意，非已验证生产结果。",
    )

    # ===== 11 分享水印 =====
    feature_page(
        "11",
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
        "用「20天后到期」类可解释原因，增强信任。",
    )

    # ===== 12 Copilot =====
    s = prs.slides.add_slide(blank)
    bg(s)
    chrome(s, "第三章  ·  核心功能", "12 / 18")
    title(s, "功能七：DAM Copilot——一句话完成过去五步操作", "统一AI入口：提问 → 建议 → 确认 → 执行。")

    section_box(s, ML, Inches(1.2), Inches(5.9), Inches(2.0), "典型场景", [
        "新经销商不熟悉系统路径，学习成本高。",
        "市场完成「搜索→分组→任务→分享」需跨多页面。",
        "审批人要在长列表中手工翻找可批事项。",
    ])
    section_box(s, Inches(6.8), Inches(1.2), Inches(5.9), Inches(2.0), "核心痛点", [
        "操作路径深，新人上手慢。",
        "跨模块批量操作点击多、易错。",
        "品牌知识分散在文档中，难即时调用。",
    ], head_color=WARN)

    intents = [
        ("素材检索", "帮我找CK春季蓝色背景产品图"),
        ("批量操作", "把选中图片移到2026春夏文件夹"),
        ("审批执行", "帮我批量处理AI预检通过的5条"),
        ("任务创建", "给华北创建秋装上图任务，截止7月底"),
        ("数据查询", "本月素材上传量环比如何？"),
        ("知识问答", "CK Logo最小尺寸要求是什么？"),
        ("问题诊断", "为什么我看不到TH素材？"),
        ("风险查询", "下个月哪些素材版权到期？"),
    ]
    card(s, ML, Inches(3.4), CW, Inches(2.7))
    tb(s, Inches(0.9), Inches(3.55), Inches(11.5), Inches(0.3), "Copilot意图类型示例", size=13, bold=True, color=NAVY)
    for i, (h, q) in enumerate(intents):
        col, row = i % 4, i // 4
        l = Inches(0.9) + Inches(3.0) * col
        t = Inches(4.0) + Inches(0.9) * row
        rrect(s, l, t, Inches(2.85), Inches(0.75), SOFT2, line=LINE)
        tb(s, l + Inches(0.1), t + Inches(0.08), Inches(2.65), Inches(0.25), h, size=11, bold=True, color=ACCENT)
        tb(s, l + Inches(0.1), t + Inches(0.35), Inches(2.65), Inches(0.3), q, size=10, color=CHARCOAL)
    kpi_bar(s, "试点目标：新人上手路径缩短；从「人找功能」转向「一句话完成任务（确认后执行）」")
    notes(s, "Copilot是体验收束点；所有写操作必须确认。")

    # ===== 13 治理 =====
    s = prs.slides.add_slide(blank)
    bg(s)
    chrome(s, "第四章  ·  治理与架构", "13 / 18")
    title(s, "企业级AI治理：可管、可控、可审计", "AI继承现有权限，关键动作人确认，全过程可追溯。")

    gov = [
        ("权限感知", "继承用户/数据/审批权限，不形成旁路。"),
        ("人在回路", "建议可采纳，关键执行必须人工确认。"),
        ("可审计", "记录建议、依据、确认与最终动作。"),
        ("可解释", "能说明「为什么这样判断」。"),
        ("知识版本", "品牌规则升级后可定位所用知识版本。"),
        ("持续监控", "采纳率、误报漏报、人工修正率持续评估。"),
    ]
    for i, (h, b) in enumerate(gov):
        col, row = i % 3, i // 3
        l = ML + Inches(4.05) * col
        t = Inches(1.25) + Inches(2.5) * row
        card(s, l, t, Inches(3.9), Inches(2.25))
        tb(s, l + Inches(0.25), t + Inches(0.35), Inches(3.4), Inches(0.4), h, size=15, bold=True, color=NAVY)
        tb(s, l + Inches(0.25), t + Inches(0.95), Inches(3.4), Inches(1.0), b, size=13, color=SLATE)
    notes(s, "对IT与品牌负责人建立信任的关键页。")

    # ===== 14 Before After =====
    s = prs.slides.add_slide(blank)
    bg(s)
    chrome(s, "第五章  ·  路线与价值", "14 / 18")
    title(s, "AI重构DAM业务体验", "更少重复劳动 · 更快发现 · 更稳合规 · 更高利用率")

    before = ["上传", "人工元数据", "人工标签", "人工合规检查", "人工审批分单", "关键词搜索", "经验式分享", "看板报表"]
    after = ["上传", "AI内容理解", "AI标注建议", "六维合规预检", "智能路由分单", "意图/语义搜索", "策略+水印守护", "洞察与推荐"]
    card(s, ML, Inches(1.25), Inches(5.7), Inches(5.3), fill_c=WHITE)
    card(s, Inches(6.95), Inches(1.25), Inches(5.7), Inches(5.3), fill_c=NAVY)
    tb(s, Inches(0.9), Inches(1.45), Inches(5.2), Inches(0.35), "升级前", size=16, bold=True, color=NAVY)
    tb(s, Inches(7.2), Inches(1.45), Inches(5.2), Inches(0.35), "升级后", size=16, bold=True, color=WHITE)
    for i, t in enumerate(before):
        tb(s, Inches(0.9), Inches(2.05) + Inches(0.5) * i, Inches(5.2), Inches(0.4), t, size=14, color=CHARCOAL)
    for i, t in enumerate(after):
        tb(s, Inches(7.2), Inches(2.05) + Inches(0.5) * i, Inches(5.2), Inches(0.4), t, size=14, color=WHITE)
    notes(s, "一条旅程对照收束七大功能。")

    # ===== 15 Roadmap =====
    s = prs.slides.add_slide(blank)
    bg(s)
    chrome(s, "第五章  ·  路线与价值", "15 / 18")
    title(s, "建设路线：先提效，再治理，后智能运营", "按价值密度渐进落地，不一锤子上齐全部能力。")

    phases = [
        ("第一阶段 · AI提效", ACCENT, ["AI智能标注", "AI智能搜索", "企业知识库接入", "基础Copilot问答"], "快速降低高频人工操作"),
        ("第二阶段 · AI治理", TEAL, ["品牌合规六维预检", "审批路由分单", "版权/分享守护", "智能水印"], "提升质量与风险防控"),
        ("第三阶段 · AI运营", NAVY, ["素材洞察推荐", "任务助手", "全量Copilot写操作", "持续模型监控"], "从管理平台到智能运营"),
    ]
    for i, (h, c, items, goal) in enumerate(phases):
        l = ML + Inches(4.05) * i
        card(s, l, Inches(1.25), Inches(3.9), Inches(5.3))
        rrect(s, l + Inches(0.2), Inches(1.5), Inches(3.5), Inches(0.5), c)
        tb(s, l + Inches(0.2), Inches(1.58), Inches(3.5), Inches(0.35), h, size=13, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
        bullets(s, l + Inches(0.3), Inches(2.3), Inches(3.3), Inches(3.0), items, size=13)
        tb(s, l + Inches(0.3), Inches(5.7), Inches(3.3), Inches(0.5), goal, size=12, bold=True, color=ACCENT)
    notes(s, "建议试点优先：智能标注+智能搜索；验证后再扩合规与Copilot写操作。")

    # ===== 16 价值 =====
    s = prs.slides.add_slide(blank)
    bg(s)
    chrome(s, "第五章  ·  路线与价值", "16 / 18")
    title(s, "业务价值与试点衡量指标", "不虚构已实现ROI；用试点基线对比定义成功。")

    vals = [
        ("运营效率", ["入库填写时间", "搜索时长", "审批等待", "分享配置耗时"]),
        ("资产质量", ["标签覆盖率", "标签采纳率", "Metadata完整度", "重复资产发现量"]),
        ("风险治理", ["预检拦截有效率", "版权误分享事件", "合规标准一致性", "人工修正率"]),
        ("资产运营", ["搜索Top命中", "零结果率", "素材复用率", "沉睡资产激活"]),
    ]
    for i, (h, items) in enumerate(vals):
        l = ML + Inches(3.05) * i
        card(s, l, Inches(1.25), Inches(2.9), Inches(3.7))
        tb(s, l + Inches(0.15), Inches(1.45), Inches(2.6), Inches(0.4), h, size=14, bold=True, color=NAVY)
        bullets(s, l + Inches(0.15), Inches(2.0), Inches(2.6), Inches(2.7), items, size=12)

    card(s, ML, Inches(5.2), CW, Inches(1.5), fill_c=SOFT2)
    tb(s, Inches(0.9), Inches(5.4), Inches(11.5), Inches(0.3), "参考目标方向（需以试点基线校准，不作为承诺值）", size=12, bold=True, color=ACCENT)
    tb(s, Inches(0.9), Inches(5.85), Inches(11.5), Inches(0.6), "入库时效↑ · 审批周期↓ · 搜索命中↑ · 合规前置拦截↑  —— 具体幅度通过Pilot Measurement共同确认", size=13, color=CHARCOAL)
    notes(s, "把上传稿里的70%/50%/40%/90%改为「目标方向」，避免无承诺。")

    # ===== 17 价值总结卡 =====
    s = prs.slides.add_slide(blank)
    bg(s)
    chrome(s, "第五章  ·  路线与价值", "17 / 18")
    title(s, "对业务团队意味着什么", "用一句话讲清每个角色的获得感。")

    roles = [
        ("市场 / 内容运营", "入库更快、找图更准、跨模块操作更少。"),
        ("品牌 / 审批负责人", "预检报告辅助决策，标准更一致，积压更可控。"),
        ("经销商 / 区域团队", "零门槛搜索与Copilot问答，降低系统学习成本。"),
        ("IT / 数字化负责人", "权限继承、私有推理、可审计可监控，风险可控。"),
        ("项目管理层", "分阶段可见成果，试点指标可衡量、可复盘。"),
        ("DAM产品负责人", "能力嵌入现有模块，产品主线清晰、可演进。"),
    ]
    for i, (h, b) in enumerate(roles):
        col, row = i % 3, i // 3
        l = ML + Inches(4.05) * col
        t = Inches(1.25) + Inches(2.55) * row
        card(s, l, t, Inches(3.9), Inches(2.3))
        tb(s, l + Inches(0.25), t + Inches(0.35), Inches(3.4), Inches(0.5), h, size=14, bold=True, color=NAVY)
        tb(s, l + Inches(0.25), t + Inches(1.0), Inches(3.4), Inches(1.0), b, size=13, color=SLATE)
    notes(s, "按听众角色收束价值，便于Q&A对位。")

    # ===== 18 结束 =====
    s = prs.slides.add_slide(blank)
    rect(s, 0, 0, W, H, NAVY)
    tb(s, ML, Inches(1.7), CW, Inches(0.5), "让品牌资产流动更高效", size=30, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    tb(s, ML, Inches(2.4), CW, Inches(0.4), "AI不是独立功能，而是贯穿资产生命周期的智能能力层", size=15, color=RGBColor(0xC9, 0xD3, 0xDE), align=PP_ALIGN.CENTER)

    pillars = [
        ("入库更高效", "标注建议+确认入库"),
        ("审批更稳健", "六维预检+智能分单"),
        ("搜索更精准", "意图理解+以图搜图"),
        ("分享更安全", "策略建议+水印守护"),
    ]
    for i, (h, b) in enumerate(pillars):
        l = ML + Inches(3.05) * i
        rrect(s, l, Inches(3.3), Inches(2.9), Inches(1.5), RGBColor(0x16, 0x3A, 0x5F))
        tb(s, l + Inches(0.15), Inches(3.55), Inches(2.6), Inches(0.4), h, size=14, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
        tb(s, l + Inches(0.15), Inches(4.1), Inches(2.6), Inches(0.45), b, size=12, color=RGBColor(0xC9, 0xD3, 0xDE), align=PP_ALIGN.CENTER)

    tb(s, ML, Inches(5.3), CW, Inches(0.4), "让每一份资产可理解、可发现、可创造价值", size=18, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    tb(s, ML, Inches(6.3), CW, Inches(0.3), "PVH Corp.  ·  LinkIO  ·  DAM AI Capability Expansion", size=12, color=RGBColor(0x9A, 0xA8, 0xB8), align=PP_ALIGN.CENTER)
    notes(s, "收尾邀请讨论：试点范围建议智能标注+搜索；治理与安全要求同步确认。")

    return prs


def main():
    out_dir = Path(__file__).resolve().parent
    out = out_dir / "PVH_DAM_AI能力扩展方案_优化中文版.pptx"
    prs = make_prs()
    prs.save(out)
    # also ascii alias
    alias = out_dir / "PVH_DAM_AI_Capability_Expansion_ZH_Optimized.pptx"
    alias.write_bytes(out.read_bytes())
    print(f"Wrote {out}")
    print(f"Wrote {alias}")
    print("slides", len(prs.slides))


if __name__ == "__main__":
    main()
