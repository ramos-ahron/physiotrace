"""Rebuild wait-times.svg. Run: python docs/diagrams/make_wait_chart.py

Figures: Fraser Institute, Waiting Your Turn 2023, median total wait from GP
referral to treatment by a specialist, in weeks. Edit DATA to update the chart.
"""
from pathlib import Path

DATA = [("Alberta", 33.5, "#9a4f36"), ("Canada", 27.7, "#335e49")]
W, H = 1000, 280
X0, SCALE = 170, 18  # bar origin and pixels per week
parts = [
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="wt-title wt-desc">',
    '<title id="wt-title">Median wait from GP referral to specialist treatment, 2023</title>',
    '<desc id="wt-desc">Alberta 33.5 weeks, Canada 27.7 weeks. This is specialist care in general, not physiotherapy alone.</desc>',
    f'<rect width="{W}" height="{H}" fill="#f7f8f4"/>',
    '<text x="24" y="40" font-family="Georgia, \'Times New Roman\', serif" font-size="24" fill="#213a31">Median wait, GP referral to specialist treatment, 2023</text>',
    '<text x="24" y="66" font-family="system-ui, \'Segoe UI\', Arial, sans-serif" font-size="15" fill="#5c665d">Weeks. All specialist care, not physiotherapy alone.</text>',
]
for i, (name, val, col) in enumerate(DATA):
    y = 100 + i * 70
    parts.append(f'<text x="24" y="{y + 32}" font-family="system-ui, \'Segoe UI\', Arial, sans-serif" font-size="20" fill="#213a31">{name}</text>')
    parts.append(f'<rect x="{X0}" y="{y}" width="{val * SCALE:.1f}" height="46" rx="6" fill="{col}"/>')
    parts.append(f'<text x="{X0 + val * SCALE + 12:.1f}" y="{y + 32}" font-family="system-ui, \'Segoe UI\', Arial, sans-serif" font-size="22" font-weight="600" fill="#213a31">{val}</text>')
parts.append('</svg>')
Path(__file__).with_name("wait-times.svg").write_text("\n".join(parts) + "\n", encoding="utf-8")
