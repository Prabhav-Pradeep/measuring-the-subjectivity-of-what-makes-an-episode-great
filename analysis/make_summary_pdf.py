"""Builds SUMMARY.pdf, the short version of README.md.   python analysis/make_summary_pdf.py"""
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

ROOT = Path(__file__).resolve().parents[1]   # repo root
INK, INK2, RULE, ACCENT = colors.HexColor("#191919"), colors.HexColor("#555555"), colors.HexColor("#dddddd"), colors.HexColor("#257de0")

ss = getSampleStyleSheet()
H1 = ParagraphStyle("h1", parent=ss["Title"], fontSize=19, leading=23, alignment=TA_LEFT, textColor=INK, spaceAfter=2)
SUB = ParagraphStyle("sub", parent=ss["Normal"], fontSize=9.5, leading=13, textColor=INK2, spaceAfter=8)
H2 = ParagraphStyle("h2", parent=ss["Heading2"], fontSize=12.5, leading=16, textColor=INK, spaceBefore=7, spaceAfter=2)
P = ParagraphStyle("p", parent=ss["Normal"], fontSize=9.5, leading=13.2, textColor=INK, spaceAfter=5)
B = ParagraphStyle("b", parent=P, leftIndent=11, bulletIndent=1, spaceAfter=3)
CELL = ParagraphStyle("cell", parent=P, fontSize=8.6, leading=11, spaceAfter=0)
NOTE = ParagraphStyle("note", parent=P, fontSize=8.3, leading=11, textColor=INK2)


def bullets(items):
    return [Paragraph(t, B, bulletText="•") for t in items]


def table(rows, widths, bold_first_row=True):
    data = [[Paragraph(c, CELL) for c in r] for r in rows]
    t = Table(data, colWidths=widths, repeatRows=1)
    style = [("LINEBELOW", (0, 0), (-1, -1), 0.4, RULE), ("VALIGN", (0, 0), (-1, -1), "TOP"),
             ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]
    if bold_first_row:
        style += [("LINEBELOW", (0, 0), (-1, 0), 0.9, INK2)]
    t.setStyle(TableStyle(style))
    return t


story = [
    Paragraph("What makes a Mentalist episode great? I tested my own hunches", H1),
    Paragraph("The short version. For the full story, code and data, see the README in the repo.", SUB),

    Paragraph("Why this silly project is relevant", H2),
    Paragraph("Streaming platforms, studios and ad-tech companies all chase one question: <b>what about a piece of "
              "content makes people like it?</b> The answer lives in subjective stuff (story, characters, setting), "
              "while the outcome is a number. So the work is turning story into data -&gt;", P),
    *bullets([
        "<b>Measure the subjective thing:</b> a local LLM read 151 episode recaps and pulled out yes/no facts, each "
        "backed by a quote from the recap (applied NLP: information extraction, LLM-as-annotator, grounded answers).",
        "<b>Check the measurement:</b> a second rater on 30 episodes, every disagreement ruled on by me, hunches "
        "with failing tags marked \"can't tell\". The step most \"we used AI to analyse X\" projects skip.",
        "<b>Don't fool yourself:</b> test a million hypotheses and you WILL find noise that looks like gold. So I "
        "wrote the hunches down before seeing any test-season ratings and tested them on seasons they didn't come from.",
    ]),
    Paragraph("A small step (one show, 151 episodes), but the same discipline at toy scale. And it produces real "
              "subject knowledge: the episodes I <i>remembered</i> as great showed no sign of being <i>rated</i> higher.", P),

    Paragraph("The question", H2),
    Paragraph("I binged The Mentalist and noticed some episodes were distinctly better, despite a very formulaic "
              "structure. So there must be recurring ingredients that make an episode great. My hunches came mainly "
              "from my S3-S4 run, and the strongest was episodes where Jane faces a <b>rival con</b>: Kristina Frye, "
              "Bret Stiles, or a newbie like Nate Glass. Do IMDb viewers agree? (Also: my reply to my mother, who says "
              "\"Questions won't come from the TV show you watch\".)", P),

    Paragraph("My hunches", H2),
    table([
        ["Hunch", "Expected"],
        ["<b>H9 (primary): a rival con is in play</b> (fake psychic, cult leader, grifter)", "Higher"],
        ["H1: domestic murder (affair/spouse motive, suburban family victim)", "Lower"],
        ["H2: someone from a main character's personal life shows up", "Higher"],
        ["H3: FBI agents work the case (CBI era)", "Higher"],
        ["H4: a returning case or villain, Red John included", "Higher"],
        ["H6a: rural setting / H6b: a specialised world, e.g. an orchestra or boxing gym", "Higher"],
        ["H7: victim, suspect or family has a criminal past", "Higher"],
        ["H8: a young girl has a real role", "Higher"],
    ], [140 * mm, 30 * mm]),
    Paragraph("H5 (Cho gets lots of lines) was dropped before computing anything for it.", NOTE),

    Paragraph("How I tested it", H2),
    *bullets([
        "<b>Preregistered:</b> hunches and rules committed before seeing any test-season ratings (I had seen some S3-S4 ones), with dated amendments.",
        "<b>Held-out test:</b> the hunches came from S3-S4, so the real test is S1, 2, 5, 6, 7 (103 episodes). "
        "S3-S4 is reported separately as \"in-sample\".",
        "<b>Tagging:</b> Qwen 2.5 14B on a free Kaggle GPU read each fan-wiki recap (I had transcripts for only 38 "
        "episodes, and they miss what's shown but never said). Code turned answers into tags and threw out any \"yes\" "
        "whose quote wasn't really in the recap. 5 prompt versions, tuned only on S3-S4, then frozen.",
        "<b>Hand-check:</b> 30 random episodes tagged blind by Claude; I ruled on all 60 disagreements. Tags that "
        "failed went to \"can't tell\", whatever their result.",
        "<b>Score:</b> each episode's rating as a z-score <i>within its own season</i>, so a great episode isn't "
        "confused with a great season.",
        "<b>Regression:</b> all hunches at once plus controls, one-sided tests, Holm correction for the 8 secondary "
        "hunches, and a bar set in advance: an effect must be at least 0.3 season-SDs to matter. First run on fake "
        "random ratings to prove the code works without peeking.",
    ]),

    Paragraph("What I found", H2),
    Image(str(ROOT / "analysis" / "chart.png"), width=138 * mm, height=138 * mm * 1096 / 1630),
    Spacer(1, 4),
    *bullets([
        "<b>Every preregistered hunch came out \"can't tell\"</b>, so these are leans, not results.",
        "<b>No sign of my favourite hunch.</b> Rival con episodes rate like any other (-0.08), even in S3-S4 where "
        "the hunch came from (-0.03). Memorable, not visibly higher-rated, though a small effect can't be ruled out.",
        "<b>RED JOHN EPISODES ARE (ALMOST ALWAYS) CERTIFIED BANGERS.</b> +1.33 season-SDs (95% CI +0.70 to +1.96); in raw "
        "ratings a typical one beats about 85% of its season. Premieres and finales seem to get a bump too (+0.87), "
        "but Red John still holds at +1.04 on top. Exploratory, since \"Red John alone\" came from splitting H4.",
        "<b>Rural leaned the other way</b> (-0.57). Gritty and scary for me, not for comfort watchers. Lightly held: "
        "the rural tag failed the hand-check.",
        "<b>Young girl</b> leans positive (+0.68), but on only 7 episodes.",
        "<b>Why so much \"can't tell\":</b> 103 episodes can only catch effects of about 0.6 season-SDs and up. "
        "Catching 0.3 would need ~400 episodes; the show has 151.",
    ]),

    Paragraph("What went wrong along the way", H2),
    *bullets([
        "The tagger got the FBI era wrong on 18 episodes and I caught it only after seeing results. Fixed from the "
        "show's timeline (a fact, not a judgment), both versions kept: results barely moved.",
        "The tagger reads one recap at a time, so it can't spot a returning villain. \"Returning\" became \"Red John\".",
        "The first tagger (a 3B model on my laptop CPU) looped on episode 1 for 7,500+ tokens. Moved to Kaggle.",
    ]),

    Paragraph("Something I noticed", H2),
    Paragraph("Domestic murders (H1) and team members' personal lives (H2) <b>never</b> share an episode: 0, where "
              "chance predicts about 3. My 2 cents: the writers keep tragedy away from the regulars, and/or protect "
              "the show's one central family tragedy, Jane's. Spotted after the fact among 45 pairs, so it's a "
              "hypothesis, not a finding.", P),

    Paragraph("Limits", H2),
    Paragraph("One show, 151 episodes. IMDb raters aren't everyone. Recap-based tags miss things. The rival con tag "
              "is noisy, which drags its effect toward zero, so a small real effect could be hiding there.", P),

    Spacer(1, 6),
    Paragraph("Recaps: The Mentalist Wiki (thementalist.fandom.com), CC BY-SA. Episode list and ratings: IMDb "
              "non-commercial datasets. I came up with the hunches, the tag rules, every ruling and the "
              "interpretations, and wrote the analysis with guidance; Claude (an AI assistant) helped define the "
              "hunches, wrote the scrapers and tagging prompt, parts of the code, and the blind second tagging; Qwen "
              "2.5 14B did the tagging.", NOTE),
]


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(INK2)
    canvas.drawRightString(A4[0] - 18 * mm, 10 * mm, f"{doc.page}")
    canvas.restoreState()


doc = SimpleDocTemplate(str(ROOT / "SUMMARY.pdf"), pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
                        topMargin=15 * mm, bottomMargin=15 * mm,
                        title="What makes a Mentalist episode great? (short version)")
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print("Saved -> SUMMARY.pdf")
