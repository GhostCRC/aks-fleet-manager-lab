#!/usr/bin/env python3
"""
Generate the "Azure Kubernetes Fleet Manager" enablement deck.

Usage:
    pip install python-pptx
    python build_pptx.py            # writes AKS-Fleet-Manager.pptx next to this file

All Fleet Manager facts validated against the az fleet extension 1.10.1 and
Microsoft Learn (kubernetes-fleet). LTS facts from learn.microsoft.com/azure/aks/long-term-support.
"""
from __future__ import annotations
import os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn

# ---------------------------------------------------------------- palette -----
AZURE  = RGBColor(0x00, 0x78, 0xD4)
NAVY   = RGBColor(0x24, 0x3A, 0x5E)
TEAL   = RGBColor(0x00, 0xB7, 0xC3)
LIGHT  = RGBColor(0xF3, 0xF2, 0xF1)
CARD   = RGBColor(0xEA, 0xF2, 0xFB)
DARK   = RGBColor(0x20, 0x1F, 0x1E)
GRAY   = RGBColor(0x60, 0x5E, 0x5C)
GREEN  = RGBColor(0x10, 0x7C, 0x10)
ORANGE = RGBColor(0xD8, 0x3B, 0x01)
RED    = RGBColor(0xA4, 0x26, 0x2A)
WHITE  = RGBColor(0xFF, 0xFF, 0xFF)

EMU_W = Inches(13.333)
EMU_H = Inches(7.5)

prs = Presentation()
prs.slide_width = EMU_W
prs.slide_height = EMU_H
BLANK = prs.slide_layouts[6]

# --------------------------------------------------------------- helpers ------

def _set_font(run, size=18, bold=False, color=DARK, italic=False, name="Segoe UI"):
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    run.font.name = name


def add_slide():
    return prs.slides.add_slide(BLANK)


def rect(slide, l, t, w, h, fill=None, line=None, shape=MSO_SHAPE.RECTANGLE, line_w=None):
    sp = slide.shapes.add_shape(shape, l, t, w, h)
    if fill is None:
        sp.fill.background()
    else:
        sp.fill.solid()
        sp.fill.fore_color.rgb = fill
    if line is None:
        sp.line.fill.background()
    else:
        sp.line.color.rgb = line
        sp.line.width = line_w or Pt(1)
    sp.shadow.inherit = False
    return sp


def text_in(shape, lines, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, wrap=True):
    """lines: list of dicts {text,size,bold,color,italic,space_after,align,bullet,level}"""
    tf = shape.text_frame
    tf.word_wrap = wrap
    tf.vertical_anchor = anchor
    tf.margin_left = Inches(0.1)
    tf.margin_right = Inches(0.1)
    tf.margin_top = Inches(0.04)
    tf.margin_bottom = Inches(0.04)
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = ln.get("align", align)
        p.level = ln.get("level", 0)
        if ln.get("space_after") is not None:
            p.space_after = Pt(ln["space_after"])
        if ln.get("space_before") is not None:
            p.space_before = Pt(ln["space_before"])
        run = p.add_run()
        run.text = ln["text"]
        _set_font(run, ln.get("size", 18), ln.get("bold", False),
                  ln.get("color", DARK), ln.get("italic", False),
                  ln.get("name", "Segoe UI"))
    return tf


def textbox(slide, l, t, w, h, lines, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, wrap=True):
    tb = slide.shapes.add_textbox(l, t, w, h)
    text_in(tb, lines, align, anchor, wrap)
    return tb


def content_slide(title, kicker=None, page=None):
    """Standard content slide: navy title band + accent line + footer. Returns (slide, body_top)."""
    s = add_slide()
    rect(s, 0, 0, EMU_W, EMU_H, fill=WHITE)                      # white bg
    band = rect(s, 0, 0, EMU_W, Inches(1.15), fill=NAVY)         # title band
    rect(s, 0, Inches(1.15), EMU_W, Inches(0.06), fill=TEAL)     # accent line
    lines = []
    if kicker:
        lines.append({"text": kicker.upper(), "size": 12, "bold": True, "color": TEAL,
                      "space_after": 2})
    lines.append({"text": title, "size": 27, "bold": True, "color": WHITE})
    text_in(band, lines, anchor=MSO_ANCHOR.MIDDLE)
    band.text_frame.margin_left = Inches(0.6)
    # footer
    textbox(s, Inches(0.5), Inches(7.05), Inches(9), Inches(0.35),
            [{"text": "Azure Kubernetes Fleet Manager  ·  AKS upgrade enablement",
              "size": 9, "color": GRAY}])
    if page is not None:
        textbox(s, Inches(12.2), Inches(7.05), Inches(0.9), Inches(0.35),
                [{"text": str(page), "size": 9, "color": GRAY, "align": PP_ALIGN.RIGHT}])
    return s, Inches(1.45)


def bullets(slide, l, t, w, h, items):
    """items: list of (text, level, kind) where kind in {'', 'head', 'good', 'warn', 'code'}."""
    tb = slide.shapes.add_textbox(l, t, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    for i, it in enumerate(items):
        text, level, kind = (it + ("", 0, ""))[:3] if isinstance(it, tuple) else (it, 0, "")
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.level = level
        p.space_after = Pt(7)
        p.space_before = Pt(2)
        run = p.add_run()
        marker = {"good": "✔  ", "warn": "▲  ", "head": ""}.get(kind, ("•  " if level == 0 else "–  "))
        run.text = marker + text
        color = {"good": GREEN, "warn": ORANGE, "head": AZURE}.get(kind, DARK)
        size = 19 if kind == "head" else (16 if level >= 1 else 17)
        _set_font(run, size, bold=(kind == "head"), color=color,
                  name=("Consolas" if kind == "code" else "Segoe UI"))
        if kind == "code":
            _set_font(run, 14, color=NAVY, name="Consolas")
    return tb


def table(slide, l, t, w, h, data, col_w=None, header_fill=AZURE, font=13, header_font=13):
    rows, cols = len(data), len(data[0])
    gtbl = slide.shapes.add_table(rows, cols, l, t, w, h)
    tbl = gtbl.table
    # remove default banding style -> set first row header manual
    if col_w:
        total = sum(col_w)
        for j, cw in enumerate(col_w):
            tbl.columns[j].width = Emu(int(w * cw / total))
    for i, row in enumerate(data):
        for j, val in enumerate(row):
            cell = tbl.cell(i, j)
            cell.margin_left = Inches(0.08)
            cell.margin_right = Inches(0.08)
            cell.margin_top = Inches(0.03)
            cell.margin_bottom = Inches(0.03)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            if i == 0:
                cell.fill.fore_color.rgb = header_fill
            else:
                cell.fill.fore_color.rgb = WHITE if i % 2 else LIGHT
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT
            r = p.add_run()
            r.text = str(val)
            _set_font(r, header_font if i == 0 else font,
                      bold=(i == 0), color=(WHITE if i == 0 else DARK))
    return tbl


def chip(slide, l, t, w, h, text, fill, txt_color=WHITE, size=14, bold=True, shape=MSO_SHAPE.ROUNDED_RECTANGLE):
    sp = rect(slide, l, t, w, h, fill=fill, shape=shape)
    text_in(sp, [{"text": text, "size": size, "bold": bold, "color": txt_color,
                  "align": PP_ALIGN.CENTER}], align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    return sp


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


PAGE = 0
def pg():
    global PAGE
    PAGE += 1
    return PAGE

# =============================================================== SLIDE 1 =======
s = add_slide()
rect(s, 0, 0, EMU_W, EMU_H, fill=NAVY)
rect(s, 0, Inches(4.55), EMU_W, Inches(0.08), fill=TEAL)
rect(s, Inches(0.9), Inches(2.0), Inches(0.18), Inches(2.3), fill=TEAL)
textbox(s, Inches(1.25), Inches(1.9), Inches(11), Inches(2.6), [
    {"text": "AZURE KUBERNETES SERVICE", "size": 15, "bold": True, "color": TEAL, "space_after": 6},
    {"text": "Azure Kubernetes Fleet Manager", "size": 44, "bold": True, "color": WHITE, "space_after": 6},
    {"text": "Orchestrating AKS upgrades across many clusters — safely, consistently, at scale",
     "size": 20, "color": RGBColor(0xCF, 0xE4, 0xF7)},
])
textbox(s, Inches(1.25), Inches(4.85), Inches(11), Inches(1.2), [
    {"text": "Customer enablement  ·  Kubernetes version + node-image upgrades  ·  Long-Term Support",
     "size": 14, "color": RGBColor(0xB9, 0xC7, 0xD9)},
    {"text": "Hands-on lab included  ·  Commands validated on az fleet extension 1.10.1",
     "size": 12, "color": GRAY, "space_before": 4},
])
notes(s, "Goal of this session: show why Azure Kubernetes Fleet Manager is the right way to "
         "upgrade a fleet of AKS clusters, and walk through the concepts, the CLI, and a hands-on "
         "lab. We close with Kubernetes Long-Term Support (LTS) and its cost/benefit trade-off.")

# =============================================================== SLIDE 2 =======
s, top = content_slide("Agenda", kicker="What we'll cover", page=pg())
col1 = [
    ("The challenge: upgrading AKS at scale", 0),
    ("What Fleet Manager is — hub vs hubless", 0),
    ("Member clusters & update groups", 0),
    ("Update orchestration object model", 0),
    ("Update types & node-image selection", 0),
    ("Staged rollouts & approval gates", 0),
]
col2 = [
    ("Auto-upgrade profiles & channels", 0),
    ("Safety, resilience & version skew", 0),
    ("RBAC, portal & CLI experience", 0),
    ("Hands-on lab walkthrough", 0),
    ("Kubernetes Long-Term Support (LTS)", 0),
    ("Summary & next steps", 0),
]
bullets(s, Inches(0.7), top, Inches(6.0), Inches(5.2), col1)
bullets(s, Inches(6.9), top, Inches(6.0), Inches(5.2), col2)
notes(s, "Roadmap for the session. The LTS deep-dive sits just before the summary, per request.")

# =============================================================== SLIDE 3 =======
s, top = content_slide("The challenge: upgrading AKS at scale",
                       kicker="Why this matters", page=pg())
textbox(s, Inches(0.7), top, Inches(12), Inches(0.5), [
    {"text": "Kubernetes ships a new minor version ~every 4 months, with ~1 year of community "
             "support. Multiply that by every cluster you run:", "size": 16, "color": GRAY}])
data = [
    ["Pain without Fleet Manager", "Consequence"],
    ["Upgrade each cluster by hand, one command at a time", "Slow, error-prone, doesn't scale"],
    ["No guaranteed order across environments", "Prod can be upgraded before dev is validated"],
    ["No soak / bake time between environments", "Regressions reach prod with no early warning"],
    ["Node OS images drift per cluster", "Inconsistent patch levels & hard-to-debug issues"],
    ["No single view of versions & node images", "Version sprawl; unsupported clusters slip through"],
]
table(s, Inches(0.7), Inches(2.35), Inches(12.0), Inches(3.9), data, col_w=[5, 5], font=15)
notes(s, "Frame the problem in the customer's language. The more clusters and environments, the "
         "more these pains compound. Fleet Manager exists to remove exactly this toil.")

# =============================================================== SLIDE 4 =======
s, top = content_slide("What is Azure Kubernetes Fleet Manager?",
                       kicker="The service", page=pg())
bullets(s, Inches(0.7), top, Inches(6.2), Inches(5.0), [
    ("One place to manage MANY AKS clusters", 0, "head"),
    ("Update orchestration — Kubernetes + node-image upgrades (our focus)", 0),
    ("Workload / config placement, multi-cluster networking, DNS — only with a hub", 0),
    ("A Fleet is an Azure (ARM) resource; AKS clusters join as members", 0),
    ("Update orchestration is Generally Available", 0, "good"),
    ("A hubless fleet is free — no hub cluster required for upgrades", 0, "good"),
])
# mini architecture diagram
dl = Inches(7.3); dw = Inches(5.3)
chip(s, dl, Inches(1.7), dw, Inches(0.8), "Azure Kubernetes Fleet Manager  (hubless)", NAVY, size=13)
for i, (name, grp) in enumerate([("aks-dev", "dev"), ("aks-staging", "staging"), ("aks-prod", "prod")]):
    cx = dl + Inches(0.15) + i * Inches(1.75)
    chip(s, cx, Inches(3.4), Inches(1.6), Inches(1.1), f"{name}\n({grp})", AZURE, size=12)
    con = s.shapes.add_connector(2, cx + Inches(0.8), Inches(2.5), cx + Inches(0.8), Inches(3.4))
    con.line.color.rgb = TEAL; con.line.width = Pt(2)
textbox(s, dl, Inches(4.7), dw, Inches(0.5),
        [{"text": "One fleet orchestrates upgrades across all members",
          "size": 12, "italic": True, "color": GRAY, "align": PP_ALIGN.CENTER}])
notes(s, "Fleet Manager is the control plane for multi-cluster operations. For upgrades you only "
         "need the free hubless mode. A hub cluster unlocks workload placement etc., out of scope here.")

# =============================================================== SLIDE 5 =======
s, top = content_slide("Hub vs hubless — which do you need?",
                       kicker="Choosing a fleet type", page=pg())
data = [
    ["Capability", "Hubless", "Hub"],
    ["Kubernetes & node-image update orchestration", "Yes (GA)", "Yes (GA)"],
    ["Auto-upgrade profiles", "Yes (GA)", "Yes (GA)"],
    ["Workload / resource placement", "No", "Yes"],
    ["Managed namespaces, DNS LB, multi-cluster networking", "No", "Yes"],
    ["Cost of the fleet resource", "Free", "Pay for a 1-node hub AKS cluster"],
    ["Conversion", "Can add a hub later", "Cannot revert to hubless"],
]
table(s, Inches(0.7), top, Inches(12.0), Inches(4.0), data, col_w=[6.2, 2.4, 3.4], font=14)
chip(s, Inches(0.7), Inches(6.2), Inches(12.0), Inches(0.7),
     "For upgrades you do NOT need a hub — this lab uses a free, hubless fleet.", GREEN, size=15)
notes(s, "Key decision de-risked: hubless is free and fully capable for upgrade orchestration. "
         "Only go hub if you also want workload placement or multi-cluster networking.")

# =============================================================== SLIDE 6 =======
s, top = content_slide("Member clusters & update groups",
                       kicker="Building blocks", page=pg())
bullets(s, Inches(0.7), top, Inches(6.2), Inches(4.6), [
    ("AKS clusters join the fleet as members", 0),
    ("Each member carries an update group — a plain string tag", 0),
    ("e.g. dev, staging, prod", 1),
    ("A member belongs to exactly ONE update group", 0),
    ("Groups are how stages target clusters", 0),
    ("Update runs support AKS members only", 0, "warn"),
    ("Arc-enabled clusters: workload placement only, not upgrades", 1),
])
box = rect(s, Inches(7.2), Inches(1.7), Inches(5.5), Inches(3.6), fill=LIGHT, line=AZURE, line_w=Pt(1))
text_in(box, [
    {"text": "Join a cluster & tag its group", "size": 13, "bold": True, "color": NAVY, "space_after": 8},
    {"text": "az fleet member create \\", "size": 12.5, "color": NAVY, "name": "Consolas"},
    {"text": "  -g $RG -f $FLEET -n aks-dev \\", "size": 12.5, "color": NAVY, "name": "Consolas"},
    {"text": "  --member-cluster-id $DEV_ID \\", "size": 12.5, "color": NAVY, "name": "Consolas"},
    {"text": "  --update-group dev", "size": 12.5, "color": NAVY, "name": "Consolas", "space_after": 10},
    {"text": "Move a member to another group", "size": 13, "bold": True, "color": NAVY, "space_after": 8},
    {"text": "az fleet member update \\", "size": 12.5, "color": NAVY, "name": "Consolas"},
    {"text": "  -g $RG -f $FLEET -n aks-dev \\", "size": 12.5, "color": NAVY, "name": "Consolas"},
    {"text": "  --update-group prod", "size": 12.5, "color": NAVY, "name": "Consolas"},
], anchor=MSO_ANCHOR.TOP)
box.text_frame.margin_left = Inches(0.2)
notes(s, "Update groups are just labels on members — no separate resource. They drive which "
         "clusters a stage upgrades. This is what makes dev/staging/prod ordering possible.")

# =============================================================== SLIDE 7 =======
s, top = content_slide("Update orchestration: the object model",
                       kicker="How it fits together", page=pg())
# nested hierarchy on the left
lx = Inches(0.7)
chip(s, lx, Inches(1.7), Inches(6.4), Inches(0.7), "Update Strategy  (reusable template)", NAVY, size=14)
chip(s, lx + Inches(0.4), Inches(2.55), Inches(6.0), Inches(0.65), "Stage(s)  — run sequentially", AZURE, size=13)
chip(s, lx + Inches(0.8), Inches(3.35), Inches(5.6), Inches(0.65), "Group(s)  — run in parallel", TEAL, size=13, txt_color=NAVY)
chip(s, lx + Inches(1.2), Inches(4.15), Inches(5.2), Inches(0.65), "Member clusters — sequential in a group", RGBColor(0xCF,0xE4,0xF7), size=12, txt_color=NAVY)
# right column boxes
rx = Inches(7.5)
b1 = rect(s, rx, Inches(1.7), Inches(5.2), Inches(1.55), fill=LIGHT, line=AZURE, line_w=Pt(1))
text_in(b1, [
    {"text": "Update Run", "size": 15, "bold": True, "color": AZURE, "space_after": 4},
    {"text": "One execution — manual or auto. References inline stages OR a saved strategy. Carries "
             "upgrade-type + version + node-image selection.", "size": 12.5, "color": DARK},
], anchor=MSO_ANCHOR.TOP)
b1.text_frame.margin_left = Inches(0.15)
b2 = rect(s, rx, Inches(3.5), Inches(5.2), Inches(1.55), fill=LIGHT, line=GREEN, line_w=Pt(1))
text_in(b2, [
    {"text": "Auto-Upgrade Profile", "size": 15, "bold": True, "color": GREEN, "space_after": 4},
    {"text": "Watches AKS releases; auto-creates & starts runs on a channel. Optionally follows an "
             "update strategy.", "size": 12.5, "color": DARK},
], anchor=MSO_ANCHOR.TOP)
b2.text_frame.margin_left = Inches(0.15)
textbox(s, lx, Inches(5.05), Inches(6.4), Inches(1.0), [
    {"text": "Strategies are reusable ARM resources — define dev→staging→prod once, reuse across "
             "many runs and profiles.", "size": 12.5, "italic": True, "color": GRAY}])
notes(s, "The mental model: a Strategy contains Stages, which contain Groups, which contain member "
         "clusters. A Run executes a goal; a Profile automates creating runs. Stages are sequential, "
         "groups within a stage are parallel, clusters within a group are sequential.")

# =============================================================== SLIDE 8 =======
s, top = content_slide("Update types & node-image selection",
                       kicker="What a run upgrades", page=pg())
data = [
    ["--upgrade-type", "Control plane", "Node pools (K8s)", "Node OS image"],
    ["Full", "Yes", "Yes", "Yes"],
    ["ControlPlaneOnly", "Yes", "No", "No"],
    ["NodeImageOnly", "No", "No", "Yes"],
]
table(s, Inches(0.7), top, Inches(12.0), Inches(2.0), data, col_w=[3.4, 2.8, 2.9, 2.9], font=14)
data2 = [
    ["--node-image-selection", "Behavior"],
    ["Latest", "Each cluster gets the latest image in its own region — freshest patches"],
    ["Consistent", "One image used across all clusters/regions — reproducible fleet-wide"],
]
table(s, Inches(0.7), Inches(4.0), Inches(12.0), Inches(1.6), data2, col_w=[3.4, 8.6], font=14)
bullets(s, Inches(0.7), Inches(5.75), Inches(12), Inches(1.1), [
    ("You choose the target Kubernetes version; Fleet picks the node image (you pick Latest/Consistent)", 0),
    ("Node images expire after 90 days — long-paused runs may fail on later clusters", 0, "warn"),
])
notes(s, "Full is the everyday choice. NodeImageOnly is for OS/security patching without a version "
         "change. Consistent guarantees identical images across the fleet; Latest keeps each region "
         "freshest. Remember the 90-day image validity caveat.")

# =============================================================== SLIDE 9 =======
s, top = content_slide("Staged rollout: dev → staging → prod",
                       kicker="Controlled upgrades", page=pg())
# horizontal stage flow
y = Inches(1.75)
stages = [("Stage: dev", "group dev", AZURE), ("Stage: staging", "group staging", AZURE),
          ("Stage: prod", "group prod", AZURE)]
x = Inches(0.7)
bw = Inches(2.9); gap = Inches(0.75)
for i, (title, grp, col) in enumerate(stages):
    sp = rect(s, x, y, bw, Inches(1.2), fill=col, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    text_in(sp, [{"text": title, "size": 15, "bold": True, "color": WHITE, "align": PP_ALIGN.CENTER,
                  "space_after": 2},
                 {"text": grp, "size": 12, "color": RGBColor(0xDF,0xEE,0xFB), "align": PP_ALIGN.CENTER}],
            align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    if i < 2:
        ax = x + bw + Inches(0.05)
        arr = rect(s, ax, y + Inches(0.32), gap - Inches(0.1), Inches(0.55), fill=TEAL,
                   shape=MSO_SHAPE.RIGHT_ARROW)
        text_in(arr, [{"text": "wait", "size": 10, "bold": True, "color": NAVY, "align": PP_ALIGN.CENTER}],
                align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    x = x + bw + gap
bullets(s, Inches(0.7), Inches(3.35), Inches(6.3), Inches(3.3), [
    ("Stages run sequentially; groups within a stage run in parallel", 0),
    ("Clusters within a group upgrade one at a time (raise with maxConcurrency, preview)", 0),
    ("afterStageWaitInSeconds adds soak/bake time between stages", 0),
    ("Define once as a strategy — reuse across runs & auto-upgrade", 0, "good"),
    ("Up to 50 groups per stage", 0),
])
box = rect(s, Inches(7.3), Inches(3.35), Inches(5.4), Inches(3.15), fill=LIGHT, line=AZURE, line_w=Pt(1))
text_in(box, [
    {"text": "staged-strategy.json", "size": 13, "bold": True, "color": NAVY, "space_after": 6},
    {"text": '{ "stages": [', "size": 12, "color": NAVY, "name": "Consolas"},
    {"text": '  {"name":"dev","groups":[{"name":"dev"}],', "size": 11.5, "color": NAVY, "name": "Consolas"},
    {"text": '   "afterStageWaitInSeconds":120},', "size": 11.5, "color": NAVY, "name": "Consolas"},
    {"text": '  {"name":"staging","groups":[{"name":"staging"}],', "size": 11.5, "color": NAVY, "name": "Consolas"},
    {"text": '   "afterStageWaitInSeconds":120},', "size": 11.5, "color": NAVY, "name": "Consolas"},
    {"text": '  {"name":"prod","groups":[{"name":"prod"}]}', "size": 11.5, "color": NAVY, "name": "Consolas"},
    {"text": '] }', "size": 12, "color": NAVY, "name": "Consolas"},
], anchor=MSO_ANCHOR.TOP)
box.text_frame.margin_left = Inches(0.18)
notes(s, "This is the production pattern and the heart of the value story: enforce order and add "
         "soak time so problems surface in dev/staging before prod. The strategy is reusable.")

# =============================================================== SLIDE 10 ======
s, top = content_slide("Approval gates — human sign-off",
                       kicker="Governance (preview)", page=pg())
bullets(s, Inches(0.7), top, Inches(6.2), Inches(4.6), [
    ("Add before/after gates on stages or groups", 0),
    ("The run pauses in Pending until a gate is approved", 0),
    ("Perfect for a manual go/no-go before production", 0, "good"),
    ("Combine with an automatic wait for bake time + human check", 0),
    ("Approve via CLI or the portal", 0),
])
box = rect(s, Inches(7.2), Inches(1.7), Inches(5.5), Inches(3.4), fill=LIGHT, line=AZURE, line_w=Pt(1))
text_in(box, [
    {"text": "Find & approve a pending gate", "size": 13, "bold": True, "color": NAVY, "space_after": 8},
    {"text": "az fleet gate list -g $RG -f $FLEET \\", "size": 12.5, "color": NAVY, "name": "Consolas"},
    {"text": "  --query \"[?status.state=='Pending']\"", "size": 12.5, "color": NAVY, "name": "Consolas", "space_after": 10},
    {"text": "az fleet gate approve \\", "size": 12.5, "color": NAVY, "name": "Consolas"},
    {"text": "  -g $RG -f $FLEET --gate-name $GATE_ID", "size": 12.5, "color": NAVY, "name": "Consolas"},
], anchor=MSO_ANCHOR.TOP)
box.text_frame.margin_left = Inches(0.2)
chip(s, Inches(0.7), Inches(5.7), Inches(12.0), Inches(0.7),
     "Canary pattern: upgrade dev → approval gate → then staging + prod", NAVY, size=15)
notes(s, "Gates bring change-management into the upgrade flow. Demo: start a gated run, watch it "
         "pause after the canary stage, approve, and see production proceed. Note it's preview.")

# =============================================================== SLIDE 11 ======
s, top = content_slide("Auto-upgrade profiles & channels",
                       kicker="Hands-off currency", page=pg())
textbox(s, Inches(0.7), top, Inches(12), Inches(0.5), [
    {"text": "Fleet Manager watches AKS releases and automatically creates & starts runs — "
             "optionally following your staged strategy.", "size": 16, "color": GRAY}])
data = [
    ["Channel", "Tracks", "Changes K8s version?"],
    ["Rapid", "Latest supported minor (N)", "Yes"],
    ["Stable", "One behind latest (N-1) — recommended for prod", "Yes"],
    ["TargetKubernetesVersion", "Latest patch of a minor you pin (e.g. 1.35)", "Patch only"],
    ["NodeImage", "Weekly node OS image refresh", "No"],
    ["SecurityPatch (preview)", "Linux OS security patches, weekly", "No"],
]
table(s, Inches(0.7), Inches(2.4), Inches(12.0), Inches(3.1), data, col_w=[3.4, 6.0, 2.6], font=13.5)
bullets(s, Inches(0.7), Inches(5.7), Inches(12), Inches(1.1), [
    ("Bind a strategy → auto runs are staged; else one-by-one", 0, "good"),
    ("Won't skip more than one minor at a time — baseline first with manual runs", 0, "warn"),
])
notes(s, "Auto-upgrade is how you STAY current after reaching a baseline. Stable + your staged "
         "strategy is the go-to production setup. Use generate-update-run to demo on demand.")

# =============================================================== SLIDE 12 ======
s, top = content_slide("Safety, resilience & version skew",
                       kicker="Upgrades you can trust", page=pg())
bullets(s, Inches(0.7), top, Inches(12), Inches(5.0), [
    ("Honors AKS planned maintenance windows on each member", 0, "good"),
    ("A member waits (Pending) until its window opens", 1),
    ("Kubernetes version skew: control plane and nodes within ±2 minors", 0),
    ("Always upgrade the control plane before node pools — Fleet does this for you", 1),
    ("Never skip more than one minor version per hop (e.g. 1.33 → 1.34 → 1.35)", 0, "warn"),
    ("Failure handling is graceful", 0, "head"),
    ("If a cluster fails, in-flight upgrades finish, then the run goes Failed", 1),
    ("Restart resumes from the last unprocessed cluster", 1, "good"),
    ("Kubernetes cannot downgrade — validate in dev/staging first (that's the point of staging)", 0, "warn"),
])
notes(s, "Address the 'is this safe?' question head-on: maintenance windows, skew rules, graceful "
         "failure + resume, and no-downgrade reality. Staged strategy is your safety net.")

# =============================================================== SLIDE 13 ======
s, top = content_slide("RBAC & delegation",
                       kicker="Who may upgrade", page=pg())
data = [
    ["Role", "Scope", "Grants"],
    ["Contributor", "Resource group / subscription", "Create the RG + AKS clusters"],
    ["Azure Kubernetes Fleet Manager Contributor", "The fleet", "Members, strategies, runs, auto-upgrade"],
    ["Fleet Manager Hub Cluster User Role", "The fleet", "Read fleet resources (+ hub kubeconfig on hub fleets)"],
]
table(s, Inches(0.7), top, Inches(12.0), Inches(2.5), data, col_w=[4.6, 3.2, 4.2], font=13)
bullets(s, Inches(0.7), Inches(4.35), Inches(12), Inches(2.2), [
    ("Delegate upgrades by granting Fleet Manager Contributor at the fleet scope — no broad subscription access", 0, "good"),
    ("Use a service principal / managed identity for CI/CD-driven upgrades", 0),
    ("Keep AKS Contributor separate from Fleet Manager Contributor (separation of duties)", 0),
    ("Hubless fleets have no Kubernetes data plane of their own to secure", 0),
])
notes(s, "Least privilege: a platform team can own upgrades via one role at the fleet scope, "
         "without owning every cluster or the subscription.")

# =============================================================== SLIDE 14 ======
s, top = content_slide("Portal & CLI experience",
                       kicker="Two ways to drive it", page=pg())
b1 = rect(s, Inches(0.7), top, Inches(5.8), Inches(4.4), fill=LIGHT, line=AZURE, line_w=Pt(1))
text_in(b1, [
    {"text": "Azure Portal", "size": 16, "bold": True, "color": AZURE, "space_after": 6},
    {"text": "Fleet → Settings → Multi-cluster update", "size": 13.5, "bold": True, "color": NAVY, "space_after": 6},
    {"text": "• Update runs — create / start / stop / skip", "size": 13.5, "color": DARK},
    {"text": "• Strategies — reusable stage/group templates", "size": 13.5, "color": DARK},
    {"text": "• Auto-upgrade profiles — channel config", "size": 13.5, "color": DARK},
    {"text": "• Overview dashboard: versions, node-image spread, run success/failure", "size": 13.5, "color": DARK},
], anchor=MSO_ANCHOR.TOP)
b1.text_frame.margin_left = Inches(0.2)
b2 = rect(s, Inches(6.9), top, Inches(5.8), Inches(4.4), fill=LIGHT, line=GREEN, line_w=Pt(1))
text_in(b2, [
    {"text": "Azure CLI  (az fleet)", "size": 16, "bold": True, "color": GREEN, "space_after": 6},
    {"text": "member · updaterun · updatestrategy", "size": 13.5, "bold": True, "color": NAVY, "space_after": 6},
    {"text": "autoupgradeprofile · gate", "size": 13.5, "bold": True, "color": NAVY, "space_after": 8},
    {"text": "az fleet updaterun create ... \\", "size": 12.5, "color": NAVY, "name": "Consolas"},
    {"text": "  --upgrade-type Full \\", "size": 12.5, "color": NAVY, "name": "Consolas"},
    {"text": "  --kubernetes-version 1.35.5 \\", "size": 12.5, "color": NAVY, "name": "Consolas"},
    {"text": "  --update-strategy-name ring", "size": 12.5, "color": NAVY, "name": "Consolas", "space_after": 8},
    {"text": "Scriptable, repeatable, CI/CD-friendly", "size": 12.5, "italic": True, "color": GRAY},
], anchor=MSO_ANCHOR.TOP)
b2.text_frame.margin_left = Inches(0.2)
notes(s, "Portal is great for demos and ad-hoc ops; CLI is what you automate. They act on the same "
         "fleet resources, so you can mix and match.")

# =============================================================== SLIDE 15 ======
s, top = content_slide("Hands-on lab (in the repo)",
                       kicker="Prove it end-to-end", page=pg())
bullets(s, Inches(0.7), top, Inches(6.2), Inches(4.8), [
    ("3 AKS clusters: dev / staging / prod", 0),
    ("Hubless fleet — free", 0, "good"),
    ("Walk two minor versions: 1.33 → 1.34 → 1.35", 0),
    ("Versions auto-detected — the lab won't go stale", 0, "good"),
    ("Bash automation + PowerShell mirror", 0),
    ("Optional zero-downtime demo workload (PDB + surge)", 0),
])
box = rect(s, Inches(7.2), Inches(1.7), Inches(5.5), Inches(4.6), fill=LIGHT, line=AZURE, line_w=Pt(1))
text_in(box, [
    {"text": "Six labs", "size": 14, "bold": True, "color": NAVY, "space_after": 6},
    {"text": "00  Provision fleet + members", "size": 13, "color": DARK},
    {"text": "01  Manual one-by-one run", "size": 13, "color": DARK},
    {"text": "02  Staged strategy (dev→staging→prod)", "size": 13, "color": DARK},
    {"text": "03  Node-image upgrade (Consistent)", "size": 13, "color": DARK},
    {"text": "04  Auto-upgrade profile (Stable)", "size": 13, "color": DARK},
    {"text": "05  Approval gates (bonus)", "size": 13, "color": DARK, "space_after": 10},
    {"text": "Fast path", "size": 14, "bold": True, "color": NAVY, "space_after": 4},
    {"text": "bash scripts/01-provision-fleet-and-members.sh", "size": 11.5, "color": NAVY, "name": "Consolas"},
    {"text": "bash scripts/02-manual-update-run.sh", "size": 11.5, "color": NAVY, "name": "Consolas"},
], anchor=MSO_ANCHOR.TOP)
box.text_frame.margin_left = Inches(0.2)
notes(s, "The lab makes the story tangible. Provision once, then run manual → staged → node-image → "
         "auto-upgrade → gates. Everything is scripted and idempotent-friendly with a cleanup script.")

# =============================================================== SLIDE 16 ======
s, top = content_slide("Recommended adoption path",
                       kicker="Best practices", page=pg())
steps = [
    ("1", "Start hubless", "Free; all you need for upgrades"),
    ("2", "Group by environment", "dev / staging / prod update groups"),
    ("3", "Baseline with manual runs", "Close version gaps one minor at a time"),
    ("4", "Adopt a staged strategy", "Enforce order + soak time; reuse it"),
    ("5", "Turn on Stable auto-upgrade", "Bound to the strategy → stay current, hands-off"),
    ("6", "Add NodeImage channel + gates", "Weekly OS patching; human sign-off before prod"),
]
y = Inches(1.7)
for num, title, sub in steps:
    chip(s, Inches(0.7), y, Inches(0.6), Inches(0.6), num, AZURE, size=16, shape=MSO_SHAPE.OVAL)
    textbox(s, Inches(1.5), y - Inches(0.03), Inches(11), Inches(0.7), [
        {"text": title, "size": 16, "bold": True, "color": NAVY},
        {"text": sub, "size": 13, "color": GRAY, "space_before": 0},
    ])
    y = y + Inches(0.82)
notes(s, "A pragmatic rollout: hubless → environment groups → manual baseline → staged strategy → "
         "Stable auto-upgrade → node-image + gates. This sequence de-risks the customer's adoption.")

# =============================================================== SLIDE 17 (LTS) =
s, top = content_slide("Kubernetes Long-Term Support (LTS)",
                       kicker="Before we wrap — extended support", page=pg())
bullets(s, Inches(0.6), top, Inches(6.7), Inches(4.9), [
    ("What it is", 0, "head"),
    ("Extends the support window for a Kubernetes version", 0),
    ("Community support ≈ 1 year (3 most recent GA minors)", 0),
    ("LTS adds 1 more year → 2 years total from GA", 0, "good"),
    ("Eligible: all supported versions from 1.27 onward", 0),
    ("LTS covers the two most recent patch versions", 0),
    ("Requires the Premium tier + selecting the LTS plan", 0, "warn"),
    ("Why it matters", 0, "head"),
    ("More time to plan & test upgrades; less churn for stable apps", 0),
    ("Stay supported — keep receiving backported CVE/security fixes", 0),
    ("Meet compliance & change-control constraints", 0),
])
# cost callout
cost = rect(s, Inches(7.6), Inches(1.7), Inches(5.1), Inches(2.35), fill=CARD, line=ORANGE, line_w=Pt(1.5))
text_in(cost, [
    {"text": "COST OF LTS (control plane only)", "size": 12, "bold": True, "color": ORANGE, "space_after": 6},
    {"text": "+500%", "size": 40, "bold": True, "color": ORANGE, "align": PP_ALIGN.CENTER, "space_after": 2},
    {"text": "Premium is 6× the Standard tier", "size": 13, "color": NAVY, "align": PP_ALIGN.CENTER, "space_after": 6},
    {"text": "Standard $0.10  →  Premium $0.60  per cluster / hour",
     "size": 12.5, "color": DARK, "align": PP_ALIGN.CENTER},
], anchor=MSO_ANCHOR.TOP)
cost.text_frame.margin_left = Inches(0.15)
# benefits / fleet tie-in
tie = rect(s, Inches(7.6), Inches(4.25), Inches(5.1), Inches(2.25), fill=LIGHT, line=AZURE, line_w=Pt(1))
text_in(tie, [
    {"text": "Benefits & Fleet Manager tie-in", "size": 13, "bold": True, "color": AZURE, "space_after": 6},
    {"text": "• 2-year runway per version — fewer, calmer upgrades", "size": 12.5, "color": DARK},
    {"text": "• Predictable, planned migration cadence", "size": 12.5, "color": DARK},
    {"text": "• Pair with Fleet auto-upgrade TargetKubernetesVersion", "size": 12.5, "color": DARK},
    {"text": "  channel + --long-term-support to pin & auto-patch LTS", "size": 12.5, "color": DARK},
    {"text": "• Cost is control-plane only; nodes billed as usual", "size": 12.5, "italic": True, "color": GRAY},
], anchor=MSO_ANCHOR.TOP)
tie.text_frame.margin_left = Inches(0.15)
notes(s, "LTS trade-off in one slide. Support math: 1 yr community + 1 yr LTS = 2 yrs from GA, "
         "eligible 1.27+. Enabling LTS means Premium tier: $0.10→$0.60 per cluster/hour = +500% "
         "(6×), control-plane only (compute/storage/networking unchanged). Position it as buying "
         "stability, security backports, and compliance headroom for slower-moving workloads. With "
         "Fleet Manager, use the TargetKubernetesVersion channel with --long-term-support to keep "
         "an LTS version auto-patched across the whole fleet.")

# =============================================================== SLIDE 18 ======
s = add_slide()
rect(s, 0, 0, EMU_W, EMU_H, fill=NAVY)
rect(s, 0, Inches(1.05), EMU_W, Inches(0.06), fill=TEAL)
textbox(s, Inches(0.8), Inches(0.5), Inches(12), Inches(0.7),
        [{"text": "Summary & next steps", "size": 30, "bold": True, "color": WHITE}])
bullets_data = [
    ("Fleet Manager centralizes AKS upgrades — Kubernetes + node images", 0),
    ("Hubless is free; a hub is only for workload placement", 0),
    ("Stages, groups & strategies enforce safe dev→staging→prod rollouts", 0),
    ("Auto-upgrade keeps you current; gates add human control", 0),
    ("LTS buys a 2-year runway per version at Premium tier (+500%, control-plane only)", 0),
]
tb = s.shapes.add_textbox(Inches(0.8), Inches(1.4), Inches(11.6), Inches(3.0))
tf = tb.text_frame; tf.word_wrap = True
for i, (t, lvl) in enumerate(bullets_data):
    p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
    p.space_after = Pt(9)
    r = p.add_run(); r.text = "✔  " + t
    _set_font(r, 17, color=RGBColor(0xE6,0xEE,0xF7))
# next steps card
card = rect(s, Inches(0.8), Inches(4.75), Inches(11.6), Inches(1.9), fill=RGBColor(0x1B,0x2B,0x45),
           line=TEAL, line_w=Pt(1))
text_in(card, [
    {"text": "Next steps", "size": 16, "bold": True, "color": TEAL, "space_after": 6},
    {"text": "1)  Run the lab:  bash scripts/01-provision-fleet-and-members.sh", "size": 14,
     "color": WHITE, "name": "Consolas"},
    {"text": "2)  Onboard a few real clusters into a hubless fleet & group them by environment",
     "size": 14, "color": WHITE},
    {"text": "3)  Adopt a staged strategy, then Stable auto-upgrade; evaluate LTS for slow-moving workloads",
     "size": 14, "color": WHITE},
], anchor=MSO_ANCHOR.TOP)
card.text_frame.margin_left = Inches(0.25)
notes(s, "Close with the value recap and a concrete call to action: run the lab, onboard real "
         "clusters, and land on staged auto-upgrade — plus LTS where stability/compliance justify the cost.")

# ------------------------------------------------------------------ save ------
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "AKS-Fleet-Manager.pptx")
prs.save(out)
print(f"Saved {out} with {len(prs.slides._sldIdLst)} slides")
