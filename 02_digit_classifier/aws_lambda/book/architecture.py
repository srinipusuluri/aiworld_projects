"""Draw figures/architecture.png."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

fig, ax = plt.subplots(figsize=(10, 6.4), dpi=170)
ax.set_xlim(0, 100)
ax.set_ylim(0, 64)
ax.axis("off")


def box(x, y, w, h, title, sub, color, dashed=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.3,rounding_size=1.2",
                                fc="white" if dashed else color, ec=color, lw=1.6,
                                ls="--" if dashed else "-"))
    ink = "#1F2937" if dashed else "white"
    ax.text(x + w / 2, y + h * .66, title, ha="center", va="center", color=ink, fontsize=9.5 if len(title) < 13 else 8.2, weight="bold")
    ax.text(x + w / 2, y + h * .28, sub, ha="center", va="center", color=ink, fontsize=7.6)


def arrow(a, b, label="", dashed=False, shift=(0, 1.3)):
    ax.annotate("", b, a, arrowprops=dict(arrowstyle="->", color="#475569", lw=1.4,
                                          ls="--" if dashed else "-"))
    ax.text((a[0] + b[0]) / 2 + shift[0], (a[1] + b[1]) / 2 + shift[1], label,
            ha="center", fontsize=7.4, color="#475569")


ax.text(1, 61.5, "Run time", fontsize=11, weight="bold", color="#0B1F3A")
box(1, 45, 18, 10, "Users", "browser, phone,\nwebsite, app", "#0B1F3A")
box(31, 45, 19, 10, "Function URL", "HTTPS, public", "#7C3AED")
box(62, 45, 20, 10, "AWS Lambda", "handler + model", "#D97706")
box(84.5, 45, 14, 10, "CloudWatch", "logs, 7 days", "#059669")
box(31, 31, 19, 9, "API Gateway", "optional: rate limits", "#0EA5E9", True)
box(62, 31, 20, 9, "IAM role", "may write logs", "#E11D48")
arrow((19.5, 50), (30.5, 50), "HTTPS")
arrow((50.5, 50), (61.5, 50), "event")
arrow((82.5, 50), (84, 50))
arrow((19.5, 46), (30.5, 36), "or", True, (-1, 1))
arrow((50.5, 36), (61.5, 46), "", True)
arrow((72, 40.5), (72, 44.5))
box(1, 31, 18, 9, "Salesforce", "optional: LWC + Apex", "#0EA5E9", True)
arrow((10, 40.5), (10, 44.5), "", True)

ax.plot([1, 99], [26, 26], color="#CBD5E1", lw=1)
ax.text(1, 22, "Deployment time", fontsize=11, weight="bold", color="#0B1F3A")
box(1, 8, 18, 10, "Your computer", "code, AWS CLI", "#0B1F3A")
box(31, 13, 19, 8, "Docker + ECR", "image, up to 10 GB", "#7C3AED")
box(31, 2, 19, 8, "Zip file", "up to 250 MB unzipped", "#0EA5E9")
box(62, 8, 20, 10, "Create / update", "Lambda function", "#D97706")
box(84, 8, 15.5, 10, "CloudFormation", "optional", "#059669", True)
arrow((19.5, 15), (30.5, 17), "build, push")
arrow((19.5, 11), (30.5, 6), "package", False, (0, -3))
arrow((50.5, 17), (61.5, 15))
arrow((50.5, 6), (61.5, 11))
arrow((84, 13), (82.5, 13), "", True)
fig.savefig(Path(__file__).resolve().parent.parent / "figures" / "architecture.png",
            bbox_inches="tight", facecolor="white")
