#!/usr/bin/env python3
"""
Build the profile page's panes (cards/*.svg) from profile.json, in the same
terminal style as generate_profile_svg.py, reusing its helpers.

Usage:
    python3 generate_panes.py

The hero card reuses the portrait dots saved in assets/portrait-dots.svg.
To change the photo: run generate_profile_svg.py with your --image/--crop,
then `python3 generate_panes.py --portrait-from profile.svg` to save its dots.
"""
import argparse, hashlib, json, re
import generate_profile_svg as gen

G, W_, D, B, R = gen.GREEN, gen.WHITE, gen.DIM, gen.BORDER, gen.RED
AMBER = "#ffbd2e"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
e = gen.esc


def cw(size):
    return size * 0.6


def t(x, y, s, fill=W_, size=13, extra=""):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" '
            f'xml:space="preserve" {extra}>{s}</text>')


def frame(W, H, title, badges=None, body=""):
    """Same chrome as the hero card: border, traffic lights, prompt, badge."""
    pad, hh = 24, 52
    dot_y = pad + hh / 2
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{MONO}">',
         f'<rect width="{W}" height="{H}" fill="{gen.BG}"/>',
         f'<rect x="{pad}" y="{pad}" width="{W - 2 * pad}" height="{H - 2 * pad}" rx="14" fill="#070c0a" stroke="{B}" stroke-width="1.5"/>']
    for i, c in enumerate([gen.RED, gen.YELLOW, gen.GREENDOT]):
        p.append(f'<circle cx="{pad + 30 + i * 24}" cy="{dot_y}" r="6" fill="{c}"/>')
    p.append(t(pad + 130, dot_y + 5, e(title), G, 15))
    if badges:
        bx = W - pad - 24
        p.append(gen.cycling_badge(badges, bx, dot_y))
        p.append(f'<g transform="translate({bx},{dot_y})"><circle cx="12" cy="0" r="4" fill="{R}">'
                 f'<animate attributeName="opacity" values="1;0.15;1" dur="1.6s" repeatCount="indefinite"/></circle></g>')
    p.append(f'<line x1="{pad}" y1="{pad + hh}" x2="{W - pad}" y2="{pad + hh}" stroke="{B}" stroke-width="1"/>')
    p.append(body)
    p.append("</svg>")
    return "\n".join(p)


def row(x, y, i, inner, size=13):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" xml:space="preserve">{inner}</text>'


def span(s, fill=W_, extra=""):
    return f'<tspan fill="{fill}" {extra}>{e(s)}</tspan>'


# ---------- hero ----------
def hero(cfg, portrait):
    h = cfg["hero"]
    card_cfg = json.load(open("config.json"))
    card_cfg.update(fields=[], contact=[], footer_note="")
    svg = gen.build_svg(card_cfg, [[]]).replace("<g></g>", portrait, 1)
    svg = re.sub(r'<text[^>]*>(SYSTEM\.INFO|- CONTACT)</text>', "", svg)

    X0, Y0, Y1 = 556, 94, 616
    p = [gen.section_label("SYSTEM.INFO", X0, Y0)]
    y = Y0 + 28
    lc = gen.label_column([{"label": r[0]} for r in h["whoami"]])
    for i, r in enumerate(h["whoami"]):
        col = AMBER if len(r) > 2 and r[2] == "amber" else W_
        val = ("● " + r[1]) if col == AMBER else r[1]
        p.append(gen.field_row(r[0], val, X0, y, lc, value_color=col))
        y += 22
    y += 22
    p.append(gen.section_label("SERVICES", X0, y)); y += 26
    for name, desc in h["services"]:
        p.append(t(X0, y, span("› ", G) + span(name), size=13))
        p.append(t(X0 + 2 * cw(13), y + 17, e(desc), D, 12))
        y += 40
    y += 10
    p.append(gen.section_label("STATS", X0, y)); y += 36
    for i, (num, lab) in enumerate(h["stats"]):
        x = X0 + i * 148
        p.append(t(x, y, e(num), G, 26, 'font-weight="700"'))
        p.append(t(x, y + 20, e(lab), D, 11))
    p.append(t(X0, Y1 - 6, "&gt; " + e(h["footer"]) +
               f' <tspan fill="{G}">▍<animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></tspan>', D, 12))
    i = svg.rfind('<g clip-path="url(#cardClip)">')
    return svg[:i] + "".join(p) + svg[i:]


# ---------- career, as git log --graph ----------
def career(cfg):
    rows_ = cfg["career"]
    W, step, top = 1200, 50, 112
    H = top + step * len(rows_) + 20
    p = []
    x_graph, x_hash, x_date, x_role = 64, 88, 168, 360
    p.append(f'<line x1="{x_graph}" y1="{top - 4}" x2="{x_graph}" y2="{top + step * (len(rows_) - 1) - 4}" stroke="{D}" stroke-width="2"/>')
    for i, r in enumerate(rows_):
        period, title, org, note = r[:4]
        head = len(r) > 4 and r[4]
        y = top + i * step
        sha = hashlib.sha1((title + org).encode()).hexdigest()[:7]
        p.append(f'<circle cx="{x_graph}" cy="{y - 4}" r="{6 if head else 5}" fill="{G if head else gen.BG}" stroke="{G}" stroke-width="2"/>')
        label = span(title, W_, 'font-weight="700"') + (span("  @ " + org, G) if org else "")
        if head:
            label = span("(HEAD -> main) ", AMBER) + label
        p.append(row(x_hash, y, i, span(sha, D)))
        p.append(row(x_date, y, i, span(period, D)))
        p.append(row(x_role, y, i, label))
        p.append(row(x_role, y + 19, i, span(note, D), 12))
    return frame(W, H, "~ % git log --graph --format=career", ["5 YEARS · 0 FORCE-PUSHES"], "".join(p))


# ---------- public audits ----------
def audits(cfg):
    rows_ = cfg["audits"]
    W, step, top = 1200, 32, 140
    H = top + step * len(rows_) + 46
    x = [52, 150, 510, 740]
    p = [t(x[0], 108, "YEAR", D, 11, 'letter-spacing="2"'), t(x[1], 108, "PROTOCOL", D, 11, 'letter-spacing="2"'),
         t(x[2], 108, "TYPE", D, 11, 'letter-spacing="2"'), t(x[3], 108, "REPORT BY", D, 11, 'letter-spacing="2"'),
         f'<line x1="52" y1="120" x2="{W - 52}" y2="120" stroke="{B}" opacity="0.6"/>']
    for i, (yr, name, kind, firm, _url) in enumerate(rows_):
        y = top + i * step
        p.append(row(x[0], y, i, span(yr, D)))
        p.append(row(x[1], y, i, span(name, W_)))
        p.append(row(x[2], y, i, span(kind, G)))
        p.append(row(x[3], y, i, span(firm, D)))
        p.append(row(W - 140, y, i, span("↗ report", G)))
    p.append(t(52, top + step * len(rows_) + 8, "# " + e(cfg["audits_note"]), D, 12))
    return frame(W, H, "~ % ls ~/audits/public", ["READ THE REPORTS ↓"], "".join(p))


# ---------- talks ----------
def talks(cfg):
    rows_ = cfg["talks"]
    W, step, top = 1200, 30, 112
    H = top + step * len(rows_) + 62
    p = []
    for i, (yr, venue, title) in enumerate(rows_):
        y = top + i * step
        p.append(row(52, y, i, span("-rw-r--r--  ", D) + span(yr, W_) + "   " + span(f"{venue:<26}", G) + span(title, W_)))
    y = top + step * len(rows_) + 14
    p.append(t(52, y, span("drwxr-xr-x  ", D) + span("mentor/", G, 'font-weight="700"') + "   " + span(cfg["mentor"], W_)))
    return frame(W, H, "~ % ls -la ~/talks", [f"{len(rows_)} TALKS · 4 MENTORSHIPS"], "".join(p))


# ---------- open source cards ----------
def oss(item):
    _slug, name, desc, lang, shown, _url = item[:6]
    soon = len(item) > 6 and item[6] == "soon"
    W, H = 392, 210
    p = [t(52, 116, e(name), W_, 19, 'font-weight="700"'),
         t(52, 144, e(desc), D, 12)]
    if soon:
        # pushing soon: a progress bar that fills and restarts, instead of a link
        p.append(f'<rect x="52" y="160" width="288" height="6" rx="3" fill="#10261a"/>')
        p.append(f'<rect x="52" y="160" width="0" height="6" rx="3" fill="{AMBER}">'
                 f'<animate attributeName="width" values="0;250;250" keyTimes="0;0.8;1" dur="4s" repeatCount="indefinite"/></rect>')
        p.append(t(52, 182, span("● ", AMBER) + span(lang, W_) + span("   pushing soon", AMBER), size=12))
        return frame(W, H, "~ % git push", None, "".join(p))
    p.append(t(52, 180, span("● ", G) + span(lang, W_) + span("   ↗ ", D) + span(shown, G), size=12))
    return frame(W, H, "~ % cd " + name.lower(), None, "".join(p))


# ---------- contact ----------
def contact(cfg):
    c = cfg["contact"]
    W, H = 1200, 210
    defs, mk = gen.typewriter_command_line("razzor@localhost ~ % ", c["commands"], 52, 112, font_size=15, color=G)
    p = [defs, mk]
    y = 148
    for line in c["lines"]:
        p.append(t(52, y, e(line), D, 13)); y += 22
    x = 52
    for k, v in c["links"]:
        p.append(t(x, y + 8, span(f"[{k}] ", G) + span(v), size=14))
        x += (len(k) + len(v) + 9) * cw(14)
    return frame(W, H, "~ % ./contact.sh", ["SUDO MEOW", "PAWS ONLY"], "".join(p))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--portrait-from", help="save the portrait dots from a generated profile.svg first")
    args = ap.parse_args()
    if args.portrait_from:
        s = open(args.portrait_from).read()
        m = re.search(r'<g><circle cx="[^"]+" cy="[^"]+" r="[^"]+" fill="rgb\(.*?</g>', s, re.S)
        open("assets/portrait-dots.svg", "w").write(
            '<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="660" viewBox="0 0 1200 660">' + m.group(0) + "</svg>")
    portrait = re.search(r"<g>.*</g>", open("assets/portrait-dots.svg").read(), re.S).group(0)
    cfg = json.load(open("profile.json"))
    out = {"hero.svg": hero(cfg, portrait), "career.svg": career(cfg), "audits.svg": audits(cfg),
           "talks.svg": talks(cfg), "contact.svg": contact(cfg)}
    for item in cfg["oss"]:
        out[f"oss-{item[0]}.svg"] = oss(item)
    for name, svg in out.items():
        with open(f"cards/{name}", "w", encoding="utf-8") as f:
            f.write(svg)
        print(f"[ok] cards/{name} ({len(svg) // 1024} KB)")


if __name__ == "__main__":
    main()
